from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash
from datetime import datetime
import pymysql

# Fix for MySQL connection using PyMySQL
pymysql.install_as_MySQLdb()

app = Flask(__name__)
app.secret_key = 'police_secret_key'

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:@127.0.0.1/securityinfo_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ----------------------------------------------------------------
# DATABASE MODELS
# ----------------------------------------------------------------

class Personnel(db.Model):
    __tablename__ = 'personnel'
    __table_args__ = {'extend_existing': True}
    id = db.Column(db.Integer, primary_key=True)
    officer_id = db.Column(db.String(20), unique=True, nullable=False)
    fname = db.Column(db.String(100))
    password = db.Column(db.String(255))
    rank = db.Column(db.String(50))
    role = db.Column(db.String(20), default='Officer')
    sex = db.Column(db.String(10))
    dob = db.Column(db.Date)
    age = db.Column(db.Integer)
    height = db.Column(db.String(10))
    address = db.Column(db.Text)
    department = db.Column(db.String(100))

class Signal(db.Model):
    __tablename__ = 'signals'
    __table_args__ = {'extend_existing': True}
    id = db.Column(db.Integer, primary_key=True)
    signal_type = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    details = db.Column(db.Text) 
    status = db.Column(db.String(20), default='Pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ----------------------------------------------------------------
# ROUTES
# ----------------------------------------------------------------

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        try:
            officer_id = request.form.get('officer_id')
            password = request.form.get('password')

            user = Personnel.query.filter_by(officer_id=officer_id).first()

            if user and check_password_hash(user.password, password):
                session['user_id'] = user.id
                session['user_name'] = user.fname
                session['role'] = user.role
                return redirect(url_for('dashboard'))
            else:
                flash("Invalid ID or Password", "danger")
                return redirect(url_for('login'))
        except Exception as e:
            return f"System Error: {e}. Check if XAMPP MySQL is running."
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # FIXED: Changed 'Signals.id' to 'Signal.id'
    signals = Signal.query.order_by(Signal.id.desc()).all()
    
    total_signals = len(signals)
    intrusion_count = Signal.query.filter_by(signal_type='Intrusion').count()
    
    return render_template('dashboard.html', 
                           signals=signals, 
                           total_signals=total_signals, 
                           intrusion_count=intrusion_count)

@app.route('/submit_signal', methods=['POST'])
def submit_signal():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    new_signal = Signal(
        signal_type=request.form.get('signal_type'),
        location=request.form.get('location'),
        details=request.form.get('details'),
        status='Pending'
    )

    try:
        db.session.add(new_signal)
        db.session.commit()
        flash("Signal Broadcasted Successfully!", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error broadcasting signal: {str(e)}", "danger")

    return redirect(url_for('dashboard'))

@app.route('/report', methods=['GET', 'POST'])
def report():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('report.html')

@app.route('/manage_personnel')
def manage_personnel():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    all_officers = Personnel.query.all()
    return render_template('personnel.html', officers=all_officers)

@app.route('/add_officer', methods=['POST'])
def add_officer():
    if 'user_id' not in session: 
        return redirect(url_for('login'))
    
    dob_str = request.form.get('dob')
    dob_date = datetime.strptime(dob_str, '%Y-%m-%d').date() if dob_str else None

    new_user = Personnel(
        officer_id=request.form.get('officer_id'),
        fname=request.form.get('fname'),
        password=generate_password_hash(request.form.get('password')),
        rank=request.form.get('rank'),
        role=request.form.get('role'),
        sex=request.form.get('sex'),
        dob=dob_date,
        age=request.form.get('age'),
        height=request.form.get('height'),
        address=request.form.get('address'),
        department=request.form.get('department')
    )

    try:
        db.session.add(new_user)
        db.session.commit()
        flash("Officer successfully added!", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error: {str(e)}", "danger")

    return redirect(url_for('manage_personnel'))

@app.route('/delete/<int:id>')
def delete_signal(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    signal_to_delete = Signal.query.get_or_404(id)
    try:
        db.session.delete(signal_to_delete)
        db.session.commit()
        flash("Signal record deleted successfully.", "info")
    except Exception as e:
        db.session.rollback()
        flash("Error: Could not delete record.", "danger")
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)