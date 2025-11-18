"""
Обработчик MIDI устройств
"""
import pygame.midi


class MidiHandler:
    """Управляет MIDI устройствами ввода/вывода"""

    def __init__(self):
        self.midi_output = None
        self.midi_initialized = False

    def initialize(self):
        """Инициализирует MIDI систему"""
        try:
            pygame.midi.quit()
            pygame.midi.init()

            if pygame.midi.get_count() > 0:
                self.midi_output = pygame.midi.Output(0)
                self.midi_initialized = True
                print("MIDI system initialized successfully")
            else:
                self.midi_output = None
                self.midi_initialized = False
                print("No MIDI devices found")

        except Exception as e:
            self.midi_output = None
            self.midi_initialized = False
            print(f"MIDI init error: {e}")

    def note_on(self, note_name, velocity=64):
        """Отправляет MIDI сообщение Note On"""
        if not self.midi_initialized or not self.midi_output:
            return

        try:
            from utils.constants import NOTE_FREQUENCIES
            midi_note = self._note_name_to_midi(note_name)
            if midi_note is not None:
                self.midi_output.note_on(midi_note, velocity)
        except Exception as e:
            print(f"MIDI note on error: {e}")

    def note_off(self, note_name, velocity=0):
        """Отправляет MIDI сообщение Note Off"""
        if not self.midi_initialized or not self.midi_output:
            return

        try:
            from utils.constants import NOTE_FREQUENCIES
            midi_note = self._note_name_to_midi(note_name)
            if midi_note is not None:
                self.midi_output.note_off(midi_note, velocity)
        except Exception as e:
            print(f"MIDI note off error: {e}")

    def _note_name_to_midi(self, note_name):
        """Конвертирует название ноты в MIDI номер"""
        from utils.constants import NOTE_FREQUENCIES, NOTE_NAMES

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

        if note_char in NOTE_FREQUENCIES:
            midi_base = 60  # C4
            note_index = NOTE_NAMES.index(note_char)
            return midi_base + note_index + 12 * (octave - 4)

        return None

    def close(self):
        """Закрывает MIDI соединения"""
        if self.midi_output:
            self.midi_output.close()
        pygame.midi.quit()