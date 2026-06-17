import csv
import sqlite3
import matplotlib.pyplot as plt
import os

CSV_FILE = "students.csv"
DB_FILE = "students.db"
REPORT_FILE = "performance_report.txt"


# ------------------ Database Setup ------------------

def create_database():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            roll_no INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            maths INTEGER NOT NULL,
            science INTEGER NOT NULL,
            english INTEGER NOT NULL,
            total INTEGER NOT NULL,
            average REAL NOT NULL,
            grade TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# ------------------ Grade Calculation ------------------

def calculate_grade(average):
    if average >= 90:
        return "A+"
    elif average >= 80:
        return "A"
    elif average >= 70:
        return "B"
    elif average >= 60:
        return "C"
    elif average >= 50:
        return "D"
    else:
        return "F"


def calculate_status(maths, science, english):
    if maths >= 35 and science >= 35 and english >= 35:
        return "Pass"
    else:
        return "Fail"


def validate_marks(mark):
    return 0 <= mark <= 100


# ------------------ Add Student ------------------

def add_student():
    try:
        roll_no = int(input("Enter Roll Number: "))
        name = input("Enter Student Name: ")

        maths = int(input("Enter Mathematics Marks: "))
        science = int(input("Enter Science Marks: "))
        english = int(input("Enter English Marks: "))

        if not (validate_marks(maths) and validate_marks(science) and validate_marks(english)):
            print("Marks should be between 0 and 100.")
            return

        total = maths + science + english
        average = total / 3
        grade = calculate_grade(average)
        status = calculate_status(maths, science, english)

        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO students 
            (roll_no, name, maths, science, english, total, average, grade, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (roll_no, name, maths, science, english, total, average, grade, status))

        conn.commit()
        conn.close()

        save_to_csv()

        print("Student record added successfully.")

    except ValueError:
        print("Invalid input. Please enter correct values.")
    except sqlite3.IntegrityError:
        print("Roll number already exists.")


# ------------------ View Students ------------------

def view_students():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    conn.close()

    if not students:
        print("No student records found.")
        return

    print("\nStudent Records")
    print("-" * 100)
    print(f"{'Roll No':<10}{'Name':<20}{'Maths':<10}{'Science':<10}{'English':<10}{'Total':<10}{'Average':<10}{'Grade':<10}{'Status':<10}")
    print("-" * 100)

    for student in students:
        print(f"{student[0]:<10}{student[1]:<20}{student[2]:<10}{student[3]:<10}{student[4]:<10}{student[5]:<10}{student[6]:<10.2f}{student[7]:<10}{student[8]:<10}")

    print("-" * 100)


# ------------------ Save Data to CSV ------------------

def save_to_csv():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    conn.close()

    with open(CSV_FILE, "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "Roll No", "Name", "Maths", "Science", "English",
            "Total", "Average", "Grade", "Status"
        ])

        writer.writerows(students)


# ------------------ Load Data from CSV ------------------

def load_from_csv():
    if not os.path.exists(CSV_FILE):
        print("CSV file not found.")
        return

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    with open(CSV_FILE, "r") as file:
        reader = csv.reader(file)
        next(reader)

        for row in reader:
            cursor.execute("""
                INSERT OR REPLACE INTO students
                (roll_no, name, maths, science, english, total, average, grade, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, row)

    conn.commit()
    conn.close()

    print("Data loaded from CSV successfully.")


# ------------------ Find Topper ------------------

def find_topper():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students ORDER BY total DESC LIMIT 1")
    topper = cursor.fetchone()

    conn.close()

    if topper:
        print("\nClass Topper")
        print("-" * 40)
        print(f"Roll Number : {topper[0]}")
        print(f"Name        : {topper[1]}")
        print(f"Total Marks : {topper[5]}")
        print(f"Average     : {topper[6]:.2f}")
        print(f"Grade       : {topper[7]}")
        print("-" * 40)
    else:
        print("No records found.")


# ------------------ Subject-wise Average ------------------

def subject_averages():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT AVG(maths), AVG(science), AVG(english) FROM students")
    result = cursor.fetchone()

    conn.close()

    if result and result[0] is not None:
        print("\nSubject-wise Averages")
        print("-" * 40)
        print(f"Mathematics Average : {result[0]:.2f}")
        print(f"Science Average     : {result[1]:.2f}")
        print(f"English Average     : {result[2]:.2f}")
        print("-" * 40)
    else:
        print("No records found.")


# ------------------ Pass/Fail Count ------------------

def pass_fail_count():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT status, COUNT(*) FROM students GROUP BY status")
    result = cursor.fetchall()

    conn.close()

    if result:
        print("\nPass/Fail Count")
        print("-" * 40)
        for status, count in result:
            print(f"{status}: {count}")
        print("-" * 40)
    else:
        print("No records found.")


# ------------------ Grade Distribution ------------------

def grade_distribution():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT grade, COUNT(*) FROM students GROUP BY grade")
    result = cursor.fetchall()

    conn.close()

    if result:
        print("\nGrade Distribution")
        print("-" * 40)
        for grade, count in result:
            print(f"Grade {grade}: {count}")
        print("-" * 40)
    else:
        print("No records found.")


# ------------------ Bar Chart: Subject Averages ------------------

def subject_average_chart():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT AVG(maths), AVG(science), AVG(english) FROM students")
    result = cursor.fetchone()

    conn.close()

    if result and result[0] is not None:
        subjects = ["Mathematics", "Science", "English"]
        averages = [result[0], result[1], result[2]]

        plt.bar(subjects, averages)
        plt.title("Subject-wise Average Marks")
        plt.xlabel("Subjects")
        plt.ylabel("Average Marks")
        plt.ylim(0, 100)
        plt.show()
    else:
        print("No records found.")


# ------------------ Pie Chart: Grade Distribution ------------------

def grade_distribution_chart():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT grade, COUNT(*) FROM students GROUP BY grade")
    result = cursor.fetchall()

    conn.close()

    if result:
        grades = [row[0] for row in result]
        counts = [row[1] for row in result]

        plt.pie(counts, labels=grades, autopct="%1.1f%%")
        plt.title("Grade Distribution")
        plt.show()
    else:
        print("No records found.")


# ------------------ Generate Text Report ------------------

def generate_report():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    cursor.execute("SELECT * FROM students ORDER BY total DESC LIMIT 1")
    topper = cursor.fetchone()

    cursor.execute("SELECT AVG(maths), AVG(science), AVG(english) FROM students")
    averages = cursor.fetchone()

    cursor.execute("SELECT status, COUNT(*) FROM students GROUP BY status")
    status_count = cursor.fetchall()

    cursor.execute("SELECT grade, COUNT(*) FROM students GROUP BY grade")
    grades = cursor.fetchall()

    conn.close()

    if not students:
        print("No records found.")
        return

    with open(REPORT_FILE, "w") as file:
        file.write("STUDENT PERFORMANCE ANALYZER SYSTEM REPORT\n")
        file.write("=" * 60 + "\n\n")

        file.write("STUDENT DETAILS\n")
        file.write("-" * 60 + "\n")

        for student in students:
            file.write(f"Roll No : {student[0]}\n")
            file.write(f"Name    : {student[1]}\n")
            file.write(f"Maths   : {student[2]}\n")
            file.write(f"Science : {student[3]}\n")
            file.write(f"English : {student[4]}\n")
            file.write(f"Total   : {student[5]}\n")
            file.write(f"Average : {student[6]:.2f}\n")
            file.write(f"Grade   : {student[7]}\n")
            file.write(f"Status  : {student[8]}\n")
            file.write("-" * 60 + "\n")

        file.write("\nCLASS TOPPER\n")
        file.write("-" * 60 + "\n")
        file.write(f"Name        : {topper[1]}\n")
        file.write(f"Roll No     : {topper[0]}\n")
        file.write(f"Total Marks : {topper[5]}\n")
        file.write(f"Average     : {topper[6]:.2f}\n")
        file.write(f"Grade       : {topper[7]}\n")

        file.write("\nSUBJECT-WISE AVERAGES\n")
        file.write("-" * 60 + "\n")
        file.write(f"Mathematics Average : {averages[0]:.2f}\n")
        file.write(f"Science Average     : {averages[1]:.2f}\n")
        file.write(f"English Average     : {averages[2]:.2f}\n")

        file.write("\nPASS/FAIL COUNT\n")
        file.write("-" * 60 + "\n")
        for status, count in status_count:
            file.write(f"{status}: {count}\n")

        file.write("\nGRADE DISTRIBUTION\n")
        file.write("-" * 60 + "\n")
        for grade, count in grades:
            file.write(f"Grade {grade}: {count}\n")

    print(f"Report generated successfully: {REPORT_FILE}")


# ------------------ Search Student ------------------

def search_student():
    try:
        roll_no = int(input("Enter Roll Number to Search: "))

        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM students WHERE roll_no = ?", (roll_no,))
        student = cursor.fetchone()

        conn.close()

        if student:
            print("\nStudent Found")
            print("-" * 40)
            print(f"Roll No : {student[0]}")
            print(f"Name    : {student[1]}")
            print(f"Maths   : {student[2]}")
            print(f"Science : {student[3]}")
            print(f"English : {student[4]}")
            print(f"Total   : {student[5]}")
            print(f"Average : {student[6]:.2f}")
            print(f"Grade   : {student[7]}")
            print(f"Status  : {student[8]}")
            print("-" * 40)
        else:
            print("Student not found.")

    except ValueError:
        print("Invalid roll number.")


# ------------------ Delete Student ------------------

def delete_student():
    try:
        roll_no = int(input("Enter Roll Number to Delete: "))

        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()

        cursor.execute("DELETE FROM students WHERE roll_no = ?", (roll_no,))

        conn.commit()
        conn.close()

        save_to_csv()

        print("Student record deleted successfully if it existed.")

    except ValueError:
        print("Invalid roll number.")


# ------------------ Menu ------------------

def menu():
    create_database()

    while True:
        print("\n========== Student Performance Analyzer System ==========")
        print("1. Add Student")
        print("2. View All Students")
        print("3. Search Student")
        print("4. Find Class Topper")
        print("5. Subject-wise Averages")
        print("6. Pass/Fail Count")
        print("7. Grade Distribution")
        print("8. Show Subject Average Bar Chart")
        print("9. Show Grade Distribution Pie Chart")
        print("10. Generate Text Report")
        print("11. Load Data from CSV")
        print("12. Delete Student")
        print("13. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            add_student()
        elif choice == "2":
            view_students()
        elif choice == "3":
            search_student()
        elif choice == "4":
            find_topper()
        elif choice == "5":
            subject_averages()
        elif choice == "6":
            pass_fail_count()
        elif choice == "7":
            grade_distribution()
        elif choice == "8":
            subject_average_chart()
        elif choice == "9":
            grade_distribution_chart()
        elif choice == "10":
            generate_report()
        elif choice == "11":
            load_from_csv()
        elif choice == "12":
            delete_student()
        elif choice == "13":
            print("Thank you for using Student Performance Analyzer System.")
            break
        else:
            print("Invalid choice. Please try again.")


# ------------------ Main Program ------------------

if __name__ == "__main__":
    menu()