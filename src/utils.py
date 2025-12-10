from typing import List
from .vacancy import Vacancy


def filter_vacancies(vacancies: List[Vacancy], filter_words: List[str]) -> List[Vacancy]:
    """Фильтрация вакансий по ключевым словам"""
    if not filter_words:
        return vacancies

    filtered = []
    for vacancy in vacancies:
        # Собираем весь текст для поиска
        text = f"{vacancy.title} {vacancy.description} {vacancy.requirements}".lower()

        # Проверяем, что хотя бы одно ключевое слово присутствует
        # Приводим к нижнему регистру для case-insensitive поиска
        filter_words_lower = [word.lower() for word in filter_words]
        text_lower = text.lower()

        if any(word in text_lower for word in filter_words_lower):
            filtered.append(vacancy)

    return filtered


def get_vacancies_by_salary(vacancies: List[Vacancy], salary_range: str) -> List[Vacancy]:
    """Получение вакансий по диапазону зарплат"""
    if not salary_range or salary_range.strip() == "":
        return vacancies

    try:
        # Парсим диапазон
        parts = salary_range.split('-')
        if len(parts) != 2:
            raise ValueError

        min_salary, max_salary = map(int, parts)

        ranged = []
        for vacancy in vacancies:
            # Получаем зарплату для сравнения
            # Используем среднюю зарплату для упрощения
            avg_salary = vacancy.avg_salary

            # Проверяем, попадает ли средняя зарплата в диапазон
            if min_salary <= avg_salary <= max_salary:
                ranged.append(vacancy)

        return ranged
    except ValueError:
        print("Неверный формат диапазона зарплат. Используйте: '100000-150000'")
        return vacancies


def sort_vacancies(vacancies: List[Vacancy]) -> List[Vacancy]:
    """Сортировка вакансий по убыванию зарплаты"""
    return sorted(vacancies, reverse=True)


def get_top_vacancies(vacancies: List[Vacancy], top_n: int) -> List[Vacancy]:
    """Получение топ N вакансий"""
    return vacancies[:top_n] if top_n > 0 else []


def print_vacancies(vacancies: List[Vacancy]) -> None:
    """Вывод вакансий в читаемом формате"""
    if not vacancies:
        print("Вакансии не найдены")
        return

    for i, vacancy in enumerate(vacancies, 1):
        print(f"\n{'=' * 60}")
        print(f"Вакансия #{i}")
        print(str(vacancy))