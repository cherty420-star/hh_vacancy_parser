from abc import ABC, abstractmethod
from typing import Any, List, Dict


class APIConnector(ABC):
    """Абстрактный класс для работы с API сервисов вакансий"""

    @abstractmethod
    def connect(self) -> None:
        """Метод для подключения к API"""
        pass

    @abstractmethod
    def get_vacancies(self, keyword: str, **kwargs) -> List[Dict[str, Any]]:
        """Метод для получения вакансий по ключевому слову"""
        pass


class FileHandler(ABC):
    """Абстрактный класс для работы с файлами"""

    @abstractmethod
    def add_vacancy(self, vacancy: Any) -> None:
        """Добавление вакансии в файл"""
        pass

    @abstractmethod
    def get_vacancies(self, criteria: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Получение вакансий по критериям"""
        pass

    @abstractmethod
    def delete_vacancy(self, vacancy_id: str) -> None:
        """Удаление вакансии по ID"""
        pass