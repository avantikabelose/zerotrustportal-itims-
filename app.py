from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "supersecretkey"

# Database connection
def get_db():
    conn = sqlite3.connect("users.db")
    conn.row_factory = sqlite3.Row
    return conn

# Logging function
def log_activity(message):
    with open("security_logs.txt", "a") as file:
        file.write(f"{datetime.now()} - {message}\n")

@app.route('/', methods=['GET', 'POST'])
def login():
    message = ""

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        device_id = request.form['device_id']

        conn = get_db()
        user = conn.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        ).fetchone()

        if user:
            if user['failed_attempts'] >= 3:
                message = "Account Locked!"
                log_activity(f"Account Locked: {username}")

            elif user['password'] == password and user['device_id'] == device_id:
                conn.execute(
                    "UPDATE users SET failed_attempts=0 WHERE username=?",
                    (username,)
                )
                conn.commit()

                session['username'] = username
                session['role'] = user['role']

                log_activity(f"Login Success: {username}")

                if user['role'] == 'admin':
                    return redirect(url_for('admin'))
                else:
                    return redirect(url_for('dashboard'))

            else:
                conn.execute(
                    "UPDATE users SET failed_attempts = failed_attempts + 1 WHERE username=?",
                    (username,)
                )
                conn.commit()

                message = "Invalid Credentials!"
                log_activity(f"Failed Login Attempt: {username}")
        else:
            message = "User Not Found!"
            log_activity(f"Unknown User Attempt: {username}")

    return render_template("login.html", message=message)


@app.route('/dashboard')
def dashboard():
    if 'username' in session and session['role'] == 'user':
        return render_template("dashboard.html", username=session['username'])
    return redirect(url_for('login'))


@app.route('/admin')
def admin():
    if 'username' in session and session['role'] == 'admin':
        return render_template("admin.html", username=session['username'])
    return redirect(url_for('login'))


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True)
