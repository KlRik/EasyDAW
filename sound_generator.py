"""
Генератор звуковых волн
"""
import numpy as np
from utils.constants import SAMPLE_RATE, DEFAULT_VOLUME


class SimpleSoundGenerator:
    """Генерирует звуковые волны для различных нот"""

    def __init__(self):
        self.sample_rate = SAMPLE_RATE

    def generate_tone(self, frequency, duration, volume=DEFAULT_VOLUME):
        """
        Генерирует синусоидальную волну заданной частоты

        Args:
            frequency (float): Частота звука в Герцах
            duration (float): Длительность звука в секундах
            volume (float): Громкость от 0.0 до 1.0

        Returns:
            numpy.ndarray: Стерео аудиоданные
        """
        try:
            # Вычисляем количество сэмплов
            samples = int(duration * self.sample_rate)

            # Создаем временную шкалу
            t = np.linspace(0, duration, samples, False)

            # Генерируем синусоидальную волну
            wave = np.sin(2 * np.pi * frequency * t)

            # Добавляем плавное затухание
            wave = self._apply_fade_out(wave, samples)

            # Создаем стерео звук
            stereo_wave = self._create_stereo(wave, volume)

            return stereo_wave

        except Exception as e:
            print(f"Error generating tone: {e}")
            return np.zeros((1024, 2), dtype=np.int16)

    def _apply_fade_out(self, wave, total_samples):
        """Добавляет плавное затухание в конце звука"""
        fade_samples = int(0.1 * self.sample_rate)
        if fade_samples < total_samples:
            fade_out = np.ones(total_samples)
            fade_out[-fade_samples:] = np.linspace(1, 0, fade_samples)
            wave *= fade_out
        return wave

    def _create_stereo(self, wave, volume):
        """Преобразует моно волну в стерео"""
        samples = len(wave)
        stereo_wave = np.zeros((samples, 2), dtype=np.int16)
        amplitude = volume * 32767  # Максимальная амплитуда для 16-битного звука

        stereo_wave[:, 0] = (wave * amplitude).astype(np.int16)
        stereo_wave[:, 1] = (wave * amplitude).astype(np.int16)

        return stereo_wave