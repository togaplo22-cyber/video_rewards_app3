
from flask import Flask, render_template, request, redirect, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'secret_key'
DB_PATH = 'database.db'

# Initialize database
if not os.path.exists(DB_PATH):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cellphone TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            is_admin INTEGER DEFAULT 0,
            income REAL DEFAULT 0.0
        )
    """)
    c.execute("""
        INSERT INTO users (cellphone, password, is_admin)
        VALUES (?, ?, ?)
    """, ('09186087606', 'Password1515', 1))
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return redirect('/login')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        cellphone = request.form['cellphone']
        password = request.form['password']
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE cellphone=? AND password=?", (cellphone, password))
        user = c.fetchone()
        conn.close()
        if user:
            session['user_id'] = user[0]
            session['is_admin'] = user[3]
            return redirect('/admin' if user[3] else '/dashboard')
        else:
            return "Invalid credentials"
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        cellphone = request.form['cellphone']
        password = request.form['password']
        try:
            conn = sqlite3.connect(DB_PATH)
            c = conn.cursor()
            c.execute("INSERT INTO users (cellphone, password) VALUES (?, ?)", (cellphone, password))
            conn.commit()
            conn.close()
            return redirect('/login')
        except sqlite3.IntegrityError:
            return "Cellphone number already registered"
    return render_template('register.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT income FROM users WHERE id=?", (session['user_id'],))
    income = c.fetchone()[0]
    conn.close()
    return f"Welcome to your dashboard. Accumulated income: ₱{income:.2f}"

@app.route('/admin')
def admin():
    if 'user_id' not in session or not session.get('is_admin'):
        return redirect('/login')
    return "Welcome to the admin dashboard."

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
