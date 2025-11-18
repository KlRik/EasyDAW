"""
Движок цифровой аудио рабочей станции
"""
import time
from pygame import mixer
from audio.midi_handler import MidiHandler
from core.track import Track, Pattern
from utils.constants import TRACK_COLORS, TRACK_NAMES, SAMPLE_RATE, BUFFER_SIZE


class DAWEngine:
    """Основной движок DAW, управляющий аудио и данными"""

    def __init__(self):
        self.tracks = []
        self.patterns = []
        self.current_pattern_index = 0
        self.current_bpm = 120
        self.is_playing = False
        self.transport_position = 0
        self.active_notes = set()
        self.audio_initialized = False
        self.current_sound = None

        # Для воспроизведения паттерна
        self.playback_notes = []
        self.current_playback_index = 0

        self.midi_handler = MidiHandler()

    def initialize_audio(self):
        """Инициализирует аудио систему"""
        try:
            # Закрываем предыдущие инициализации
            try:
                mixer.quit()
            except:
                pass

            # Даем время на освобождение ресурсов
            time.sleep(0.2)

            # Пробуем разные методы инициализации
            if self._try_standard_init() or self._try_pre_init():
                self.audio_initialized = True
                print("Audio initialized successfully!")
                return True
            else:
                self.audio_initialized = False
                print("Audio initialization failed")
                return False

        except Exception as e:
            print(f"Audio init error: {e}")
            self.audio_initialized = False
            return False

    def _try_standard_init(self):
        """Пытается инициализировать аудио стандартным методом"""
        try:
            mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2, buffer=BUFFER_SIZE)
            return mixer.get_init() is not None
        except Exception as e:
            print(f"Standard init failed: {e}")
            return False

    def _try_pre_init(self):
        """Пытается инициализировать аудио с предварительными настройками"""
        try:
            mixer.pre_init(SAMPLE_RATE, -16, 2, BUFFER_SIZE)
            mixer.init()
            return mixer.get_init() is not None
        except Exception as e:
            print(f"Pre-init failed: {e}")
            return False

    def initialize_midi(self):
        """Инициализирует MIDI систему"""
        self.midi_handler.initialize()

    def create_default_tracks(self):
        """Создает треки по умолчанию"""
        for i, (name, color) in enumerate(zip(TRACK_NAMES, TRACK_COLORS)):
            track = Track(name, i, color)
            self.tracks.append(track)

    def create_default_patterns(self):
        """Создает паттерны по умолчанию"""
        for i in range(4):
            pattern = Pattern(f"Pattern {i + 1}")
            self.patterns.append(pattern)

    def add_track(self, name):
        """Добавляет новый трек"""
        colors = TRACK_COLORS
        color = colors[len(self.tracks) % len(colors)]
        track = Track(name, len(self.tracks), color)
        self.tracks.append(track)
        return track

    def remove_track(self, track_index):
        """Удаляет трек по индексу"""
        if 0 <= track_index < len(self.tracks):
            return self.tracks.pop(track_index)
        return None

    def get_current_pattern(self):
        """Возвращает текущий паттерн"""
        if self.patterns and 0 <= self.current_pattern_index < len(self.patterns):
            return self.patterns[self.current_pattern_index]
        return None

    def get_pattern(self, pattern_index):
        """Возвращает паттерн по индексу"""
        if 0 <= pattern_index < len(self.patterns):
            return self.patterns[pattern_index]
        return None

    def clear_pattern(self, pattern_index):
        """Очищает указанный паттерн"""
        if 0 <= pattern_index < len(self.patterns):
            self.patterns[pattern_index].clear_all_tracks()

    def prepare_playback_notes(self):
        """Подготавливает ноты для воспроизведения из текущего паттерна"""
        self.playback_notes = []
        pattern = self.get_current_pattern()
        if not pattern:
            return

        # Собираем все ноты из всех треков паттерна
        for track_index, notes in pattern.tracks_data.items():
            for note_data in notes:
                if 'name' in note_data and 'x' in note_data:
                    # Используем x-координату как время воспроизведения
                    play_time = note_data['x'] / 100.0
                    self.playback_notes.append({
                        'time': play_time,
                        'name': note_data['name'],
                        'track': track_index
                    })

        # Сортируем ноты по времени
        self.playback_notes.sort(key=lambda x: x['time'])
        self.current_playback_index = 0

    def close(self):
        """Закрывает все ресурсы"""
        self.stop_playback()
        self.midi_handler.close()
        mixer.quit()

    def stop_playback(self):
        """Останавливает воспроизведение"""
        self.is_playing = False
        # Отключаем все активные ноты
        for note in list(self.active_notes):
            self.midi_handler.note_off(note)
        self.active_notes.clear()