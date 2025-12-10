import sys
sys.path.insert(0, '.')

from src.vacancy import Vacancy

# Проверка создания вакансии
v = Vacancy(title="Test", url="url", salary_from=100000)
print(f"Вакансия создана: {v.title}, зарплата: {v.salary_from}")
print("Все OK!")

# Проверка API
from src.api import HeadHunterAPI
api = HeadHunterAPI()
print(f"API создан: {type(api)}")

# Проверка JSONSaver
from src.file_handlers import JSONSaver
saver = JSONSaver("test.json")
print(f"JSONSaver создан")