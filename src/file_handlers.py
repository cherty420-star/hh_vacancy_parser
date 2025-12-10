import json
import os
from typing import List, Dict, Any
from .abstract_classes import FileHandler
from .vacancy import Vacancy


class JSONSaver(FileHandler):
    """Класс для сохранения вакансий в JSON файл"""

    def __init__(self, filename: str = "data/vacancies.json"):
        self.__filename = filename
        self.__ensure_directory()

    def __ensure_directory(self) -> None:
        """Создание директории, если её нет"""
        directory = os.path.dirname(self.__filename)
        if directory:  # Проверяем, что путь не пустой
            os.makedirs(directory, exist_ok=True)

    def add_vacancy(self, vacancy: Vacancy) -> None:
        """Добавление вакансии в файл"""
        vacancies = self._load_vacancies()

        # Проверка на дубликаты по ID
        if vacancy.id and any(v.get('id') == vacancy.id for v in vacancies):
            return

        vacancy_dict = {
            'title': vacancy.title,
            'url': vacancy.url,
            'salary_from': vacancy.salary_from,
            'salary_to': vacancy.salary_to,
            'currency': vacancy.currency,
            'description': vacancy.description,
            'requirements': vacancy.requirements,
            'id': vacancy.id
        }

        vacancies.append(vacancy_dict)
        self._save_vacancies(vacancies)

    def get_vacancies(self, criteria: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Получение вакансий по критериям"""
        vacancies = self._load_vacancies()
        filtered = []

        for vacancy in vacancies:
            match = True
            for key, value in criteria.items():
                if key == 'keyword' and value:
                    text = f"{vacancy.get('title', '')} {vacancy.get('description', '')}".lower()
                    if value.lower() not in text:
                        match = False
                        break
                elif key == 'salary_min' and value:
                    salary_to = vacancy.get('salary_to', 0)
                    if salary_to < value:
                        match = False
                        break

            if match:
                filtered.append(vacancy)

        return filtered

    def delete_vacancy(self, vacancy_id: str) -> None:
        """Удаление вакансии по ID"""
        vacancies = self._load_vacancies()
        vacancies = [v for v in vacancies if v.get('id') != vacancy_id]
        self._save_vacancies(vacancies)

    def _load_vacancies(self) -> List[Dict[str, Any]]:
        """Приватный метод загрузки вакансий из файла"""
        try:
            if os.path.exists(self.__filename):
                with open(self.__filename, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            pass
        return []

    def _save_vacancies(self, vacancies: List[Dict[str, Any]]) -> None:
        """Приватный метод сохранения вакансий в файл"""
        with open(self.__filename, 'w', encoding='utf-8') as f:
            json.dump(vacancies, f, ensure_ascii=False, indent=2)