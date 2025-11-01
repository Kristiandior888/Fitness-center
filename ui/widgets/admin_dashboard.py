# ui/widgets/admin_dashboard.py
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel,
    QPushButton, QTextEdit, QMessageBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView,
    QDialog, QFormLayout, QLineEdit, QComboBox, QDateTimeEdit, QSpinBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from models.report import Report
from models.client import Client
from models.trainer import Trainer
from ui.dialogs.add_schedule_dialog import AddScheduleDialog
from ui.dialogs.add_trainer_dialog import AddTrainerDialog
### ИЗМЕНЕНИЕ: Импорты для абонементов
from models.membership import MembershipFactory
import datetime


class AdminDashboard(QWidget):
    def __init__(self, club):
        super().__init__()
        self.club = club
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Вкладки админ-панели
        self.tabs = QTabWidget()

        # Вкладка статистики
        stats_tab = QWidget()
        stats_layout = QVBoxLayout()
        stats_layout.addWidget(self.create_stats_group())
        stats_layout.addWidget(self.create_management_group())
        stats_tab.setLayout(stats_layout)

        # Вкладка записей на занятия
        bookings_tab = QWidget()
        bookings_layout = QVBoxLayout()
        bookings_layout.addWidget(self.create_bookings_table())
        bookings_tab.setLayout(bookings_layout)

        # Вкладка клиентов
        clients_tab = QWidget()
        clients_layout = QVBoxLayout()
        clients_layout.addWidget(self.create_clients_table())
        clients_tab.setLayout(clients_layout)

        # Вкладка тренеров
        trainers_tab = QWidget()
        trainers_layout = QVBoxLayout()
        trainers_layout.addWidget(self.create_trainers_table())
        trainers_tab.setLayout(trainers_layout)

        # Вкладка отчетов
        reports_tab = QWidget()
        reports_layout = QVBoxLayout()
        reports_layout.addWidget(self.create_reports_group())
        reports_tab.setLayout(reports_layout)

        self.tabs.addTab(stats_tab, "📊 Статистика")
        self.tabs.addTab(bookings_tab, "📋 Записи на занятия")
        self.tabs.addTab(clients_tab, "👥 Управление клиентами")
        self.tabs.addTab(trainers_tab, "👨‍🏫 Управление тренерами")
        self.tabs.addTab(reports_tab, "📈 Отчеты")

        layout.addWidget(self.tabs)
        self.setLayout(layout)

        self.update_stats()

    def create_stats_group(self):
        stats_group = QGroupBox("📈 Общая статистика")
        stats_layout = QHBoxLayout()

        self.clients_label = QLabel("Клиенты: 0")
        self.trainers_label = QLabel("Тренеры: 0")
        self.classes_label = QLabel("Занятия: 0")
        self.bookings_label = QLabel("Записи: 0")

        for label in [self.clients_label, self.trainers_label, self.classes_label,
                      self.bookings_label]:
            label.setStyleSheet("""
                font-size: 14px; 
                font-weight: bold; 
                padding: 15px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
                color: white;
                border-radius: 8px;
                min-width: 150px;
                text-align: center;
            """)
            stats_layout.addWidget(label)

        stats_group.setLayout(stats_layout)
        return stats_group

    def create_management_group(self):
        management_group = QGroupBox("⚙️ Управление")
        management_layout = QVBoxLayout()

        # Первая строка кнопок
        top_buttons_layout = QHBoxLayout()

        add_schedule_btn = QPushButton("➕ Добавить занятие")
        add_schedule_btn.clicked.connect(self.add_schedule_dialog)
        add_schedule_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 14px;
                margin: 5px;
            }
            QPushButton:hover { background-color: #218838; }
        """)

        add_trainer_btn = QPushButton("👨‍💼 Добавить тренера")
        add_trainer_btn.clicked.connect(self.add_trainer_dialog)
        add_trainer_btn.setStyleSheet("""
            QPushButton {
                background-color: #17a2b8;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 14px;
                margin: 5px;
            }
            QPushButton:hover { background-color: #138496; }
        """)

        add_client_btn = QPushButton("👤 Добавить клиента")
        add_client_btn.clicked.connect(self.add_client_dialog)
        add_client_btn.setStyleSheet("""
            QPushButton {
                background-color: #6f42c1;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 14px;
                margin: 5px;
            }
            QPushButton:hover { background-color: #5a2d91; }
        """)

        top_buttons_layout.addWidget(add_schedule_btn)
        top_buttons_layout.addWidget(add_trainer_btn)
        top_buttons_layout.addWidget(add_client_btn)

        management_layout.addLayout(top_buttons_layout)

        management_group.setLayout(management_layout)
        return management_group

    def create_bookings_table(self):
        group = QGroupBox("📋 Записи на занятия")
        layout = QVBoxLayout()

        self.bookings_table = QTableWidget()
        self.bookings_table.setColumnCount(6)
        self.bookings_table.setHorizontalHeaderLabels([
            "ID", "Клиент", "Занятие", "Тренер", "Время", "Статус"
        ])
        self.bookings_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.bookings_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 8px;
            }
        """)

        refresh_bookings_btn = QPushButton("🔄 Обновить список")
        refresh_bookings_btn.clicked.connect(self.update_bookings_table)
        refresh_bookings_btn.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #0069d9; }
        """)

        layout.addWidget(self.bookings_table)
        layout.addWidget(refresh_bookings_btn)
        group.setLayout(layout)
        return group

    def create_clients_table(self):
        group = QGroupBox("👥 Управление клиентами")  # Изменил название
        layout = QVBoxLayout()

        self.clients_table = QTableWidget()
        self.clients_table.setColumnCount(7)  # Добавил столбец для действий
        self.clients_table.setHorizontalHeaderLabels([
            "Имя", "Email", "Телефон", "Роль", "Дата регистрации", "Абонемент", "Действия"
        ])
        self.clients_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.clients_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 8px;
            }
        """)

        # Кнопки управления
        buttons_layout = QHBoxLayout()

        refresh_clients_btn = QPushButton("🔄 Обновить список")
        refresh_clients_btn.clicked.connect(self.update_clients_table)
        refresh_clients_btn.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #0069d9; }
        """)

        buttons_layout.addWidget(refresh_clients_btn)

        layout.addWidget(self.clients_table)
        layout.addLayout(buttons_layout)
        group.setLayout(layout)
        return group

    def create_trainers_table(self):
        group = QGroupBox("👨‍🏫 Список тренеров")
        layout = QVBoxLayout()

        self.trainers_table = QTableWidget()
        self.trainers_table.setColumnCount(3)  # Убрал "Рейтинг"
        self.trainers_table.setHorizontalHeaderLabels([
            "Имя", "Специализация", "Био", "Доступен"
        ])
        self.trainers_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.trainers_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 8px;
            }
        """)

        refresh_trainers_btn = QPushButton("🔄 Обновить список")
        refresh_trainers_btn.clicked.connect(self.update_trainers_table)
        refresh_trainers_btn.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #0069d9; }
        """)

        layout.addWidget(self.trainers_table)
        layout.addWidget(refresh_trainers_btn)
        group.setLayout(layout)
        return group

    def create_reports_group(self):
        group = QGroupBox("📈 Генерация отчетов")
        layout = QVBoxLayout()

        generate_btn = QPushButton("📊 Сгенерировать детальный отчет")
        generate_btn.clicked.connect(self.generate_detailed_report)
        generate_btn.setStyleSheet("""
            QPushButton {
                background-color: #ffc107;
                color: black;
                border: none;
                padding: 12px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #e0a800; }
        """)

        self.report_text = QTextEdit()
        self.report_text.setReadOnly(True)
        self.report_text.setStyleSheet("""
            QTextEdit {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 8px;
                padding: 10px;
            }
        """)

        layout.addWidget(generate_btn)
        layout.addWidget(self.report_text)
        group.setLayout(layout)
        return group

    def update_stats(self):
        self.clients_label.setText(f"Клиенты: {len(self.club._clients)}")
        self.trainers_label.setText(f"Тренеры: {len(self.club._trainers)}")
        self.classes_label.setText(f"Занятия: {len(self.club._schedules)}")
        self.bookings_label.setText(f"Записи: {len(self.club.get_active_bookings())}")

    def update_bookings_table(self):
        """Обновляет таблицу записей с защитой от ошибок"""
        try:
            self.bookings_table.setRowCount(0)
            bookings = self.club.get_active_bookings()

            for booking in bookings:
                try:
                    info = booking.get_info()
                    row = self.bookings_table.rowCount()
                    self.bookings_table.insertRow(row)

                    # Используем get() для безопасного доступа к ключам
                    self.bookings_table.setItem(row, 0, QTableWidgetItem(str(info.get('id', 'N/A'))))
                    self.bookings_table.setItem(row, 1, QTableWidgetItem(info.get('client', 'N/A')))
                    self.bookings_table.setItem(row, 2, QTableWidgetItem(info.get('class_type', 'N/A')))
                    self.bookings_table.setItem(row, 3,
                                                QTableWidgetItem(info.get('trainer', 'N/A')))  # Безопасный доступ

                    time_value = info.get('time')
                    if time_value:
                        time_str = time_value.toString("dd.MM.yyyy HH:mm") if hasattr(time_value, 'toString') else str(
                            time_value)
                    else:
                        time_str = 'N/A'
                    self.bookings_table.setItem(row, 4, QTableWidgetItem(time_str))

                    self.bookings_table.setItem(row, 5, QTableWidgetItem(info.get('status', 'N/A')))

                except Exception as e:
                    print(f"❌ Error processing booking {booking._id}: {e}")
                    continue

        except Exception as e:
            print(f"❌ Error in update_bookings_table: {e}")
            QMessageBox.warning(self, "Ошибка", f"Не удалось обновить таблицу записей: {str(e)}")

    def update_clients_table(self):
        self.clients_table.setRowCount(len(self.club._clients))
        for row, client in enumerate(self.club._clients):
            self.clients_table.setItem(row, 0, QTableWidgetItem(client.get_name()))
            self.clients_table.setItem(row, 1, QTableWidgetItem(client.get_email()))
            self.clients_table.setItem(row, 2, QTableWidgetItem(client._phone))
            self.clients_table.setItem(row, 3, QTableWidgetItem(client._role))
            self.clients_table.setItem(row, 4, QTableWidgetItem(client._registration_date.isoformat()))

            membership_status = "Активен" if client.has_active_membership() else "Не активен"
            self.clients_table.setItem(row, 5, QTableWidgetItem(membership_status))

            ### ИЗМЕНЕНИЕ: Добавляем кнопки действий (удаление + активация абонемента)
            actions_widget = QWidget()
            actions_layout = QHBoxLayout()
            actions_layout.setContentsMargins(0, 0, 0, 0)

            delete_btn = QPushButton("🗑️ Удалить")
            delete_btn.setStyleSheet("""
                QPushButton { background-color: #dc3545; color: white; border-radius: 4px; padding: 4px; }
                QPushButton:hover { background-color: #c82333; }
            """)
            delete_btn.clicked.connect(lambda _, c=client: self.delete_client(c))

            activate_btn = QPushButton("💳 Активировать абонемент")
            activate_btn.setStyleSheet("""
                QPushButton { background-color: #28a745; color: white; border-radius: 4px; padding: 4px; }
                QPushButton:hover { background-color: #218838; }
            """)
            activate_btn.clicked.connect(lambda _, c=client: self.activate_membership_dialog(c))

            actions_layout.addWidget(delete_btn)
            actions_layout.addWidget(activate_btn)
            actions_widget.setLayout(actions_layout)

            self.clients_table.setCellWidget(row, 6, actions_widget)

    def update_trainers_table(self):
        self.trainers_table.setRowCount(0)
        for trainer in self.club._trainers:
            row = self.trainers_table.rowCount()
            self.trainers_table.insertRow(row)
            info = trainer.get_info()
            self.trainers_table.setItem(row, 0, QTableWidgetItem(info['name']))
            self.trainers_table.setItem(row, 1, QTableWidgetItem(info['specialization']))
            self.trainers_table.setItem(row, 2, QTableWidgetItem(info['bio']))
            self.trainers_table.setItem(row, 3, QTableWidgetItem("Да" if info['is_available'] else "Нет"))

    def activate_membership_dialog(self, client):
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Активировать абонемент для {client.get_name()}")
        dialog.setMinimumWidth(300)

        layout = QFormLayout()

        type_label = QLabel("Тип абонемента:")
        membership_combo = QComboBox()
        membership_combo.addItems(["Месячный", "Квартальный", "Годовой"])

        layout.addRow(type_label, membership_combo)

        buttons = QHBoxLayout()
        save_btn = QPushButton("💾 Активировать")
        save_btn.clicked.connect(lambda: self.activate_membership(client, membership_combo.currentText(), dialog))
        cancel_btn = QPushButton("❌ Отмена")
        cancel_btn.clicked.connect(dialog.reject)

        buttons.addWidget(save_btn)
        buttons.addWidget(cancel_btn)
        layout.addRow(buttons)

        dialog.setLayout(layout)
        dialog.exec()

    def activate_membership(self, client, membership_type, dialog):
        prices = {
            "Месячный": 3000.0,
            "Квартальный": 8000.0,
            "Годовой": 25000.0
        }
        price = prices.get(membership_type, 3000.0)

        reply = QMessageBox.question(
            self,
            "Подтверждение",
            f"Активировать {membership_type.lower()} абонемент для {client.get_name()}?\n\n"
            f"💳 Стоимость: {price:,.0f} ₽\n"
            f"📅 Срок: {self.get_membership_duration(membership_type)}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                membership = MembershipFactory.create_membership(membership_type, price)
                membership.start(datetime.date.today())
                client.set_membership(membership)

                cursor = self.club._conn.cursor()
                cursor.execute("SELECT id FROM clients WHERE email = ?", (client.get_email(),))
                client_row = cursor.fetchone()

                if client_row:
                    client_id = client_row[0]
                    cursor.execute("DELETE FROM memberships WHERE client_id = ?", (client_id,))
                    cursor.execute(
                        "INSERT INTO memberships (client_id, type, start_date, end_date, price, is_active) VALUES (?, ?, ?, ?, ?, ?)",
                        (client_id, membership_type, membership._start_date.isoformat(),
                         membership._end_date.isoformat(), price, 1)
                    )
                    cursor.execute(
                        "INSERT INTO payments (client_id, amount, method, description, date, status) VALUES (?, ?, ?, ?, ?, ?)",
                        (client_id, price, "admin", f"Активация {membership_type.lower()} абонемента (админ)",
                         datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "completed")
                    )
                    self.club._conn.commit()

                    self.club.load_clients()
                    self.club.load_memberships()

                    QMessageBox.information(
                        self,
                        "Успех!",
                        f"✅ {membership_type} абонемент активирован для {client.get_name()}!\n"
                        f"Действует до: {membership._end_date.strftime('%d.%m.%Y')}"
                    )
                    dialog.accept()
                    self.update_clients_table()
                    self.update_stats()

                else:
                    QMessageBox.warning(self, "Ошибка", "Клиент не найден в БД!")

            except Exception as e:
                QMessageBox.warning(self, "Ошибка", f"Не удалось активировать: {str(e)}")

    def get_membership_duration(self, membership_type):
        durations = {
            "Месячный": "1 месяц",
            "Квартальный": "3 месяца",
            "Годовой": "12 месяцев"
        }
        return durations.get(membership_type, "1 месяц")

    def add_client_dialog(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("➕ Добавить клиента")
        dialog.setFixedSize(400, 300)
        layout = QFormLayout()

        name_edit = QLineEdit()
        email_edit = QLineEdit()
        phone_edit = QLineEdit()
        role_combo = QComboBox()
        role_combo.addItems(["user", "admin"])

        layout.addRow("Имя:", name_edit)
        layout.addRow("Email:", email_edit)
        layout.addRow("Телефон:", phone_edit)
        layout.addRow("Роль:", role_combo)

        buttons = QHBoxLayout()
        save_btn = QPushButton("💾 Сохранить")
        save_btn.clicked.connect(lambda: self.add_client(
            name_edit.text(), email_edit.text(), phone_edit.text(), role_combo.currentText(), dialog
        ))
        cancel_btn = QPushButton("❌ Отмена")
        cancel_btn.clicked.connect(dialog.reject)

        buttons.addWidget(save_btn)
        buttons.addWidget(cancel_btn)
        layout.addRow(buttons)

        dialog.setLayout(layout)
        dialog.exec()

    def add_client(self, name, email, phone, role, dialog):
        if not name or not email:
            QMessageBox.warning(self, "Ошибка", "Заполните обязательные поля!")
            return

        # Проверяем, существует ли уже клиент
        if any(client.get_email() == email for client in self.club._clients):
            QMessageBox.warning(self, "Ошибка", "Клиент с таким email уже существует!")
            return

        # Создаем нового клиента
        client = Client(name, email, phone, role)
        self.club._clients.append(client)

        QMessageBox.information(self, "Успех", f"Клиент {name} добавлен!")
        dialog.accept()
        self.update_stats()

    def generate_detailed_report(self):
        report = Report()

        # Генерация отчетов (убрал revenue)
        attendance_data = report.generate_attendance(self.club._schedules)

        # Красивый HTML отчет (убрал финансовую аналитику)
        report_html = f"""
        <html>
        <head>
        <style>
            body {{ font-family: Arial, sans-serif; color: #333; }}
            .header {{ 
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white; 
                padding: 20px; 
                border-radius: 10px;
                text-align: center;
            }}
            .section {{ 
                background: white; 
                margin: 15px 0; 
                padding: 20px; 
                border-radius: 8px;
                border-left: 4px solid #667eea;
            }}
            .metric {{ 
                display: inline-block; 
                background: #f8f9fa; 
                padding: 15px; 
                margin: 10px; 
                border-radius: 8px;
                min-width: 200px;
                text-align: center;
            }}
            .metric-value {{ font-size: 24px; font-weight: bold; color: #667eea; }}
            .class-item {{ 
                background: #e3f2fd; 
                padding: 10px; 
                margin: 5px 0; 
                border-radius: 5px;
            }}
        </style>
        </head>
        <body>
            <div class="header">
                <h1>🏋️‍♂️ Отчет Фитнес-Клуба</h1>
                <p>Отчет сгенерирован</p>
            </div>

            <div class="section">
                <h2>📊 Ключевые метрики</h2>
                <div class="metric">
                    <div>👥 Всего клиентов</div>
                    <div class="metric-value">{len(self.club._clients)}</div>
                </div>
                <div class="metric">
                    <div>👨‍🏫 Тренеры</div>
                    <div class="metric-value">{len(self.club._trainers)}</div>
                </div>
                <div class="metric">
                    <div>📅 Занятия</div>
                    <div class="metric-value">{len(self.club._schedules)}</div>
                </div>
            </div>

            <div class="section">
                <h2>🎯 Посещаемость занятий</h2>
                <div class="metric">
                    <div>📈 Всего записей</div>
                    <div class="metric-value">{attendance_data['total_attendance']}</div>
                </div>
                <div class="metric">
                    <div>🏆 Популярное</div>
                    <div class="metric-value">{attendance_data['most_popular_class']}</div>
                </div>

                <h3>Распределение по типам:</h3>
        """

        for class_type, count in attendance_data['class_attendance'].items():
            percentage = (count / attendance_data['total_attendance'] * 100) if attendance_data[
                                                                                    'total_attendance'] > 0 else 0
            report_html += f"""
                <div class="class-item">
                    <strong>{class_type}</strong>: {count} записей ({percentage:.1f}%)
                </div>
            """

        report_html += """
            </div>
        </body>
        </html>
        """

        self.report_text.setHtml(report_html)
        QMessageBox.information(self, "Успех", "Детальный отчет сгенерирован!")

    def add_schedule_dialog(self):
        dialog = AddScheduleDialog(self.club, self)
        if dialog.exec():
            self.update_stats()

    def add_trainer_dialog(self):
        dialog = AddTrainerDialog(self.club, self)
        if dialog.exec():
            self.update_stats()


    def delete_client(self, client):
        """Удаляет клиента из системы"""
        try:
            if client.get_role() == "admin":
                QMessageBox.warning(self, "Ошибка", "Нельзя удалить администратора!")
                return

            reply = QMessageBox.question(
                self,
                "Подтверждение удаления",
                f"Вы уверены, что хотите удалить клиента?\n\n"
                f"👤 Имя: {client.get_name()}\n"
                f"📧 Email: {client.get_email()}\n"
                f"📞 Телефон: {getattr(client, '_phone', 'Не указан')}\n\n"
                f"⚠️ Это действие нельзя отменить!",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                # Удаляем связанные записи из базы данных
                cursor = self.club._conn.cursor()

                # Находим ID клиента
                cursor.execute("SELECT id FROM clients WHERE email = ?", (client.get_email(),))
                client_row = cursor.fetchone()

                if client_row:
                    client_id = client_row[0]

                    # Удаляем связанные записи (каскадное удаление)
                    cursor.execute("DELETE FROM bookings WHERE client_id = ?", (client_id,))
                    cursor.execute("DELETE FROM memberships WHERE client_id = ?", (client_id,))
                    cursor.execute("DELETE FROM payments WHERE client_id = ?", (client_id,))

                    # Удаляем самого клиента
                    cursor.execute("DELETE FROM clients WHERE id = ?", (client_id,))

                    self.club._conn.commit()

                    # Удаляем из памяти
                    self.club._clients = [c for c in self.club._clients if c.get_email() != client.get_email()]

                    # Удаляем записи клиента из расписаний
                    for schedule in self.club._schedules:
                        schedule._bookings = [b for b in schedule._bookings if
                                              b._client.get_email() != client.get_email()]

                    QMessageBox.information(self, "Успех", f"Клиент {client.get_name()} успешно удален!")

                    # Обновляем интерфейс
                    self.update_clients_table()
                    self.update_stats()
                    self.update_bookings_table()

                else:
                    QMessageBox.warning(self, "Ошибка", "Клиент не найден в базе данных!")

        except Exception as e:
            print(f"❌ Error deleting client: {e}")
            QMessageBox.critical(self, "Ошибка", f"Не удалось удалить клиента: {str(e)}")