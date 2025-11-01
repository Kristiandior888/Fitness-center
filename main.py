# main.py
import sys
import os
import traceback

sys.path.append(os.path.dirname(os.path.abspath(__file__)))


def exception_handler(exctype, value, tb):
    print("❌ CRITICAL ERROR OCCURRED:")
    print(f"Type: {exctype}")
    print(f"Value: {value}")
    print("Traceback:")
    traceback.print_tb(tb)

    # Сохраняем в файл для отладки
    with open('error_log.txt', 'w') as f:
        traceback.print_exception(exctype, value, tb, file=f)

    sys.__excepthook__(exctype, value, tb)


sys.excepthook = exception_handler

from PyQt6.QtWidgets import QApplication
from ui.main_window import ModernFitnessApp


def main():
    app = QApplication(sys.argv)

    # Загружаем стили
    if os.path.exists('styles.qss'):
        with open('styles.qss', 'r', encoding='utf-8') as f:
            app.setStyleSheet(f.read())

    window = ModernFitnessApp()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()