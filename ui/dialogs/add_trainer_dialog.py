# ui/dialogs/add_trainer_dialog.py
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
                             QLineEdit, QTextEdit, QPushButton, QMessageBox)
from PyQt6.QtCore import Qt
from models.trainer import Trainer


class AddTrainerDialog(QDialog):
    def __init__(self, club, parent=None):
        super().__init__(parent)
        self.club = club
        self.setWindowTitle("➕ Добавить тренера")
        self.setFixedSize(500, 400)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # Форма
        form_layout = QFormLayout()
        form_layout.setSpacing(10)
        form_layout.setVerticalSpacing(12)
        form_layout.setHorizontalSpacing(15)

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Введите полное имя тренера")
        self.name_edit.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #dee2e6;
                border-radius: 6px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border-color: #007bff;
            }
        """)

        self.specialization_edit = QLineEdit()
        self.specialization_edit.setPlaceholderText("Например: Йога, Силовые тренировки, Пилатес")
        self.specialization_edit.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #dee2e6;
                border-radius: 6px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border-color: #007bff;
            }
        """)

        self.bio_edit = QTextEdit()
        self.bio_edit.setPlaceholderText("Опыт работы, образование, достижения...")
        self.bio_edit.setMaximumHeight(120)
        self.bio_edit.setStyleSheet("""
            QTextEdit {
                padding: 8px;
                border: 2px solid #dee2e6;
                border-radius: 6px;
                font-size: 14px;
            }
            QTextEdit:focus {
                border-color: #007bff;
            }
        """)

        form_layout.addRow("👨‍🏫 Имя тренера:", self.name_edit)
        form_layout.addRow("📚 Специализация:", self.specialization_edit)
        form_layout.addRow("📝 Биография:", self.bio_edit)

        layout.addLayout(form_layout)
        layout.addSpacing(10)

        # Кнопки
        buttons_layout = QHBoxLayout()

        cancel_btn = QPushButton("❌ Отмена")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                border: none;
                padding: 10px 15px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        cancel_btn.clicked.connect(self.reject)

        add_btn = QPushButton("✅ Добавить тренера")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                padding: 10px 15px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        add_btn.clicked.connect(self.add_trainer)

        buttons_layout.addWidget(cancel_btn)
        buttons_layout.addStretch()
        buttons_layout.addWidget(add_btn)

        layout.addLayout(buttons_layout)
        self.setLayout(layout)

    def add_trainer(self):
        """Добавляет тренера в систему"""
        try:
            name = self.name_edit.text().strip()
            specialization = self.specialization_edit.text().strip()
            bio = self.bio_edit.toPlainText().strip()

            if not name or not specialization:
                QMessageBox.warning(self, "Ошибка",
                                    "Заполните обязательные поля: имя и специализация!")
                return

            # ИСПРАВЛЕНИЕ: Создаем тренера с правильным количеством аргументов
            trainer = Trainer(name, specialization, bio)
            # Убрали лишний аргумент 0.0

            # Добавляем тренера в клуб
            if self.club.add_trainer(trainer):
                QMessageBox.information(self, "Успех",
                                        f"Тренер {name} успешно добавлен!\n"
                                        f"Специализация: {specialization}")
                self.accept()
            else:
                QMessageBox.warning(self, "Ошибка",
                                    "Не удалось добавить тренера!\n"
                                    "Возможно, тренер с таким именем уже существует.")

        except Exception as e:
            print(f"❌ Error adding trainer: {e}")
            QMessageBox.critical(self, "Ошибка",
                                 f"Произошла ошибка при добавлении тренера:\n{str(e)}")