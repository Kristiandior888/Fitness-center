# ui/dialogs/add_schedule_dialog.py
from PyQt6.QtWidgets import (
    QDialog, QFormLayout, QLineEdit, QPushButton, QComboBox,
    QDateTimeEdit, QSpinBox, QMessageBox
)
from PyQt6.QtCore import QDateTime
from models.schedule import ClassSchedule


class AddScheduleDialog(QDialog):
    def __init__(self, club, parent=None):
        super().__init__(parent)
        self.club = club
        self.setWindowTitle("Добавить занятие")
        self.setFixedSize(400, 300)

        layout = QFormLayout()

        self.type_edit = QLineEdit()
        self.time_edit = QDateTimeEdit(QDateTime.currentDateTime().addDays(1))
        self.time_edit.setCalendarPopup(True)

        self.trainer_combo = QComboBox()
        for trainer in self.club._trainers:
            self.trainer_combo.addItem(trainer.get_name())

        self.duration_spin = QSpinBox()
        self.duration_spin.setRange(30, 180)
        self.duration_spin.setValue(60)
        self.duration_spin.setSuffix(" минут")

        self.max_participants = QSpinBox()
        self.max_participants.setRange(1, 50)
        self.max_participants.setValue(10)

        layout.addRow("Тип занятия:", self.type_edit)
        layout.addRow("Время:", self.time_edit)
        layout.addRow("Тренер:", self.trainer_combo)
        layout.addRow("Продолжительность:", self.duration_spin)
        layout.addRow("Макс. участников:", self.max_participants)

        add_btn = QPushButton("Добавить")
        add_btn.clicked.connect(self.add_schedule)
        layout.addRow(add_btn)

        self.setLayout(layout)

    def add_schedule(self):
        if not self.type_edit.text().strip():
            QMessageBox.warning(self, "Ошибка", "Введите тип занятия!")
            return

        if self.trainer_combo.currentIndex() == -1:
            QMessageBox.warning(self, "Ошибка", "Выберите тренера!")
            return

        schedule = ClassSchedule(
            self.time_edit.dateTime(),
            self.type_edit.text(),
            self.club._trainers[self.trainer_combo.currentIndex()],
            self.duration_spin.value(),
            self.max_participants.value()
        )
        self.club.add_schedule(schedule)
        QMessageBox.information(self, "Успех", "Занятие добавлено!")
        self.accept()