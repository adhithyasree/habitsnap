from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
from db import get_connection

app = Flask(__name__)
app.secret_key = "habitsnap_secret_key"


# ---------------- LANDING PAGE ----------------
@app.route("/")
def landing():
    return render_template("landing.html")


# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        hashed_password = generate_password_hash(password)

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO users (username, email, password)
            VALUES (%s, %s, %s)
        """, (username, email, hashed_password))

        conn.commit()
        cursor.close()
        conn.close()

        return redirect("/login")

    return render_template("register.html")


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id, password FROM users WHERE email = %s",
            (email,)
        )
        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user and check_password_hash(user[1], password):
            session["user_id"] = user[0]
            return redirect("/dashboard")
        else:
            return "Invalid login"

    return render_template("login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    return render_template("dashboard.html")


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ---------------- ADD HABIT PAGE ----------------
@app.route("/add-habit")
def add_habit_page():
    if "user_id" not in session:
        return redirect("/login")

    return render_template("index.html")


# ---------------- ADD HABIT (POST) ----------------
@app.route("/add", methods=["POST"])
def add_habit():
    if "user_id" not in session:
        return redirect("/login")

    habit_name = request.form["habit_name"]
    frequency = request.form["frequency"]
    started_on = request.form["started_on"]
    completed_on = request.form["completed_on"]
    status = request.form["status"]

    if completed_on == "":
        completed_on = None

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO habits 
        (habit_name, frequency, status, started_on, completed_on, user_id)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (
        habit_name,
        frequency,
        status,
        started_on,
        completed_on,
        session["user_id"]
    ))

    conn.commit()
    cursor.close()
    conn.close()

    return redirect("/habits")


# ---------------- VIEW HABITS ----------------
@app.route("/habits")
def view_habits():
    if "user_id" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, habit_name, frequency, started_on, completed_on, status
        FROM habits
        WHERE user_id = %s
    """, (session["user_id"],))

    habits = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("view.html", habits=habits)


# ---------------- DELETE HABIT ----------------
@app.route("/delete/<int:habit_id>")
def delete_habit(habit_id):
    if "user_id" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM habits
        WHERE id = %s AND user_id = %s
    """, (habit_id, session["user_id"]))

    conn.commit()
    cursor.close()
    conn.close()

    return redirect("/habits")


# ---------------- UPDATE PAGE ----------------
@app.route("/update/<int:habit_id>")
def show_update(habit_id):
    if "user_id" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, completed_on, status
        FROM habits
        WHERE id = %s AND user_id = %s
    """, (habit_id, session["user_id"]))

    habit = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template("update.html", habit=habit)


# ---------------- UPDATE HABIT ----------------
@app.route("/update/<int:habit_id>", methods=["POST"])
def update_habit(habit_id):
    if "user_id" not in session:
        return redirect("/login")

    completed_on = request.form["completed_on"]
    status = request.form["status"]

    if completed_on == "":
        completed_on = None

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE habits
        SET completed_on = %s, status = %s
        WHERE id = %s AND user_id = %s
    """, (completed_on, status, habit_id, session["user_id"]))

    conn.commit()
    cursor.close()
    conn.close()

    return redirect("/habits")


if __name__ == "__main__":
    app.run(debug=True)








