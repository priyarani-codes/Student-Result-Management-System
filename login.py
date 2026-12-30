import tkinter as tk
from tkinter import messagebox
import subprocess
import sys
import bcrypt

from database import connect_database


# =========================================================
# ADMIN DASHBOARD
# =========================================================

def open_admin_dashboard():
    admin_window = tk.Toplevel(root)
    admin_window.title("Admin Dashboard")
    admin_window.geometry("700x500")
    admin_window.configure(bg="#eef2f7")

    tk.Label(
        admin_window,
        text="ADMIN DASHBOARD",
        font=("Arial", 24, "bold"),
        bg="#eef2f7",
        fg="#1f3c88"
    ).pack(pady=30)

    tk.Label(
        admin_window,
        text="Welcome Admin",
        font=("Arial", 15),
        bg="#eef2f7"
    ).pack(pady=10)

    tk.Label(
        admin_window,
        text="Admin has full access to the Student Result Management System.",
        font=("Arial", 11),
        bg="#eef2f7"
    ).pack(pady=10)

    tk.Button(
        admin_window,
        text="OPEN FULL SYSTEM",
        font=("Arial", 12, "bold"),
        width=20,
        bg="#1f3c88",
        fg="white",
        command=lambda: open_main_system(admin_window, "admin")
    ).pack(pady=30)

    tk.Button(
        admin_window,
        text="LOGOUT",
        font=("Arial", 11),
        width=15,
        command=admin_window.destroy
    ).pack()


# =========================================================
# TEACHER DASHBOARD
# =========================================================

def open_teacher_dashboard():
    teacher_window = tk.Toplevel(root)
    teacher_window.title("Teacher Dashboard")
    teacher_window.geometry("700x500")
    teacher_window.configure(bg="#eef2f7")

    tk.Label(
        teacher_window,
        text="TEACHER DASHBOARD",
        font=("Arial", 24, "bold"),
        bg="#eef2f7",
        fg="#166534"
    ).pack(pady=30)

    tk.Label(
        teacher_window,
        text="Welcome Teacher",
        font=("Arial", 15),
        bg="#eef2f7"
    ).pack(pady=10)

    tk.Label(
        teacher_window,
        text="Teacher Access",
        font=("Arial", 12, "bold"),
        bg="#eef2f7"
    ).pack(pady=10)

    tk.Label(
        teacher_window,
        text="â€¢ View Students\nâ€¢ Manage Marks\nâ€¢ View Results",
        font=("Arial", 12),
        justify="left",
        bg="#eef2f7"
    ).pack(pady=10)

    tk.Button(
        teacher_window,
        text="OPEN TEACHER SYSTEM",
        font=("Arial", 12, "bold"),
        width=22,
        bg="#166534",
        fg="white",
        command=lambda: open_main_system(teacher_window, "teacher")
    ).pack(pady=30)

    tk.Button(
        teacher_window,
        text="LOGOUT",
        font=("Arial", 11),
        width=15,
        command=teacher_window.destroy
    ).pack()


# =========================================================
# STUDENT DASHBOARD
# =========================================================

def open_student_dashboard(username):
    student_window = tk.Toplevel(root)
    student_window.title("Student Dashboard")
    student_window.geometry("850x650")
    student_window.configure(bg="#eef2f7")

    tk.Label(
        student_window,
        text="STUDENT DASHBOARD",
        font=("Arial", 24, "bold"),
        bg="#eef2f7",
        fg="#7c3aed"
    ).pack(pady=(25, 5))

    tk.Label(
        student_window,
        text=f"Welcome, {username}",
        font=("Arial", 14),
        bg="#eef2f7"
    ).pack(pady=(0, 20))

    result_frame = tk.Frame(
        student_window,
        bg="white",
        padx=25,
        pady=20
    )
    result_frame.pack(fill="both", expand=True, padx=30, pady=15)

    result_label = tk.Label(
        result_frame,
        text="Loading your result...",
        font=("Arial", 12),
        bg="white",
        fg="#555555",
        justify="left"
    )
    result_label.pack(anchor="w")

    def load_student_result():
        db = connect_database()

        if db is None:
            result_label.config(
                text="Could not connect to MySQL.",
                fg="red"
            )
            return

        cursor = db.cursor()

        try:
            cursor.execute(
                "SELECT student_code FROM users WHERE username=%s AND role=%s",
                (username, "student")
            )
            account = cursor.fetchone()

            if account is None or not account[0]:
                result_label.config(
                    text="No Student Code is linked to this account.",
                    fg="red"
                )
                return

            student_code = account[0]

            query = """
                SELECT
                    student_code, roll_no, name, father_name,
                    course, semester, subject1, subject2,
                    subject3, subject4, subject5,
                    total, percentage, grade
                FROM students
                WHERE student_code = %s
            """

            cursor.execute(query, (student_code,))
            student = cursor.fetchone()

            if student is None:
                result_label.config(
                    text="Your student record was not found.",
                    fg="red"
                )
                return

            (
                code, roll_no, name, father_name, course, semester,
                subject1, subject2, subject3, subject4, subject5,
                total, percentage, grade
            ) = student

            result_text = f"""
STUDENT RESULT

Student Code : {code}
Roll Number  : {roll_no}
Name         : {name}
Father Name  : {father_name}
Course       : {course}
Semester     : {semester}

----------------------------------------

Mathematics  : {subject1}
English      : {subject2}
Computer     : {subject3}
Science      : {subject4}
Hindi        : {subject5}

----------------------------------------

Total        : {total}
Percentage   : {percentage}%
Grade        : {grade}

Result       : {"PASS" if grade != "F" else "FAIL"}
"""

            result_label.config(
                text=result_text,
                font=("Arial", 12),
                fg="#222222"
            )

        except Exception as error:
            messagebox.showerror("Error", str(error))

        finally:
            cursor.close()
            db.close()

    load_student_result()

    tk.Button(
        student_window,
        text="LOGOUT",
        font=("Arial", 11),
        width=15,
        command=student_window.destroy
    ).pack(pady=10)


# OPEN MAIN SYSTEM
# =========================================================

def open_main_system(current_window, role):
    current_window.destroy()

    try:
        subprocess.Popen([sys.executable, "main.py", "--role", role])
    except Exception as error:
        messagebox.showerror(
            "Error",
            f"Could not open main system.\n\n{error}"
        )


# =========================================================
# LOGIN FUNCTION
# =========================================================

def login():
    username = username_entry.get().strip()
    password = password_entry.get().strip()

    if username == "" or password == "":
        messagebox.showwarning(
            "Missing Information",
            "Please enter username and password."
        )
        return

    db = connect_database()

    if db is None:
        messagebox.showerror(
            "Database Error",
            "Could not connect to MySQL database."
        )
        return

    cursor = db.cursor()

    try:
        query = """
        SELECT role, password
        FROM users
        WHERE username = %s
        """

        cursor.execute(query, (username,))
        result = cursor.fetchone()

        if result and bcrypt.checkpw(
            password.encode("utf-8"),
            result[1].encode("utf-8")
        ):
            role = result[0]
        else:
            result = None

        if result:
            role = result[0]

            if role == "admin":
                open_admin_dashboard()

            elif role == "teacher":
                open_teacher_dashboard()

            elif role == "student":
                open_student_dashboard(username)

            else:
                messagebox.showerror(
                    "Error",
                    "Unknown user role."
                )

        else:
            messagebox.showerror(
                "Login Failed",
                "Invalid username or password."
            )

    except Exception as error:
        messagebox.showerror(
            "Error",
            str(error)
        )

    finally:
        cursor.close()
        db.close()


# =========================================================
# CLEAR FUNCTION
# =========================================================

def clear_fields():
    username_entry.delete(0, tk.END)
    password_entry.delete(0, tk.END)
    username_entry.focus()


# =========================================================
# LOGIN WINDOW
# =========================================================

root = tk.Tk()

root.title("Student Result Management System - Login")
root.geometry("550x450")
root.resizable(False, False)
root.configure(bg="#eef2f7")


tk.Label(
    root,
    text="Student Result Management System",
    font=("Arial", 21, "bold"),
    bg="#eef2f7",
    fg="#1f3c88"
).pack(pady=(35, 8))


tk.Label(
    root,
    text="Role Based Login",
    font=("Arial", 13),
    bg="#eef2f7",
    fg="#555555"
).pack(pady=(0, 25))


login_frame = tk.Frame(
    root,
    bg="white",
    padx=35,
    pady=30
)
login_frame.pack()


tk.Label(
    login_frame,
    text="Username",
    font=("Arial", 11, "bold"),
    bg="white"
).grid(row=0, column=0, sticky="w", pady=10)

username_entry = tk.Entry(
    login_frame,
    font=("Arial", 12),
    width=25
)
username_entry.grid(row=0, column=1, padx=15, pady=10)


tk.Label(
    login_frame,
    text="Password",
    font=("Arial", 11, "bold"),
    bg="white"
).grid(row=1, column=0, sticky="w", pady=10)

password_entry = tk.Entry(
    login_frame,
    font=("Arial", 12),
    width=25,
    show="*"
)
password_entry.grid(row=1, column=1, padx=15, pady=10)


tk.Button(
    login_frame,
    text="LOGIN",
    font=("Arial", 11, "bold"),
    width=13,
    bg="#1f3c88",
    fg="white",
    command=login
).grid(row=2, column=0, columnspan=2, pady=(25, 8))


tk.Button(
    login_frame,
    text="CLEAR",
    font=("Arial", 10),
    width=13,
    command=clear_fields
).grid(row=3, column=0, columnspan=2, pady=5)


tk.Label(
    root,
    text="Admin: admin / admin123",
    font=("Arial", 9),
    bg="#eef2f7",
    fg="#555555"
).pack(pady=(18, 2))

tk.Label(
    root,
    text="Teacher: teacher / teacher123",
    font=("Arial", 9),
    bg="#eef2f7",
    fg="#555555"
).pack(pady=2)

tk.Label(
    root,
    text="Student: student / student123",
    font=("Arial", 9),
    bg="#eef2f7",
    fg="#555555"
).pack(pady=2)


username_entry.focus()

root.mainloop()
