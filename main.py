"""
Главный файл приложения EasyDAW
Точка входа в программу
"""
import sys
import traceback
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from ui.main_window import SimpleDAW


def main():
    """
    Главная функция приложения
    Инициализирует и запускает EasyDAW
    """
    try:
        # Создаем экземпляр приложения
        app = QApplication(sys.argv)
        app.setAttribute(Qt.AA_EnableHighDpiScaling, True)
        app.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

        # Создаем и показываем главное окно
        daw = SimpleDAW()
        daw.show()

        # Запускаем главный цикл приложения
        return app.exec_()

    except Exception as e:
        # Обработка критических ошибок
        print(f"Fatal error: {e}")
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    # Запускаем приложение
    sys.exit(main())