import pytest
from src.vacancy import Vacancy


def test_vacancy_validation_on_init():
    """Тест валидации при инициализации"""
    vacancy = Vacancy(
        title="Test",
        url="url",
        salary_from=None,
        salary_to=None,
        currency=None
    )

    # Проверка, что валидация сработала
    assert vacancy.salary_from == 0
    assert vacancy.salary_to == 0
    assert vacancy.currency == "Не указана"


@pytest.mark.parametrize("salary_from,salary_to,expected_avg", [
    (100000, 150000, 125000.0),
    (100000, None, 100000.0),
    (None, 150000, 150000.0),
    (None, None, 0.0),
    (0, 0, 0.0),
])
def test_avg_salary_parametrized(salary_from, salary_to, expected_avg):
    """Параметризованный тест средней зарплаты"""
    vacancy = Vacancy(
        title="Test",
        url="url",
        salary_from=salary_from,
        salary_to=salary_to
    )
    assert vacancy.avg_salary == expected_avg


def test_vacancy_equality():
    """Тест равенства вакансий"""
    v1 = Vacancy(title="A", url="url1", salary_from=100000, salary_to=150000)
    v2 = Vacancy(title="A", url="url1", salary_from=100000, salary_to=150000)
    v3 = Vacancy(title="B", url="url2", salary_from=100000, salary_to=150000)

    # Вакансии с одинаковыми зарплатами должны быть равны по зарплате
    assert v1 == v3  # Должны быть равны по зарплате
    assert v1 == v2  # И по зарплате, и по всем полям


def test_vacancy_sorting():
    """Тест сортировки вакансий"""
    vacancies = [
        Vacancy(title="Low", url="url1", salary_from=50000, salary_to=60000),
        Vacancy(title="High", url="url2", salary_from=200000, salary_to=250000),
        Vacancy(title="Medium", url="url3", salary_from=100000, salary_to=120000),
        Vacancy(title="NoSalary", url="url4"),
    ]

    sorted_vacancies = sorted(vacancies, reverse=True)

    assert sorted_vacancies[0].title == "High"
    assert sorted_vacancies[1].title == "Medium"
    assert sorted_vacancies[2].title == "Low"
    assert sorted_vacancies[3].title == "NoSalary"