import sqlite3

# ==========================================
# ІНІЦІАЛІЗАЦІЯ БАЗИ ДАНИХ ТА ТАБЛИЦЬ
# ==========================================
def init_db():
    conn = sqlite3.connect("university.db")
    cursor = conn.cursor()
    
    # Таблиця Студентів
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            major TEXT
        )
    """)
    
    # Таблиця Курсів
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            course_id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT NOT NULL,
            instructor TEXT
        )
    """)
    
    # Таблиця зв'язку Many-to-Many
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student_courses (
            student_id INTEGER,
            course_id INTEGER,
            PRIMARY KEY (student_id, course_id),
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
            FOREIGN KEY (course_id) REFERENCES courses(course_id) ON DELETE CASCADE
        )
    """)
    
    conn.commit()
    conn.close()


# ==========================================
# ФУНКЦІЇ ВЗАЄМОДІЇ З БД (CRUD)
# ==========================================

def add_student(name, age, major):
    conn = sqlite3.connect("university.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO students (name, age, major) VALUES (?, ?, ?)", (name, age, major))
    conn.commit()
    conn.close()
    print(f"👍 Студента '{name}' успішно додано!")

def add_course(course_name, instructor):
    conn = sqlite3.connect("university.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO courses (course_name, instructor) VALUES (?, ?)", (course_name, instructor))
    conn.commit()
    conn.close()
    print(f"📚 Курс '{course_name}' успішно створено!")

def show_all_students():
    conn = sqlite3.connect("university.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, age, major FROM students")
    rows = cursor.fetchall()
    conn.close()
    
    print("\n--- Список всіх студентів ---")
    if not rows:
        print("База даних студентів порожня.")
    for row in rows:
        print(f"ID: {row[0]} | Ім'я: {row[1]} | Вік: {row[2]} | Спеціальність: {row[3]}")

def show_all_courses():
    conn = sqlite3.connect("university.db")
    cursor = conn.cursor()
    cursor.execute("SELECT course_id, course_name, instructor FROM courses")
    rows = cursor.fetchall()
    conn.close()
    
    print("\n--- Список всіх курсів ---")
    if not rows:
        print("База даних курсів порожня.")
    for row in rows:
        print(f"ID Курсу: {row[0]} | Назва: '{row[1]}' | Викладач: {row[2]}")

def enroll_student(student_id, course_id):
    conn = sqlite3.connect("university.db")
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO student_courses (student_id, course_id) VALUES (?, ?)", (student_id, course_id))
        conn.commit()
        print("🔗 Студента успішно зареєстровано на курс!")
    except sqlite3.IntegrityError:
        print("❌ Помилка: або студент вже записаний, або вказано неіснуючий ID.")
    finally:
        conn.close()

def show_students_on_course(course_id):
    conn = sqlite3.connect("university.db")
    cursor = conn.cursor()
    
    # Складний розширений SQL-запит з фільтрацією за ID курсу
    query = """
        SELECT students.id, students.name, students.major 
        FROM student_courses
        JOIN students ON student_courses.student_id = students.id
        WHERE student_courses.course_id = ?
    """
    cursor.execute(query, (course_id,))
    rows = cursor.fetchall()
    
    # Окремо дізнаємось назву курсу для красивого виведення
    cursor.execute("SELECT course_name FROM courses WHERE course_id = ?", (course_id,))
    course_title = cursor.fetchone()
    conn.close()
    
    if not course_title:
        print("❌ Курсу з таким ID не існує.")
        return

    print(f"\n--- Студенти на курсі '{course_title[0]}' ---")
    if not rows:
        print("На цей курс ще не записано жодного студента.")
    for row in rows:
        print(f"ID: {row[0]} | Ім'я: {row[1]} | Спеціальність: {row[2]}")


# ==========================================
# ГОЛОВНИЙ ЦИКЛ ПРОГРАМИ (ІНТЕРФЕЙС)
# ==========================================
def main():
    init_db()
    
    while True:
        print("\n1. Додати нового студента")
        print("2. Додати новий курс")
        print("3. Показати список студентів")
        print("4. Показати список курсів")
        print("5. Зареєструвати студента на курс")
        print("6. Показати студентів на конкретному курсі")
        print("7. Вийти")
        
        choice = input("Оберіть опцію (1-7): ").strip()
        
        if choice == "1":
            name = input("Введіть ім'я студента: ")
            try:
                age = int(input("Введіть вік студента: "))
                major = input("Введіть спеціальність: ")
                add_student(name, age, major)
            except ValueError:
                print("❌ Помилка: вік має бути числом.")
                
        elif choice == "2":
            course_name = input("Введіть назву курсу: ")
            instructor = input("Введіть викладача курсу: ")
            add_course(course_name, instructor)
            
        elif choice == "3":
            show_all_students()
            
        elif choice == "4":
            show_all_courses()
            
        elif choice == "5":
            try:
                student_id = int(input("Введіть ID студента: "))
                course_id = int(input("Введіть ID курсу: "))
                enroll_student(student_id, course_id)
            except ValueError:
                print("❌ Помилка: ID мають бути числами.")
                
        elif choice == "6":
            try:
                course_id = int(input("Введіть ID курсу для перегляду студентів: "))
                show_students_on_course(course_id)
            except ValueError:
                print("❌ Помилка: ID має бути числом.")
                
        elif choice == "7":
            print("Вихід з програми...")
            break
        else:
            print("Некоректний вибір. Будь ласка, введіть число від 1 до 7.")

if __name__ == "__main__":
    main()