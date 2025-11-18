"""
Виджет виртуального пианино
"""
from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QPainter, QPen, QColor, QBrush
from utils.constants import NOTE_NAMES


class PianoKeyboard(QWidget):
    """Виджет виртуального пианино для игры в реальном времени"""

    # Сигналы для нажатия и отпускания клавиш
    note_on = pyqtSignal(str)  # Нота нажата
    note_off = pyqtSignal(str)  # Нота отпущена

    def __init__(self):
        super().__init__()
        self.setFixedHeight(120)

        # Настройки клавиш
        self.white_keys = ['C', 'D', 'E', 'F', 'G', 'A', 'B']
        self.black_keys = ['C#', 'D#', '', 'F#', 'G#', 'A#', '']
        self.pressed_keys = set()

    def paintEvent(self, event):
        """Отрисовывает виртуальное пианино"""
        try:
            painter = QPainter(self)
            painter.setRenderHint(QPainter.Antialiasing)

            width = self.width()
            key_width = width / 7  # 7 белых клавиш в октаве

            # Рисуем белые клавиши
            self._draw_white_keys(painter, width, key_width)

            # Рисуем черные клавиши
            self._draw_black_keys(painter, width, key_width)

        except Exception as e:
            print(f"Error painting keyboard: {e}")

    def _draw_white_keys(self, painter, width, key_width):
        """Рисует белые клавиши пианино"""
        for i, note in enumerate(self.white_keys):
            x = i * key_width

            # Выбираем цвет в зависимости от состояния нажатия
            if note in self.pressed_keys:
                color = QColor(100, 200, 255)  # Голубой для нажатых
            else:
                color = QColor(240, 240, 240)  # Белый для обычных

            painter.setBrush(QBrush(color))
            painter.setPen(QPen(QColor(200, 200, 200), 1))
            painter.drawRect(int(x), 0, int(key_width), 100)

            # Подписываем ноты
            painter.setPen(QColor(0, 0, 0))
            painter.drawText(int(x + key_width / 2 - 5), 70, note)

    def _draw_black_keys(self, painter, width, key_width):
        """Рисует черные клавиши пианино"""
        for i, note in enumerate(self.black_keys):
            if note:  # Пропускаем пустые позиции (между E-F и B-C)
                x = i * key_width + key_width * 0.7

                # Выбираем цвет в зависимости от состояния нажатия
                if note in self.pressed_keys:
                    color = QColor(100, 150, 255)  # Светло-синий для нажатых
                else:
                    color = QColor(50, 50, 50)  # Черный для обычных

                painter.setBrush(QBrush(color))
                painter.setPen(QPen(QColor(30, 30, 30), 1))
                painter.drawRect(int(x), 0, int(key_width * 0.6), 60)

                # Подписываем ноты белым цветом
                painter.setPen(QColor(255, 255, 255))
                painter.drawText(int(x + key_width * 0.3 - 8), 30, note)

    def mousePressEvent(self, event):
        """Обрабатывает нажатие кнопки мыши на клавишах"""
        try:
            width = self.width()
            key_width = width / 7
            x = event.x()
            y = event.y()

            # Сначала проверяем черные клавиши
            note = self._get_black_key_at_position(x, y, key_width)

            # Если не нашли черную клавишу, проверяем белую
            if not note:
                note = self._get_white_key_at_position(x, y, key_width)

            # Если нота найдена и еще не нажата
            if note and note not in self.pressed_keys:
                self.pressed_keys.add(note)
                self.note_on.emit(note)  # Отправляем сигнал о нажатии
                self.update()  # Перерисовываем для обновления цвета

        except Exception as e:
            print(f"Error in keyboard mouse press: {e}")

    def _get_black_key_at_position(self, x, y, key_width):
        """Определяет черную клавишу по позиции мыши"""
        for i, note in enumerate(self.black_keys):
            if note:  # Пропускаем пустые позиции
                black_key_x = i * key_width + key_width * 0.7
                black_key_width = key_width * 0.6

                # Проверяем попадание в область черной клавиши
                if (black_key_x <= x <= black_key_x + black_key_width and
                    0 <= y <= 60):
                    return note
        return None

    def _get_white_key_at_position(self, x, y, key_width):
        """Определяет белую клавишу по позиции мыши"""
        white_key_index = int(x / key_width)
        if white_key_index < len(self.white_keys):
            return self.white_keys[white_key_index]
        return None

    def mouseReleaseEvent(self, event):
        """Обрабатывает отпускание кнопки мыши"""
        try:
            # Отпускаем все нажатые клавиши
            for note in list(self.pressed_keys):
                self.pressed_keys.discard(note)
                self.note_off.emit(note)  # Отправляем сигнал об отпускании

            self.update()  # Перерисовываем для обновления цвета

        except Exception as e:
            print(f"Error in keyboard mouse release: {e}")