"""
Виджет пианоролла для редактирования нот
"""
from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import Qt, pyqtSignal, QPoint, QRect, QTimer
from PyQt5.QtGui import QPainter, QPen, QColor, QPainterPath
from utils.constants import (
    COLOR_PRIMARY, COLOR_SECONDARY, BASE_CELL_SIZE,
    MIN_ZOOM, MAX_ZOOM, OCTAVE_COUNT, NOTES_PER_OCTAVE, NOTE_NAMES
)


class PianoRollWidget(QWidget):
    """Виджет для визуального редактирования нот на временной шкале"""

    # Сигналы для коммуникации с основным окном
    note_added = pyqtSignal(dict)  # Добавлена новая нота
    note_selected = pyqtSignal(dict)  # Выбрана существующая нота
    note_played = pyqtSignal(str)  # Воспроизводится нота при клике

    def __init__(self):
        super().__init__()
        self.notes = []
        self.selected_note = None
        self.current_tool = "pencil"

        # Настройки отображения
        self.setMinimumHeight(300)
        self.setStyleSheet(
            f"background-color: {COLOR_PRIMARY}; border: 1px solid {COLOR_SECONDARY}; border-radius: 5px;")

        # Настройки масштабирования и прокрутки
        self.zoom_level = 1.0
        self.scroll_offset_x = 0
        self.scroll_offset_y = 0
        self.is_dragging = False
        self.last_mouse_pos = QPoint()

        self._setup_ui()

    def _setup_ui(self):
        """Настраивает начальное состояние UI"""
        pass  # Дополнительная настройка может быть добавлена здесь

    def set_tool(self, tool):
        """Устанавливает текущий инструмент"""
        self.current_tool = tool

    def set_notes(self, notes):
        """Устанавливает ноты для отображения"""
        self.notes = notes.copy()
        self.update()

    def wheelEvent(self, event):
        """Обрабатывает колесико мыши для масштабирования"""
        if event.angleDelta().y() > 0:
            self.zoom_in()
        else:
            self.zoom_out()
        event.accept()

    def zoom_in(self):
        """Увеличивает масштаб"""
        if self.zoom_level < MAX_ZOOM:
            self.zoom_level = min(self.zoom_level * 1.2, MAX_ZOOM)
            self.update()

    def zoom_out(self):
        """Уменьшает масштаб"""
        if self.zoom_level > MIN_ZOOM:
            self.zoom_level = max(self.zoom_level / 1.2, MIN_ZOOM)
            self.update()

    def reset_zoom(self):
        """Сбрасывает масштаб к исходному"""
        self.zoom_level = 1.0
        self.scroll_offset_x = 0
        self.scroll_offset_y = 0
        self.update()

    def mousePressEvent(self, event):
        """Обрабатывает нажатие кнопки мыши"""
        try:
            if event.button() == Qt.LeftButton:
                if event.modifiers() & Qt.ShiftModifier:
                    # Shift + левая кнопка - перетаскивание для прокрутки
                    self._start_dragging(event)
                else:
                    # Обычный клик - работа с нотами
                    self._handle_note_click(event)

        except Exception as e:
            print(f"Error in piano roll mouse press: {e}")

    def _start_dragging(self, event):
        """Начинает перетаскивание для прокрутки"""
        self.is_dragging = True
        self.last_mouse_pos = event.pos()
        self.setCursor(Qt.ClosedHandCursor)

    def _handle_note_click(self, event):
        """Обрабатывает клик для добавления/выделения нот"""
        cell_size = int(BASE_CELL_SIZE * self.zoom_level)
        x, y = self._get_grid_position(event.pos(), cell_size)

        # Определяем ноту по Y-координате
        note_name = self._get_note_name_at_position(y, cell_size)
        if note_name:
            # Воспроизводим звук ноты
            self.note_played.emit(note_name)

            if self.current_tool == "pencil":
                self._add_note(x, y, note_name, cell_size)
            elif self.current_tool == "select":
                self._select_note(event.pos(), cell_size)

    def _get_grid_position(self, pos, cell_size):
        """Возвращает координаты на сетке"""
        x = ((pos.x() - self.scroll_offset_x) // cell_size) * cell_size + self.scroll_offset_x
        y = ((pos.y() - self.scroll_offset_y) // cell_size) * cell_size + self.scroll_offset_y
        return x, y

    def _get_note_name_at_position(self, y, cell_size):
        """Определяет название ноты по Y-координате"""
        note_index = (y - self.scroll_offset_y) // cell_size
        octave = 7 - (note_index // NOTES_PER_OCTAVE)  # От C7 до C2
        note_in_octave = note_index % NOTES_PER_OCTAVE

        if note_in_octave < len(NOTE_NAMES):
            return f"{NOTE_NAMES[note_in_octave]}{octave}"
        return None

    def _add_note(self, x, y, note_name, cell_size):
        """Добавляет новую ноту"""
        note_data = {
            'x': x - self.scroll_offset_x,
            'y': y - self.scroll_offset_y,
            'width': int(80 * self.zoom_level),
            'name': note_name,
            'duration': 1.0
        }
        self.notes.append(note_data)
        self.note_added.emit(note_data)
        self.update()
        print(f"Добавлена нота: {note_name} на позиции Y={y}")

    def _select_note(self, pos, cell_size):
        """Выбирает ноту под курсором"""
        self.selected_note = None
        for note in self.notes:
            note_x = note['x'] + self.scroll_offset_x
            note_y = note['y'] + self.scroll_offset_y
            note_rect = QRect(note_x, note_y, note['width'], cell_size)
            if note_rect.contains(pos):
                self.selected_note = note
                self.note_selected.emit(note)
                break
        self.update()

    def mouseMoveEvent(self, event):
        """Обрабатывает перемещение мыши"""
        if self.is_dragging:
            self._handle_dragging(event)
        else:
            self._update_cursor(event)

    def _handle_dragging(self, event):
        """Обрабатывает перетаскивание для прокрутки"""
        delta = event.pos() - self.last_mouse_pos
        self.scroll_offset_x += delta.x()
        self.scroll_offset_y += delta.y()
        self.last_mouse_pos = event.pos()
        self.update()

    def _update_cursor(self, event):
        """Обновляет курсор в зависимости от позиции"""
        cell_size = int(BASE_CELL_SIZE * self.zoom_level)
        over_note = any(
            QRect(
                note['x'] + self.scroll_offset_x,
                note['y'] + self.scroll_offset_y,
                note['width'], cell_size
            ).contains(event.pos())
            for note in self.notes
        )

        if over_note and self.current_tool == "select":
            self.setCursor(Qt.PointingHandCursor)
        elif self.current_tool == "select":
            self.setCursor(Qt.ArrowCursor)
        else:
            self.setCursor(Qt.CrossCursor)

    def mouseReleaseEvent(self, event):
        """Обрабатывает отпускание кнопки мыши"""
        if event.button() == Qt.LeftButton and self.is_dragging:
            self.is_dragging = False
            self.setCursor(Qt.ArrowCursor)

    def paintEvent(self, event):
        """Отрисовывает виджет"""
        try:
            painter = QPainter(self)
            painter.setRenderHint(QPainter.Antialiasing)

            # Заливаем фон
            painter.fillRect(self.rect(), QColor(COLOR_PRIMARY))

            # Рисуем компоненты
            self._draw_grid(painter)
            self._draw_notes(painter)
            self._draw_zoom_info(painter)

        except Exception as e:
            print(f"Error painting piano roll: {e}")

    def _draw_grid(self, painter):
        """Рисует сетку пианоролла"""
        try:
            width = self.width()
            height = self.height()
            cell_size = int(BASE_CELL_SIZE * self.zoom_level)

            # Рисуем вертикальные линии (время)
            self._draw_vertical_lines(painter, width, height, cell_size)

            # Рисуем горизонтальные линии (ноты)
            self._draw_horizontal_lines(painter, width, height, cell_size)

        except Exception as e:
            print(f"Error drawing grid: {e}")

    def _draw_vertical_lines(self, painter, width, height, cell_size):
        """Рисует вертикальные линии временной сетки"""
        start_x = - (self.scroll_offset_x % cell_size)
        for x in range(int(start_x), width + cell_size, cell_size):
            absolute_x = x + (self.scroll_offset_x // cell_size) * cell_size

            # Каждая 4-я линия толще (тактовые линии)
            if (absolute_x - self.scroll_offset_x) % (cell_size * 4) == 0:
                painter.setPen(QPen(QColor(52, 73, 94), 2))
            else:
                painter.setPen(QPen(QColor(52, 73, 94, 100), 1))

            painter.drawLine(x, 0, x, height)

    def _draw_horizontal_lines(self, painter, width, height, cell_size):
        """Рисует горизонтальные линии нотной сетки"""
        start_y = - (self.scroll_offset_y % cell_size)
        for y in range(int(start_y), height + cell_size, cell_size):
            absolute_y = y + (self.scroll_offset_y // cell_size) * cell_size
            note_index = (absolute_y - self.scroll_offset_y) // cell_size
            octave = 7 - (note_index // NOTES_PER_OCTAVE)
            note_in_octave = note_index % NOTES_PER_OCTAVE

            if note_in_octave < len(NOTE_NAMES):
                note_name = f"{NOTE_NAMES[note_in_octave]}{octave}"

                # Подписываем ноты C
                if NOTE_NAMES[note_in_octave] == 'C':
                    painter.setPen(QColor(100, 100, 100))
                    painter.drawText(5, int(y + 15), note_name)

            # Черные клавиши рисуем темнее
            if NOTE_NAMES[note_in_octave] in ['C#', 'D#', 'F#', 'G#', 'A#']:
                painter.setPen(QPen(QColor(40, 40, 40, 100), 1))
                painter.fillRect(0, y, width, cell_size, QColor(40, 40, 40, 50))
            else:
                painter.setPen(QPen(QColor(52, 73, 94, 150), 1))

            painter.drawLine(0, y, width, y)

    def _draw_notes(self, painter):
        """Рисует ноты на пианоролле"""
        try:
            cell_size = int(BASE_CELL_SIZE * self.zoom_level)

            for note in self.notes:
                x = note['x'] + self.scroll_offset_x
                y = note['y'] + self.scroll_offset_y
                width = note['width']
                height = cell_size

                # Проверяем, видна ли нота на экране
                if self._is_note_visible(x, y, width, height):
                    self._draw_single_note(painter, note, x, y, width, height)

        except Exception as e:
            print(f"Error drawing notes: {e}")

    def _is_note_visible(self, x, y, width, height):
        """Проверяет, видна ли нота в текущей области просмотра"""
        return not (x + width < 0 or x > self.width() or
                    y + height < 0 or y > self.height())

    def _draw_single_note(self, painter, note, x, y, width, height):
        """Рисует одну ноту"""
        # Выбираем цвет в зависимости от выделения
        if note == self.selected_note:
            brush_color = QColor(255, 255, 100, 200)  # Желтый для выделенной
            pen_color = QPen(QColor(255, 200, 50), 3)
        else:
            brush_color = QColor(255, 107, 107, 200)  # Красный для обычной
            pen_color = QPen(QColor(231, 76, 60), 2)

        painter.setBrush(brush_color)
        painter.setPen(pen_color)
        painter.drawRoundedRect(x, y, width, height, 5, 5)

        # Подписываем ноту
        painter.setPen(QColor(255, 255, 255))
        note_name = note.get('name', 'C4')
        painter.drawText(int(x + 5), int(y + 15), note_name)

    def _draw_zoom_info(self, painter):
        """Отображает информацию о масштабе"""
        zoom_text = f"Масштаб: {self.zoom_level:.1f}x"
        painter.setPen(QColor(200, 200, 200))
        painter.drawText(10, self.height() - 10, zoom_text)

    def keyPressEvent(self, event):
        """Обрабатывает нажатия клавиш"""
        # Удаление выделенной ноты
        if event.key() == Qt.Key_Delete and self.selected_note:
            if self.selected_note in self.notes:
                self.notes.remove(self.selected_note)
                self.selected_note = None
                self.update()

        # Управление масштабированием
        elif event.key() == Qt.Key_0:
            self.reset_zoom()
        elif event.key() == Qt.Key_Plus or event.key() == Qt.Key_Equal:
            self.zoom_in()
        elif event.key() == Qt.Key_Minus:
            self.zoom_out()