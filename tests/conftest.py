import pytest
import json
import os
from typing import Dict, List, Any
from src.vacancy import Vacancy


@pytest.fixture
def sample_vacancy_data() -> Dict[str, Any]:
    """Фикстура с данными вакансии из API HH"""
    return {
        "id": "123456",
        "name": "Python Developer",
        "alternate_url": "https://hh.ru/vacancy/123456",
        "salary": {
            "from": 100000,
            "to": 150000,
            "currency": "RUR"
        },
        "snippet": {
            "requirement": "Опыт работы от 3 лет. Знание Django.",
            "responsibility": "Разработка backend части."
        }
    }


@pytest.fixture
def vacancy_without_salary() -> Dict[str, Any]:
    """Фикстура с данными вакансии без зарплаты"""
    return {
        "id": "789012",
        "name": "Junior Python Developer",
        "alternate_url": "https://hh.ru/vacancy/789012",
        "salary": None,
        "snippet": {
            "requirement": "Базовые знания Python.",
            "responsibility": "Помощь в разработке."
        }
    }


@pytest.fixture
def vacancy_list_data() -> List[Dict[str, Any]]:
    """Фикстура со списком данных вакансий"""
    return [
        {
            "id": "1",
            "name": "Python Developer",
            "alternate_url": "https://hh.ru/vacancy/1",
            "salary": {"from": 100000, "to": 150000, "currency": "RUR"},
            "snippet": {"requirement": "Python 3+", "responsibility": "Разработка"}
        },
        {
            "id": "2",
            "name": "Java Developer",
            "alternate_url": "https://hh.ru/vacancy/2",
            "salary": {"from": 120000, "to": 180000, "currency": "RUR"},
            "snippet": {"requirement": "Java 8+", "responsibility": "Разработка"}
        },
        {
            "id": "3",
            "name": "JavaScript Developer",
            "alternate_url": "https://hh.ru/vacancy/3",
            "salary": None,
            "snippet": {"requirement": "React", "responsibility": "Frontend"}
        }
    ]


@pytest.fixture
def vacancy_objects() -> List[Vacancy]:
    """Фикстура с объектами вакансий"""
    return [
        Vacancy(
            title="Python Developer",
            url="https://hh.ru/vacancy/1",
            salary_from=100000,
            salary_to=150000,
            currency="RUR",
            description="Python 3+",
            requirements="Разработка"
        ),
        Vacancy(
            title="Java Developer",
            url="https://hh.ru/vacancy/2",
            salary_from=120000,
            salary_to=180000,
            currency="RUR",
            description="Java 8+",
            requirements="Разработка"
        ),
        Vacancy(
            title="JS Developer",
            url="https://hh.ru/vacancy/3",
            salary_from=None,
            salary_to=None,
            description="React",
            requirements="Frontend"
        )
    ]


@pytest.fixture
def temp_json_file(tmp_path):
    """Фикстура для временного JSON файла"""
    file_path = tmp_path / "test_vacancies.json"
    test_data = [
        {
            "id": "1",
            "title": "Python Developer",
            "url": "https://hh.ru/vacancy/1",
            "salary_from": 100000,
            "salary_to": 150000,
            "currency": "RUR",
            "description": "Python разработчик"
        }
    ]
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(test_data, f, ensure_ascii=False, indent=2)
    return file_path


@pytest.fixture
def empty_json_file(tmp_path):
    """Фикстура для пустого JSON файла"""
    file_path = tmp_path / "empty_vacancies.json"
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump([], f)
    return file_path