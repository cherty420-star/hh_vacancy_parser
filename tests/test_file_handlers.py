import pytest
import json
import os
from src.file_handlers import JSONSaver
from src.vacancy import Vacancy


def test_json_saver_initialization():
    """Тест инициализации JSONSaver"""
    saver = JSONSaver()

    # Проверка приватного атрибута
    assert hasattr(saver, '_JSONSaver__filename')
    assert saver._JSONSaver__filename == "data/vacancies.json"

    # С кастомным именем файла
    custom_saver = JSONSaver("test_custom.json")
    assert custom_saver._JSONSaver__filename == "test_custom.json"


def test_json_saver_directory_creation(tmp_path):
    """Тест создания директории"""
    file_path = tmp_path / "subdir" / "vacancies.json"
    saver = JSONSaver(str(file_path))

    # Директория должна быть создана
    assert os.path.exists(os.path.dirname(file_path))


def test_add_vacancy_to_empty_file(empty_json_file):
    """Тест добавления вакансии в пустой файл"""
    saver = JSONSaver(str(empty_json_file))
    vacancy = Vacancy(
        title="Python Developer",
        url="https://hh.ru/vacancy/1",
        salary_from=100000,
        salary_to=150000,
        currency="RUR",
        vacancy_id="123"
    )

    saver.add_vacancy(vacancy)

    # Читаем файл и проверяем
    with open(empty_json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    assert len(data) == 1
    assert data[0]['title'] == "Python Developer"
    assert data[0]['id'] == "123"


def test_add_duplicate_vacancy(temp_json_file):
    """Тест добавления дубликата вакансии"""
    saver = JSONSaver(str(temp_json_file))

    # Читаем начальные данные
    with open(temp_json_file, 'r', encoding='utf-8') as f:
        initial_data = json.load(f)

    # Пытаемся добавить вакансию с таким же ID
    duplicate_vacancy = Vacancy(
        title="Python Developer Duplicate",
        url="https://hh.ru/vacancy/999",
        salary_from=200000,
        salary_to=250000,
        currency="RUR",
        vacancy_id="1"  # Такой же ID как в фикстуре
    )

    saver.add_vacancy(duplicate_vacancy)

    # Читаем данные после попытки добавления
    with open(temp_json_file, 'r', encoding='utf-8') as f:
        after_data = json.load(f)

    # Дубликат не должен быть добавлен
    assert len(after_data) == len(initial_data)
    assert after_data[0]['title'] == "Python Developer"  # Оригинальное название


def test_get_vacancies_by_keyword(temp_json_file):
    """Тест поиска вакансий по ключевому слову"""
    saver = JSONSaver(str(temp_json_file))

    # Добавим еще одну вакансию
    vacancy2 = Vacancy(
        title="Java Developer",
        url="https://hh.ru/vacancy/2",
        salary_from=120000,
        salary_to=180000,
        currency="RUR",
        description="Java программист",
        vacancy_id="2"
    )
    saver.add_vacancy(vacancy2)

    # Поиск по ключевому слову "Python"
    results = saver.get_vacancies({'keyword': 'Python'})
    assert len(results) == 1
    assert results[0]['title'] == "Python Developer"

    # Поиск по ключевому слову "Java"
    results = saver.get_vacancies({'keyword': 'Java'})
    assert len(results) == 1
    assert results[0]['title'] == "Java Developer"

    # Поиск по несуществующему слову
    results = saver.get_vacancies({'keyword': 'C++'})
    assert len(results) == 0


def test_get_vacancies_by_salary(temp_json_file):
    """Тест поиска вакансий по зарплате"""
    saver = JSONSaver(str(temp_json_file))

    # Добавим вакансии с разными зарплатами
    vacancy2 = Vacancy(
        title="Senior Developer",
        url="https://hh.ru/vacancy/3",
        salary_from=200000,
        salary_to=300000,
        currency="RUR",
        vacancy_id="3"
    )
    vacancy3 = Vacancy(
        title="Junior Developer",
        url="https://hh.ru/vacancy/4",
        salary_from=50000,
        salary_to=80000,
        currency="RUR",
        vacancy_id="4"
    )

    saver.add_vacancy(vacancy2)
    saver.add_vacancy(vacancy3)

    # Поиск с минимальной зарплатой 150000
    results = saver.get_vacancies({'salary_min': 150000})
    # Должно найти Senior (200-300k) и Python (100-150k)
    # Junior (50-80k) не должен найтись
    assert len(results) == 2

    # Проверим что найденные вакансии правильные
    titles = {v['title'] for v in results}
    assert "Python Developer" in titles
    assert "Senior Developer" in titles
    assert "Junior Developer" not in titles

    # Поиск с минимальной зарплатой 250000
    results = saver.get_vacancies({'salary_min': 250000})
    assert len(results) == 1  # Только Senior
    assert results[0]['title'] == "Senior Developer"


def test_get_vacancies_multiple_criteria(temp_json_file):
    """Тест поиска по нескольким критериям"""
    saver = JSONSaver(str(temp_json_file))

    results = saver.get_vacancies({
        'keyword': 'Developer',
        'salary_min': 90000
    })

    # Должна найтись оригинальная вакансия (100-150k)
    assert len(results) >= 1


def test_delete_vacancy(temp_json_file):
    """Тест удаления вакансии"""
    saver = JSONSaver(str(temp_json_file))

    # Проверяем начальное состояние
    with open(temp_json_file, 'r', encoding='utf-8') as f:
        initial_data = json.load(f)
    initial_count = len(initial_data)

    # Удаляем вакансию с ID "1"
    saver.delete_vacancy("1")

    # Проверяем конечное состояние
    with open(temp_json_file, 'r', encoding='utf-8') as f:
        after_data = json.load(f)

    assert len(after_data) == initial_count - 1
    assert all(v['id'] != "1" for v in after_data)


def test_delete_nonexistent_vacancy(temp_json_file):
    """Тест удаления несуществующей вакансии"""
    saver = JSONSaver(str(temp_json_file))

    with open(temp_json_file, 'r', encoding='utf-8') as f:
        initial_data = json.load(f)

    # Удаляем несуществующую вакансию
    saver.delete_vacancy("999")

    with open(temp_json_file, 'r', encoding='utf-8') as f:
        after_data = json.load(f)

    # Данные не должны измениться
    assert len(after_data) == len(initial_data)


def test_load_nonexistent_file(tmp_path):
    """Тест загрузки несуществующего файла"""
    file_path = tmp_path / "nonexistent.json"
    saver = JSONSaver(str(file_path))

    # Должен вернуть пустой список
    vacancies = saver.get_vacancies({})
    assert vacancies == []


def test_save_and_load_integrity(tmp_path):
    """Тест целостности при сохранении и загрузке"""
    file_path = tmp_path / "test.json"
    saver = JSONSaver(str(file_path))

    # Создаем и добавляем вакансии
    vacancies_to_add = []
    for i in range(3):
        vacancy = Vacancy(
            title=f"Developer {i}",
            url=f"https://hh.ru/vacancy/{i}",
            salary_from=100000 + i * 20000,
            salary_to=150000 + i * 20000,
            currency="RUR",
            description=f"Description {i}",
            vacancy_id=str(i)
        )
        vacancies_to_add.append(vacancy)
        saver.add_vacancy(vacancy)

    # Загружаем и проверяем
    loaded = saver.get_vacancies({})

    assert len(loaded) == 3
    for i in range(3):
        assert loaded[i]['title'] == f"Developer {i}"
        assert loaded[i]['salary_from'] == 100000 + i * 20000


def test_json_saver_inheritance():
    """Тест наследования от абстрактного класса"""
    saver = JSONSaver()
    from src.abstract_classes import FileHandler
    assert isinstance(saver, FileHandler)


def test_file_encoding_preservation(tmp_path):
    """Тест сохранения кириллицы в файле"""
    file_path = tmp_path / "cyrillic.json"
    saver = JSONSaver(str(file_path))

    vacancy = Vacancy(
        title="Разработчик Python",
        url="https://hh.ru/vacancy/1",
        salary_from=100000,
        salary_to=150000,
        currency="RUR",
        description="Работа с кириллицей",
        vacancy_id="1"
    )

    saver.add_vacancy(vacancy)

    # Проверяем что файл читается с правильной кодировкой
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    assert data[0]['title'] == "Разработчик Python"
    assert data[0]['description'] == "Работа с кириллицей"