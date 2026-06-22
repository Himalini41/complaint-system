from flask import Flask, render_template, request, redirect, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'secret_key'


# -------------------- DATABASE INITIALIZATION --------------------

def init_db():
    conn = sqlite3.connect('complaint_system.db')
    cursor = conn.cursor()

    # Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            email TEXT,
            password TEXT
        )
    ''')

    # Complaints Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS complaints (
            complaint_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            title TEXT,
            description TEXT,
            status TEXT DEFAULT 'Pending',
            assigned_to TEXT DEFAULT 'Not Assigned'
        )
    ''')

    # Admin Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            password TEXT
        )
    ''')

    # Insert Default Admin If Not Exists
    cursor.execute("SELECT * FROM admin WHERE username=?", ("admin",))
    admin_exists = cursor.fetchone()

    if not admin_exists:
        cursor.execute(
            "INSERT INTO admin (username, password) VALUES (?, ?)",
            ("admin", generate_password_hash("admin123"))
        )

    conn.commit()
    conn.close()


# -------------------- HOME --------------------

@app.route('/')
def index():
    return render_template('index.html')


# -------------------- USER REGISTER --------------------

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])

        conn = sqlite3.connect('complaint_system.db')
        cur = conn.cursor()
        cur.execute("INSERT INTO users (username,email,password) VALUES (?,?,?)",
                    (username, email, password))
        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template('register.html')


# -------------------- USER LOGIN --------------------

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('complaint_system.db')
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=?", (username,))
        user = cur.fetchone()
        conn.close()

        if user and check_password_hash(user[3], password):
            session['user_id'] = user[0]
            session['username'] = user[1]
            return redirect('/user_dashboard')
        else:
            return "Invalid Credentials"

    return render_template('login.html')


# -------------------- SUBMIT COMPLAINT --------------------

@app.route('/submit_complaint', methods=['GET', 'POST'])
def submit_complaint():
    if 'user_id' in session:
        if request.method == 'POST':
            title = request.form['title']
            description = request.form['description']

            conn = sqlite3.connect('complaint_system.db')
            cur = conn.cursor()
            cur.execute("INSERT INTO complaints (user_id,title,description) VALUES (?,?,?)",
                        (session['user_id'], title, description))
            conn.commit()
            conn.close()

            return redirect('/user_dashboard')

        return render_template('submit_complaint.html')

    return redirect('/login')


# -------------------- USER DASHBOARD --------------------

@app.route('/user_dashboard')
def user_dashboard():
    if 'user_id' in session:
        conn = sqlite3.connect('complaint_system.db')
        cur = conn.cursor()
        cur.execute("SELECT * FROM complaints WHERE user_id=?",
                    (session['user_id'],))
        complaints = cur.fetchall()
        conn.close()

        return render_template('user_dashboard.html', complaints=complaints)

    return redirect('/login')


# -------------------- COMPLAINT STATUS --------------------

@app.route('/complaint_status')
def complaint_status():
    if 'user_id' in session:
        conn = sqlite3.connect('complaint_system.db')
        cur = conn.cursor()
        cur.execute("SELECT * FROM complaints WHERE user_id=?",
                    (session['user_id'],))
        complaints = cur.fetchall()
        conn.close()

        return render_template('complaint_status.html', complaints=complaints)

    return redirect('/login')


# -------------------- ADMIN LOGIN --------------------

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('complaint_system.db')
        cur = conn.cursor()
        cur.execute("SELECT * FROM admin WHERE username=?", (username,))
        admin_user = cur.fetchone()
        conn.close()

        if admin_user and check_password_hash(admin_user[2], password):
            session['admin'] = admin_user[0]
            return redirect('/admin_dashboard')
        else:
            return "Invalid Admin Credentials"

    return render_template('admin_login.html')


# -------------------- ADMIN DASHBOARD --------------------

@app.route('/admin_dashboard')
def admin_dashboard():
    if 'admin' in session:
        conn = sqlite3.connect('complaint_system.db')
        cur = conn.cursor()
        cur.execute("SELECT * FROM complaints")
        complaints = cur.fetchall()
        conn.close()

        return render_template('admin_dashboard.html', complaints=complaints)

    return redirect('/admin')


# -------------------- UPDATE STATUS --------------------

@app.route('/update_status/<int:complaint_id>', methods=['POST'])
def update_status(complaint_id):
    if 'admin' in session:
        status = request.form['status']
        assigned_to = request.form['assigned_to']

        conn = sqlite3.connect('complaint_system.db')
        cur = conn.cursor()
        cur.execute("UPDATE complaints SET status=?, assigned_to=? WHERE complaint_id=?",
                    (status, assigned_to, complaint_id))
        conn.commit()
        conn.close()

        return redirect('/admin_dashboard')

    return redirect('/admin')


# -------------------- LOGOUT --------------------

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


# -------------------- RUN APP --------------------

if __name__ == '__main__':
    init_db()   # VERY IMPORTANT
    app.run(debug=True)