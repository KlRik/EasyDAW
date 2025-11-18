"""
Константы приложения
"""

# Цветовая схема
COLOR_PRIMARY = "#2C3E50"
COLOR_SECONDARY = "#34495E"
COLOR_ACCENT = "#3498DB"
COLOR_SUCCESS = "#27AE60"
COLOR_WARNING = "#E74C3C"

# Настройки аудио
SAMPLE_RATE = 44100
BUFFER_SIZE = 512
DEFAULT_VOLUME = 0.3

# Настройки пианоролла
BASE_CELL_SIZE = 20
MIN_ZOOM = 0.5
MAX_ZOOM = 3.0
OCTAVE_COUNT = 5
NOTES_PER_OCTAVE = 12

# Частоты нот (C4 = 261.63 Гц)
NOTE_FREQUENCIES = {
    'C': 261.63, 'C#': 277.18, 'D': 293.66, 'D#': 311.13,
    'E': 329.63, 'F': 349.23, 'F#': 369.99, 'G': 392.00,
    'G#': 415.30, 'A': 440.00, 'A#': 466.16, 'B': 493.88
}

# Названия нот
NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']

# Цвета треков по умолчанию
TRACK_COLORS = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", "#FFEAA7", "#DDA0DD"]

# Названия треков по умолчанию
TRACK_NAMES = ["Барабаны", "Бас", "Пианино", "Струнные", "Лид", "Эффекты"]