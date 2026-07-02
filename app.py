# from flask import Flask, render_template, request, redirect, session, jsonify
# import pandas as pd
# import sqlite3
# import os

# app = Flask(__name__)
# app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key")

# ADMIN_PASSWORD = "nuces-2029"
# DATABASE = "database.db"


# # ---------------- DATABASE ----------------

# def create_database():
#     conn = sqlite3.connect(DATABASE)
#     cursor = conn.cursor()
#     cursor.execute("""
#         CREATE TABLE IF NOT EXISTS students (
#             ARN TEXT PRIMARY KEY,
#             Name TEXT,
#             Date TEXT,
#             Time TEXT,
#             LAB TEXT,
#             Seat TEXT
#         )
#     """)
#     conn.commit()
#     conn.close()


# def upload_excel(file):
#     df = pd.read_excel(file)
#     df.columns = df.columns.str.strip()

#     conn = sqlite3.connect(DATABASE)
#     cursor = conn.cursor()
#     cursor.execute("DELETE FROM students")

#     for _, row in df.iterrows():
#         # Format date nicely if it's a datetime
#         date_val = str(row["Date"])
#         try:
#             date_val = pd.to_datetime(row["Date"]).strftime("%d %B %Y")
#         except:
#             pass

#         # Format time nicely
#         time_val = str(row["Time"]).strip()
#         try:
#             time_val = pd.to_datetime(row["Time"], format="%H:%M:%S").strftime("%I:%M %p")
#         except:
#             try:
#                 time_val = str(row["Time"]).strip()
#             except:
#                 pass

#         cursor.execute(
#             "INSERT OR REPLACE INTO students VALUES (?,?,?,?,?,?)",
#             (
#                 str(int(float(str(row["ARN"]).replace(".0", "")))),
#                 str(row["Name"]).strip(),
#                 date_val,
#                 time_val,
#                 str(row["LAB"]).strip(),
#                 str(row["Seat"]).strip()
#             )
#         )

#     conn.commit()
#     conn.close()


# def preload_excel_if_empty():
#     """Load the students.xlsx on first run if DB is empty."""
#     conn = sqlite3.connect(DATABASE)
#     cursor = conn.cursor()
#     cursor.execute("SELECT COUNT(*) FROM students")
#     count = cursor.fetchone()[0]
#     conn.close()

#     if count == 0 and os.path.exists("students.xlsx"):
#         upload_excel("students.xlsx")


# # ---------------- STUDENT ----------------

# @app.route("/")
# def home():
#     return render_template("index.html")


# @app.route("/search", methods=["POST"])
# def search():
#     arn = request.form.get("arn", "").strip()

#     if not arn:
#         return render_template("index.html", error="Please enter an ARN number.")

#     conn = sqlite3.connect(DATABASE)
#     cursor = conn.cursor()
#     cursor.execute("SELECT * FROM students WHERE ARN=?", (arn,))
#     student = cursor.fetchone()
#     conn.close()

#     if student:
#         return render_template("index.html", student=student)
#     else:
#         return render_template("index.html", not_found=True, arn=arn)


# # ---------------- ADMIN ----------------

# @app.route("/admin")
# def admin_login():
#     if "admin" in session:
#         return redirect("/dashboard")
#     return render_template("admin_login.html")


# @app.route("/admin/check", methods=["POST"])
# def check_admin():
#     password = request.form.get("password", "")
#     if password == ADMIN_PASSWORD:
#         session["admin"] = True
#         return redirect("/dashboard")
#     return render_template("admin_login.html", error="Incorrect password. Please try again.")


# @app.route("/dashboard")
# def dashboard():
#     if "admin" not in session:
#         return redirect("/admin")

#     conn = sqlite3.connect(DATABASE)
#     cursor = conn.cursor()
#     cursor.execute("SELECT COUNT(*) FROM students")
#     count = cursor.fetchone()[0]
#     conn.close()

#     return render_template("admin.html", student_count=count)


# @app.route("/upload", methods=["POST"])
# def upload():
#     if "admin" not in session:
#         return redirect("/admin")

#     file = request.files.get("file")
#     if not file or file.filename == "":
#         return render_template("admin.html", error="No file selected.", student_count=0)

#     if not file.filename.endswith(('.xlsx', '.xls')):
#         return render_template("admin.html", error="Please upload a valid Excel file (.xlsx or .xls).", student_count=0)

#     try:
#         upload_excel(file)
#         conn = sqlite3.connect(DATABASE)
#         cursor = conn.cursor()
#         cursor.execute("SELECT COUNT(*) FROM students")
#         count = cursor.fetchone()[0]
#         conn.close()
#         return render_template("admin.html", success=True, student_count=count)
#     except Exception as e:
#         return render_template("admin.html", error=f"Upload failed: {str(e)}", student_count=0)


# @app.route("/logout")
# def logout():
#     session.pop("admin", None)
#     return redirect("/admin")


# create_database()
# preload_excel_if_empty()

# if __name__ == "__main__":
#     app.run(debug=False, host="0.0.0.0", port=5000)
from flask import Flask, render_template, request, redirect, session
import pandas as pd
import sqlite3
import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "fast-nuces-islamabad-secret-2029")

ADMIN_PASSWORD = "nuces-2029"
DATABASE = "database.db"


# ---------------- DATABASE ----------------

def create_database():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            ARN TEXT PRIMARY KEY,
            Name TEXT,
            Date TEXT,
            Time TEXT,
            LAB TEXT,
            Seat TEXT
        )
    """)
    conn.commit()
    conn.close()


def upload_excel(file):
    df = pd.read_excel(file)
    df.columns = df.columns.str.strip()

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM students")

    for _, row in df.iterrows():

        # ---------------- SAFE ARN HANDLING ----------------
        arn_val = str(row.get("ARN", "")).strip()

        try:
            arn_val = str(int(float(arn_val)))
        except:
            arn_val = str(arn_val)

        # ---------------- DATE ----------------
        date_val = str(row.get("Date", ""))
        try:
            date_val = pd.to_datetime(date_val).strftime("%d %B %Y")
        except:
            pass

        # ---------------- TIME ----------------
        time_val = str(row.get("Time", ""))
        try:
            time_val = pd.to_datetime(time_val).strftime("%I:%M %p")
        except:
            pass

        name = str(row.get("Name", "")).strip()
        lab = str(row.get("LAB", "")).strip()
        seat = str(row.get("Seat", "")).strip()

        cursor.execute(
            "INSERT OR REPLACE INTO students VALUES (?,?,?,?,?,?)",
            (arn_val, name, date_val, time_val, lab, seat)
        )

    conn.commit()
    conn.close()


def preload_excel_if_empty():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM students")
    count = cursor.fetchone()[0]
    conn.close()

    if count == 0 and os.path.exists("students.xlsx"):
        upload_excel("students.xlsx")


# ---------------- INIT (IMPORTANT FOR RAILWAY) ----------------
create_database()
preload_excel_if_empty()


# ---------------- STUDENT ROUTE ----------------

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/search", methods=["POST"])
def search():
    arn = request.form.get("arn", "").strip()

    if not arn:
        return render_template("index.html", error="Please enter ARN.")

    try:
        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students WHERE ARN=?", (arn,))
        student = cursor.fetchone()
        conn.close()

        if student:
            return render_template("index.html", student=student)
        else:
            return render_template("index.html", not_found=True, arn=arn)

    except Exception as e:
        return f"Server Error: {str(e)}"


# ---------------- ADMIN ----------------

@app.route("/admin")
def admin():
    if "admin" in session:
        return redirect("/dashboard")
    return render_template("admin_login.html")


@app.route("/admin/check", methods=["POST"])
def admin_check():
    password = request.form.get("password", "")

    if password == ADMIN_PASSWORD:
        session["admin"] = True
        return redirect("/dashboard")

    return render_template("admin_login.html", error="Wrong password")


@app.route("/dashboard")
def dashboard():
    if "admin" not in session:
        return redirect("/admin")

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM students")
    count = cursor.fetchone()[0]
    conn.close()

    return render_template("admin.html", student_count=count)


@app.route("/upload", methods=["POST"])
def upload():
    if "admin" not in session:
        return redirect("/admin")

    file = request.files.get("file")

    if not file or file.filename == "":
        return render_template("admin.html", error="No file selected.")

    if not file.filename.endswith((".xlsx", ".xls")):
        return render_template("admin.html", error="Invalid file format.")

    try:
        upload_excel(file)
        return redirect("/dashboard")

    except Exception as e:
        return render_template("admin.html", error=str(e))


@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect("/admin")


# ---------------- MAIN ----------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)