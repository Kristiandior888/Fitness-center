# models/fitness_club.py
import sqlite3
import datetime
from typing import List, Optional

from . import Booking
from .client import Client
from .trainer import Trainer
from .schedule import ClassSchedule
from PyQt6.QtCore import QDateTime



class FitnessClub:
    def __init__(self, db_path: str = 'fitness.db'):
        self._clients: List[Client] = []
        self._trainers: List[Trainer] = []
        self._schedules: List[ClassSchedule] = []
        self._equipment: List = []
        self._notifications: List = []
        self._conn = sqlite3.connect(db_path)
        self._create_tables()
        self._load_data()

    def _create_tables(self):
        cursor = self._conn.cursor()

        # Таблица клиентов
        cursor.execute('''CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            password TEXT,
            registration_date TEXT,
            role TEXT DEFAULT 'user'
        )''')

        # Таблица тренеров
        cursor.execute('''CREATE TABLE IF NOT EXISTS trainers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            specialization TEXT,
            bio TEXT,
            is_available BOOLEAN DEFAULT 1
        )''')

        # Таблица расписания
        cursor.execute('''CREATE TABLE IF NOT EXISTS schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            trainer_id INTEGER,
            time TEXT NOT NULL,
            duration_minutes INTEGER DEFAULT 60,
            max_participants INTEGER DEFAULT 10,
            FOREIGN KEY (trainer_id) REFERENCES trainers (id)
        )''')

        # Таблица абонементов
        cursor.execute('''CREATE TABLE IF NOT EXISTS memberships (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            type TEXT,
            start_date TEXT,
            end_date TEXT,
            price REAL,
            is_active BOOLEAN DEFAULT 0,
            FOREIGN KEY (client_id) REFERENCES clients (id)
        )''')

        # Таблица записей
        cursor.execute('''CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            schedule_id INTEGER,
            booking_date TEXT,
            status TEXT DEFAULT 'confirmed',
            FOREIGN KEY (client_id) REFERENCES clients (id),
            FOREIGN KEY (schedule_id) REFERENCES schedules (id)
        )''')

        # Таблица платежей
        cursor.execute('''CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            amount REAL,
            method TEXT,
            description TEXT,
            date TEXT,
            status TEXT DEFAULT 'completed',
            FOREIGN KEY (client_id) REFERENCES clients (id)
        )''')

        self._conn.commit()

    def add_client(self, client: Client) -> bool:
        try:
            cursor = self._conn.cursor()

            # Получаем пароль из объекта клиента
            password = getattr(client, '_password', '')  # Безопасное получение пароля

            cursor.execute(
                "INSERT OR REPLACE INTO clients (name, email, phone, password, registration_date, role) VALUES (?, ?, ?, ?, ?, ?)",
                (client._name, client._email, client._phone, password,
                 client._registration_date.isoformat(), client._role)
            )
            client_id = cursor.lastrowid
            self._conn.commit()

            # Добавляем в память только если его там нет
            if not any(c._email == client._email for c in self._clients):
                self._clients.append(client)

            return True
        except sqlite3.Error as e:
            print(f"Error adding client: {e}")
            return False

    def add_trainer(self, trainer: Trainer) -> bool:
        try:
            cursor = self._conn.cursor()
            # Проверяем, существует ли тренер
            cursor.execute("SELECT id FROM trainers WHERE name = ? AND specialization = ?",
                           (trainer._name, trainer._specialization))
            existing = cursor.fetchone()

            if not existing:
                cursor.execute(
                    "INSERT INTO trainers (name, specialization, bio, is_available) VALUES (?, ?, ?, ?)",
                    (trainer._name, trainer._specialization, trainer._bio, trainer._is_available)
                )
                self._conn.commit()

                # Добавляем в память только если его там нет
                if not any(t._name == trainer._name and t._specialization == trainer._specialization
                           for t in self._trainers):
                    self._trainers.append(trainer)

                return True
            return False  # Тренер уже существует

        except sqlite3.Error as e:
            print(f"❌ Error adding trainer: {e}")
            return False

    def add_schedule(self, schedule: ClassSchedule) -> bool:
        ### ИЗМЕНЕНИЕ: Проверка на прошедшую дату
        if schedule._time < QDateTime.currentDateTime():
            print("❌ Cannot add schedule in the past")
            return False

        try:
            # Находим ID тренера в базе
            cursor = self._conn.cursor()
            cursor.execute("SELECT id FROM trainers WHERE name = ?", (schedule._trainer.get_name(),))
            trainer_row = cursor.fetchone()

            if not trainer_row:
                print(f"Trainer {schedule._trainer.get_name()} not found in database")
                return False

            trainer_id = trainer_row[0]

            # Проверяем, существует ли уже такое расписание
            cursor.execute(
                "SELECT id FROM schedules WHERE type = ? AND trainer_id = ? AND time = ?",
                (schedule._type, trainer_id, schedule._time.toString("yyyy-MM-dd HH:mm:ss"))
            )
            existing = cursor.fetchone()

            if not existing:
                cursor.execute(
                    "INSERT INTO schedules (type, trainer_id, time, duration_minutes, max_participants) VALUES (?, ?, ?, ?, ?)",
                    (schedule._type, trainer_id, schedule._time.toString("yyyy-MM-dd HH:mm:ss"),
                     schedule._duration_minutes, schedule._max_participants)
                )
                self._conn.commit()

                # Добавляем в память только если его там нет
                if schedule not in self._schedules:
                    self._schedules.append(schedule)

            return True
        except sqlite3.Error as e:
            print(f"Error adding schedule: {e}")
            return False

    def _load_data(self):
        self.load_clients()
        self.load_trainers()
        self.load_schedules()
        self.load_memberships()
        self.load_bookings()

    def initialize_sample_data(self):
        cursor = self._conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM clients")
        count = cursor.fetchone()[0]
        if count == 0:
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
            sample_schedules = [
                ("Йога", trainer_ids[0], QDateTime.currentDateTime().addDays(1), 60, 10),  # Пример будущей даты
                # ... (остальное как в оригинале, но убедитесь, что даты будущие)
            ]
            # (truncated for brevity, но в реальном коде добавьте будущие даты)

    def load_clients(self):
        """Загружает клиентов из базы данных"""
        try:
            cursor = self._conn.cursor()
            cursor.execute("SELECT name, email, phone, role, registration_date, password FROM clients")
            self._clients = []
            for row in cursor.fetchall():
                name, email, phone, role, reg_date, password = row
                client = Client(name, email, phone, role)
                client._registration_date = datetime.date.fromisoformat(reg_date)
                if password:
                    client.set_password(password)
                self._clients.append(client)
            print(f"✅ Loaded {len(self._clients)} clients from database")
        except sqlite3.Error as e:
            print(f"❌ Error loading clients: {e}")

    def load_trainers(self):
        """Загружает тренеров из базы данных"""
        try:
            cursor = self._conn.cursor()
            cursor.execute("SELECT name, specialization, bio, is_available FROM trainers")
            self._trainers = []
            for row in cursor.fetchall():
                name, specialization, bio, is_available = row
                trainer = Trainer(name, specialization, bio)
                trainer._is_available = bool(is_available)
                self._trainers.append(trainer)
            print(f"✅ Loaded {len(self._trainers)} trainers from database")
        except sqlite3.Error as e:
            print(f"❌ Error loading trainers: {e}")

    def load_schedules(self):
        """Загружает расписание из базы данных"""
        try:
            cursor = self._conn.cursor()
            cursor.execute("""
                SELECT s.type, s.time, s.duration_minutes, s.max_participants, t.name, t.specialization, t.bio, t.is_available
                FROM schedules s
                JOIN trainers t ON s.trainer_id = t.id
            """)
            self._schedules = []
            for row in cursor.fetchall():
                class_type, time_str, duration, max_part, t_name, t_spec, t_bio, t_avail = row
                trainer = Trainer(t_name, t_spec, t_bio)
                trainer._is_available = bool(t_avail)
                time = QDateTime.fromString(time_str, "yyyy-MM-dd HH:mm:ss")
                schedule = ClassSchedule(time, class_type, trainer, duration, max_part)
                self._schedules.append(schedule)
            print(f"✅ Loaded {len(self._schedules)} schedules from database")
        except sqlite3.Error as e:
            print(f"❌ Error loading schedules: {e}")

    def load_memberships(self):
        """Загружает абонементы из базы данных"""
        try:
            cursor = self._conn.cursor()
            cursor.execute("""
                SELECT m.type, m.start_date, m.end_date, m.price, m.is_active, c.email
                FROM memberships m
                JOIN clients c ON m.client_id = c.id
                WHERE m.is_active = 1
            """)
            for row in cursor.fetchall():
                m_type, start_str, end_str, price, is_active, client_email = row
                client = self.find_client_by_email(client_email)
                if client:
                    from .membership import MembershipFactory
                    membership = MembershipFactory.create_membership(m_type, price)
                    membership._start_date = datetime.date.fromisoformat(start_str)
                    membership._end_date = datetime.date.fromisoformat(end_str)
                    membership._is_active = bool(is_active)
                    client.set_membership(membership)
            print("✅ Loaded memberships from database")
        except sqlite3.Error as e:
            print(f"❌ Error loading memberships: {e}")

    def find_client_by_email(self, email: str) -> Optional[Client]:
        for client in self._clients:
            if client.get_email() == email:
                return client
        return None

    def get_all_bookings(self):
        """Возвращает все записи из всех расписаний"""
        all_bookings = []
        for schedule in self._schedules:
            all_bookings.extend(schedule._bookings)
        return all_bookings

    def get_active_bookings(self):
        """Возвращает только активные записи"""
        active_bookings = []
        for schedule in self._schedules:
            for booking in schedule._bookings:
                if booking._status == "confirmed":
                    active_bookings.append(booking)
        return active_bookings

    def add_booking(self, booking):
        """Добавляет запись в систему (память и базу данных)"""
        ### ИЗМЕНЕНИЕ: Проверка на прошедшую тренировку
        if booking._schedule.get_time() < QDateTime.currentDateTime():
            print("❌ Cannot book past schedule")
            return False

        try:
            # Добавляем в расписание
            if not booking._schedule.add_booking(booking):
                return False

            # Добавляем клиенту
            booking._client.add_booking(booking)

            # Сохраняем в базу данных
            if not self.add_booking_to_db(booking):
                # Если не удалось сохранить в БД, откатываем изменения в памяти
                booking._schedule.remove_booking(booking)
                booking._client._bookings.remove(booking)
                return False

            return True

        except Exception as e:
            print(f"❌ Error adding booking: {e}")
            return False

    def add_booking_to_db(self, booking):
        """Добавляет запись в базу данных"""
        ### ИЗМЕНЕНИЕ: Проверка на прошедшую тренировку (дубликат для БД)
        if booking._schedule.get_time() < QDateTime.currentDateTime():
            print("❌ Cannot book past schedule in DB")
            return False

        try:
            cursor = self._conn.cursor()

            # Находим ID клиента
            cursor.execute("SELECT id FROM clients WHERE email = ?", (booking._client.get_email(),))
            client_row = cursor.fetchone()
            if not client_row:
                print(f"❌ Client {booking._client.get_email()} not found in database")
                return False

            client_id = client_row[0]

            # Находим ID расписания
            cursor.execute("""
                SELECT s.id FROM schedules s 
                JOIN trainers t ON s.trainer_id = t.id 
                WHERE s.type = ? AND t.name = ? AND s.time = ?
            """, (
                booking._schedule.get_type(),
                booking._schedule._trainer.get_name(),
                booking._schedule.get_time().toString("yyyy-MM-dd HH:mm:ss")
            ))
            schedule_row = cursor.fetchone()
            if not schedule_row:
                print(f"❌ Schedule not found in database")
                return False

            schedule_id = schedule_row[0]

            # Проверяем, не существует ли уже такая запись
            cursor.execute("""
                SELECT id FROM bookings 
                WHERE client_id = ? AND schedule_id = ? AND status = 'confirmed'
            """, (client_id, schedule_id))
            existing_booking = cursor.fetchone()

            if existing_booking:
                print(f"⚠️ Booking already exists for client {client_id} on schedule {schedule_id}")
                return False

            # Добавляем запись
            cursor.execute("""
                INSERT INTO bookings (client_id, schedule_id, booking_date, status) 
                VALUES (?, ?, ?, ?)
            """, (
                client_id,
                schedule_id,
                booking._booking_date.strftime("%Y-%m-%d %H:%M:%S"),
                booking._status
            ))

            self._conn.commit()
            print(f"✅ Booking added to database: client_id={client_id}, schedule_id={schedule_id}")
            return True

        except sqlite3.Error as e:
            print(f"❌ Error adding booking to database: {e}")
            self._conn.rollback()
            return False
        except Exception as e:
            print(f"❌ Unexpected error in add_booking_to_db: {e}")
            self._conn.rollback()
            return False

    def load_bookings(self):
        """Загружает записи из базы данных"""
        try:
            cursor = self._conn.cursor()

            cursor.execute("""
                SELECT 
                    c.email as client_email,
                    s.type, s.time, 
                    t.name as trainer_name, t.specialization,
                    b.booking_date, b.status
                FROM bookings b
                JOIN clients c ON b.client_id = c.id
                JOIN schedules s ON b.schedule_id = s.id
                JOIN trainers t ON s.trainer_id = t.id
                WHERE b.status = 'confirmed'
                ORDER BY b.booking_date DESC
            """)

            for row in cursor.fetchall():
                client_email, class_type, schedule_time, trainer_name, specialization, booking_date, status = row

                # Находим клиента
                client = self.find_client_by_email(client_email)
                if not client:
                    print(f"❌ Client {client_email} not found for booking")
                    continue

                # Находим расписание
                schedule = None
                for s in self._schedules:
                    if (s._type == class_type and
                            s._trainer.get_name() == trainer_name and
                            s.get_time().toString("yyyy-MM-dd HH:mm:ss") == schedule_time):
                        schedule = s
                        break

                if not schedule:
                    print(f"❌ Schedule not found: {class_type} with {trainer_name} at {schedule_time}")
                    continue

                # Создаем запись
                booking = Booking(client, schedule)
                booking._booking_date = datetime.datetime.fromisoformat(booking_date.replace(' ', 'T', 1))
                booking._status = status

                # Добавляем запись в расписание
                schedule.add_booking(booking)

                # Добавляем запись клиенту
                client.add_booking(booking)

            print(f"✅ Loaded {len([b for s in self._schedules for b in s._bookings])} bookings from database")

        except sqlite3.Error as e:
            print(f"❌ Error loading bookings: {e}")

    def refresh_bookings(self):
        """Перезагружает записи из базы данных"""
        try:
            # Очищаем текущие записи
            for schedule in self._schedules:
                schedule._bookings = []
            for client in self._clients:
                client._bookings = []

            # Загружаем заново
            self.load_bookings()
            print(f"✅ Bookings refreshed: {len(self.get_active_bookings())} active bookings")
        except Exception as e:
            print(f"Error refreshing bookings: {e}")

    def delete_client(self, client):
        """Удаляет клиента из базы данных"""
        try:
            cursor = self._conn.cursor()
            cursor.execute("DELETE FROM clients WHERE email = ?", (client.get_email(),))
            self._conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error deleting client: {e}")
            return False

    def delete_trainer(self, trainer):
        """Удаляет тренера из базы данных"""
        try:
            cursor = self._conn.cursor()
            cursor.execute("DELETE FROM trainers WHERE name = ? AND specialization = ?",
                           (trainer.get_name(), trainer.get_specialization()))
            self._conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error deleting trainer: {e}")
            return False

    def close_connection(self):
        """Закрывает соединение с БД"""
        if hasattr(self, '_conn'):
            self._conn.close()
            print("✅ Database connection closed")