# ui/widgets/profile_widget.py
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QFormLayout, QLabel, QGroupBox, QFrame
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap, QPainter
import datetime


class ClientProfileWidget(QWidget):
    def __init__(self, client, club):
        super().__init__()
        self.client = client
        self.club = club
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(15, 15, 15, 15)

        # Заголовок профиля
        profile_header = QLabel("👤 Профиль клиента")
        profile_header.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        profile_header.setStyleSheet("""
            QLabel {
                color: #2c3e50;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
                padding: 15px;
                border-radius: 10px;
                color: white;
                text-align: center;
            }
        """)
        profile_header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        profile_header.setMinimumHeight(50)
        layout.addWidget(profile_header)

        # Карточка профиля
        profile_card = QGroupBox()
        profile_card.setStyleSheet("""
            QGroupBox {
                background-color: white;
                border: 2px solid #e9ecef;
                border-radius: 10px;
                padding: 15px;
                margin-top: 10px;
                font-weight: bold;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 8px 0 8px;
                color: #495057;
                font-weight: bold;
                font-size: 13px;
            }
        """)
        profile_layout = QFormLayout()
        profile_layout.setSpacing(12)
        profile_layout.setVerticalSpacing(10)
        profile_layout.setHorizontalSpacing(15)

        if self.client:
            # Стили для данных профиля
            data_style = """
                QLabel {
                    font-size: 13px;
                    font-weight: bold;
                    padding: 10px 12px;
                    background-color: #f8f9fa;
                    border: 1px solid #dee2e6;
                    border-radius: 8px;
                    color: #495057;
                    min-height: 20px;
                }
            """

            self.name_label = QLabel(self.client.get_name())
            self.email_label = QLabel(self.client.get_email())

            # Статус абонемента с иконкой
            membership_status = "Активен ✅" if self.client.has_active_membership() else "Не активен ❌"
            membership_color = "#28a745" if self.client.has_active_membership() else "#dc3545"
            self.membership_label = QLabel(membership_status)

            self.name_label.setStyleSheet(data_style)
            self.email_label.setStyleSheet(data_style)
            self.membership_label.setStyleSheet(f"""
                QLabel {{
                    font-size: 13px;
                    font-weight: bold;
                    padding: 10px 12px;
                    background-color: {membership_color};
                    color: white;
                    border-radius: 8px;
                    min-height: 20px;
                    text-align: center;
                }}
            """)

            for label in [self.name_label, self.email_label, self.membership_label]:
                label.setWordWrap(True)
                label.setMinimumHeight(35)
                label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        else:
            # Стили для неавторизованного пользователя
            unauthorized_style = """
                QLabel {
                    font-size: 13px;
                    font-weight: bold;
                    padding: 10px 12px;
                    background-color: #6c757d;
                    color: white;
                    border-radius: 8px;
                    min-height: 20px;
                    text-align: center;
                }
            """

            self.name_label = QLabel("Не авторизован")
            self.email_label = QLabel("—")
            self.membership_label = QLabel("Не активен")

            for label in [self.name_label, self.email_label, self.membership_label]:
                label.setStyleSheet(unauthorized_style)
                label.setWordWrap(True)
                label.setMinimumHeight(35)
                label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Метки
        label_style = """
            QLabel {
                font-size: 13px;
                font-weight: bold;
                color: #2c3e50;
                padding: 5px 0;
                min-width: 80px;
            }
        """

        name_desc = QLabel("Имя:")
        email_desc = QLabel("Email:")
        membership_desc = QLabel("Абонемент:")

        for label in [name_desc, email_desc, membership_desc]:
            label.setStyleSheet(label_style)
            label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            label.setMinimumHeight(30)

        profile_layout.addRow(name_desc, self.name_label)
        profile_layout.addRow(email_desc, self.email_label)
        profile_layout.addRow(membership_desc, self.membership_label)

        profile_card.setLayout(profile_layout)
        layout.addWidget(profile_card)

        # Статистика
        stats_card = QGroupBox("📊 Статистика посещений")
        stats_card.setStyleSheet("""
            QGroupBox {
                background-color: white;
                border: 2px solid #e9ecef;
                border-radius: 10px;
                padding: 15px;
                margin-top: 10px;
                font-weight: bold;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 8px 0 8px;
                color: #495057;
                font-weight: bold;
                font-size: 13px;
            }
        """)
        stats_layout = QVBoxLayout()
        stats_layout.setSpacing(10)

        if self.client:
            total_bookings = len(self.client._bookings)
            recent_bookings = len(self.client.get_recent_bookings())

            # Стили для статистики
            stats_style_good = """
                QLabel {
                    font-size: 13px;
                    font-weight: bold;
                    padding: 12px 15px;
                    background-color: #d4edda;
                    border: 2px solid #c3e6cb;
                    border-radius: 8px;
                    color: #155724;
                    min-height: 25px;
                }
            """

            stats_style_warning = """
                QLabel {
                    font-size: 13px;
                    font-weight: bold;
                    padding: 12px 15px;
                    background-color: #fff3cd;
                    border: 2px solid #ffeaa7;
                    border-radius: 8px;
                    color: #856404;
                    min-height: 25px;
                }
            """

            stats_style_neutral = """
                QLabel {
                    font-size: 13px;
                    font-weight: bold;
                    padding: 12px 15px;
                    background-color: #e2e3e5;
                    border: 2px solid #d6d8db;
                    border-radius: 8px;
                    color: #383d41;
                    min-height: 25px;
                }
            """

            self.total_bookings_label = QLabel(f"🎯 Всего записей: {total_bookings}")
            self.active_bookings_label = QLabel(f"✅ Активных записей: {recent_bookings}")

            # Динамическое оформление
            if total_bookings == 0:
                self.total_bookings_label.setStyleSheet(stats_style_neutral)
            elif total_bookings <= 3:
                self.total_bookings_label.setStyleSheet(stats_style_warning)
            else:
                self.total_bookings_label.setStyleSheet(stats_style_good)

            if recent_bookings == 0:
                self.active_bookings_label.setStyleSheet(stats_style_neutral)
            else:
                self.active_bookings_label.setStyleSheet(stats_style_good)

        else:
            self.total_bookings_label = QLabel("🎯 Всего записей: 0")
            self.active_bookings_label = QLabel("✅ Активных записей: 0")

            unauthorized_stats_style = """
                QLabel {
                    font-size: 13px;
                    font-weight: bold;
                    padding: 12px 15px;
                    background-color: #f8d7da;
                    border: 2px solid #f5c6cb;
                    border-radius: 8px;
                    color: #721c24;
                    min-height: 25px;
                }
            """
            self.total_bookings_label.setStyleSheet(unauthorized_stats_style)
            self.active_bookings_label.setStyleSheet(unauthorized_stats_style)

        for label in [self.total_bookings_label, self.active_bookings_label]:
            label.setWordWrap(True)
            label.setMinimumHeight(40)
            label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)

        stats_layout.addWidget(self.total_bookings_label)
        stats_layout.addWidget(self.active_bookings_label)
        stats_card.setLayout(stats_layout)
        layout.addWidget(stats_card)

        layout.addStretch()
        self.setLayout(layout)

    def update_stats(self):
        """Обновляет статистику без пересоздания виджета"""
        if self.client:
            total_bookings = len(self.client._bookings)
            recent_bookings = len(self.client.get_recent_bookings())

            self.total_bookings_label.setText(f"🎯 Всего записей: {total_bookings}")
            self.active_bookings_label.setText(f"✅ Активных записей: {recent_bookings}")

            # Обновляем стили
            stats_style_good = """
                QLabel {
                    font-size: 13px;
                    font-weight: bold;
                    padding: 12px 15px;
                    background-color: #d4edda;
                    border: 2px solid #c3e6cb;
                    border-radius: 8px;
                    color: #155724;
                    min-height: 25px;
                }
            """

            stats_style_warning = """
                QLabel {
                    font-size: 13px;
                    font-weight: bold;
                    padding: 12px 15px;
                    background-color: #fff3cd;
                    border: 2px solid #ffeaa7;
                    border-radius: 8px;
                    color: #856404;
                    min-height: 25px;
                }
            """

            stats_style_neutral = """
                QLabel {
                    font-size: 13px;
                    font-weight: bold;
                    padding: 12px 15px;
                    background-color: #e2e3e5;
                    border: 2px solid #d6d8db;
                    border-radius: 8px;
                    color: #383d41;
                    min-height: 25px;
                }
            """

            if total_bookings == 0:
                self.total_bookings_label.setStyleSheet(stats_style_neutral)
            elif total_bookings <= 3:
                self.total_bookings_label.setStyleSheet(stats_style_warning)
            else:
                self.total_bookings_label.setStyleSheet(stats_style_good)

            if recent_bookings == 0:
                self.active_bookings_label.setStyleSheet(stats_style_neutral)
            else:
                self.active_bookings_label.setStyleSheet(stats_style_good)

            self.total_bookings_label.setWordWrap(True)
            self.active_bookings_label.setWordWrap(True)