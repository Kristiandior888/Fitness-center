# ui/widgets/schedule_widget.py
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QLabel, QFrame, QPushButton, QMessageBox, QScrollArea, QLineEdit
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from models.booking import Booking
import datetime


class ScheduleWidget(QWidget):
    booking_updated = pyqtSignal()

    def __init__(self, club, current_client, update_profile_callback):
        super().__init__()
        self.club = club
        self.current_client = current_client
        self.update_profile_callback = update_profile_callback
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)

        # Заголовок
        header_label = QLabel("📅 Расписание занятий")
        header_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        header_label.setStyleSheet("""
            QLabel {
                color: #2c3e50;
                margin-bottom: 15px;
                padding: 12px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
                color: white;
                border-radius: 10px;
                text-align: center;
            }
        """)
        header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_label.setMinimumHeight(50)
        layout.addWidget(header_label)

        # Поиск
        search_layout = QHBoxLayout()
        search_label = QLabel("🔍 Поиск:")
        search_label.setFont(QFont("Arial", 13))
        search_label.setStyleSheet("font-weight: bold; color: #2c3e50;")

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Поиск по типу занятия, тренеру...")
        self.search_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #dee2e6;
                border-radius: 6px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border-color: #007bff;
            }
        """)
        self.search_input.textChanged.connect(self.filter_schedules)

        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        layout.addLayout(search_layout)

        # Область прокрутки для расписания
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollBar:vertical {
                background: #f1f1f1;
                width: 12px;
                margin: 0px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background: #c1c1c1;
                border-radius: 6px;
                min-height: 25px;
            }
            QScrollBar::handle:vertical:hover {
                background: #a8a8a8;
            }
        """)

        # Контейнер для карточек расписания
        self.schedules_container = QWidget()
        self.schedules_layout = QVBoxLayout(self.schedules_container)
        self.schedules_layout.setSpacing(15)
        self.schedules_layout.setContentsMargins(10, 10, 10, 10)

        scroll_area.setWidget(self.schedules_container)
        layout.addWidget(scroll_area)

        self.load_schedules()
        self.setLayout(layout)

    def filter_schedules(self):
        """Фильтрует расписание по поисковому запросу"""
        query = self.search_input.text().lower().strip()

        # Очищаем контейнер
        for i in reversed(range(self.schedules_layout.count())):
            widget = self.schedules_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        # Добавляем отфильтрованные карточки
        for schedule in self.club._schedules:
            # Проверяем соответствие поисковому запросу
            if (query in schedule._type.lower() or
                    query in schedule._trainer.get_name().lower() or
                    query in schedule._trainer.get_specialization().lower() or
                    not query):  # если запрос пустой, показываем все

                schedule_card = self.create_schedule_card(schedule)
                self.schedules_layout.addWidget(schedule_card)

        self.schedules_layout.addStretch()

    def load_schedules(self):
        """Загружает расписание и создает карточки"""
        # Очищаем контейнер
        for i in reversed(range(self.schedules_layout.count())):
            widget = self.schedules_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        # Добавляем карточки расписания
        for schedule in self.club._schedules:
            schedule_card = self.create_schedule_card(schedule)
            self.schedules_layout.addWidget(schedule_card)

        self.schedules_layout.addStretch()

    def create_schedule_card(self, schedule):
        """Создает карточку занятия"""
        info = schedule.get_info()

        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: white;
                border: 2px solid #e9ecef;
                border-radius: 12px;
                padding: 0px;
            }
        """)
        card.setMinimumHeight(140)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 20, 20, 20)
        card_layout.setSpacing(12)

        # Верхняя часть: Информация о занятии
        top_layout = QHBoxLayout()

        # Левая часть: Основная информация
        left_layout = QVBoxLayout()
        left_layout.setSpacing(8)

        # Тип занятия
        type_label = QLabel(f"🏋️ {info['type']}")
        type_label.setStyleSheet("""
            QLabel {
                color: #2c3e50;
                font-size: 16px;
                font-weight: bold;
            }
        """)
        type_label.setWordWrap(True)
        left_layout.addWidget(type_label)

        # Тренер
        trainer_label = QLabel(f"👨‍🏫 Тренер: {info['trainer']}")
        trainer_label.setStyleSheet("""
            QLabel {
                color: #495057;
                font-size: 13px;
                font-weight: bold;
            }
        """)
        trainer_label.setWordWrap(True)
        left_layout.addWidget(trainer_label)

        # Время
        time_str = info['time'].toString("dd.MM.yyyy HH:mm")
        time_label = QLabel(f"🕐 Время: {time_str}")
        time_label.setStyleSheet("""
            QLabel {
                color: #495057;
                font-size: 13px;
                font-weight: bold;
            }
        """)
        left_layout.addWidget(time_label)

        # Правая часть: Статус и кнопка
        right_layout = QVBoxLayout()
        right_layout.setSpacing(8)
        right_layout.setAlignment(Qt.AlignmentFlag.AlignRight)

        # Статус доступности
        slots = info['available_slots']
        is_full = info['is_full']

        if is_full:
            status_text = "❌ Мест нет"
            status_color = "#dc3545"
        elif slots <= 2:
            status_text = f"⚠️ Осталось {slots} места"
            status_color = "#ffc107"
        else:
            status_text = f"✅ Свободно: {slots} мест"
            status_color = "#28a745"

        status_label = QLabel(status_text)
        status_label.setStyleSheet(f"""
            QLabel {{
                color: white;
                font-size: 12px;
                font-weight: bold;
                background-color: {status_color};
                padding: 6px 10px;
                border-radius: 5px;
                text-align: center;
            }}
        """)
        right_layout.addWidget(status_label)

        # Кнопка записи/отмены
        action_btn = QPushButton()
        action_btn.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                padding: 8px 12px;
                border-radius: 5px;
                font-size: 12px;
                font-weight: bold;
                min-height: 30px;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #0069d9;
            }
            QPushButton:disabled {
                background-color: #6c757d;
            }
        """)

        # Проверяем, записан ли уже пользователь
        is_booked = False
        if self.current_client:
            for booking in schedule._bookings:
                if (hasattr(booking, '_client') and
                        booking._client.get_email() == self.current_client.get_email()):
                    is_booked = True
                    break

        if is_booked:
            action_btn.setText("❌ Отменить запись")
            action_btn.clicked.connect(lambda: self.cancel_booking(schedule))
        else:
            if is_full or not self.current_client:
                action_btn.setEnabled(False)
                action_btn.setText("Запись недоступна")
            else:
                action_btn.setText("✅ Записаться")
                action_btn.clicked.connect(lambda: self.book_class(schedule))

        right_layout.addWidget(action_btn)

        top_layout.addLayout(left_layout)
        top_layout.addStretch()
        top_layout.addLayout(right_layout)

        # Нижняя часть: Дополнительная информация
        bottom_layout = QHBoxLayout()

        duration_label = QLabel(f"⏱ Длительность: {info['duration']} мин")
        duration_label.setStyleSheet("""
            QLabel {
                color: #6c757d;
                font-size: 12px;
                font-weight: bold;
            }
        """)

        participants_label = QLabel(f"👥 Записано: {info['participants_count']}/{schedule._max_participants}")
        participants_label.setStyleSheet("""
            QLabel {
                color: #6c757d;
                font-size: 12px;
                font-weight: bold;
            }
        """)

        bottom_layout.addWidget(duration_label)
        bottom_layout.addStretch()
        bottom_layout.addWidget(participants_label)

        # Собираем карточку
        card_layout.addLayout(top_layout)
        card_layout.addLayout(bottom_layout)

        return card

    def book_class(self, schedule):
        """Записывает клиента на занятие"""
        if not self.current_client:
            QMessageBox.warning(self, "Ошибка", "Необходимо войти в систему!")
            return

        if not self.current_client.has_active_membership():
            QMessageBox.warning(self, "Ошибка",
                                "Для записи на занятия необходим активный абонемент!")
            return

        # Создаем запись
        booking = Booking(self.current_client, schedule)

        # Добавляем запись в систему
        if self.club.add_booking(booking):
            QMessageBox.information(self, "Успех",
                                    f"Вы успешно записались на {schedule._type}!\n"
                                    f"Тренер: {schedule._trainer.get_name()}\n"
                                    f"Время: {schedule.get_time().toString('dd.MM.yyyy HH:mm')}")

            # Обновляем интерфейс
            self.load_schedules()
            self.booking_updated.emit()

            if self.update_profile_callback:
                self.update_profile_callback()
        else:
            QMessageBox.warning(self, "Ошибка",
                                "Не удалось записаться на занятие!\n"
                                "Возможно, вы уже записаны или мест нет.")

    def cancel_booking(self, schedule):
        """Отменяет запись клиента на занятие"""
        if not self.current_client:
            return

        # Находим запись для отмены
        booking_to_cancel = None
        for booking in schedule._bookings:
            if (hasattr(booking, '_client') and
                    booking._client.get_email() == self.current_client.get_email()):
                booking_to_cancel = booking
                break

        if not booking_to_cancel:
            QMessageBox.warning(self, "Ошибка", "Запись не найдена!")
            return

        reply = QMessageBox.question(
            self,
            "Отмена записи",
            f"Вы уверены, что хотите отменить запись на занятие?\n\n"
            f"🏋️ {schedule._type}\n"
            f"👨‍🏫 {schedule._trainer.get_name()}\n"
            f"🕐 {schedule.get_time().toString('dd.MM.yyyy HH:mm')}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                # Удаляем запись из расписания
                schedule.remove_booking(booking_to_cancel)

                # Удаляем запись у клиента
                self.current_client._bookings = [
                    b for b in self.current_client._bookings
                    if b != booking_to_cancel
                ]

                # Удаляем запись из базы данных
                cursor = self.club._conn.cursor()

                # Находим ID клиента
                cursor.execute("SELECT id FROM clients WHERE email = ?",
                               (self.current_client.get_email(),))
                client_row = cursor.fetchone()

                if client_row:
                    client_id = client_row[0]

                    # Находим ID расписания
                    cursor.execute("""
                        SELECT s.id FROM schedules s 
                        JOIN trainers t ON s.trainer_id = t.id 
                        WHERE s.type = ? AND t.name = ? AND s.time = ?
                    """, (
                        schedule._type,
                        schedule._trainer.get_name(),
                        schedule.get_time().toString("yyyy-MM-dd HH:mm:ss")
                    ))
                    schedule_row = cursor.fetchone()

                    if schedule_row:
                        schedule_id = schedule_row[0]

                        # Удаляем запись из базы
                        cursor.execute(
                            "DELETE FROM bookings WHERE client_id = ? AND schedule_id = ?",
                            (client_id, schedule_id)
                        )
                        self.club._conn.commit()

                QMessageBox.information(self, "Успех", "Запись отменена!")

                # Обновляем интерфейс
                self.load_schedules()
                self.booking_updated.emit()

                if self.update_profile_callback:
                    self.update_profile_callback()

            except Exception as e:
                print(f"❌ Error canceling booking: {e}")
                QMessageBox.critical(self, "Ошибка",
                                     f"Не удалось отменить запись: {str(e)}")