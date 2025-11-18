"""
Обработчик файлов для сохранения и загрузки проектов
"""
import json
import os
from datetime import datetime
from core.track import Track, Pattern


class FileHandler:
    """Управляет сохранением и загрузкой проектов DAW"""

    def __init__(self, daw_engine):
        self.daw_engine = daw_engine
        self.current_file_path = None

    def save_project(self, file_path=None):
        """Сохраняет проект в файл"""
        try:
            if file_path is None:
                file_path = self.current_file_path
            if file_path is None:
                return False

            project_data = self._serialize_project()

            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(project_data, f, indent=2, ensure_ascii=False)

            self.current_file_path = file_path
            print(f"Проект сохранен: {len(self.daw_engine.patterns)} паттернов")
            for i, pattern in enumerate(self.daw_engine.patterns):
                total_notes = sum(len(notes) for notes in pattern.tracks_data.values())
                print(f"Паттерн {i}: {total_notes} нот")
            return True

        except Exception as e:
            print(f"Error saving project: {e}")
            return False

    def save_project_as(self, file_path):
        """Сохраняет проект под новым именем"""
        self.current_file_path = file_path
        return self.save_project(file_path)

    def load_project(self, file_path):
        """Загружает проект из файла"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                project_data = json.load(f)

            success = self._deserialize_project(project_data)
            if success:
                self.current_file_path = file_path
                print(f"Проект загружен: {len(self.daw_engine.patterns)} паттернов")
                for i, pattern in enumerate(self.daw_engine.patterns):
                    total_notes = sum(len(notes) for notes in pattern.tracks_data.values())
                    print(f"Паттерн {i}: {total_notes} нот")
            return success

        except Exception as e:
            print(f"Error loading project: {e}")
            return False

    def new_project(self):
        """Создает новый проект"""
        self.current_file_path = None
        # Сбрасываем движок к начальному состоянию
        self.daw_engine.tracks.clear()
        self.daw_engine.patterns.clear()
        self.daw_engine.create_default_tracks()
        self.daw_engine.create_default_patterns()
        self.daw_engine.current_pattern_index = 0
        self.daw_engine.current_bpm = 120

    def _serialize_project(self):
        """Сериализует данные проекта в словарь"""
        # Собираем все паттерны
        patterns_data = []
        for pattern in self.daw_engine.patterns:
            # Конвертируем данные треков в формат, пригодный для JSON
            tracks_data_serializable = {}
            for track_index, notes in pattern.tracks_data.items():
                # Конвертируем каждый track_index в строку для JSON
                tracks_data_serializable[str(track_index)] = notes

            patterns_data.append({
                'name': pattern.name,
                'tracks_data': tracks_data_serializable
            })

        return {
            'metadata': {
                'version': '1.0',
                'created': datetime.now().isoformat(),
                'name': os.path.basename(self.current_file_path) if self.current_file_path else 'Untitled'
            },
            'project': {
                'bpm': self.daw_engine.current_bpm,
                'current_pattern': self.daw_engine.current_pattern_index,
                'tracks': [
                    {
                        'name': track.name,
                        'instrument': track.instrument,
                        'color': track.color,
                        'volume': track.volume,
                        'pan': track.pan,
                        'muted': track.muted,
                        'solo': track.solo,
                        'notes': track.notes
                    }
                    for track in self.daw_engine.tracks
                ],
                'patterns': patterns_data
            }
        }

    def _deserialize_project(self, project_data):
        """Десериализует данные проекта из словаря"""
        try:
            project = project_data['project']

            # Восстанавливаем BPM и текущий паттерн
            self.daw_engine.current_bpm = project.get('bpm', 120)
            pattern_index = project.get('current_pattern', 0)

            # ОЧИЩАЕМ старые данные перед загрузкой
            self.daw_engine.tracks.clear()
            self.daw_engine.patterns.clear()

            # Восстанавливаем треки
            for track_data in project.get('tracks', []):
                track = Track(
                    track_data['name'],
                    track_data.get('instrument', 0),
                    track_data.get('color', '#FF6B6B')
                )
                track.volume = track_data.get('volume', 80)
                track.pan = track_data.get('pan', 64)
                track.muted = track_data.get('muted', False)
                track.solo = track_data.get('solo', False)
                track.notes = track_data.get('notes', [])
                self.daw_engine.tracks.append(track)

            # Восстанавливаем паттерны - КРИТИЧЕСКИ ВАЖНАЯ ЧАСТЬ
            patterns_data = project.get('patterns', [])
            if patterns_data:
                # Создаем паттерны по количеству сохраненных
                for pattern_data in patterns_data:
                    pattern = Pattern(pattern_data.get('name', 'Pattern'))

                    # Восстанавливаем данные треков для паттерна
                    tracks_data = pattern_data.get('tracks_data', {})
                    for track_index_str, notes in tracks_data.items():
                        try:
                            track_index = int(track_index_str)
                            pattern.tracks_data[track_index] = notes
                        except (ValueError, TypeError) as e:
                            print(f"Ошибка загрузки трека {track_index_str}: {e}")
                            continue

                    self.daw_engine.patterns.append(pattern)
            else:
                # Если паттернов нет в файле, создаем по умолчанию
                self.daw_engine.create_default_patterns()

            # Устанавливаем текущий паттерн
            if 0 <= pattern_index < len(self.daw_engine.patterns):
                self.daw_engine.current_pattern_index = pattern_index
            else:
                self.daw_engine.current_pattern_index = 0

            print(f"Загружено: {len(self.daw_engine.tracks)} треков, {len(self.daw_engine.patterns)} паттернов")
            return True

        except Exception as e:
            print(f"Error deserializing project: {e}")
            import traceback
            traceback.print_exc()
            # В случае ошибки создаем проект по умолчанию
            self.new_project()
            return False