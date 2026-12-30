import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from database import connect_database


# ==========================================================
# OPTIONAL PDF IMPORT
# ==========================================================

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False


# ==========================================================
# ROLE VALIDATION
# ==========================================================

if len(sys.argv) != 3 or sys.argv[1] != "--role":
    print("Access denied: Please login through login.py.")
    raise SystemExit(1)

CURRENT_ROLE = sys.argv[2].strip().lower()

if CURRENT_ROLE not in ("admin", "teacher"):
    print("Access denied: Invalid user role.")
    raise SystemExit(1)


# ==========================================================
# MAIN WINDOW
# ==========================================================

root = tk.Tk()
root.title("Student Result Management System")
root.geometry("1350x850")
root.minsize(1150, 750)
root.configure(bg="#eef2f7")


# ==========================================================
# VARIABLES
# ==========================================================

student_id = tk.StringVar()
student_name = tk.StringVar()
roll_no = tk.StringVar()
student_class = tk.StringVar()

maths = tk.StringVar()
english = tk.StringVar()
computer = tk.StringVar()
science = tk.StringVar()
hindi = tk.StringVar()

total = tk.StringVar()
percentage = tk.StringVar()
grade = tk.StringVar()
result = tk.StringVar()

search_var = tk.StringVar()

selected_student_id = None

course_value = tk.StringVar(value="BCA")


# ==========================================================
# DASHBOARD VARIABLES
# ==========================================================

total_students_var = tk.StringVar(value="0")
passed_students_var = tk.StringVar(value="0")
failed_students_var = tk.StringVar(value="0")
average_percentage_var = tk.StringVar(value="0.00%")


# ==========================================================
# CALCULATE RESULT
# ==========================================================

def calculate_result():

    try:

        marks = [
            float(maths.get()),
            float(english.get()),
            float(computer.get()),
            float(science.get()),
            float(hindi.get())
        ]

        for mark in marks:

            if mark < 0 or mark > 100:

                messagebox.showerror(
                    "Invalid Marks",
                    "Marks must be between 0 and 100."
                )

                return False

        total_marks = sum(marks)
        percentage_marks = total_marks / 5

        total.set(f"{total_marks:.0f}")
        percentage.set(f"{percentage_marks:.2f}%")

        if percentage_marks >= 90:
            grade_value = "A+"
        elif percentage_marks >= 80:
            grade_value = "A"
        elif percentage_marks >= 70:
            grade_value = "B+"
        elif percentage_marks >= 60:
            grade_value = "B"
        elif percentage_marks >= 50:
            grade_value = "C"
        elif percentage_marks >= 40:
            grade_value = "D"
        else:
            grade_value = "F"

        if all(mark >= 33 for mark in marks):
            result_value = "PASS"
        else:
            result_value = "FAIL"
            grade_value = "F"

        grade.set(grade_value)
        result.set(result_value)

        return True

    except ValueError:

        messagebox.showerror(
            "Input Error",
            "Please enter marks for all subjects."
        )

        return False


# ==========================================================
# CLEAR TABLE
# ==========================================================

def clear_table():

    for item in student_table.get_children():
        student_table.delete(item)


# ==========================================================
# INSERT ROW
# ==========================================================

def insert_row(row):

    db_id = row[0]
    student_code_value = row[1]
    name_value = row[2]
    roll_value = row[3]
    class_value = row[4]
    total_value = row[5]
    percentage_value = row[6]
    grade_value = row[7]

    percentage_text = f"{percentage_value:.2f}%"

    result_value = "PASS" if grade_value != "F" else "FAIL"

    student_table.insert(
        "",
        "end",
        values=(
            db_id,
            student_code_value,
            name_value,
            roll_value,
            class_value,
            total_value,
            percentage_text,
            grade_value,
            result_value
        )
    )


# ==========================================================
# UPDATE DASHBOARD
# ==========================================================

def update_dashboard():

    db = connect_database()

    if db is None:
        return

    cursor = db.cursor()

    try:

        # Total students
        cursor.execute(
            "SELECT COUNT(*) FROM students"
        )

        total_count = cursor.fetchone()[0]

        # Passed students
        cursor.execute(
            "SELECT COUNT(*) FROM students WHERE grade != 'F'"
        )

        passed_count = cursor.fetchone()[0]

        # Failed students
        cursor.execute(
            "SELECT COUNT(*) FROM students WHERE grade = 'F'"
        )

        failed_count = cursor.fetchone()[0]

        # Average percentage
        cursor.execute(
            "SELECT AVG(percentage) FROM students"
        )

        average = cursor.fetchone()[0]

        if average is None:
            average = 0

        total_students_var.set(str(total_count))
        passed_students_var.set(str(passed_count))
        failed_students_var.set(str(failed_count))
        average_percentage_var.set(
            f"{float(average):.2f}%"
        )

    except Exception as error:

        messagebox.showerror(
            "Dashboard Error",
            str(error)
        )

    finally:

        cursor.close()
        db.close()


# ==========================================================
# LOAD ALL STUDENTS
# ==========================================================

def load_students():

    clear_table()

    db = connect_database()

    if db is None:
        return

    cursor = db.cursor()

    query = """
        SELECT
            id,
            student_code,
            name,
            roll_no,
            semester,
            total,
            percentage,
            grade
        FROM students
        ORDER BY id DESC
    """

    try:

        cursor.execute(query)

        rows = cursor.fetchall()

        for row in rows:
            insert_row(row)

    except Exception as error:

        messagebox.showerror(
            "Database Error",
            str(error)
        )

    finally:

        cursor.close()
        db.close()

    update_dashboard()


# ==========================================================
# ADD STUDENT
# ==========================================================

def add_student():

    if student_id.get().strip() == "":

        messagebox.showwarning(
            "Missing Information",
            "Please enter Student ID."
        )

        return

    if student_name.get().strip() == "":

        messagebox.showwarning(
            "Missing Information",
            "Please enter Student Name."
        )

        return

    if roll_no.get().strip() == "":

        messagebox.showwarning(
            "Missing Information",
            "Please enter Roll Number."
        )

        return

    if student_class.get().strip() == "":

        messagebox.showwarning(
            "Missing Information",
            "Please enter Class / Semester."
        )

        return

    if not calculate_result():
        return

    db = connect_database()

    if db is None:
        return

    cursor = db.cursor()

    query = """
        INSERT INTO students
        (
            student_code,
            roll_no,
            name,
            father_name,
            course,
            semester,
            subject1,
            subject2,
            subject3,
            subject4,
            subject5,
            total,
            percentage,
            grade
        )
        VALUES
        (
            %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s,
            %s, %s, %s
        )
    """

    values = (
        student_id.get().strip(),
        roll_no.get().strip(),
        student_name.get().strip(),
        "",
        course_value.get(),
        student_class.get().strip(),
        float(maths.get()),
        float(english.get()),
        float(computer.get()),
        float(science.get()),
        float(hindi.get()),
        float(total.get()),
        float(percentage.get().replace("%", "")),
        grade.get()
    )

    try:

        cursor.execute(query, values)

        db.commit()

        messagebox.showinfo(
            "Success",
            "Student added successfully!"
        )

        clear_fields()
        load_students()

    except Exception as error:

        messagebox.showerror(
            "Database Error",
            str(error)
        )

    finally:

        cursor.close()
        db.close()


# ==========================================================
# SEARCH STUDENT
# ==========================================================

def search_student():

    search_text = search_var.get().strip()

    if search_text == "":
        load_students()
        return

    db = connect_database()

    if db is None:
        return

    cursor = db.cursor()

    query = """
        SELECT
            id,
            student_code,
            name,
            roll_no,
            semester,
            total,
            percentage,
            grade
        FROM students
        WHERE
            student_code LIKE %s
            OR name LIKE %s
            OR roll_no LIKE %s
    """

    search_value = "%" + search_text + "%"

    try:

        cursor.execute(
            query,
            (
                search_value,
                search_value,
                search_value
            )
        )

        rows = cursor.fetchall()

        clear_table()

        for row in rows:
            insert_row(row)

        if len(rows) == 0:

            messagebox.showinfo(
                "Search",
                "No student record found."
            )

    except Exception as error:

        messagebox.showerror(
            "Database Error",
            str(error)
        )

    finally:

        cursor.close()
        db.close()


# ==========================================================
# SELECT STUDENT
# ==========================================================

def select_student(event):

    global selected_student_id

    selected = student_table.selection()

    if not selected:
        return

    data = student_table.item(
        selected[0],
        "values"
    )

    selected_student_id = data[0]

    student_id.set(data[1])
    student_name.set(data[2])
    roll_no.set(data[3])
    student_class.set(data[4])

    load_selected_student_marks(
        selected_student_id
    )


# ==========================================================
# LOAD SELECTED STUDENT MARKS
# ==========================================================

def load_selected_student_marks(db_id):

    db = connect_database()

    if db is None:
        return

    cursor = db.cursor()

    query = """
        SELECT
            subject1,
            subject2,
            subject3,
            subject4,
            subject5,
            total,
            percentage,
            grade
        FROM students
        WHERE id = %s
    """

    try:

        cursor.execute(
            query,
            (db_id,)
        )

        row = cursor.fetchone()

        if row:

            maths.set(row[0])
            english.set(row[1])
            computer.set(row[2])
            science.set(row[3])
            hindi.set(row[4])

            total.set(row[5])
            percentage.set(
                f"{row[6]:.2f}%"
            )

            grade.set(row[7])

            if row[7] == "F":
                result.set("FAIL")
            else:
                result.set("PASS")

    except Exception as error:

        messagebox.showerror(
            "Database Error",
            str(error)
        )

    finally:

        cursor.close()
        db.close()


# ==========================================================
# UPDATE STUDENT
# ==========================================================

def update_student():

    global selected_student_id

    if selected_student_id is None:

        messagebox.showwarning(
            "Select Student",
            "First select a student from the table."
        )

        return

    if not calculate_result():
        return

    # Teacher can update academic marks only.
    if CURRENT_ROLE == "teacher":

        db = connect_database()

        if db is None:
            return

        cursor = db.cursor()

        query = """
            UPDATE students
            SET
                subject1 = %s,
                subject2 = %s,
                subject3 = %s,
                subject4 = %s,
                subject5 = %s,
                total = %s,
                percentage = %s,
                grade = %s
            WHERE id = %s
        """

        values = (
            float(maths.get()),
            float(english.get()),
            float(computer.get()),
            float(science.get()),
            float(hindi.get()),
            float(total.get()),
            float(percentage.get().replace("%", "")),
            grade.get(),
            selected_student_id
        )

        try:
            cursor.execute(query, values)
            db.commit()

            messagebox.showinfo(
                "Marks Updated",
                "Student marks and result updated successfully!"
            )

            clear_fields()
            load_students()

        except Exception as error:
            db.rollback()
            messagebox.showerror("Database Error", str(error))

        finally:
            cursor.close()
            db.close()

        return

    db = connect_database()

    if db is None:
        return

    cursor = db.cursor()

    query = """
        UPDATE students
        SET
            student_code = %s,
            roll_no = %s,
            name = %s,
            course = %s,
            semester = %s,
            subject1 = %s,
            subject2 = %s,
            subject3 = %s,
            subject4 = %s,
            subject5 = %s,
            total = %s,
            percentage = %s,
            grade = %s
        WHERE id = %s
    """

    values = (
        student_id.get().strip(),
        roll_no.get().strip(),
        student_name.get().strip(),
        course_value.get(),
        student_class.get().strip(),
        float(maths.get()),
        float(english.get()),
        float(computer.get()),
        float(science.get()),
        float(hindi.get()),
        float(total.get()),
        float(percentage.get().replace("%", "")),
        grade.get(),
        selected_student_id
    )

    try:

        cursor.execute(
            query,
            values
        )

        db.commit()

        messagebox.showinfo(
            "Updated",
            "Student record updated successfully!"
        )

        clear_fields()
        load_students()

    except Exception as error:

        messagebox.showerror(
            "Database Error",
            str(error)
        )

    finally:

        cursor.close()
        db.close()


# ==========================================================
# DELETE STUDENT
# ==========================================================

def delete_student():

    global selected_student_id

    if selected_student_id is None:

        messagebox.showwarning(
            "Select Student",
            "Please select a student from the table."
        )

        return

    confirm = messagebox.askyesno(
        "Delete Student",
        "Are you sure you want to delete this record?"
    )

    if not confirm:
        return

    db = connect_database()

    if db is None:
        return

    cursor = db.cursor()

    query = """
        DELETE FROM students
        WHERE id = %s
    """

    try:

        cursor.execute(
            query,
            (selected_student_id,)
        )

        db.commit()

        messagebox.showinfo(
            "Deleted",
            "Student record deleted successfully!"
        )

        clear_fields()
        load_students()

    except Exception as error:

        messagebox.showerror(
            "Database Error",
            str(error)
        )

    finally:

        cursor.close()
        db.close()


# ==========================================================
# CLEAR FIELDS
# ==========================================================

def clear_fields():

    global selected_student_id

    selected_student_id = None

    student_id.set("")
    student_name.set("")
    roll_no.set("")
    student_class.set("")

    maths.set("")
    english.set("")
    computer.set("")
    science.set("")
    hindi.set("")

    total.set("")
    percentage.set("")
    grade.set("")
    result.set("")


# ==========================================================
# GET SELECTED STUDENT DATA
# ==========================================================

def get_selected_student_data():

    global selected_student_id

    if selected_student_id is None:

        messagebox.showwarning(
            "Select Student",
            "Please select a student from the table first."
        )

        return None

    db = connect_database()

    if db is None:
        return None

    cursor = db.cursor()

    query = """
        SELECT
            student_code,
            name,
            roll_no,
            course,
            semester,
            subject1,
            subject2,
            subject3,
            subject4,
            subject5,
            total,
            percentage,
            grade
        FROM students
        WHERE id = %s
    """

    try:

        cursor.execute(
            query,
            (selected_student_id,)
        )

        row = cursor.fetchone()

        return row

    except Exception as error:

        messagebox.showerror(
            "Database Error",
            str(error)
        )

        return None

    finally:

        cursor.close()
        db.close()


# ==========================================================
# VIEW STUDENT RESULT
# ==========================================================

def view_result():

    row = get_selected_student_data()

    if row is None:
        return

    result_window = tk.Toplevel(root)

    result_window.title("Student Result")
    result_window.geometry("600x700")
    result_window.configure(bg="#eef2f7")

    # ------------------------------------------------------
    # TITLE
    # ------------------------------------------------------

    tk.Label(
        result_window,
        text="STUDENT RESULT",
        font=("Arial", 22, "bold"),
        bg="#1e3a8a",
        fg="white",
        pady=15
    ).pack(fill="x")

    # ------------------------------------------------------
    # STUDENT INFORMATION
    # ------------------------------------------------------

    info_frame = tk.LabelFrame(
        result_window,
        text="Student Information",
        font=("Arial", 12, "bold"),
        bg="white",
        fg="#1e3a8a",
        padx=15,
        pady=10
    )

    info_frame.pack(
        fill="x",
        padx=20,
        pady=15
    )

    details = [
        ("Student ID", row[0]),
        ("Student Name", row[1]),
        ("Roll Number", row[2]),
        ("Course", row[3]),
        ("Semester", row[4])
    ]

    for index, (label, value) in enumerate(details):

        tk.Label(
            info_frame,
            text=label + ":",
            font=("Arial", 10, "bold"),
            bg="white"
        ).grid(
            row=index,
            column=0,
            sticky="w",
            padx=10,
            pady=4
        )

        tk.Label(
            info_frame,
            text=str(value),
            font=("Arial", 10),
            bg="white"
        ).grid(
            row=index,
            column=1,
            sticky="w",
            padx=20,
            pady=4
        )

    # ------------------------------------------------------
    # SUBJECT MARKS
    # ------------------------------------------------------

    marks_frame = tk.LabelFrame(
        result_window,
        text="Subject Marks",
        font=("Arial", 12, "bold"),
        bg="white",
        fg="#1e3a8a",
        padx=15,
        pady=10
    )

    marks_frame.pack(
        fill="x",
        padx=20,
        pady=5
    )

    subjects_result = [
        ("Mathematics", row[5]),
        ("English", row[6]),
        ("Computer", row[7]),
        ("Science", row[8]),
        ("Hindi", row[9])
    ]

    for index, (subject, marks) in enumerate(subjects_result):

        tk.Label(
            marks_frame,
            text=subject,
            font=("Arial", 10),
            bg="white"
        ).grid(
            row=index,
            column=0,
            sticky="w",
            padx=10,
            pady=4
        )

        tk.Label(
            marks_frame,
            text=str(marks),
            font=("Arial", 10, "bold"),
            bg="white"
        ).grid(
            row=index,
            column=1,
            padx=40,
            pady=4
        )

    # ------------------------------------------------------
    # FINAL RESULT
    # ------------------------------------------------------

    final_frame = tk.LabelFrame(
        result_window,
        text="Final Result",
        font=("Arial", 12, "bold"),
        bg="white",
        fg="#1e3a8a",
        padx=15,
        pady=10
    )

    final_frame.pack(
        fill="x",
        padx=20,
        pady=15
    )

    final_result_value = (
        "FAIL"
        if row[12] == "F"
        else "PASS"
    )

    final_details = [
        ("Total Marks", row[10]),
        ("Percentage", f"{row[11]:.2f}%"),
        ("Grade", row[12]),
        ("Result", final_result_value)
    ]

    for index, (label, value) in enumerate(final_details):

        tk.Label(
            final_frame,
            text=label + ":",
            font=("Arial", 10, "bold"),
            bg="white"
        ).grid(
            row=index,
            column=0,
            sticky="w",
            padx=10,
            pady=4
        )

        tk.Label(
            final_frame,
            text=str(value),
            font=("Arial", 11, "bold"),
            bg="white"
        ).grid(
            row=index,
            column=1,
            padx=30,
            pady=4
        )

    # ------------------------------------------------------
    # CLOSE
    # ------------------------------------------------------

    tk.Button(
        result_window,
        text="CLOSE",
        command=result_window.destroy,
        font=("Arial", 10, "bold"),
        bg="#475569",
        fg="white",
        padx=25,
        pady=7,
        cursor="hand2"
    ).pack(pady=5)


# ==========================================================
# SAVE RESULT AS PDF
# ==========================================================

def save_result_pdf():

    if not PDF_AVAILABLE:

        messagebox.showerror(
            "PDF Library Missing",
            "ReportLab is not installed.\n\n"
            "Open a new VS Code terminal and run:\n\n"
            "pip install reportlab"
        )

        return

    row = get_selected_student_data()

    if row is None:
        return

    file_path = filedialog.asksaveasfilename(
        title="Save Student Result",
        defaultextension=".pdf",
        filetypes=[
            ("PDF Files", "*.pdf")
        ],
        initialfile=f"{row[1]}_Result.pdf"
    )

    if not file_path:
        return

    try:

        pdf = canvas.Canvas(
            file_path,
            pagesize=A4
        )

        width, height = A4

        # --------------------------------------------------
        # HEADER
        # --------------------------------------------------

        pdf.setFont(
            "Helvetica-Bold",
            22
        )

        pdf.drawCentredString(
            width / 2,
            height - 55,
            "STUDENT RESULT"
        )

        pdf.setFont(
            "Helvetica",
            11
        )

        pdf.drawCentredString(
            width / 2,
            height - 75,
            "Student Result Management System"
        )

        # --------------------------------------------------
        # STUDENT INFORMATION
        # --------------------------------------------------

        y = height - 120

        pdf.setFont(
            "Helvetica-Bold",
            13
        )

        pdf.drawString(
            50,
            y,
            "Student Information"
        )

        y -= 25

        pdf.setFont(
            "Helvetica",
            11
        )

        details = [
            ("Student ID", row[0]),
            ("Student Name", row[1]),
            ("Roll Number", row[2]),
            ("Course", row[3]),
            ("Semester", row[4])
        ]

        for label, value in details:

            pdf.drawString(
                70,
                y,
                f"{label}: {value}"
            )

            y -= 21

        # --------------------------------------------------
        # SUBJECT MARKS
        # --------------------------------------------------

        y -= 15

        pdf.setFont(
            "Helvetica-Bold",
            13
        )

        pdf.drawString(
            50,
            y,
            "Subject Marks"
        )

        y -= 25

        pdf.setFont(
            "Helvetica-Bold",
            11
        )

        pdf.drawString(
            70,
            y,
            "Subject"
        )

        pdf.drawString(
            350,
            y,
            "Marks"
        )

        y -= 20

        pdf.setFont(
            "Helvetica",
            11
        )

        subjects = [
            ("Mathematics", row[5]),
            ("English", row[6]),
            ("Computer", row[7]),
            ("Science", row[8]),
            ("Hindi", row[9])
        ]

        for subject, marks in subjects:

            pdf.drawString(
                70,
                y,
                subject
            )

            pdf.drawString(
                350,
                y,
                str(marks)
            )

            y -= 21

        # --------------------------------------------------
        # FINAL RESULT
        # --------------------------------------------------

        y -= 15

        pdf.setFont(
            "Helvetica-Bold",
            13
        )

        pdf.drawString(
            50,
            y,
            "Final Result"
        )

        y -= 25

        pdf.setFont(
            "Helvetica",
            11
        )

        final_result = (
            "FAIL"
            if row[12] == "F"
            else "PASS"
        )

        final_details = [
            ("Total Marks", row[10]),
            ("Percentage", f"{row[11]:.2f}%"),
            ("Grade", row[12]),
            ("Result", final_result)
        ]

        for label, value in final_details:

            pdf.drawString(
                70,
                y,
                f"{label}: {value}"
            )

            y -= 22

        # --------------------------------------------------
        # FOOTER
        # --------------------------------------------------

        pdf.setFont(
            "Helvetica",
            9
        )

        pdf.drawCentredString(
            width / 2,
            40,
            "Generated by Student Result Management System"
        )

        pdf.save()

        messagebox.showinfo(
            "PDF Saved",
            "Student result PDF saved successfully!"
        )

    except Exception as error:

        messagebox.showerror(
            "PDF Error",
            str(error)
        )


# ==========================================================
# TITLE
# ==========================================================

HEADER_COLOR = "#1e3a8a" if CURRENT_ROLE == "admin" else "#166534"

HEADER_TITLE = (
    "ADMIN DASHBOARD - STUDENT RESULT MANAGEMENT"
    if CURRENT_ROLE == "admin"
    else "TEACHER WORKSPACE - STUDENT RESULTS"
)

root.title(HEADER_TITLE)

title_frame = tk.Frame(
    root,
    bg=HEADER_COLOR,
    height=70
)

title_frame.pack(
    fill="x"
)

tk.Label(
    title_frame,
    text=HEADER_TITLE,
    font=("Arial", 22, "bold"),
    bg=HEADER_COLOR,
    fg="white"
).pack(
    pady=18
)


# ==========================================================
# DASHBOARD
# ==========================================================

dashboard_frame = tk.Frame(
    root,
    bg="#eef2f7"
)

dashboard_frame.pack(
    fill="x",
    padx=20,
    pady=12
)


# ----------------------------------------------------------
# DASHBOARD CARD FUNCTION
# ----------------------------------------------------------

def create_dashboard_card(
    parent,
    title,
    variable,
    column
):

    card = tk.Frame(
        parent,
        bg="white",
        bd=1,
        relief="solid",
        width=250,
        height=90
    )

    card.grid(
        row=0,
        column=column,
        padx=8,
        sticky="nsew"
    )

    card.grid_propagate(False)

    tk.Label(
        card,
        text=title,
        font=("Arial", 10, "bold"),
        bg="white",
        fg="#64748b"
    ).pack(
        pady=(12, 2)
    )

    tk.Label(
        card,
        textvariable=variable,
        font=("Arial", 22, "bold"),
        bg="white",
        fg="#1e3a8a"
    ).pack()


if CURRENT_ROLE == "admin":

    create_dashboard_card(
        dashboard_frame,
        "TOTAL STUDENTS",
        total_students_var,
        0
    )

    create_dashboard_card(
        dashboard_frame,
        "PASSED STUDENTS",
        passed_students_var,
        1
    )

    create_dashboard_card(
        dashboard_frame,
        "FAILED STUDENTS",
        failed_students_var,
        2
    )

    create_dashboard_card(
        dashboard_frame,
        "AVERAGE PERCENTAGE",
        average_percentage_var,
        3
    )

else:

    teacher_panel = tk.Frame(
        dashboard_frame,
        bg="white",
        bd=1,
        relief="solid",
        padx=25,
        pady=15
    )

    teacher_panel.pack(fill="x", padx=8, pady=5)

    tk.Label(
        teacher_panel,
        text="TEACHER WORKSPACE",
        font=("Arial", 17, "bold"),
        bg="white",
        fg="#166534"
    ).pack(anchor="w", pady=(0, 8))

    tk.Label(
        teacher_panel,
        text="Student Records  |  Academic Result Review  |  Result PDF Export",
        font=("Arial", 11),
        bg="white",
        fg="#475569"
    ).pack(anchor="w")



# ==========================================================
# MAIN CONTAINER
# ==========================================================

main_frame = tk.Frame(
    root,
    bg="#eef2f7"
)

main_frame.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=5
)


# ==========================================================
# STUDENT INFORMATION
# ==========================================================

info_frame = tk.LabelFrame(
    main_frame,
    text="  Student Information  ",
    font=("Arial", 13, "bold"),
    bg="white",
    fg="#1e3a8a",
    padx=15,
    pady=10
)

info_frame.pack(
    fill="x",
    pady=5
)


tk.Label(
    info_frame,
    text="Student ID",
    font=("Arial", 11, "bold"),
    bg="white"
).grid(
    row=0,
    column=0,
    padx=10,
    pady=8,
    sticky="w"
)

tk.Entry(
    info_frame,
    textvariable=student_id,
    state="disabled" if CURRENT_ROLE == "teacher" else "normal",
    font=("Arial", 11),
    width=25
).grid(
    row=0,
    column=1,
    padx=10,
    pady=8
)


tk.Label(
    info_frame,
    text="Student Name",
    font=("Arial", 11, "bold"),
    bg="white"
).grid(
    row=0,
    column=2,
    padx=10,
    pady=8,
    sticky="w"
)

tk.Entry(
    info_frame,
    textvariable=student_name,
    state="disabled" if CURRENT_ROLE == "teacher" else "normal",
    font=("Arial", 11),
    width=25
).grid(
    row=0,
    column=3,
    padx=10,
    pady=8
)


tk.Label(
    info_frame,
    text="Roll Number",
    font=("Arial", 11, "bold"),
    bg="white"
).grid(
    row=1,
    column=0,
    padx=10,
    pady=8,
    sticky="w"
)

tk.Entry(
    info_frame,
    textvariable=roll_no,
    state="disabled" if CURRENT_ROLE == "teacher" else "normal",
    font=("Arial", 11),
    width=25
).grid(
    row=1,
    column=1,
    padx=10,
    pady=8
)


tk.Label(
    info_frame,
    text="Class / Semester",
    font=("Arial", 11, "bold"),
    bg="white"
).grid(
    row=1,
    column=2,
    padx=10,
    pady=8,
    sticky="w"
)

tk.Entry(
    info_frame,
    textvariable=student_class,
    state="disabled" if CURRENT_ROLE == "teacher" else "normal",
    font=("Arial", 11),
    width=25
).grid(
    row=1,
    column=3,
    padx=10,
    pady=8
)


# ==========================================================
# MARKS SECTION
# ==========================================================

marks_frame = tk.LabelFrame(
    main_frame,
    text="  Subject Marks (0 - 100)  ",
    font=("Arial", 13, "bold"),
    bg="white",
    fg="#1e3a8a",
    padx=10,
    pady=10
)

marks_frame.pack(
    fill="x",
    pady=8
)


subjects = [
    ("Mathematics", maths),
    ("English", english),
    ("Computer", computer),
    ("Science", science),
    ("Hindi", hindi)
]


for column, (subject, variable) in enumerate(subjects):

    tk.Label(
        marks_frame,
        text=subject,
        font=("Arial", 10, "bold"),
        bg="white"
    ).grid(
        row=0,
        column=column,
        padx=20,
        pady=5
    )

    tk.Entry(
        marks_frame,
        textvariable=variable,
        font=("Arial", 11),
        width=12,
        justify="center"
    ).grid(
        row=1,
        column=column,
        padx=20,
        pady=5
    )


# ==========================================================
# CALCULATE BUTTON
# ==========================================================

tk.Button(
    main_frame,
    text="CALCULATE RESULT",
    command=calculate_result,
    font=("Arial", 11, "bold"),
    bg="#2563eb",
    fg="white",
    padx=25,
    pady=8,
    cursor="hand2"
).pack(
    pady=5
)


# ==========================================================
# RESULT SUMMARY
# ==========================================================

result_frame = tk.LabelFrame(
    main_frame,
    text="  Result Summary  ",
    font=("Arial", 13, "bold"),
    bg="white",
    fg="#1e3a8a",
    padx=15,
    pady=8
)

result_frame.pack(
    fill="x",
    pady=8
)


result_items = [
    ("Total Marks", total),
    ("Percentage", percentage),
    ("Grade", grade),
    ("Result", result)
]


for column, (label_text, variable) in enumerate(result_items):

    tk.Label(
        result_frame,
        text=label_text,
        font=("Arial", 10, "bold"),
        bg="white"
    ).grid(
        row=0,
        column=column,
        padx=45,
        pady=4
    )

    tk.Label(
        result_frame,
        textvariable=variable,
        font=("Arial", 13, "bold"),
        bg="white",
        width=12
    ).grid(
        row=1,
        column=column,
        padx=45,
        pady=4
    )


# ==========================================================
# BUTTONS
# ==========================================================

button_frame = tk.Frame(
    main_frame,
    bg="#eef2f7"
)

button_frame.pack(
    pady=8
)


buttons = [
    (
        "ADD STUDENT",
        add_student,
        "#16a34a"
    ),
    (
        "UPDATE",
        update_student,
        "#f59e0b"
    ),
    (
        "DELETE",
        delete_student,
        "#dc2626"
    ),
    (
        "CLEAR",
        clear_fields,
        "#64748b"
    ),
    (
        "VIEW RESULT",
        view_result,
        "#2563eb"
    ),
    (
        "SAVE PDF",
        save_result_pdf,
        "#9333ea"
    )
]


for column, (text, command, bg_color) in enumerate(buttons):

    button_state = (
        "disabled"
        if CURRENT_ROLE == "teacher"
        and text in ("ADD STUDENT", "DELETE")
        else "normal"
    )

    tk.Button(
        button_frame,
        text=text,
        command=command,
        state=button_state,
        font=("Arial", 10, "bold"),
        bg=bg_color,
        fg="white",
        padx=16,
        pady=8,
        cursor="hand2"
    ).grid(
        row=0,
        column=column,
        padx=5
    )


# ==========================================================
# SEARCH SECTION
# ==========================================================

search_frame = tk.Frame(
    main_frame,
    bg="white",
    padx=10,
    pady=8
)

search_frame.pack(
    fill="x",
    pady=5
)


tk.Label(
    search_frame,
    text="Search Student:",
    font=("Arial", 11, "bold"),
    bg="white"
).pack(
    side="left",
    padx=10
)


tk.Entry(
    search_frame,
    textvariable=search_var,
    font=("Arial", 11),
    width=30
).pack(
    side="left",
    padx=5
)


tk.Button(
    search_frame,
    text="SEARCH",
    command=search_student,
    font=("Arial", 10, "bold"),
    bg="#7c3aed",
    fg="white",
    padx=15,
    pady=5,
    cursor="hand2"
).pack(
    side="left",
    padx=5
)


tk.Button(
    search_frame,
    text="SHOW ALL",
    command=load_students,
    font=("Arial", 10, "bold"),
    bg="#475569",
    fg="white",
    padx=15,
    pady=5,
    cursor="hand2"
).pack(
    side="left",
    padx=5
)


# ==========================================================
# TABLE
# ==========================================================

table_frame = tk.Frame(
    main_frame,
    bg="white"
)

table_frame.pack(
    fill="both",
    expand=True,
    pady=8
)


columns = (
    "DB ID",
    "Student ID",
    "Name",
    "Roll No",
    "Class",
    "Total",
    "Percentage",
    "Grade",
    "Result"
)


student_table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    height=7
)


for column in columns:

    student_table.heading(
        column,
        text=column
    )

    student_table.column(
        column,
        width=110,
        anchor="center"
    )


student_table.pack(
    side="left",
    fill="both",
    expand=True
)


scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=student_table.yview
)

scrollbar.pack(
    side="right",
    fill="y"
)

student_table.configure(
    yscrollcommand=scrollbar.set
)


student_table.bind(
    "<ButtonRelease-1>",
    select_student
)


# ==========================================================
# LOAD DATA
# ==========================================================

load_students()


# ==========================================================
# START APPLICATION
# ==========================================================

root.mainloop()
