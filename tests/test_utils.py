import pytest
from src.utils import (
    filter_vacancies,
    get_vacancies_by_salary,
    sort_vacancies,
    get_top_vacancies,
    print_vacancies
)
from src.vacancy import Vacancy
from io import StringIO
import sys


@pytest.fixture
def sample_vacancies():
    """Фикстура с тестовыми вакансиями"""
    return [
        Vacancy(
            title="Python Developer",
            url="url1",
            salary_from=100000,
            salary_to=150000,
            description="Разработка на Python и Django",
            requirements="Опыт работы с Python"
        ),
        Vacancy(
            title="Java Developer",
            url="url2",
            salary_from=120000,
            salary_to=180000,
            description="Разработка на Java Spring",
            requirements="Знание Java"
        ),
        Vacancy(
            title="Frontend Developer",
            url="url3",
            salary_from=80000,
            salary_to=120000,
            description="Разработка на React",
            requirements="JavaScript, React"
        ),
        Vacancy(
            title="DevOps Engineer",  # Нет "Developer" в названии
            url="url4",
            salary_from=150000,
            salary_to=200000,
            description="Работа с Docker и Kubernetes",
            requirements="Linux, Docker"
        ),
    ]


def test_filter_vacancies_with_keywords(sample_vacancies):
    """Тест фильтрации по ключевым словам"""
    # Фильтр по "Python" - должно найти только Python Developer
    filtered = filter_vacancies(sample_vacancies, ["Python"])
    assert len(filtered) == 1
    assert filtered[0].title == "Python Developer"

    # Фильтр по "Developer" - должно найти три вакансии
    filtered = filter_vacancies(sample_vacancies, ["Developer"])
    assert len(filtered) == 3

    # Фильтр по "Java" - найдет Java Developer и Frontend Developer
    # (потому что "Java" содержится в "JavaScript")
    filtered = filter_vacancies(sample_vacancies, ["Java"])
    assert len(filtered) == 2

    # Фильтр по "Spring" - должно найти только Java Developer
    filtered = filter_vacancies(sample_vacancies, ["Spring"])
    assert len(filtered) == 1
    assert filtered[0].title == "Java Developer"

    # Фильтр по "React" - должно найти только Frontend Developer
    filtered = filter_vacancies(sample_vacancies, ["React"])
    assert len(filtered) == 1
    assert filtered[0].title == "Frontend Developer"


def test_filter_vacancies_no_keywords(sample_vacancies):
    """Тест фильтрации без ключевых слов"""
    filtered = filter_vacancies(sample_vacancies, [])
    assert len(filtered) == len(sample_vacancies)


def test_filter_vacancies_case_insensitive(sample_vacancies):
    """Тест нечувствительности к регистру"""
    filtered = filter_vacancies(sample_vacancies, ["python"])
    assert len(filtered) == 1
    assert filtered[0].title == "Python Developer"


def test_filter_vacancies_no_matches(sample_vacancies):
    """Тест когда нет совпадений"""
    filtered = filter_vacancies(sample_vacancies, ["C++", "Ruby"])
    assert len(filtered) == 0


def test_get_vacancies_by_salary_valid_range(sample_vacancies):
    """Тест фильтрации по диапазону зарплат"""
    # Диапазон 90000-160000
    ranged = get_vacancies_by_salary(sample_vacancies, "90000-160000")

    # Средние зарплаты:
    # - Python: (100000 + 150000) / 2 = 125000 ✓
    # - Java: (120000 + 180000) / 2 = 150000 ✓
    # - Frontend: (80000 + 120000) / 2 = 100000 ✓
    # - DevOps: (150000 + 200000) / 2 = 175000 ✗ (больше 160000)

    # Должно найтись 3 вакансии (Python, Java, Frontend)
    assert len(ranged) == 3

    titles = {v.title for v in ranged}
    assert "Python Developer" in titles
    assert "Java Developer" in titles
    assert "Frontend Developer" in titles
    assert "DevOps Engineer" not in titles


def test_get_vacancies_by_salary_no_range(sample_vacancies):
    """Тест без указания диапазона"""
    ranged = get_vacancies_by_salary(sample_vacancies, "")
    assert len(ranged) == len(sample_vacancies)


def test_get_vacancies_by_salary_invalid_format(sample_vacancies, capsys):
    """Тест с неверным форматом диапазона"""
    ranged = get_vacancies_by_salary(sample_vacancies, "not-a-range")

    # Должен вернуть все вакансии
    assert len(ranged) == len(sample_vacancies)

    # Должно вывести сообщение об ошибке
    captured = capsys.readouterr()
    assert "Неверный формат" in captured.out


def test_get_vacancies_by_salary_edge_cases():
    """Тест граничных случаев фильтрации по зарплате"""
    vacancies = [
        Vacancy(title="A", url="url1", salary_from=100000, salary_to=150000),
        Vacancy(title="B", url="url2", salary_from=0, salary_to=100000),
        Vacancy(title="C", url="url3"),  # Нет зарплаты (avg_salary = 0)
    ]

    # Диапазон 50000-120000
    ranged = get_vacancies_by_salary(vacancies, "50000-120000")

    # Вакансия A: средняя 125000 - не входит
    # Вакансия B: средняя 50000 - входит
    # Вакансия C: средняя 0 - не входит

    assert len(ranged) == 1
    assert ranged[0].title == "B"


def test_sort_vacancies(sample_vacancies):
    """Тест сортировки вакансий"""
    sorted_list = sort_vacancies(sample_vacancies)

    # Проверяем порядок по убыванию средней зарплаты
    # DevOps: 175000, Java: 150000, Python: 125000, Frontend: 100000
    assert sorted_list[0].title == "DevOps Engineer"
    assert sorted_list[1].title == "Java Developer"
    assert sorted_list[2].title == "Python Developer"
    assert sorted_list[3].title == "Frontend Developer"


def test_sort_vacancies_empty_list():
    """Тест сортировки пустого списка"""
    sorted_list = sort_vacancies([])
    assert sorted_list == []


def test_sort_vacancies_single_item():
    """Тест сортировки одного элемента"""
    vacancy = Vacancy(title="Test", url="url", salary_from=100000)
    sorted_list = sort_vacancies([vacancy])
    assert sorted_list == [vacancy]


def test_get_top_vacancies(sample_vacancies):
    """Тест получения топ N вакансий"""
    sorted_vacancies = sort_vacancies(sample_vacancies)

    # Топ 2
    top_2 = get_top_vacancies(sorted_vacancies, 2)
    assert len(top_2) == 2
    assert top_2[0].title == "DevOps Engineer"
    assert top_2[1].title == "Java Developer"

    # Топ 0
    top_0 = get_top_vacancies(sorted_vacancies, 0)
    assert len(top_0) == 0

    # Топ больше чем количество вакансий
    top_10 = get_top_vacancies(sorted_vacancies, 10)
    assert len(top_10) == 4


def test_get_top_vacancies_empty_list():
    """Тест получения топ N из пустого списка"""
    top = get_top_vacancies([], 5)
    assert top == []


def test_get_top_vacancies_negative_n():
    """Тест с отрицательным N"""
    vacancy = Vacancy(title="Test", url="url")
    top = get_top_vacancies([vacancy], -1)
    assert top == []


def test_print_vacancies(sample_vacancies, capsys):
    """Тест вывода вакансий"""
    print_vacancies(sample_vacancies[:2])

    captured = capsys.readouterr()
    output = captured.out

    # Проверяем что вывод содержит нужную информацию
    assert "Python Developer" in output
    assert "Java Developer" in output
    assert "100000-150000" in output
    assert "120000-180000" in output
    assert "=" * 60 in output  # Разделитель


def test_print_vacancies_empty_list(capsys):
    """Тест вывода пустого списка"""
    print_vacancies([])

    captured = capsys.readouterr()
    assert "Вакансии не найдены" in captured.out


def test_print_vacancies_with_none_salary():
    """Тест вывода вакансии без зарплаты"""
    vacancy = Vacancy(title="Intern", url="url")

    import io
    import sys

    old_stdout = sys.stdout
    sys.stdout = io.StringIO()

    try:
        print_vacancies([vacancy])
        output = sys.stdout.getvalue()
        assert "Зарплата не указана" in output
    finally:
        sys.stdout = old_stdout


def test_integration_filter_sort_top(sample_vacancies):
    """Интеграционный тест: фильтрация + сортировка + топ"""
    # 1. Фильтрация по "Developer"
    filtered = filter_vacancies(sample_vacancies, ["Developer"])
    assert len(filtered) == 3

    # 2. Сортировка
    sorted_vac = sort_vacancies(filtered)
    assert sorted_vac[0].title == "Java Developer"  # 150k
    assert sorted_vac[1].title == "Python Developer"  # 125k
    assert sorted_vac[2].title == "Frontend Developer"  # 100k

    # 3. Топ 2
    top = get_top_vacancies(sorted_vac, 2)
    assert len(top) == 2
    assert top[0].title == "Java Developer"
    assert top[1].title == "Python Developer"