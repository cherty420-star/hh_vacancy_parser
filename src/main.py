from src.api import HeadHunterAPI
from src.vacancy import Vacancy
from src.file_handlers import JSONSaver
from src.utils import (filter_vacancies, sort_vacancies,
                       get_top_vacancies, print_vacancies)


def user_interaction():
    """Функция взаимодействия с пользователем"""
    print("=" * 60)
    print("ПАРСЕР ВАКАНСИЙ С HH.RU")
    print("=" * 60)

    # 1. Получение вакансий через API
    search_query = input("\nВведите поисковый запрос (например: Python разработчик): ")

    hh_api = HeadHunterAPI()
    print("\nИщу вакансии...")

    vacancies_data = hh_api.get_vacancies(search_query, per_page=50)
    vacancies_list = Vacancy.cast_to_object_list(vacancies_data)

    print(f"Найдено вакансий: {len(vacancies_list)}")

    # 2. Сохранение в файл
    json_saver = JSONSaver()
    for vacancy in vacancies_list:
        json_saver.add_vacancy(vacancy)

    print("Вакансии сохранены в файл")

    # 3. Фильтрация
    filter_words = input("\nВведите ключевые слова для фильтрации через запятую (или Enter чтобы пропустить): ")
    if filter_words:
        filter_list = [word.strip() for word in filter_words.split(',')]
        filtered_vacancies = filter_vacancies(vacancies_list, filter_list)
        print(f"После фильтрации осталось: {len(filtered_vacancies)} вакансий")
    else:
        filtered_vacancies = vacancies_list

    # 4. Сортировка по зарплате
    sorted_vacancies = sort_vacancies(filtered_vacancies)

    # 5. Выбор топ N
    while True:
        try:
            top_n = int(input("\nСколько вакансий показать в топе? "))
            if top_n > 0:
                break
            print("Введите положительное число")
        except ValueError:
            print("Введите число")

    top_vacancies = get_top_vacancies(sorted_vacancies, top_n)

    # 6. Вывод результата
    print(f"\n{'=' * 60}")
    print(f"ТОП-{top_n} ВАКАНСИЙ ПО ЗАРПЛАТЕ:")
    print_vacancies(top_vacancies)

    # 7. Дополнительный поиск
    keyword = input("\nПоиск по ключевому слову в сохраненных вакансиях (или Enter чтобы выйти): ")
    if keyword:
        saved_vacancies = json_saver.get_vacancies({'keyword': keyword})
        print(f"\nНайдено сохраненных вакансий с ключевым словом '{keyword}': {len(saved_vacancies)}")

        for vacancy_data in saved_vacancies[:5]:  # Показываем первые 5
            print(f"\n- {vacancy_data['title']}")
            salary_from = vacancy_data.get('salary_from', '?')
            salary_to = vacancy_data.get('salary_to', '?')
            print(f"  Зарплата: {salary_from}-{salary_to}")
            print(f"  Ссылка: {vacancy_data['url']}")


if __name__ == "__main__":
    user_interaction()