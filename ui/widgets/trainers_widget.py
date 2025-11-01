# ui/widgets/trainers_widget.py
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QLabel, QFrame, QPushButton, QMessageBox, QMenu, QScrollArea, QGridLayout, QSizePolicy
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QAction


# ui/widgets/trainers_widget.py
class TrainersWidget(QWidget):
    def __init__(self, club, current_client):
        super().__init__()
        self.club = club
        self.current_client = current_client
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)

        # Заголовок
        header_label = QLabel("👨‍🏫 Управление тренерами")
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

        # Информация о количестве тренеров
        self.info_label = QLabel(f"📊 Всего тренеров: {len(self.club._trainers)}")
        self.info_label.setStyleSheet("""
            QLabel {
                background-color: #e3f2fd;
                color: #1565c0;
                padding: 12px 15px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 13px;
                border: 2px solid #bbdefb;
                min-height: 20px;
            }
        """)
        layout.addWidget(self.info_label)

        # Кнопка обновления для администратора
        is_admin = self.current_client and hasattr(self.current_client, 'is_admin') and self.current_client.is_admin()
        if is_admin:
            refresh_btn = QPushButton("🔄 Обновить список тренеров")
            refresh_btn.setStyleSheet("""
                QPushButton {
                    background-color: #17a2b8;
                    color: white;
                    border: none;
                    padding: 10px 15px;
                    border-radius: 6px;
                    font-weight: bold;
                    font-size: 13px;
                    min-height: 35px;
                }
                QPushButton:hover {
                    background-color: #138496;
                }
            """)
            refresh_btn.clicked.connect(self.load_trainers)
            layout.addWidget(refresh_btn)

        # Область прокрутки для тренеров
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

        # Контейнер для карточек тренеров
        self.trainers_container = QWidget()
        self.trainers_layout = QVBoxLayout(self.trainers_container)
        self.trainers_layout.setSpacing(15)
        self.trainers_layout.setContentsMargins(10, 10, 10, 10)

        scroll_area.setWidget(self.trainers_container)
        layout.addWidget(scroll_area)

        self.load_trainers()
        self.setLayout(layout)

    def load_trainers(self):
        """Загружает тренеров и создает карточки"""
        # Очищаем контейнер
        for i in reversed(range(self.trainers_layout.count())):
            widget = self.trainers_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        # Обновляем информацию
        self.info_label.setText(f"📊 Всего тренеров: {len(self.club._trainers)}")

        # Добавляем карточки тренеров
        for trainer in self.club._trainers:
            trainer_card = self.create_trainer_card(trainer)
            self.trainers_layout.addWidget(trainer_card)

        self.trainers_layout.addStretch()

    def create_trainer_card(self, trainer):
        """Создает карточку тренера с кнопкой удаления для администратора"""
        info = trainer.get_info()

        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
                border-radius: 12px;
                padding: 0px;
            }
        """)
        card.setMinimumHeight(180)
        card.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        card.customContextMenuRequested.connect(lambda pos: self.show_context_menu(pos, trainer))

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 20, 20, 20)
        card_layout.setSpacing(15)

        # Верхняя часть: Имя, специализация
        top_layout = QHBoxLayout()
        top_layout.setSpacing(15)

        # Левая часть: Имя и специализация
        left_layout = QVBoxLayout()
        left_layout.setSpacing(8)

        name_label = QLabel(info['name'])
        name_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 16px;
                font-weight: bold;
                padding: 3px 0px;
            }
        """)
        name_label.setWordWrap(True)
        name_label.setMinimumHeight(25)
        left_layout.addWidget(name_label)

        spec_label = QLabel(f"📚 Специализация: {info['specialization']}")
        spec_label.setStyleSheet("""
            QLabel {
                color: rgba(255,255,255,0.95);
                font-size: 13px;
                font-weight: bold;
                padding: 3px 0px;
            }
        """)
        spec_label.setWordWrap(True)
        spec_label.setMinimumHeight(20)
        left_layout.addWidget(spec_label)

        # Правая часть: Статус доступности и кнопка увольнения
        right_layout = QVBoxLayout()
        right_layout.setSpacing(8)
        right_layout.setAlignment(Qt.AlignmentFlag.AlignRight)

        status_text = "✅ Доступен" if info['is_available'] else "❌ Занят"
        status_color = "rgba(40,167,69,0.9)" if info['is_available'] else "rgba(220,53,69,0.9)"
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
                min-height: 18px;
            }}
        """)
        right_layout.addWidget(status_label)

        # Кнопка увольнения для администратора
        is_admin = False
        if self.current_client:
            if hasattr(self.current_client, 'is_admin'):
                is_admin = self.current_client.is_admin()
            elif hasattr(self.current_client, '_role'):
                is_admin = getattr(self.current_client, '_role') == 'admin'
            elif hasattr(self.current_client, 'get_role'):
                is_admin = self.current_client.get_role() == 'admin'

        if is_admin:
            fire_btn = QPushButton("🗑️ Уволить")
            fire_btn.setStyleSheet("""
                QPushButton {
                    background-color: #dc3545;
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
                    background-color: #c82333;
                }
            """)
            fire_btn.clicked.connect(lambda: self.fire_trainer(trainer))
            right_layout.addWidget(fire_btn)

        top_layout.addLayout(left_layout)
        top_layout.addStretch()
        top_layout.addLayout(right_layout)

        # Биография
        bio_label = QLabel(info['bio'])
        bio_label.setStyleSheet("""
            QLabel {
                color: rgba(255,255,255,0.95);
                font-size: 12px;
                background-color: rgba(0,0,0,0.25);
                padding: 12px;
                border-radius: 8px;
                line-height: 1.4;
            }
        """)
        bio_label.setWordWrap(True)
        bio_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        bio_label.setMinimumHeight(60)
        bio_label.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.MinimumExpanding
        )

        # Собираем карточку
        card_layout.addLayout(top_layout)
        card_layout.addWidget(bio_label)

        return card

    # ... остальные методы без изменений ...

    def show_context_menu(self, position, trainer):
        """Показывает контекстное меню для администратора"""
        is_admin = self.current_client and hasattr(self.current_client, 'is_admin') and self.current_client.is_admin()
        if not is_admin:
            return

        context_menu = QMenu(self)
        fire_action = QAction("❌ Уволить тренера", self)
        fire_action.triggered.connect(lambda: self.fire_trainer(trainer))
        context_menu.addAction(fire_action)
        context_menu.exec(self.mapToGlobal(position))

    def fire_trainer(self, trainer):
        """Увольняет тренера (только для администратора)"""
        is_admin = self.current_client and hasattr(self.current_client, 'is_admin') and self.current_client.is_admin()
        if not is_admin:
            return

        reply = QMessageBox.question(
            self,
            "Увольнение тренера",
            f"Вы уверены, что хотите уволить тренера {trainer.get_name()}?\n\n"
            f"📚 Специализация: {trainer.get_specialization()}\n"
            f"📝 Биография: {trainer._bio}\n\n"
            f"⚠️ Это действие также удалит все связанные расписания занятий!",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            try:
                # Удаляем тренера из базы данных
                cursor = self.club._conn.cursor()
                cursor.execute("DELETE FROM trainers WHERE name = ? AND specialization = ?",
                               (trainer.get_name(), trainer.get_specialization()))

                # Удаляем связанные расписания
                cursor.execute(
                    "DELETE FROM schedules WHERE trainer_id IN (SELECT id FROM trainers WHERE name = ? AND specialization = ?)",
                    (trainer.get_name(), trainer.get_specialization()))

                self.club._conn.commit()

                # Удаляем тренера из памяти
                self.club._trainers = [t for t in self.club._trainers if t != trainer]

                # Удаляем связанные расписания из памяти
                self.club._schedules = [
                    schedule for schedule in self.club._schedules
                    if schedule._trainer != trainer
                ]

                QMessageBox.information(self, "Успех", f"Тренер {trainer.get_name()} уволен!")
                self.load_trainers()

            except Exception as e:
                print(f"❌ Error firing trainer: {e}")
                QMessageBox.critical(self, "Ошибка", f"Не удалось уволить тренера: {str(e)}")