from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

app.secret_key = "scholarsync_secret_key"


# ----------------------------------
# DATABASE CONNECTION FUNCTION
# ----------------------------------

def get_db_connection():
    conn = sqlite3.connect("scholarsync.db")
    conn.row_factory = sqlite3.Row
    return conn


# ----------------------------------
# HOME ROUTE
# ----------------------------------

@app.route("/")
def home():

    if "user" in session:
        return redirect("/dashboard")

    return redirect("/login")


# ----------------------------------
# REGISTER
# ----------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        conn = get_db_connection()
        cursor = conn.cursor()

        try:

            cursor.execute(
                """
                INSERT INTO users(username, password)
                VALUES (?, ?)
                """,
                (username, hashed_password)
            )

            conn.commit()

            flash("Registration Successful! Please Login.")

            return redirect("/login")

        except sqlite3.IntegrityError:

            flash("Username already exists!")

            return redirect("/register")

        finally:
            conn.close()

    return render_template("register.html")


# ----------------------------------
# LOGIN
# ----------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()

        user = conn.execute(
            """
            SELECT * FROM users
            WHERE username = ?
            """,
            (username,)
        ).fetchone()

        conn.close()

        if user:

            if check_password_hash(user["password"], password):

                session["user"] = user["username"]

                flash("Login Successful!")

                return redirect("/dashboard")

        flash("Invalid Username or Password!")

        return redirect("/login")

    return render_template("login.html")


# ----------------------------------
# DASHBOARD
# ----------------------------------

@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/login")

    conn = get_db_connection()

    students = conn.execute(
        "SELECT * FROM students"
    ).fetchall()

    student_count = len(students)

    conn.close()

    return render_template(
        "dashboard.html",
        students=students,
        username=session["user"],
        student_count=student_count
    )

# ----------------------------------
# ADD ROUTE
# ----------------------------------


@app.route("/add_student", methods=["GET", "POST"])
def add_student():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        name = request.form["name"]
        age = request.form["age"]
        department = request.form["department"]

        conn = get_db_connection()

        conn.execute(
            """
            INSERT INTO students
            (name, age, department)
            VALUES (?, ?, ?)
            """,
            (name, age, department)
        )

        conn.commit()
        conn.close()

        flash("Student Added Successfully!")

        return redirect("/dashboard")

    return render_template("add_student.html")

# ----------------------------------
# EDIT ROUTE
# ----------------------------------


@app.route("/edit_student/<int:id>", methods=["GET", "POST"])
def edit_student(id):

    if "user" not in session:
        return redirect("/login")

    conn = get_db_connection()

    student = conn.execute(
        """
        SELECT * FROM students
        WHERE id = ?
        """,
        (id,)
    ).fetchone()

    if request.method == "POST":

        name = request.form["name"]
        age = request.form["age"]
        department = request.form["department"]

        conn.execute(
            """
            UPDATE students
            SET name = ?,
                age = ?,
                department = ?
            WHERE id = ?
            """,
            (name, age, department, id)
        )

        conn.commit()
        conn.close()

        flash("Student Updated Successfully!")

        return redirect("/dashboard")

    conn.close()

    return render_template(
        "edit_student.html",
        student=student
    )

# ----------------------------------
# DELETE
# ----------------------------------

@app.route("/delete_student/<int:id>")
def delete_student(id):

    if "user" not in session:
        return redirect("/login")

    conn = get_db_connection()

    conn.execute(
        """
        DELETE FROM students
        WHERE id = ?
        """,
        (id,)
    )

    conn.commit()
    conn.close()

    flash("Student Deleted Successfully!")

    return redirect("/dashboard")

# ----------------------------------
# LOGOUT
# ----------------------------------

@app.route("/logout")
def logout():

    session.pop("user", None)

    flash("Logged Out Successfully!")

    return redirect("/login")


# ----------------------------------
# RUN APP
# ----------------------------------

if __name__ == "__main__":
    app.run(debug=True)