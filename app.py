# from flask import Flask, render_template, request, redirect, session
# import sqlite3
# import os

# app = Flask(__name__)
# app.secret_key = "usb_secret"

# DB = "database.db"

# # ===== INIT DATABASE =====
# def init_db():
#     conn = sqlite3.connect(DB)
#     c = conn.cursor()

#     c.execute('''CREATE TABLE IF NOT EXISTS devices (
#         id INTEGER PRIMARY KEY AUTOINCREMENT,
#         device_id TEXT UNIQUE
#     )''')

#     conn.commit()
#     conn.close()

# init_db()

# # ===== LOGIN =====
# @app.route("/", methods=["GET", "POST"])
# def login():
#     error = None
#     if request.method == "POST":
#         if request.form["username"] == "admin" and request.form["password"] == "admin123":
#             session["user"] = "admin"
#             return redirect("/dashboard")
#         else:
#             error = "Invalid Credentials"
#     return render_template("login.html", error=error)

# # ===== DASHBOARD =====
# @app.route("/dashboard")
# def dashboard():
#     if "user" not in session:
#         return redirect("/")

#     conn = sqlite3.connect(DB)
#     c = conn.cursor()
#     c.execute("SELECT * FROM devices")
#     devices = c.fetchall()

#     # Read logs
#     if os.path.exists("logs.txt"):
#         with open("logs.txt") as f:
#             logs = f.readlines()
#     else:
#         logs = []

#     unauthorized_count = len([l for l in logs if "UNAUTHORIZED" in l])
#     authorized_count = len([l for l in logs if "AUTHORIZED" in l])
#     last_device = logs[-1] if logs else "No device yet"

#     conn.close()

#     return render_template("dashboard.html",
#         devices=devices,
#         total_logs=len(logs),
#         unauthorized_count=unauthorized_count,
#         authorized_count=authorized_count,
#         last_device=last_device,
#         unauthorized=(unauthorized_count > 0)
#     )

# # ===== ADD DEVICE =====
# @app.route("/add_device", methods=["GET", "POST"])
# def add_device():
#     if "user" not in session:
#         return redirect("/")

#     if request.method == "POST":
#         device_id = request.form["device_id"]

#         conn = sqlite3.connect(DB)
#         c = conn.cursor()
#         try:
#             c.execute("INSERT INTO devices (device_id) VALUES (?)", (device_id,))
#             conn.commit()
#         except:
#             pass
#         conn.close()

#         return redirect("/dashboard")

#     return render_template("add_device.html")

# # ===== DELETE DEVICE =====
# @app.route("/delete_device/<int:id>")
# def delete_device(id):
#     conn = sqlite3.connect(DB)
#     c = conn.cursor()
#     c.execute("DELETE FROM devices WHERE id=?", (id,))
#     conn.commit()
#     conn.close()
#     return redirect("/dashboard")

# # ===== LOGS =====
# @app.route("/logs")
# def logs():
#     if "user" not in session:
#         return redirect("/")

#     if os.path.exists("logs.txt"):
#         with open("logs.txt") as f:
#             data = f.readlines()
#     else:
#         data = []

#     return render_template("logs.html", logs=data)

# # ===== LOGOUT =====
# @app.route("/logout")
# def logout():
#     session.clear()
#     return redirect("/")

# if __name__ == "__main__":
#     app.run(debug=True)




from flask import Flask, render_template, request, redirect, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "usb_secret"

DB = "database.db"

# ===== INIT DATABASE =====
def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS devices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        device_id TEXT UNIQUE
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        device_name TEXT,
        device_id TEXT,
        status TEXT
    )''')

    conn.commit()
    conn.close()

init_db()

# ===== LOGIN =====
@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        if request.form["username"] == "admin" and request.form["password"] == "admin123":
            session["user"] = "admin"
            return redirect("/dashboard")
        else:
            error = "Invalid Credentials"
    return render_template("login.html", error=error)

# ===== DASHBOARD =====
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("SELECT * FROM devices")
    devices = c.fetchall()

    # 🔥 Pending Requests Count
    c.execute("SELECT COUNT(*) FROM requests WHERE status='PENDING'")
    pending_requests = c.fetchone()[0]

    # Logs
    if os.path.exists("logs.txt"):
        with open("logs.txt") as f:
            logs = f.readlines()
    else:
        logs = []

    unauthorized_count = len([l for l in logs if "UNAUTHORIZED" in l])
    authorized_count = len([l for l in logs if "AUTHORIZED" in l])
    last_device = logs[-1] if logs else "No device yet"

    conn.close()

    return render_template("dashboard.html",
        devices=devices,
        total_logs=len(logs),
        unauthorized_count=unauthorized_count,
        authorized_count=authorized_count,
        last_device=last_device,
        unauthorized=(unauthorized_count > 0),
        pending_requests=pending_requests
    )

# ===== REQUESTS PAGE =====
@app.route("/requests")
def requests_page():
    if "user" not in session:
        return redirect("/")

    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT * FROM requests WHERE status='PENDING'")
    data = c.fetchall()
    conn.close()

    return render_template("requests.html", requests=data)

# ===== APPROVE =====
@app.route("/approve/<int:id>")
def approve(id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("SELECT device_id FROM requests WHERE id=?", (id,))
    device = c.fetchone()

    if device:
        c.execute("INSERT OR IGNORE INTO devices (device_id) VALUES (?)", (device[0],))
        c.execute("UPDATE requests SET status='APPROVED' WHERE id=?", (id,))

    conn.commit()
    conn.close()
    return redirect("/requests")

# ===== REJECT =====
@app.route("/reject/<int:id>")
def reject(id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("UPDATE requests SET status='REJECTED' WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/requests")

# ===== ADD DEVICE =====
@app.route("/add_device", methods=["GET", "POST"])
def add_device():
    if "user" not in session:
        return redirect("/")

    if request.method == "POST":
        device_id = request.form["device_id"]

        conn = sqlite3.connect(DB)
        c = conn.cursor()
        try:
            c.execute("INSERT INTO devices (device_id) VALUES (?)", (device_id,))
            conn.commit()
        except:
            pass
        conn.close()

        return redirect("/dashboard")

    return render_template("add_device.html")

# ===== DELETE DEVICE =====
@app.route("/delete_device/<int:id>")
def delete_device(id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("DELETE FROM devices WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect("/dashboard")

# ===== LOGS =====
@app.route("/logs")
def logs():
    if "user" not in session:
        return redirect("/")

    if os.path.exists("logs.txt"):
        with open("logs.txt") as f:
            data = f.readlines()
    else:
        data = []

    return render_template("logs.html", logs=data)

# ===== LOGOUT =====
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)