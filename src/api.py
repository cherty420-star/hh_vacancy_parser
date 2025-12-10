import requests
from typing import List, Dict, Any
from .abstract_classes import APIConnector


class HeadHunterAPI(APIConnector):
    """Класс для работы с API HeadHunter"""

    def __init__(self):
        self.__base_url = "https://api.hh.ru/vacancies"
        self.__headers = {'User-Agent': 'HH-User-Agent'}

    def connect(self) -> requests.Session:
        """Метод для подключения к API"""
        session = requests.Session()
        session.headers.update(self.__headers)
        return session

    def get_vacancies(self, keyword: str, per_page: int = 100) -> List[Dict[str, Any]]:
        """
        Получение вакансий по ключевому слову

        Args:
            keyword: Ключевое слово для поиска
            per_page: Количество вакансий на странице

        Returns:
            Список словарей с вакансиями
        """
        session = self.connect()
        params = {
            'text': keyword,
            'per_page': per_page,
            'area': 113,  # Россия
            'only_with_salary': False
        }

        try:
            response = session.get(self.__base_url, params=params)
            response.raise_for_status()

            try:
                data = response.json()
            except ValueError as e:
                print(f"Ошибка при декодировании JSON: {e}")
                return []

            return data.get('items', [])

        except requests.RequestException as e:
            print(f"Ошибка при запросе к API: {e}")
            return []