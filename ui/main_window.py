# ui/main_window.py
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QSplitter, QMessageBox, QDialog, QLabel, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap, QPalette, QColor
from models.fitness_club import FitnessClub
from models.client import Client
from ui.login_dialog import ModernLoginDialog
from ui.widgets.profile_widget import ClientProfileWidget
from ui.widgets.schedule_widget import ScheduleWidget
from ui.widgets.membership_widget import MembershipWidget
from ui.widgets.admin_dashboard import AdminDashboard
from ui.widgets.trainers_widget import TrainersWidget


# ui/main_window.py
class ModernFitnessApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.club = FitnessClub()
        self.current_client = None

        self.setWindowTitle("Фитнес-Клуб Премиум - Система управления")
        self.setGeometry(100, 100, 1400, 900)
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #f8f9fa, stop:1 #e9ecef);
            }
        """)

        # Инициализируем тестовые данные только если база пустая
        self.club.initialize_sample_data()

        # Инициализируем UI
        self.init_ui()

    def init_ui(self):
        """Инициализация пользовательского интерфейса"""
        # Создаем основной интерфейс
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #dee2e6;
                background: white;
                border-radius: 10px;
            }
            QTabBar::tab {
                background: #f8f9fa;
                padding: 12px 20px;
                margin-right: 2px;
                font-weight: bold;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }
            QTabBar::tab:selected {
                background: white;
                border: 1px solid #dee2e6;
                border-bottom: none;
            }
        """)

        self.setCentralWidget(self.tabs)
        self.setup_update_connections()
        self.show_login_dialog()

    def setup_update_connections(self):
        """Настраивает связи для обновления данных между виджетами"""
        # Связываем виджеты для обновления данных
        if hasattr(self, 'schedule_widget') and hasattr(self.schedule_widget, 'booking_updated'):
            self.schedule_widget.booking_updated.connect(self.on_booking_updated)

    def show_login_dialog(self):
        dialog = ModernLoginDialog(self)
        dialog.login_success.connect(self.handle_login_success)
        dialog.exec()

    def handle_login_success(self, client):
        self.current_client = client

        # Добавляем клиента в клуб если его там нет
        if not self.club.find_client_by_email(client.get_email()):
            self.club.add_client(client)

        # Настраиваем интерфейс в зависимости от роли
        self.setup_interface_by_role()

        self.update_profile()
        self.update_all_widgets()

        # Показываем приветственное сообщение
        role_text = "Администратор" if client.is_admin() else "Клиент"
        QMessageBox.information(self, "Добро пожаловать!",
                                f"{role_text} {client.get_name()}!\n"
                                f"Email: {client.get_email()}")

    def setup_interface_by_role(self):
        # Очищаем все вкладки
        self.tabs.clear()

        # СОЗДАЕМ ВИДЖЕТЫ ЗДЕСЬ, после логина
        self.init_widgets()

        # Добавляем главную вкладку для всех
        self.main_widget = QWidget()
        self.setup_main_page()
        self.tabs.addTab(self.main_widget, "🏠 Главная")

        if self.current_client and self.current_client.is_admin():
            # Для администратора добавляем админ-панель
            self.admin_widget = AdminDashboard(self.club)
            self.tabs.addTab(self.admin_widget, "⚙️ Администрирование")

            # ОБНОВЛЯЕМ данные при открытии админ-панели
            self.tabs.currentChanged.connect(self.on_tab_changed)

    def init_widgets(self):
        """Инициализация всех виджетов ПОСЛЕ логина"""
        # Создаем виджеты с актуальным current_client
        self.schedule_widget = ScheduleWidget(self.club, self.current_client, self.update_profile)
        self.membership_widget = MembershipWidget(self.club, self.current_client, self.update_profile, parent=self)
        self.membership_widget.main_window = self
        self.trainers_widget = TrainersWidget(self.club, self.current_client)  # Передаем актуального клиента

    def on_booking_updated(self):
        """Обрабатывает обновление записей с защитой от ошибок"""
        try:
            # Обновляем админ-панель если она открыта
            if hasattr(self, 'admin_widget'):
                try:
                    self.admin_widget.update_stats()
                    self.admin_widget.update_bookings_table()
                except Exception as e:
                    print(f"❌ Error updating admin widget: {e}")

            # Обновляем профиль пользователя
            try:
                self.update_profile()
            except Exception as e:
                print(f"❌ Error updating profile: {e}")

        except Exception as e:
            print(f"❌ Critical error in on_booking_updated: {e}")

    def update_profile(self):
        """Обновляет боковую панель профиля"""
        if hasattr(self, 'sidebar'):
            old_width = self.sidebar.maximumWidth()
            self.sidebar.deleteLater()

        self.sidebar = ClientProfileWidget(self.current_client, self.club)
        self.sidebar.setMaximumWidth(old_width if hasattr(self, 'sidebar') else 300)

        # Перестраиваем главную страницу
        self.main_widget = QWidget()
        self.setup_main_page()

        # Находим индекс главной вкладки
        main_tab_index = -1
        for i in range(self.tabs.count()):
            if self.tabs.tabText(i) == "🏠 Главная":
                main_tab_index = i
                break

        if main_tab_index != -1:
            self.tabs.removeTab(main_tab_index)
            self.tabs.insertTab(0, self.main_widget, "🏠 Главная")
            self.tabs.setCurrentIndex(0)

    def update_all_widgets(self):
        """Обновляет все виджеты, которые зависят от текущего клиента"""
        if not self.current_client:
            return

        self.update_profile()

        # Обновляем виджет расписания
        if hasattr(self, 'schedule_widget'):
            self.schedule_widget.current_client = self.current_client
            self.schedule_widget.load_schedules()

        # Обновляем виджет абонементов
        if hasattr(self, 'membership_widget'):
            self.membership_widget.current_client = self.current_client
            self.membership_widget.update_display()

        # ПЕРЕСОЗДАЕМ виджет тренеров с актуальным current_client
        if hasattr(self, 'trainers_widget'):
            # Удаляем старый виджет
            self.trainers_widget.deleteLater()

        # Создаем новый виджет с актуальным клиентом
        self.trainers_widget = TrainersWidget(self.club, self.current_client)

        # Обновляем вкладку
        self.update_trainers_tab()

        # Обновляем админ-панель
        if hasattr(self, 'admin_widget'):
            self.admin_widget.update_stats()

    def update_trainers_tab(self):
        """Обновляет вкладку с тренерами"""
        try:
            # Находим главный виджет с вкладками
            main_widget = self.tabs.widget(0)  # Первая вкладка "🏠 Главная"
            if main_widget:
                # Ищем QTabWidget внутри главного виджета
                content_tabs = None
                for child in main_widget.findChildren(QTabWidget):
                    content_tabs = child
                    break

                if content_tabs:
                    # Находим индекс вкладки "👨‍🏫 Тренеры"
                    trainers_index = -1
                    for i in range(content_tabs.count()):
                        if content_tabs.tabText(i) == "👨‍🏫 Тренеры":
                            trainers_index = i
                            break

                    if trainers_index != -1:
                        content_tabs.removeTab(trainers_index)

                    # Добавляем обновленную вкладку
                    content_tabs.insertTab(2, self.trainers_widget, "👨‍🏫 Тренеры")

        except Exception as e:
            print(f"❌ Error updating trainers tab: {e}")

    def on_tab_changed(self, index):
        """Обновляет данные при переключении на админ-панель"""
        tab_name = self.tabs.tabText(index)
        if tab_name == "⚙️ Администрирование" and self.current_client and self.current_client.is_admin():
            print("🔄 Admin tab opened - refreshing data...")
            self.admin_widget.update_stats()
            self.admin_widget.update_bookings_table()

    def setup_main_page(self):
        layout = QHBoxLayout(self.main_widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # Левая часть: Профиль
        self.sidebar = ClientProfileWidget(self.current_client, self.club)
        self.sidebar.setMaximumWidth(300)
        layout.addWidget(self.sidebar)

        # Правая часть: Основной контент (табы)
        content_tabs = QTabWidget()
        content_tabs.addTab(self.schedule_widget, "📅 Расписание")
        content_tabs.addTab(self.membership_widget, "💳 Абонемент")
        content_tabs.addTab(self.trainers_widget, "👨‍🏫 Тренеры")

        content_tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #dee2e6;
                background: white;
                border-radius: 10px;
            }
            QTabBar::tab {
                background: #f8f9fa;
                padding: 10px 15px;
                font-weight: bold;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }
            QTabBar::tab:selected {
                background: white;
                border: 1px solid #dee2e6;
                border-bottom: none;
            }
        """)

        layout.addWidget(content_tabs, stretch=1)

    def closeEvent(self, event):
        """Закрытие соединения с БД при выходе из приложения"""
        self.club.close_connection()
        event.accept()