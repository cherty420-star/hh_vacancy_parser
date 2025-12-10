import pytest
import json
import os
from unittest.mock import patch, MagicMock
from src.api import HeadHunterAPI
from src.vacancy import Vacancy
from src.file_handlers import JSONSaver
from src.utils import filter_vacancies, sort_vacancies, get_top_vacancies


class TestIntegration:
    """Класс интеграционных тестов"""

    @patch('src.api.requests.Session')
    def test_full_workflow(self, mock_session_class, tmp_path):
        """Полный рабочий процесс: API -> Vacancy -> File -> Filter"""
        # 1. Мокаем API
        mock_response = MagicMock()
        mock_response.json.return_value = {
            'items': [
                {
                    'id': '1',
                    'name': 'Python Developer',
                    'alternate_url': 'https://hh.ru/vacancy/1',
                    'salary': {'from': 100000, 'to': 150000, 'currency': 'RUR'},
                    'snippet': {
                        'requirement': 'Python Django Flask',
                        'responsibility': 'Backend development'
                    }
                },
                {
                    'id': '2',
                    'name': 'Java Developer',
                    'alternate_url': 'https://hh.ru/vacancy/2',
                    'salary': {'from': 120000, 'to': 180000, 'currency': 'RUR'},
                    'snippet': {
                        'requirement': 'Java Spring',
                        'responsibility': 'Backend development'
                    }
                }
            ]
        }
        mock_response.raise_for_status.return_value = None

        mock_session = MagicMock()
        mock_session.get.return_value = mock_response
        mock_session_class.return_value = mock_session

        # 2. Получаем вакансии через API
        api = HeadHunterAPI()
        vacancies_data = api.get_vacancies("Developer", per_page=2)
        assert len(vacancies_data) == 2

        # 3. Преобразуем в объекты Vacancy
        vacancies = Vacancy.cast_to_object_list(vacancies_data)
        assert len(vacancies) == 2
        assert isinstance(vacancies[0], Vacancy)
        assert vacancies[0].title == "Python Developer"

        # 4. Сохраняем в файл
        file_path = tmp_path / "integrated_vacancies.json"
        saver = JSONSaver(str(file_path))

        for vacancy in vacancies:
            saver.add_vacancy(vacancy)

        # Проверяем что файл создан и содержит данные
        assert os.path.exists(file_path)
        with open(file_path, 'r', encoding='utf-8') as f:
            saved_data = json.load(f)

        assert len(saved_data) == 2
        assert saved_data[0]['title'] == "Python Developer"

        # 5. Загружаем из файла и фильтруем
        loaded_vacancies_data = saver.get_vacancies({'keyword': 'Python'})
        assert len(loaded_vacancies_data) == 1
        assert loaded_vacancies_data[0]['title'] == "Python Developer"

        # 6. Создаем объекты Vacancy из загруженных данных
        loaded_vacancies = []
        for data in loaded_vacancies_data:
            vacancy = Vacancy(
                title=data['title'],
                url=data['url'],
                salary_from=data['salary_from'],
                salary_to=data['salary_to'],
                currency=data.get('currency', 'RUR'),
                description=data.get('description', ''),
                requirements=data.get('requirements', ''),
                vacancy_id=data['id']
            )
            loaded_vacancies.append(vacancy)

        # 7. Применяем вспомогательные функции
        filtered = filter_vacancies(loaded_vacancies, ["Django"])
        assert len(filtered) == 1

        sorted_vac = sort_vacancies(filtered)
        assert len(sorted_vac) == 1

        top = get_top_vacancies(sorted_vac, 1)
        assert len(top) == 1
        assert top[0].title == "Python Developer"

    def test_vacancy_comparison_integration(self):
        """Интеграционный тест сравнения вакансий"""
        vacancies = [
            Vacancy(title="Junior", url="url1", salary_from=50000, salary_to=70000),
            Vacancy(title="Middle", url="url2", salary_from=100000, salary_to=150000),
            Vacancy(title="Senior", url="url3", salary_from=200000, salary_to=300000),
        ]

        # Сортируем с помощью встроенной сортировки Python
        sorted_vacancies = sorted(vacancies, reverse=True)

        assert sorted_vacancies[0].title == "Senior"
        assert sorted_vacancies[1].title == "Middle"
        assert sorted_vacancies[2].title == "Junior"

    def test_file_operations_integration(self, tmp_path):
        """Интеграционный тест операций с файлом"""
        file_path = tmp_path / "test_operations.json"
        saver = JSONSaver(str(file_path))

        # Добавляем несколько вакансий
        for i in range(3):
            vacancy = Vacancy(
                title=f"Dev {i}",
                url=f"url{i}",
                salary_from=100000 + i * 20000,
                salary_to=150000 + i * 20000,
                currency="RUR",
                vacancy_id=str(i)
            )
            saver.add_vacancy(vacancy)

        # Проверяем что все добавлены
        all_vacancies = saver.get_vacancies({})
        assert len(all_vacancies) == 3

        # Удаляем одну
        saver.delete_vacancy("1")

        # Проверяем что осталось 2
        remaining = saver.get_vacancies({})
        assert len(remaining) == 2

        # Проверяем что удалена правильная
        ids = {v['id'] for v in remaining}
        assert "0" in ids
        assert "1" not in ids
        assert "2" in ids