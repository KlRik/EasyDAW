"""
Главное окно приложения EasyDAW
"""
import sys
import os
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QListWidget,
    QPushButton, QLabel, QSlider, QScrollArea, QButtonGroup,
    QGridLayout, QInputDialog, QMessageBox, QApplication,
    QFileDialog, QMenu, QAction
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QPalette, QColor

from ui.piano_roll import PianoRollWidget
from ui.piano_keyboard import PianoKeyboard
from ui.mixer import MixerChannel
from ui.file_handler import FileHandler
from core.daw_engine import DAWEngine
from utils.constants import (
    COLOR_PRIMARY, COLOR_SECONDARY, COLOR_ACCENT,
    COLOR_SUCCESS, TRACK_COLORS
)


class ModernButton(QPushButton):
    """Стилизованная кнопка с современным дизайном"""

    def __init__(self, text, icon=None):
        super().__init__(text)
        self.setFixedHeight(40)
        self.setStyleSheet("""
            ModernButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }
            ModernButton:hover {
                background-color: #45a049;
            }
            ModernButton:pressed {
                background-color: #3d8b40;
            }
            ModernButton:checked {
                background-color: #2196F3;
            }
        """)


class SimpleDAW(QMainWindow):
    """Главное окно приложения EasyDAW"""

    def __init__(self):
        super().__init__()

        # Инициализация движка DAW
        self.daw_engine = DAWEngine()
        self.file_handler = FileHandler(self.daw_engine)
        self.master_volume = 0.8  # Глобальная громкость от 0.0 до 1.0
        self.is_muted = False

        # Настройки интерфейса
        self.current_tool = "pencil"
        self.animation_timer = QTimer()

        self._init_ui()
        self._connect_signals()
        self._initialize_systems()

    def _init_ui(self):
        """Инициализирует пользовательский интерфейс"""
        self.setWindowTitle("EasyDAW - Simple Music Studio")
        self.setGeometry(100, 100, 1200, 700)

        # Создаем центральный виджет
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # Добавляем компоненты интерфейса
        main_layout.addWidget(self._create_transport_bar())

        workspace = QHBoxLayout()
        workspace.addWidget(self._create_left_panel())
        workspace.addWidget(self._create_center_panel())
        workspace.addWidget(self._create_mixer_panel())

        main_layout.addLayout(workspace)
        main_layout.addWidget(self._create_pattern_bar())

        # Настраиваем темную тему
        self._setup_dark_theme()

    def _setup_dark_theme(self):
        """Настраивает темную цветовую тему приложения"""
        app = QApplication.instance()
        dark_palette = QPalette()
        dark_palette.setColor(QPalette.Window, QColor(COLOR_PRIMARY))
        dark_palette.setColor(QPalette.WindowText, Qt.white)
        dark_palette.setColor(QPalette.Base, QColor(33, 47, 61))
        dark_palette.setColor(QPalette.AlternateBase, QColor(COLOR_PRIMARY))
        dark_palette.setColor(QPalette.ToolTipBase, Qt.white)
        dark_palette.setColor(QPalette.ToolTipText, Qt.white)
        dark_palette.setColor(QPalette.Text, Qt.white)
        dark_palette.setColor(QPalette.Button, QColor(COLOR_SECONDARY))
        dark_palette.setColor(QPalette.ButtonText, Qt.white)
        dark_palette.setColor(QPalette.BrightText, Qt.red)
        dark_palette.setColor(QPalette.Link, QColor(COLOR_ACCENT))
        dark_palette.setColor(QPalette.Highlight, QColor(COLOR_ACCENT))
        dark_palette.setColor(QPalette.HighlightedText, Qt.black)
        app.setPalette(dark_palette)

    def _create_transport_bar(self):
        """Создает панель управления воспроизведением"""
        widget = QWidget()
        widget.setStyleSheet(f"background-color: {COLOR_PRIMARY}; padding: 10px; border-radius: 10px;")
        layout = QHBoxLayout(widget)

        # Меню файлов
        file_menu_btn = ModernButton("📁 Файл")
        file_menu_btn.clicked.connect(self.show_file_menu)
        layout.addWidget(file_menu_btn)

        # Кнопки управления воспроизведением
        self.play_btn = ModernButton("▶ Play")
        self.play_btn.clicked.connect(self.toggle_play)
        layout.addWidget(self.play_btn)

        self.stop_btn = ModernButton("■ Stop")
        self.stop_btn.clicked.connect(self.stop)
        layout.addWidget(self.stop_btn)

        # Управление громкостью
        volume_widget = self._create_volume_controls()
        layout.addWidget(volume_widget)

        # Кнопка тестирования звука
        test_sound_btn = ModernButton("🔊 Test Sound")
        test_sound_btn.clicked.connect(self.test_sound)
        layout.addWidget(test_sound_btn)

        # Кнопка воспроизведения паттерна
        self.play_pattern_btn = ModernButton("🎵 Play Pattern")
        self.play_pattern_btn.clicked.connect(self.play_current_pattern)
        layout.addWidget(self.play_pattern_btn)

        # Регулятор BPM
        bpm_widget = self._create_bpm_controls()
        layout.addWidget(bpm_widget)

        # Отображение позиции
        self.position_label = QLabel("00:00")
        self.position_label.setStyleSheet("color: white; font-size: 16px; font-weight: bold;")
        layout.addWidget(self.position_label)

        # Статус файла
        self.file_status = QLabel("Новый проект")
        self.file_status.setStyleSheet("color: #95A5A6; font-size: 12px;")
        layout.addWidget(self.file_status)

        layout.addStretch()
        return widget

    def _create_volume_controls(self):
        """Создает элементы управления громкостью"""
        volume_widget = QWidget()
        volume_layout = QHBoxLayout(volume_widget)
        volume_layout.setContentsMargins(0, 0, 0, 0)

        # Кнопка mute
        self.mute_btn = QPushButton("🔊")
        self.mute_btn.setCheckable(True)
        self.mute_btn.setFixedSize(30, 30)
        self.mute_btn.setStyleSheet("""
            QPushButton {
                background-color: #34495E;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:checked {
                background-color: #E74C3C;
            }
            QPushButton:hover {
                background-color: #2C3E50;
            }
        """)
        self.mute_btn.toggled.connect(self.toggle_mute)
        volume_layout.addWidget(self.mute_btn)

        # Слайдер громкости
        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(int(self.master_volume * 100))
        self.volume_slider.setFixedWidth(80)
        self.volume_slider.valueChanged.connect(self.change_master_volume)
        self.volume_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                background: #34495E;
                height: 4px;
                border-radius: 2px;
            }
            QSlider::handle:horizontal {
                background: #3498DB;
                width: 12px;
                height: 12px;
                border-radius: 6px;
                margin: -4px 0;
            }
        """)
        volume_layout.addWidget(self.volume_slider)

        # Метка громкости
        self.volume_label = QLabel(f"{int(self.master_volume * 100)}%")
        self.volume_label.setStyleSheet("color: white; font-size: 12px; min-width: 30px;")
        volume_layout.addWidget(self.volume_label)

        return volume_widget

    def _create_bpm_controls(self):
        """Создает элементы управления темпом (BPM)"""
        bpm_widget = QWidget()
        bpm_layout = QHBoxLayout(bpm_widget)

        bpm_label = QLabel("BPM:")
        bpm_label.setStyleSheet("color: white; font-weight: bold;")
        bpm_layout.addWidget(bpm_label)

        # Слайдер BPM
        self.bpm_slider = QSlider(Qt.Horizontal)
        self.bpm_slider.setRange(60, 180)
        self.bpm_slider.setValue(self.daw_engine.current_bpm)
        self.bpm_slider.valueChanged.connect(self.change_bpm)
        self.bpm_slider.setFixedWidth(100)
        self.bpm_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                background: #34495E;
                height: 6px;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: #3498DB;
                width: 16px;
                height: 16px;
                border-radius: 8px;
                margin: -5px 0;
            }
        """)
        bpm_layout.addWidget(self.bpm_slider)

        # Отображение значения BPM
        self.bpm_label = QLabel(f"{self.daw_engine.current_bpm}")
        self.bpm_label.setStyleSheet("color: white; font-size: 16px; font-weight: bold;")
        bpm_layout.addWidget(self.bpm_label)

        return bpm_widget

    def _create_left_panel(self):
        """Создает левую панель с треками и тестовыми кнопками"""
        widget = QWidget()
        widget.setStyleSheet(f"background-color: {COLOR_SECONDARY}; border-radius: 10px; padding: 10px;")
        layout = QVBoxLayout(widget)

        # Заголовок треков
        title = QLabel("ТРЕКИ")
        title.setStyleSheet("color: #ECF0F1; font-size: 18px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(title)

        # Список треков
        self.tracks_list = QListWidget()
        self.tracks_list.setStyleSheet("""
            QListWidget {
                background-color: #2C3E50;
                border: none;
                border-radius: 8px;
                color: white;
                font-size: 14px;
            }
            QListWidget::item {
                padding: 10px;
                border-bottom: 1px solid #34495E;
            }
            QListWidget::item:selected {
                background-color: #3498DB;
            }
        """)
        self.tracks_list.currentRowChanged.connect(self.on_track_selected)
        layout.addWidget(self.tracks_list)

        # Кнопки управления треками
        track_buttons = QHBoxLayout()
        add_track_btn = ModernButton("+ Трек")
        add_track_btn.clicked.connect(self.add_track)
        track_buttons.addWidget(add_track_btn)

        remove_track_btn = ModernButton("- Удалить")
        remove_track_btn.clicked.connect(self.remove_track)
        track_buttons.addWidget(remove_track_btn)
        layout.addLayout(track_buttons)

        # Кнопка тестирования текущего трека
        test_track_btn = ModernButton("🎵 Test Track")
        test_track_btn.clicked.connect(self.test_current_track)
        layout.addWidget(test_track_btn)

        # Тестовые ноты
        self._add_test_notes(layout)

        layout.addStretch()
        return widget

    def _add_test_notes(self, layout):
        """Добавляет панель тестовых нот"""
        test_notes_label = QLabel("БЫСТРЫЙ ТЕСТ")
        test_notes_label.setStyleSheet("color: #ECF0F1; font-size: 16px; font-weight: bold; margin-top: 20px;")
        layout.addWidget(test_notes_label)

        test_layout = QGridLayout()
        notes = [
            ("C4", 0, 0), ("D4", 0, 1), ("E4", 0, 2),
            ("F4", 1, 0), ("G4", 1, 1), ("A4", 1, 2),
            ("B4", 2, 1)
        ]

        for note, row, col in notes:
            btn = QPushButton(note)
            btn.setFixedSize(50, 50)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #3498DB;
                    color: white;
                    border: none;
                    border-radius: 8px;
                    font-size: 12px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #2980B9;
                }
                QPushButton:pressed {
                    background-color: #21618C;
                }
            """)
            btn.clicked.connect(lambda checked, n=note: self.play_test_note(n))
            test_layout.addWidget(btn, row, col)

        layout.addLayout(test_layout)

        self.sound_info = QLabel("Нажмите клавиши пианино для теста")
        self.sound_info.setStyleSheet("color: #7F8C8D; font-size: 12px; margin-top: 10px;")
        self.sound_info.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.sound_info)

    def _create_center_panel(self):
        """Создает центральную панель с пианороллом и клавиатурой"""
        widget = QWidget()
        widget.setStyleSheet(f"background-color: {COLOR_PRIMARY}; border-radius: 10px; margin: 0 10px;")
        layout = QVBoxLayout(widget)

        # Панель инструментов
        layout.addLayout(self._create_toolbar())

        # Пианоролл
        piano_roll_container = QVBoxLayout()
        piano_roll_label = QLabel("Пианоролл - рисуйте ноты здесь (Shift+перетаскивание для прокрутки)")
        piano_roll_label.setStyleSheet("color: #BDC3C7; font-size: 12px; margin-bottom: 5px;")
        piano_roll_container.addWidget(piano_roll_label)

        self.piano_roll = PianoRollWidget()
        piano_roll_container.addWidget(self.piano_roll)
        layout.addLayout(piano_roll_container)

        # Виртуальное пианино
        keyboard_label = QLabel("Виртуальное пианино - играйте здесь:")
        keyboard_label.setStyleSheet("color: #BDC3C7; font-size: 12px; margin-top: 10px; margin-bottom: 5px;")
        layout.addWidget(keyboard_label)

        self.piano_keyboard = PianoKeyboard()
        layout.addWidget(self.piano_keyboard)

        return widget

    def _create_toolbar(self):
        """Создает панель инструментов"""
        toolbar = QHBoxLayout()

        # Инструменты
        tools_label = QLabel("Инструменты:")
        tools_label.setStyleSheet("color: white; font-weight: bold;")
        toolbar.addWidget(tools_label)

        self.tool_group = QButtonGroup(self)

        # Кнопка карандаша
        self.pencil_btn = QPushButton("✏ Карандаш")
        self.pencil_btn.setCheckable(True)
        self.pencil_btn.setChecked(True)
        self.pencil_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498DB;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 5px 10px;
            }
            QPushButton:checked {
                background-color: #E74C3C;
            }
        """)
        self.pencil_btn.toggled.connect(lambda: self.set_tool("pencil"))
        self.tool_group.addButton(self.pencil_btn)
        toolbar.addWidget(self.pencil_btn)

        # Кнопка выделения
        self.select_btn = QPushButton("↔ Выделение")
        self.select_btn.setCheckable(True)
        self.select_btn.setStyleSheet("""
            QPushButton {
                background-color: #2C3E50;
                color: white;
                border: 1px solid #555;
                border-radius: 5px;
                padding: 5px 10px;
            }
            QPushButton:checked {
                background-color: #E74C3C;
            }
        """)
        self.select_btn.toggled.connect(lambda: self.set_tool("select"))
        self.tool_group.addButton(self.select_btn)
        toolbar.addWidget(self.select_btn)

        # Управление масштабированием
        toolbar.addLayout(self._create_zoom_controls())

        toolbar.addStretch()

        # Информация о текущем треке
        self.track_info = QLabel("Выберите трек для редактирования")
        self.track_info.setStyleSheet(
            "color: #7F8C8D; font-size: 12px; background-color: #34495E; padding: 5px; border-radius: 3px;")
        toolbar.addWidget(self.track_info)

        return toolbar

    def _create_zoom_controls(self):
        """Создает элементы управления масштабированием"""
        zoom_layout = QHBoxLayout()

        zoom_label = QLabel("Масштаб:")
        zoom_label.setStyleSheet("color: white; font-weight: bold; margin-left: 20px;")
        zoom_layout.addWidget(zoom_label)

        # Кнопка уменьшения масштаба
        zoom_out_btn = QPushButton("➖")
        zoom_out_btn.setFixedSize(30, 30)
        zoom_out_btn.setStyleSheet("""
            QPushButton {
                background-color: #34495E;
                color: white;
                border: 1px solid #555;
                border-radius: 3px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2C3E50;
            }
        """)
        zoom_out_btn.clicked.connect(self.zoom_out)
        zoom_layout.addWidget(zoom_out_btn)

        # Кнопка сброса масштаба
        zoom_reset_btn = QPushButton("🔍")
        zoom_reset_btn.setFixedSize(30, 30)
        zoom_reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498DB;
                color: white;
                border: 1px solid #555;
                border-radius: 3px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980B9;
            }
        """)
        zoom_reset_btn.clicked.connect(self.zoom_reset)
        zoom_layout.addWidget(zoom_reset_btn)

        # Кнопка увеличения масштаба
        zoom_in_btn = QPushButton("➕")
        zoom_in_btn.setFixedSize(30, 30)
        zoom_in_btn.setStyleSheet("""
            QPushButton {
                background-color: #34495E;
                color: white;
                border: 1px solid #555;
                border-radius: 3px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2C3E50;
            }
        """)
        zoom_in_btn.clicked.connect(self.zoom_in)
        zoom_layout.addWidget(zoom_in_btn)

        return zoom_layout

    def _create_mixer_panel(self):
        """Создает правую панель с микшером"""
        widget = QWidget()
        widget.setStyleSheet(f"background-color: {COLOR_SECONDARY}; border-radius: 10px; padding: 10px;")
        layout = QVBoxLayout(widget)

        # Заголовок микшера
        title = QLabel("МИКШЕР")
        title.setStyleSheet("color: #ECF0F1; font-size: 18px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(title)

        # Область прокрутки для каналов микшера
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        # Контейнер для каналов микшера
        self.mixer_container = QWidget()
        self.mixer_layout = QVBoxLayout(self.mixer_container)
        self.mixer_layout.setAlignment(Qt.AlignTop)

        scroll.setWidget(self.mixer_container)
        layout.addWidget(scroll)

        return widget

    def _create_pattern_bar(self):
        """Создает нижнюю панель с паттернами"""
        widget = QWidget()
        widget.setStyleSheet(f"background-color: {COLOR_PRIMARY}; border-radius: 10px; padding: 10px;")
        layout = QHBoxLayout(widget)

        # Заголовок паттернов
        pattern_label = QLabel("ПАТТЕРНЫ:")
        pattern_label.setStyleSheet("color: white; font-weight: bold;")
        layout.addWidget(pattern_label)

        # Кнопки выбора паттернов
        self.pattern_group = QButtonGroup(self)
        self.pattern_buttons = []

        for i in range(4):
            btn = QPushButton(f"П{i + 1}")
            btn.setCheckable(True)
            btn.setFixedSize(60, 40)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #34495E;
                    color: white;
                    border: 1px solid #555;
                    border-radius: 5px;
                    font-weight: bold;
                }
                QPushButton:checked {
                    background-color: #3498DB;
                }
                QPushButton:hover {
                    background-color: #2C3E50;
                }
            """)
            if i == 0:
                btn.setChecked(True)
            btn.clicked.connect(lambda checked, idx=i: self.select_pattern(idx))
            self.pattern_group.addButton(btn)
            self.pattern_buttons.append(btn)
            layout.addWidget(btn)

        layout.addStretch()

        # Статусная строка
        self.status_label = QLabel("Готов к созданию музыки!")
        self.status_label.setStyleSheet(f"color: {COLOR_SUCCESS}; font-size: 14px; font-weight: bold;")
        layout.addWidget(self.status_label)

        return widget

    def _connect_signals(self):
        """Подключает сигналы между компонентами"""
        # Сигналы пианоролла
        self.piano_roll.note_added.connect(self.on_note_added)
        self.piano_roll.note_selected.connect(self.on_note_selected)
        self.piano_roll.note_played.connect(self.on_note_played)

        # Сигналы виртуального пианино
        self.piano_keyboard.note_on.connect(self.on_note_on)
        self.piano_keyboard.note_off.connect(self.on_note_off)

        # Таймер анимации
        self.animation_timer.timeout.connect(self.update_visuals)
        self.animation_timer.start(50)

    def _initialize_systems(self):
        """Инициализирует аудио системы и создает данные по умолчанию"""
        # Инициализация аудио и MIDI
        if self.daw_engine.initialize_audio():
            self.status_label.setText("Аудио: ГОТОВО")
        else:
            self.status_label.setText("Аудио: НЕДОСТУПНО")

        self.daw_engine.initialize_midi()

        # Создание треков и паттернов по умолчанию
        self.daw_engine.create_default_tracks()
        self.daw_engine.create_default_patterns()

        # Добавление треков в интерфейс
        for track in self.daw_engine.tracks:
            self.tracks_list.addItem(f"🎵 {track.name}")
            self.add_mixer_channel(track)

        # Выбор первого трека
        if self.daw_engine.tracks:
            self.tracks_list.setCurrentRow(0)

    def show_file_menu(self):
        """Показывает меню файлов"""
        menu = QMenu(self)

        new_action = QAction("📄 Новый проект", self)
        new_action.triggered.connect(self.new_project)
        menu.addAction(new_action)

        open_action = QAction("📂 Открыть...", self)
        open_action.triggered.connect(self.open_project)
        menu.addAction(open_action)

        save_action = QAction("💾 Сохранить", self)
        save_action.triggered.connect(self.save_project)
        menu.addAction(save_action)

        save_as_action = QAction("💾 Сохранить как...", self)
        save_as_action.triggered.connect(self.save_project_as)
        menu.addAction(save_as_action)

        menu.addSeparator()

        export_action = QAction("📤 Экспорт MIDI...", self)
        export_action.triggered.connect(self.export_midi)
        menu.addAction(export_action)

        menu.exec_(self.sender().mapToGlobal(self.sender().rect().bottomLeft()))

    def new_project(self):
        """Создает новый проект"""
        try:
            self.file_handler.new_project()
            self.update_ui_from_project()
            self.file_status.setText("Новый проект")
            self.status_label.setText("Создан новый проект")
        except Exception as e:
            self.show_error_message("Ошибка", f"Не удалось создать проект: {e}")

    def open_project(self):
        """Открывает проект из файла"""
        try:
            file_path, _ = QFileDialog.getOpenFileName(
                self, "Открыть проект", "", "EasyDAW Projects (*.edp);;All Files (*)"
            )
            if file_path:
                if self.file_handler.load_project(file_path):
                    self.update_ui_from_project()
                    self.file_status.setText(f"Загружен: {os.path.basename(file_path)}")
                    self.status_label.setText("Проект успешно загружен")
                else:
                    self.show_error_message("Ошибка", "Не удалось загрузить проект")
        except Exception as e:
            self.show_error_message("Ошибка", f"Ошибка при открытии: {e}")

    def save_project(self):
        """Сохраняет проект"""
        try:
            if self.file_handler.current_file_path:
                if self.file_handler.save_project():
                    self.file_status.setText(f"Сохранен: {os.path.basename(self.file_handler.current_file_path)}")
                    self.status_label.setText("Проект сохранен")
                else:
                    self.save_project_as()
            else:
                self.save_project_as()
        except Exception as e:
            self.show_error_message("Ошибка", f"Ошибка при сохранении: {e}")

    def save_project_as(self):
        """Сохраняет проект под новым именем"""
        try:
            file_path, _ = QFileDialog.getSaveFileName(
                self, "Сохранить проект", "", "EasyDAW Projects (*.edp);;All Files (*)"
            )
            if file_path:
                if not file_path.endswith('.edp'):
                    file_path += '.edp'
                if self.file_handler.save_project_as(file_path):
                    self.file_status.setText(f"Сохранен: {os.path.basename(file_path)}")
                    self.status_label.setText("Проект сохранен")
                else:
                    self.show_error_message("Ошибка", "Не удалось сохранить проект")
        except Exception as e:
            self.show_error_message("Ошибка", f"Ошибка при сохранении: {e}")

    def export_midi(self):
        """Экспортирует проект в MIDI"""
        # Заглушка для будущей реализации
        self.status_label.setText("Экспорт MIDI в разработке")

    def update_ui_from_project(self):
        """Обновляет интерфейс после загрузки проекта"""
        try:
            print("Начало обновления интерфейса...")

            # Обновляем список треков
            self.tracks_list.clear()
            for track in self.daw_engine.tracks:
                self.tracks_list.addItem(f"🎵 {track.name}")

            # Обновляем микшер
            self.update_mixer_channels()

            # Обновляем BPM
            self.bpm_slider.setValue(self.daw_engine.current_bpm)
            self.bpm_label.setText(f"{self.daw_engine.current_bpm}")

            # Обновляем кнопки паттернов
            for i, btn in enumerate(self.pattern_buttons):
                if i < len(self.daw_engine.patterns):
                    btn.setChecked(i == self.daw_engine.current_pattern_index)
                else:
                    btn.setChecked(False)

            # Выбираем первый трек если есть
            if self.daw_engine.tracks:
                self.tracks_list.setCurrentRow(0)

            # ОБНОВЛЯЕМ ПИАНОРОЛЛ - это критически важно!
            self.update_piano_roll_from_pattern()

            # Принудительно обновляем отображение
            self.piano_roll.update()

            print("Интерфейс обновлен успешно")

        except Exception as e:
            print(f"Ошибка при обновлении интерфейса: {e}")
            import traceback
            traceback.print_exc()

    def change_master_volume(self, value):
        """Изменяет общую громкость"""
        try:
            self.master_volume = value / 100.0
            self.volume_label.setText(f"{value}%")

            # Применяем громкость к микшеру PyGame
            if self.daw_engine.audio_initialized:
                from pygame import mixer
                mixer.music.set_volume(self.master_volume)
        except Exception as e:
            print(f"Error changing master volume: {e}")

    def toggle_mute(self, muted):
        """Включает/выключает звук"""
        try:
            self.is_muted = muted
            if muted:
                self.mute_btn.setText("🔇")
                # Сохраняем текущую громкость и устанавливаем 0
                self.pre_mute_volume = self.master_volume
                self.volume_slider.setValue(0)
            else:
                self.mute_btn.setText("🔊")
                # Восстанавливаем громкость
                if hasattr(self, 'pre_mute_volume'):
                    self.volume_slider.setValue(int(self.pre_mute_volume * 100))
        except Exception as e:
            print(f"Error toggling mute: {e}")

    def add_mixer_channel(self, track):
        """Добавляет канал в микшер для указанного трека"""
        try:
            channel = MixerChannel(track)
            self.mixer_layout.addWidget(channel)
        except Exception as e:
            print(f"Error adding mixer channel: {e}")

    def update_mixer_channels(self):
        """Обновляет каналы микшера после изменений в треках"""
        try:
            # Очищаем текущие каналы
            for i in reversed(range(self.mixer_layout.count())):
                widget = self.mixer_layout.itemAt(i).widget()
                if widget is not None:
                    widget.setParent(None)

            # Добавляем каналы для текущих треков
            for track in self.daw_engine.tracks:
                self.add_mixer_channel(track)

        except Exception as e:
            print(f"Error updating mixer: {e}")

    def set_tool(self, tool):
        """Устанавливает текущий инструмент редактирования"""
        self.current_tool = tool
        if tool == "pencil":
            self.piano_roll.set_tool("pencil")
        else:
            self.piano_roll.set_tool("select")

    def select_pattern(self, pattern_index):
        """Выбирает паттерн для редактирования"""
        try:
            if 0 <= pattern_index < len(self.daw_engine.patterns):
                self.daw_engine.current_pattern_index = pattern_index
                pattern = self.daw_engine.patterns[pattern_index]
                total_notes = sum(len(notes) for notes in pattern.tracks_data.values())

                self.status_label.setText(f"Выбран паттерн: П{pattern_index + 1} ({total_notes} нот)")
                self.update_piano_roll_from_pattern()
            else:
                self.status_label.setText(f"Ошибка: паттерн {pattern_index} не существует")

        except Exception as e:
            print(f"Ошибка при выборе паттерна: {e}")
            self.status_label.setText("Ошибка выбора паттерна")

    def on_track_selected(self, row):
        """Обрабатывает выбор трека в списке"""
        if 0 <= row < len(self.daw_engine.tracks):
            track = self.daw_engine.tracks[row]
            self.track_info.setText(f"Редактируем: {track.name}")
            self.update_piano_roll_from_pattern()

    def update_piano_roll_from_pattern(self):
        """Обновляет пианоролл данными из текущего паттерна"""
        try:
            current_track_index = self.tracks_list.currentRow()
            print(f"Обновление пианоролла: трек {current_track_index}, паттерн {self.daw_engine.current_pattern_index}")

            if (current_track_index >= 0 and
                    self.daw_engine.patterns and
                    0 <= self.daw_engine.current_pattern_index < len(self.daw_engine.patterns)):

                pattern = self.daw_engine.patterns[self.daw_engine.current_pattern_index]
                track_notes = pattern.get_track_notes(current_track_index)

                print(f"Загружено {len(track_notes)} нот для трека {current_track_index}")
                self.piano_roll.set_notes(track_notes)

                # Обновляем информацию о треке
                track = self.daw_engine.tracks[current_track_index]
                self.track_info.setText(f"Редактируем: {track.name} ({len(track_notes)} нот)")
            else:
                self.piano_roll.set_notes([])
                self.track_info.setText("Выберите трек для редактирования")

        except Exception as e:
            print(f"Ошибка при обновлении пианоролла: {e}")
            self.piano_roll.set_notes([])

    def on_note_added(self, note_data):
        """Обрабатывает добавление новой ноты в пианоролл"""
        current_track_index = self.tracks_list.currentRow()
        if current_track_index >= 0 and self.daw_engine.patterns:
            pattern = self.daw_engine.get_current_pattern()
            pattern.add_note_to_track(current_track_index, note_data)

            # Также добавляем ноту в сам трек
            self.daw_engine.tracks[current_track_index].add_note(note_data)

            print(f"Добавлена нота в трек {self.daw_engine.tracks[current_track_index].name}: {note_data}")

    def on_note_selected(self, note_data):
        """Обрабатывает выделение ноты в пианоролле"""
        if self.current_tool == "select" and 'name' in note_data:
            self.play_note_by_name(note_data['name'])

    def on_note_played(self, note_name):
        """Обрабатывает воспроизведение ноты при клике на пианоролл"""
        try:
            self.play_note_by_name(note_name, duration=0.8, volume=0.15)
            print(f"Воспроизводим ноту: {note_name}")
        except Exception as e:
            print(f"Error playing note from piano roll: {e}")

    def on_note_on(self, note_name):
        """Обрабатывает нажатие клавиши виртуального пианино"""
        try:
            self.play_note_by_name(note_name, duration=2.0, volume=0.15)
            self.daw_engine.active_notes.add(note_name)
        except Exception as e:
            print(f"Note on error: {e}")

    def on_note_off(self, note_name):
        """Обрабатывает отпускание клавиши виртуального пианино"""
        try:
            self.daw_engine.active_notes.discard(note_name)
            self.daw_engine.midi_handler.note_off(note_name)
        except Exception as e:
            print(f"Note off error: {e}")

    def play_note_by_name(self, note_name, duration=1.0, volume=0.2):
        """Воспроизводит ноту по имени"""
        try:
            if not self.daw_engine.audio_initialized:
                print("Audio not available")
                self.sound_info.setText("Аудио недоступно")
                return

            # Применяем общую громкость
            effective_volume = volume * self.master_volume
            if self.is_muted:
                effective_volume = 0

            # Парсим имя ноты
            if len(note_name) >= 2:
                note_char = note_name[0]
                octave_str = note_name[1:]
                try:
                    octave = int(octave_str)
                except:
                    octave = 4
            else:
                note_char = note_name
                octave = 4

            # Получаем частоту ноты
            from utils.constants import NOTE_FREQUENCIES, NOTE_NAMES
            if note_char in NOTE_FREQUENCIES:
                base_freq = NOTE_FREQUENCIES[note_char]
                frequency = base_freq * (2 ** (octave - 4))

                self.sound_info.setText(f"Играем: {note_name} ({int(frequency)} Гц)")

                # Останавливаем предыдущий звук
                if self.daw_engine.current_sound:
                    try:
                        self.daw_engine.current_sound.stop()
                    except:
                        pass

                # Генерируем и воспроизводим звук
                sound_data = self.daw_engine.tracks[0].sound_generator.generate_tone(
                    frequency, duration, effective_volume  # Используем effective_volume
                )

                try:
                    import pygame.sndarray
                    self.daw_engine.current_sound = pygame.sndarray.make_sound(sound_data)
                    self.daw_engine.current_sound.play()
                    print(f"✓ Воспроизводим ноту: {note_name} ({frequency} Hz)")
                except Exception as e:
                    print(f"✗ Ошибка воспроизведения: {e}")
                    self.sound_info.setText(f"Ошибка: {e}")

                # Отправляем MIDI сообщение
                self.daw_engine.midi_handler.note_on(note_name, int(effective_volume * 127))

        except Exception as e:
            print(f"Play note error: {e}")
            self.sound_info.setText(f"Ошибка: {e}")

    def play_note(self, note_name, duration=1.0, volume=0.2):
        """Совместимость со старым кодом - для простых нот"""
        if len(note_name) == 1:
            note_name = note_name + "4"
        self.play_note_by_name(note_name, duration, volume)

    def play_test_note(self, note_name):
        """Воспроизводит тестовую ноту"""
        try:
            self.play_note(note_name, duration=1.5, volume=0.15)
        except Exception as e:
            print(f"Test note error: {e}")

    def test_sound(self):
        """Тестирует звуковую систему"""
        try:
            if not self.daw_engine.audio_initialized:
                self.sound_info.setText("Аудио недоступно")
                return

            test_notes = ['C4', 'E4', 'G4', 'C5']
            self.sound_info.setText("Тест звука: играем C4-E4-G4-C5")

            # Воспроизводим ноты с задержкой
            for i, note in enumerate(test_notes):
                QTimer.singleShot(i * 500, lambda n=note: self.play_note(n, 0.8, 0.15))

        except Exception as e:
            self.sound_info.setText(f"Ошибка теста: {str(e)}")

    def test_current_track(self):
        """Тестирует ноты текущего выбранного трека"""
        current_track_index = self.tracks_list.currentRow()
        if current_track_index >= 0:
            track = self.daw_engine.tracks[current_track_index]
            self.sound_info.setText(f"Тест трека: {track.name}")

            # Воспроизводим ноты трека с задержкой
            for i, note_data in enumerate(track.notes):
                if 'name' in note_data:
                    QTimer.singleShot(i * 300,
                                      lambda n=note_data['name']: self.play_note(n, 0.5, 0.2))

    def play_current_pattern(self):
        """Воспроизводит текущий паттерн"""
        if not self.daw_engine.patterns:
            return

        pattern = self.daw_engine.get_current_pattern()
        self.sound_info.setText(f"Воспроизводим паттерн П{self.daw_engine.current_pattern_index + 1}")

        # Собираем все ноты паттерна
        all_notes = []
        for track_index, notes in pattern.tracks_data.items():
            for note_data in notes:
                if 'name' in note_data and 'x' in note_data:
                    play_time = note_data['x'] / 20.0  # Конвертируем в секунды
                    all_notes.append({
                        'time': play_time,
                        'name': note_data['name'],
                        'track': track_index
                    })

        # Сортируем и воспроизводим ноты
        all_notes.sort(key=lambda x: x['time'])
        for note_info in all_notes:
            QTimer.singleShot(int(note_info['time'] * 500),
                              lambda n=note_info['name']: self.play_note(n, 0.3, 0.15))

    def toggle_play(self):
        """Включает/выключает воспроизведение паттерна"""
        try:
            if not self.daw_engine.is_playing:
                # Начинаем воспроизведение
                self.daw_engine.prepare_playback_notes()
                if not self.daw_engine.playback_notes:
                    self.status_label.setText("Нет нот для воспроизведения")
                    return

                self.daw_engine.is_playing = True
                self.play_btn.setText("❚❚ Пауза")
                self.play_btn.setStyleSheet("background-color: #E74C3C; color: white;")
                self.status_label.setText("Играем...")

                # Воспроизводим ноты с учетом времени
                for note_info in self.daw_engine.playback_notes:
                    QTimer.singleShot(int(note_info['time'] * 500),
                                      lambda n=note_info['name']: self.play_note(n, 0.5, 0.2))

            else:
                # Останавливаем воспроизведение
                self.daw_engine.is_playing = False
                self.play_btn.setText("▶ Play")
                self.play_btn.setStyleSheet("background-color: #4CAF50; color: white;")
                self.status_label.setText("Пауза")

        except Exception as e:
            self.show_error_message("Ошибка", str(e))

    def stop(self):
        """Полностью останавливает воспроизведение"""
        try:
            self.daw_engine.stop_playback()
            self.play_btn.setText("▶ Play")
            self.play_btn.setStyleSheet("background-color: #4CAF50; color: white;")
            self.daw_engine.transport_position = 0
            self.status_label.setText("Остановлено")

        except Exception as e:
            print(f"Error in stop: {e}")

    def change_bpm(self, value):
        """Изменяет темп (BPM)"""
        try:
            self.daw_engine.current_bpm = value
            self.bpm_label.setText(f"{value}")
        except Exception as e:
            print(f"Error changing BPM: {e}")

    def add_track(self):
        """Добавляет новый трек"""
        try:
            name, ok = QInputDialog.getText(self, 'Новый трек', 'Введите название трека:')
            if ok and name:
                track = self.daw_engine.add_track(name)
                self.tracks_list.addItem(f"🎵 {name}")
                self.add_mixer_channel(track)
                self.status_label.setText(f"Добавлен трек: {name}")
        except Exception as e:
            self.show_error_message("Ошибка", str(e))

    def remove_track(self):
        """Удаляет выбранный трек"""
        try:
            current_row = self.tracks_list.currentRow()
            if current_row >= 0 and current_row < len(self.daw_engine.tracks):
                track_name = self.daw_engine.tracks[current_row].name
                self.daw_engine.remove_track(current_row)
                self.tracks_list.takeItem(current_row)
                self.status_label.setText(f"Удален трек: {track_name}")
                self.update_mixer_channels()
        except Exception as e:
            self.show_error_message("Ошибка", str(e))

    def zoom_in(self):
        """Увеличивает масштаб пианоролла"""
        self.piano_roll.zoom_in()

    def zoom_out(self):
        """Уменьшает масштаб пианоролла"""
        self.piano_roll.zoom_out()

    def zoom_reset(self):
        """Сбрасывает масштаб пианоролла"""
        self.piano_roll.reset_zoom()

    def update_visuals(self):
        """Обновляет визуальные элементы (вызывается таймером)"""
        try:
            if self.daw_engine.is_playing:
                self.daw_engine.transport_position += 1
                seconds = self.daw_engine.transport_position // 20
                minutes = seconds // 60
                self.position_label.setText(f"{minutes:02d}:{seconds % 60:02d}")
        except Exception as e:
            print(f"Error in update_visuals: {e}")

    def show_error_message(self, title, message):
        """Показывает сообщение об ошибке"""
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Critical)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.exec_()

    def closeEvent(self, event):
        """Обрабатывает закрытие приложения"""
        try:
            self.daw_engine.close()
        except Exception as e:
            print(f"Error during close: {e}")
        finally:
            event.accept()