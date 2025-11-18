"""
Класс трека для хранения музыкальных данных
"""
from audio.sound_generator import SimpleSoundGenerator
from utils.constants import TRACK_COLORS, TRACK_NAMES


class Track:
    """Представляет музыкальный трек с нотами и настройками"""

    def __init__(self, name, instrument=0, color="#FF6B6B"):
        """
        Инициализирует трек

        Args:
            name (str): Название трека
            instrument (int): Номер инструмента
            color (str): Цвет трека в HEX формате
        """
        self.name = name
        self.instrument = instrument
        self.color = color
        self.volume = 80  # Громкость в процентах
        self.pan = 64  # Панорама (0-127)
        self.muted = False
        self.solo = False
        self.clips = []
        self.sound_generator = SimpleSoundGenerator()
        self.notes = []  # Список нот этого трека

    def add_note(self, note_data):
        """Добавляет ноту в трек"""
        self.notes.append(note_data)

    def remove_note(self, note_data):
        """Удаляет ноту из трека"""
        if note_data in self.notes:
            self.notes.remove(note_data)

    def clear_notes(self):
        """Очищает все ноты трека"""
        self.notes.clear()


class Pattern:
    """Представляет музыкальный паттерн с данными треков"""

    def __init__(self, name):
        """
        Инициализирует паттерн

        Args:
            name (str): Название паттерна
        """
        self.name = name
        self.tracks_data = {}  # {track_index: [notes]}

    def add_note_to_track(self, track_index, note_data):
        """Добавляет ноту в указанный трек паттерна"""
        if track_index not in self.tracks_data:
            self.tracks_data[track_index] = []
        self.tracks_data[track_index].append(note_data)

    def get_track_notes(self, track_index):
        """Возвращает ноты указанного трека"""
        return self.tracks_data.get(track_index, [])

    def clear_track(self, track_index):
        """Очищает ноты указанного трека"""
        if track_index in self.tracks_data:
            self.tracks_data[track_index] = []

    def clear_all_tracks(self):
        """Очищает все треки паттерна"""
        self.tracks_data.clear()