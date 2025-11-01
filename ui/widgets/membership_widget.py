# ui/widgets/membership_widget.py
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QGroupBox, QLabel, QMessageBox
)
from PyQt6.QtCore import Qt
import datetime
from models.membership import MembershipFactory


class MembershipWidget(QWidget):
    def __init__(self, club, current_client, profile_callback, parent=None):
        super().__init__(parent)
        self.club = club
        self.current_client = current_client
        self.profile_callback = profile_callback
        self.main_window = None  # ДОБАВЛЕНО: инициализация атрибута
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(15, 15, 15, 15)

        # Текущий статус абонемента
        status_group = QGroupBox("💳 Текущий абонемент")
        status_layout = QVBoxLayout()

        self.status_label = QLabel("Статус: Не активен")
        self.status_label.setStyleSheet("""
            QLabel {
                font-size: 14px;
                font-weight: bold;
                padding: 10px;
                background-color: #f8d7da;
                border: 2px solid #f5c6cb;
                border-radius: 8px;
                color: #721c24;
            }
        """)

        self.details_label = QLabel("У вас нет активного абонемента")
        self.details_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                padding: 8px;
                background-color: #e2e3e5;
                border-radius: 6px;
                color: #383d41;
            }
        """)

        status_layout.addWidget(self.status_label)
        status_layout.addWidget(self.details_label)
        status_group.setLayout(status_layout)

        ### ИЗМЕНЕНИЕ: Убрал весь блок покупки абонемента (purchase_group), так как теперь это делает админ

        layout.addWidget(status_group)
        layout.addStretch()

        self.setLayout(layout)
        self.update_display()

    def update_display(self):
        """Обновляет отображение статуса абонемента"""
        if self.current_client and self.current_client.has_active_membership():
            membership = self.current_client._membership
            info = membership.get_info()

            # Обновляем статус
            self.status_label.setText(f"✅ Статус: Активен ({info['type']})")
            self.status_label.setStyleSheet("""
                QLabel {
                    font-size: 14px;
                    font-weight: bold;
                    padding: 10px;
                    background-color: #d4edda;
                    border: 2px solid #c3e6cb;
                    border-radius: 8px;
                    color: #155724;
                }
            """)

            # Обновляем детали
            end_date = info['end_date'].strftime('%d.%m.%Y') if info['end_date'] else "Не указана"
            details_text = (
                f"📅 Действует до: {end_date}\n"
                f"💳 Стоимость: {info['price']} ₽\n"
                f"🎯 Тип: {info['type']} абонемент"
            )
            self.details_label.setText(details_text)
            self.details_label.setStyleSheet("""
                QLabel {
                    font-size: 12px;
                    padding: 10px;
                    background-color: #d1ecf1;
                    border-radius: 6px;
                    color: #0c5460;
                    line-height: 1.4;
                }
            """)
        else:
            self.status_label.setText("❌ Статус: Не активен")
            self.status_label.setStyleSheet("""
                QLabel {
                    font-size: 14px;
                    font-weight: bold;
                    padding: 10px;
                    background-color: #f8d7da;
                    border: 2px solid #f5c6cb;
                    border-radius: 8px;
                    color: #721c24;
                }
            """)
            self.details_label.setText("Для записи на занятия необходим активный абонемент. Обратитесь к администратору.")
            self.details_label.setStyleSheet("""
                QLabel {
                    font-size: 12px;
                    padding: 10px;
                    background-color: #e2e3e5;
                    border-radius: 6px;
                    color: #383d41;
                }
            """)

    # ... (убрал метод purchase_membership и get_membership_duration, так как они больше не нужны)