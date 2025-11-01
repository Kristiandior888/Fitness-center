# ui/login_dialog.py
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit,
    QPushButton, QLabel, QCheckBox, QMessageBox, QFrame, QStackedWidget
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont


class ModernLoginDialog(QDialog):
    login_success = pyqtSignal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🔐 Вход в Фитнес-Клуб")
        self.setFixedSize(800, 600)  # Уменьшил размер окна
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #667eea, stop:1 #764ba2);
                border-radius: 15px;
            }
        """)
        self.init_ui()

    def init_ui(self):
        # Основной layout
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)

        # ЗАГОЛОВОК ПРИЛОЖЕНИЯ
        title_label = QLabel("🏋️‍♂️ Фитнес-Клуб Премиум")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        title_label.setStyleSheet("color: white; margin-bottom: 20px; padding: 10px;")
        layout.addWidget(title_label)

        # СОЗДАЕМ STACKED WIDGET
        self.stacked_widget = QStackedWidget()

        # Создаем страницы
        self.user_page = self.create_user_page()
        self.admin_page = self.create_admin_page()

        self.stacked_widget.addWidget(self.user_page)
        self.stacked_widget.addWidget(self.admin_page)

        layout.addWidget(self.stacked_widget)

        self.setLayout(layout)

        # Устанавливаем начальную страницу
        self.set_user_mode("login")

    def create_user_page(self):
        """Страница для пользователей (вход/регистрация)"""
        page = QFrame()
        page.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 0.95);
                border-radius: 15px;
                padding: 25px;
            }
        """)
        layout = QVBoxLayout(page)
        layout.setSpacing(20)

        # Переключатель режима
        mode_frame = QFrame()
        mode_layout = QHBoxLayout(mode_frame)
        mode_layout.setSpacing(10)
        mode_layout.setContentsMargins(0, 0, 0, 0)

        self.login_btn = QPushButton("👤 Вход пользователя")
        self.register_btn = QPushButton("📝 Регистрация")
        self.admin_mode_btn = QPushButton("⚙️ Вход администратора")

        # Стили для кнопок
        button_style = """
            QPushButton {
                border: none;
                background-color: #f8f9fa;
                border-radius: 8px;
                font-weight: bold;
                color: #6c757d;
                font-size: 12px;
                padding: 10px 15px;
                min-width: 140px;
            }
            QPushButton:checked {
                background-color: #007bff;
                color: white;
            }
            QPushButton:hover:!checked {
                background-color: #e9ecef;
            }
            QPushButton:checked:hover {
                background-color: #0056b3;
            }
        """
        for btn in [self.login_btn, self.register_btn, self.admin_mode_btn]:
            btn.setCheckable(True)
            btn.setFixedHeight(45)
            btn.setStyleSheet(button_style)
            mode_layout.addWidget(btn)

        self.login_btn.setChecked(True)
        self.login_btn.clicked.connect(lambda: self.set_user_mode("login"))
        self.register_btn.clicked.connect(lambda: self.set_user_mode("register"))
        self.admin_mode_btn.clicked.connect(self.switch_to_admin_page)

        layout.addWidget(mode_frame)
        layout.addSpacing(10)

        # Форма пользователя
        self.user_form = QFormLayout()
        self.user_form.setSpacing(15)
        self.user_form.setVerticalSpacing(12)
        self.user_form.setHorizontalSpacing(15)
        self.user_form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        # Уменьшенные стили для полей ввода
        input_style = """
            QLineEdit {
                padding: 8px;
                border: 2px solid #e9ecef;
                border-radius: 8px;
                font-size: 13px;
                background-color: white;
                min-width: 200px;
            }
            QLineEdit:focus {
                border-color: #007bff;
                background-color: #f8f9ff;
            }
        """

        # Улучшенные стили для лейблов
        label_style = """
            QLabel {
                font-size: 13px;
                font-weight: bold;
                color: #495057;
                padding: 5px 0;
                min-width: 150px;
                max-width: 150px;
                text-align: left;
            }
        """

        # Поля формы (уменьшены в 3 раза)
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Введите ваше полное имя")
        self.name_edit.setFixedHeight(35)
        self.name_edit.setStyleSheet(input_style)

        self.email_edit = QLineEdit()
        self.email_edit.setPlaceholderText("example@email.com")
        self.email_edit.setFixedHeight(35)
        self.email_edit.setStyleSheet(input_style)

        self.phone_edit = QLineEdit()
        self.phone_edit.setPlaceholderText("+7 (XXX) XXX-XX-XX")
        self.phone_edit.setFixedHeight(35)
        self.phone_edit.setStyleSheet(input_style)

        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText("Введите пароль (минимум 6 символов)")
        self.password_edit.setFixedHeight(35)
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setStyleSheet(input_style)

        # Метки с фиксированной шириной для полного отображения текста
        name_label = QLabel("Имя:")
        email_label = QLabel("Email:")
        phone_label = QLabel("Телефон:")
        password_label = QLabel("Пароль:")

        for label in [name_label, email_label, phone_label, password_label]:
            label.setStyleSheet(label_style)
            label.setWordWrap(True)
            label.setFixedWidth(120)  # Фиксированная ширина для ровного отображения

        self.user_form.addRow(name_label, self.name_edit)
        self.user_form.addRow(email_label, self.email_edit)
        self.user_form.addRow(phone_label, self.phone_edit)
        self.user_form.addRow(password_label, self.password_edit)

        layout.addLayout(self.user_form)
        layout.addSpacing(15)

        # Кнопка действия
        self.user_action_btn = QPushButton("Войти в систему")
        self.user_action_btn.setFixedHeight(45)
        self.user_action_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
                padding: 12px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        self.user_action_btn.clicked.connect(self.authenticate_user)
        layout.addWidget(self.user_action_btn)

        layout.addStretch()
        return page

    def create_admin_page(self):
        """Страница для администратора"""
        page = QFrame()
        page.setStyleSheet("""
            QFrame {
                background-color: rgba(255, 255, 255, 0.95);
                border-radius: 15px;
                padding: 25px;
            }
        """)
        layout = QVBoxLayout(page)
        layout.setSpacing(20)

        # Заголовок для админа
        admin_title = QLabel("🔐 Вход для администратора")
        admin_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        admin_title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        admin_title.setStyleSheet("color: #dc3545; margin-bottom: 15px; padding: 8px;")
        layout.addWidget(admin_title)

        # Форма админа
        admin_form = QFormLayout()
        admin_form.setSpacing(15)
        admin_form.setVerticalSpacing(12)
        admin_form.setHorizontalSpacing(15)

        admin_password_label = QLabel("Пароль администратора:")
        admin_password_label.setStyleSheet("""
            QLabel {
                font-size: 13px;
                font-weight: bold;
                color: #495057;
                padding: 5px 0;
                min-width: 150px;
            }
        """)

        self.admin_password_edit = QLineEdit()
        self.admin_password_edit.setPlaceholderText("Введите секретный пароль")
        self.admin_password_edit.setFixedHeight(35)
        self.admin_password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.admin_password_edit.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #e9ecef;
                border-radius: 8px;
                font-size: 13px;
                background-color: white;
            }
            QLineEdit:focus {
                border-color: #dc3545;
                background-color: #fff5f5;
            }
        """)

        admin_form.addRow(admin_password_label, self.admin_password_edit)
        layout.addLayout(admin_form)

        # Кнопки администратора
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)

        self.admin_login_btn = QPushButton("🚪 Войти как администратор")
        self.admin_login_btn.setFixedHeight(45)
        self.admin_login_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
                padding: 12px;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
        """)
        self.admin_login_btn.clicked.connect(self.authenticate_admin)

        self.back_to_user_btn = QPushButton("← Назад к пользователю")
        self.back_to_user_btn.setFixedHeight(45)
        self.back_to_user_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: bold;
                font-size: 12px;
                padding: 12px;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        self.back_to_user_btn.clicked.connect(self.switch_to_user_page)

        button_layout.addWidget(self.back_to_user_btn)
        button_layout.addWidget(self.admin_login_btn)
        layout.addLayout(button_layout)

        layout.addStretch()
        return page

    # Остальные методы без изменений...
    def set_user_mode(self, mode):
        """Устанавливает режим пользователя (вход/регистрация)"""
        self.login_btn.setChecked(mode == "login")
        self.register_btn.setChecked(mode == "register")
        self.admin_mode_btn.setChecked(False)

        if mode == "login":
            self.user_action_btn.setText("Войти в систему")
            # Скрываем поля имени и телефона
            self.user_form.setRowVisible(0, False)  # Имя
            self.user_form.setRowVisible(2, False)  # Телефон
            self.password_edit.setPlaceholderText("Введите ваш пароль")
        else:
            self.user_action_btn.setText("Зарегистрироваться")
            # Показываем все поля
            self.user_form.setRowVisible(0, True)  # Имя
            self.user_form.setRowVisible(2, True)  # Телефон
            self.password_edit.setPlaceholderText("Придумайте пароль (минимум 6 символов)")

    def switch_to_admin_page(self):
        """Переключается на страницу администратора"""
        self.stacked_widget.setCurrentWidget(self.admin_page)
        self.admin_password_edit.setFocus()
        # Сбрасываем выбор кнопок пользователя
        self.login_btn.setChecked(False)
        self.register_btn.setChecked(False)
        self.admin_mode_btn.setChecked(True)

    def switch_to_user_page(self):
        """Возвращается на страницу пользователя"""
        self.stacked_widget.setCurrentWidget(self.user_page)
        self.set_user_mode("login")  # По умолчанию режим входа
        self.email_edit.setFocus()

    def validate_email(self, email):
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    def validate_phone(self, phone):
        import re
        pattern = r'^\+7 \(\d{3}\) \d{3}-\d{2}-\d{2}$'
        return re.match(pattern, phone) is not None

    def authenticate_user(self):
        """Аутентификация пользователя (вход или регистрация)"""
        email = self.email_edit.text().strip()
        password = self.password_edit.text().strip()

        if not email or not password:
            QMessageBox.warning(self, "Ошибка", "Заполните все обязательные поля!")
            return

        if not self.validate_email(email):
            QMessageBox.warning(self, "Ошибка", "Введите корректный email адрес!")
            return

        if self.register_btn.isChecked():
            # РЕГИСТРАЦИЯ ПОЛЬЗОВАТЕЛЯ
            name = self.name_edit.text().strip()
            phone = self.phone_edit.text().strip()

            if not name:
                QMessageBox.warning(self, "Ошибка", "Введите ваше имя!")
                return

            if not self.validate_phone(phone):
                QMessageBox.warning(self, "Ошибка",
                                    "Введите телефон в формате: +7 (XXX) XXX-XX-XX")
                return

            if len(password) < 6:
                QMessageBox.warning(self, "Ошибка",
                                    "Пароль должен содержать минимум 6 символов!")
                return

            # Проверяем, существует ли уже пользователь
            from models.fitness_club import FitnessClub
            club = self.parent().club if hasattr(self.parent(), 'club') else FitnessClub()
            if club.find_client_by_email(email):
                QMessageBox.warning(self, "Ошибка",
                                    "Пользователь с таким email уже существует!")
                return

            # Создаем нового клиента (только пользователь)
            from models.client import Client
            client = Client(name, email, phone, "user")
            client.set_password(password)

            self.login_success.emit(client)
            self.accept()

        else:
            # ВХОД ПОЛЬЗОВАТЕЛЯ
            from models.fitness_club import FitnessClub
            club = self.parent().club if hasattr(self.parent(), 'club') else FitnessClub()
            client = club.find_client_by_email(email)

            if client and client.check_password(password):
                self.login_success.emit(client)
                self.accept()
            else:
                QMessageBox.warning(self, "Ошибка",
                                    "Неверный email или пароль!\n\n"
                                    "Проверьте правильность введенных данных.")

    def authenticate_admin(self):
        """Аутентификация администратора"""
        admin_password = self.admin_password_edit.text().strip()

        if not admin_password:
            QMessageBox.warning(self, "Ошибка", "Введите пароль администратора!")
            return

        # Ищем администратора в базе данных
        from models.fitness_club import FitnessClub
        club = self.parent().club if hasattr(self.parent(), 'club') else FitnessClub()

        # Ищем администратора по email и паролю
        admin_client = None
        for client in club._clients:
            if client.get_role() == "admin" and client.check_password(admin_password):
                admin_client = client
                break

        if admin_client:
            self.login_success.emit(admin_client)
            self.accept()
        else:
            QMessageBox.warning(self, "Ошибка",
                                "Неверный пароль администратора!\n\n"
                                "Обратитесь к главному администратору.")