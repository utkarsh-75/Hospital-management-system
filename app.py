from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os

app = Flask(__name__)
DB_NAME = "hospital.db"


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # so we can access columns by name
    return conn


def init_db():
    # Create tables if they don't exist
    conn = get_db_connection()
    cur = conn.cursor()

    # Patients table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            phone TEXT
        );
    """)

    # Doctors table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            specialty TEXT,
            phone TEXT
        );
    """)

    # Appointments table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            notes TEXT,
            FOREIGN KEY (patient_id) REFERENCES patients(id),
            FOREIGN KEY (doctor_id) REFERENCES doctors(id)
        );
    """)

    conn.commit()
    conn.close()


@app.route("/")
def home():
    return render_template("home.html")


# ---------- PATIENTS ----------

@app.route("/patients", methods=["GET", "POST"])
def patients():
    conn = get_db_connection()
    cur = conn.cursor()

    if request.method == "POST":
        name = request.form["name"]
        age = request.form.get("age") or None
        gender = request.form.get("gender")
        phone = request.form.get("phone")

        cur.execute(
            "INSERT INTO patients (name, age, gender, phone) VALUES (?, ?, ?, ?)",
            (name, age, gender, phone),
        )
        conn.commit()
        conn.close()
        return redirect(url_for("patients"))

    cur.execute("SELECT * FROM patients ORDER BY id DESC")
    patients_list = cur.fetchall()
    conn.close()
    return render_template("patients.html", patients=patients_list)


@app.route("/patients/delete/<int:patient_id>")
def delete_patient(patient_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM patients WHERE id = ?", (patient_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("patients"))


# ---------- DOCTORS ----------

@app.route("/doctors", methods=["GET", "POST"])
def doctors():
    conn = get_db_connection()
    cur = conn.cursor()

    if request.method == "POST":
        name = request.form["name"]
        specialty = request.form.get("specialty")
        phone = request.form.get("phone")

        cur.execute(
            "INSERT INTO doctors (name, specialty, phone) VALUES (?, ?, ?)",
            (name, specialty, phone),
        )
        conn.commit()
        conn.close()
        return redirect(url_for("doctors"))

    cur.execute("SELECT * FROM doctors ORDER BY id DESC")
    doctors_list = cur.fetchall()
    conn.close()
    return render_template("doctors.html", doctors=doctors_list)


@app.route("/doctors/delete/<int:doctor_id>")
def delete_doctor(doctor_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM doctors WHERE id = ?", (doctor_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("doctors"))


# ---------- APPOINTMENTS ----------

@app.route("/appointments", methods=["GET", "POST"])
def appointments():
    conn = get_db_connection()
    cur = conn.cursor()

    # Fetch patients and doctors for dropdowns
    cur.execute("SELECT * FROM patients")
    patients_list = cur.fetchall()

    cur.execute("SELECT * FROM doctors")
    doctors_list = cur.fetchall()

    if request.method == "POST":
        patient_id = request.form["patient_id"]
        doctor_id = request.form["doctor_id"]
        date = request.form["date"]
        notes = request.form.get("notes")

        cur.execute(
            """INSERT INTO appointments (patient_id, doctor_id, date, notes)
               VALUES (?, ?, ?, ?)""",
            (patient_id, doctor_id, date, notes),
        )
        conn.commit()
        conn.close()
        return redirect(url_for("appointments"))

    # Show appointments with patient + doctor names
    cur.execute("""
        SELECT a.id, a.date, a.notes,
               p.name AS patient_name,
               d.name AS doctor_name
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN doctors d ON a.doctor_id = d.id
        ORDER BY a.date DESC, a.id DESC
    """)
    appointments_list = cur.fetchall()
    conn.close()

    return render_template(
        "appointments.html",
        appointments=appointments_list,
        patients=patients_list,
        doctors=doctors_list,
    )


@app.route("/appointments/delete/<int:appointment_id>")
def delete_appointment(appointment_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM appointments WHERE id = ?", (appointment_id,))
    conn.commit()
    conn.close()
    return redirect(url_for("appointments"))

if __name__ == "__main__":
    if not os.path.exists(DB_NAME):
        init_db()
    else:
        init_db()  # Ensure tables exist

    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

