import pytest
from unittest.mock import patch, MagicMock
from io import StringIO
import sys
from src.main import user_interaction


class TestMain:
    """Тесты главного модуля"""

    @patch('src.main.HeadHunterAPI')
    @patch('src.main.Vacancy.cast_to_object_list')
    @patch('src.main.JSONSaver')
    @patch('builtins.input')
    def test_user_interaction_full_flow(
            self, mock_input, mock_json_saver, mock_cast, mock_hh_api
    ):
        """Тест полного потока взаимодействия с пользователем"""
        # Настройка моков
        mock_api_instance = MagicMock()
        mock_hh_api.return_value = mock_api_instance

        # Мок данных API
        mock_api_instance.get_vacancies.return_value = [
            {'id': '1', 'name': 'Python Dev'}
        ]

        # Мок преобразования
        mock_vacancy = MagicMock()
        mock_vacancy.title = "Python Dev"
        mock_vacancy.url = "url"
        mock_vacancy.salary_from = 100000
        mock_vacancy.salary_to = 150000
        mock_vacancy._currency = "RUR"
        mock_vacancy._description = "Test"
        mock_vacancy._requirements = "Test"
        mock_vacancy._id = "1"

        mock_cast.return_value = [mock_vacancy]

        # Мок JSONSaver
        mock_saver_instance = MagicMock()
        mock_json_saver.return_value = mock_saver_instance

        # Симулируем ввод пользователя
        input_responses = [
            "Python",  # поисковый запрос
            "React",  # фильтр (пропускаем)
            "3",  # топ N
            "",  # дополнительный поиск (выход)
        ]
        mock_input.side_effect = input_responses

        # Захватываем вывод
        with patch('sys.stdout', new=StringIO()) as fake_output:
            user_interaction()

        # Проверяем вызовы
        mock_hh_api.assert_called_once()
        mock_api_instance.get_vacancies.assert_called_once_with("Python", per_page=50)
        mock_json_saver.assert_called_once()
        assert mock_saver_instance.add_vacancy.call_count == 1

    @patch('builtins.input')
    def test_user_interaction_invalid_top_n(self, mock_input):
        """Тест с некорректным вводом top N"""
        # Настройка моков
        with patch('src.main.HeadHunterAPI') as mock_hh_api, \
                patch('src.main.Vacancy.cast_to_object_list') as mock_cast, \
                patch('src.main.JSONSaver'):
            mock_api_instance = MagicMock()
            mock_api_instance.get_vacancies.return_value = []
            mock_hh_api.return_value = mock_api_instance
            mock_cast.return_value = []

            # Симулируем ввод: сначала некорректный, потом корректный
            input_responses = [
                "Python",  # поиск
                "",  # фильтр
                "abc",  # некорректный top N
                "-5",  # отрицательный top N
                "3",  # корректный top N
                "",  # выход
            ]
            mock_input.side_effect = input_responses

            # Запускаем без ошибок
            user_interaction()

            # Должно быть 4 вызова input для top N (включая повторные попытки)
            assert mock_input.call_count == 6