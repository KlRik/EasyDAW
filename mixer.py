"""
Виджеты микшера для управления треками
"""
from PyQt5.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel, QSlider
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor
from utils.constants import COLOR_SECONDARY


class MixerChannel(QFrame):
    """Канал микшера для управления отдельным треком"""

    def __init__(self, track):
        """
        Инициализирует канал микшера

        Args:
            track: Объект трека для управления
        """
        super().__init__()
        self.track = track
        self._init_ui()

    def _init_ui(self):
        """Инициализирует пользовательский интерфейс канала"""
        try:
            # Настраиваем стиль фрейма
            self.setFrameStyle(QFrame.Box)
            self.setStyleSheet(f"""
                MixerChannel {{
                    background-color: {self.track.color}20;
                    border: 2px solid {self.track.color};
                    border-radius: 10px;
                    padding: 10px;
                    margin: 5px;
                }}
            """)

            # Создаем основной layout
            layout = QVBoxLayout(self)

            # Название трека
            name_label = QLabel(self.track.name)
            name_label.setStyleSheet("color: white; font-weight: bold; font-size: 14px;")
            name_label.setAlignment(Qt.AlignCenter)
            layout.addWidget(name_label)

            # Регулятор громкости
            volume_layout = self._create_volume_controls()
            layout.addLayout(volume_layout)

        except Exception as e:
            print(f"Error initializing mixer channel: {e}")

    def _create_volume_controls(self):
        """Создает элементы управления громкостью"""
        volume_layout = QHBoxLayout()

        # Иконка громкости
        volume_layout.addWidget(QLabel("🔊"))

        # Вертикальный слайдер громкости
        self.volume_slider = QSlider(Qt.Vertical)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(self.track.volume)
        self.volume_slider.setFixedHeight(80)
        self.volume_slider.valueChanged.connect(self._on_volume_changed)

        # Стилизация слайдера
        self.volume_slider.setStyleSheet("""
            QSlider::groove:vertical {
                background: #34495E;
                width: 6px;
                border-radius: 3px;
            }
            QSlider::handle:vertical {
                background: #3498DB;
                width: 16px;
                height: 16px;
                border-radius: 8px;
                margin: 0 -5px;
            }
        """)
        volume_layout.addWidget(self.volume_slider)

        # Отображение значения громкости
        self.volume_label = QLabel(f"{self.track.volume}%")
        self.volume_label.setStyleSheet("color: white; font-size: 12px;")
        volume_layout.addWidget(self.volume_label)

        return volume_layout

    def _on_volume_changed(self, value):
        """Обрабатывает изменение громкости"""
        try:
            self.track.volume = value
            self.volume_label.setText(f"{value}%")
        except Exception as e:
            print(f"Error changing volume: {e}")