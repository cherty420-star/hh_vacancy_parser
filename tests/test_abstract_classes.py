import pytest
from abc import ABC, abstractmethod
from src.abstract_classes import APIConnector, FileHandler


def test_abstract_api_connector():
    """Тест, что APIConnector является абстрактным классом"""
    assert issubclass(APIConnector, ABC)

    # Проверка, что методы абстрактные
    assert 'connect' in APIConnector.__abstractmethods__
    assert 'get_vacancies' in APIConnector.__abstractmethods__

    # Проверка, что нельзя создать экземпляр абстрактного класса
    with pytest.raises(TypeError):
        APIConnector()


def test_abstract_file_handler():
    """Тест, что FileHandler является абстрактным классом"""
    assert issubclass(FileHandler, ABC)

    # Проверка абстрактных методов
    abstract_methods = FileHandler.__abstractmethods__
    assert 'add_vacancy' in abstract_methods
    assert 'get_vacancies' in abstract_methods
    assert 'delete_vacancy' in abstract_methods

    with pytest.raises(TypeError):
        FileHandler()


class ConcreteAPIConnector(APIConnector):
    """Конкретная реализация для тестов"""

    def connect(self):
        pass

    def get_vacancies(self, keyword: str, **kwargs):
        return []


class ConcreteFileHandler(FileHandler):
    """Конкретная реализация для тестов"""

    def add_vacancy(self, vacancy):
        pass

    def get_vacancies(self, criteria):
        return []

    def delete_vacancy(self, vacancy_id):
        pass


def test_concrete_implementations():
    """Тест создания конкретных реализаций"""
    api = ConcreteAPIConnector()
    file_handler = ConcreteFileHandler()

    assert isinstance(api, APIConnector)
    assert isinstance(file_handler, FileHandler)

    # Проверка вызова методов
    assert api.get_vacancies("test") == []
    assert file_handler.get_vacancies({}) == []