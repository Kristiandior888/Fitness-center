# reset_database.py
import sqlite3
import os


def reset_database():
    """Полностью пересоздает базу данных с правильной структурой"""
    try:
        # Удаляем старую базу
        if os.path.exists('fitness.db'):
            os.remove('fitness.db')
            print("🗑️ Old database removed")

        # Создаем новую базу
        conn = sqlite3.connect('fitness.db')
        cursor = conn.cursor()

        # Создаем таблицы в правильном порядке
        cursor.execute('''CREATE TABLE clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            password TEXT,
            registration_date TEXT,
            role TEXT DEFAULT 'user'
        )''')

        cursor.execute('''CREATE TABLE trainers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            specialization TEXT,
            bio TEXT,
            is_available BOOLEAN DEFAULT 1
        )''')

        cursor.execute('''CREATE TABLE schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            trainer_id INTEGER,
            time TEXT NOT NULL,
            duration_minutes INTEGER DEFAULT 60,
            max_participants INTEGER DEFAULT 10,
            FOREIGN KEY (trainer_id) REFERENCES trainers (id)
        )''')

        cursor.execute('''CREATE TABLE memberships (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            type TEXT,
            start_date TEXT,
            end_date TEXT,
            price REAL,
            is_active BOOLEAN DEFAULT 0,
            FOREIGN KEY (client_id) REFERENCES clients (id)
        )''')

        cursor.execute('''CREATE TABLE bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            schedule_id INTEGER,
            booking_date TEXT,
            status TEXT DEFAULT 'confirmed',
            FOREIGN KEY (client_id) REFERENCES clients (id),
            FOREIGN KEY (schedule_id) REFERENCES schedules (id)
        )''')

        cursor.execute('''CREATE TABLE payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            amount REAL,
            method TEXT,
            description TEXT,
            date TEXT,
            status TEXT DEFAULT 'completed',
            FOREIGN KEY (client_id) REFERENCES clients (id)
        )''')

        # Добавляем тестовые данные
        from datetime import datetime, timedelta

        # Тестовые клиенты
        cursor.execute(
            "INSERT INTO clients (name, email, phone, password, registration_date, role) VALUES (?, ?, ?, ?, ?, ?)",
            ("Администратор", "admin@fitness.ru", "+7 (999) 999-99-99", "admin123",
             datetime.now().date().isoformat(), "admin")
        )
        cursor.execute(
            "INSERT INTO clients (name, email, phone, password, registration_date, role) VALUES (?, ?, ?, ?, ?, ?)",
            ("Тестовый Пользователь", "user@test.ru", "+7 (888) 888-88-88", "user123",
             datetime.now().date().isoformat(), "user")
        )

        # Тестовые тренеры
        sample_trainers = [
            ("Анна Иванова", "Йога", "Сертифицированный инструктор йоги с 10-летним опытом"),
            ("Максим Петров", "Силовые тренировки", "Мастер спорта по пауэрлифтингу"),
            ("Елена Сидорова", "Пилатес", "Специалист по реабилитационным программам"),
        ]

        for name, specialization, bio in sample_trainers:
            cursor.execute(
                "INSERT INTO trainers (name, specialization, bio) VALUES (?, ?, ?)",
                (name, specialization, bio)
            )

        # Тестовое расписание
        trainer_ids = [1, 2, 3]
        class_types = ["Йога", "Силовые тренировки", "Пилатес"]

        base_time = datetime.now()
        for i, (trainer_id, class_type) in enumerate(zip(trainer_ids, class_types)):
            class_time = base_time + timedelta(days=i + 1)
            cursor.execute(
                "INSERT INTO schedules (type, trainer_id, time, duration_minutes, max_participants) VALUES (?, ?, ?, ?, ?)",
                (class_type, trainer_id, class_time.strftime("%Y-%m-%d %H:%M:%S"), 60, 10)
            )

        # Тестовый абонемент для пользователя
        start_date = datetime.now().date()
        end_date = start_date + timedelta(days=30)
        cursor.execute(
            "INSERT INTO memberships (client_id, type, start_date, end_date, price, is_active) VALUES (?, ?, ?, ?, ?, ?)",
            (2, "Месячный", start_date.isoformat(), end_date.isoformat(), 3000.0, 1)
        )

        conn.commit()
        conn.close()

        print("✅ Database reset successfully!")
        print("📊 Initial data:")
        print("   - 2 clients (admin/user)")
        print("   - 3 trainers")
        print("   - 3 class schedules")
        print("   - 1 active membership for user")
        print("   - Ready to use!")

    except Exception as e:
        print(f"❌ Error resetting database: {e}")


if __name__ == "__main__":
    reset_database()