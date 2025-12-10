from typing import Optional, List, Dict, Any


class Vacancy:
    """Класс для представления вакансии"""

    __slots__ = ('title', 'url', 'salary_from', 'salary_to',
                 'currency', 'description', 'requirements', 'id')

    def __init__(
            self,
            title: str,
            url: str,
            salary_from: Optional[int] = None,
            salary_to: Optional[int] = None,
            currency: Optional[str] = None,
            description: Optional[str] = None,
            requirements: Optional[str] = None,
            vacancy_id: Optional[str] = None
    ):
        self.title = title
        self.url = url
        self.salary_from = salary_from
        self.salary_to = salary_to
        self.currency = currency
        self.description = description
        self.requirements = requirements
        self.id = vacancy_id

        # Валидация данных
        self._validate_data()

    def _validate_data(self) -> None:
        """Приватный метод валидации данных"""
        # Валидация зарплаты
        if self.salary_from is None:
            self.salary_from = 0
        if self.salary_to is None:
            self.salary_to = 0
        if self.currency is None:
            self.currency = "Не указана"

        # Валидация текстовых полей
        if self.description is None:
            self.description = ""
        if self.requirements is None:
            self.requirements = ""

    @property
    def avg_salary(self) -> float:
        """Средняя зарплата для сравнения"""
        if self.salary_from and self.salary_to:
            return (self.salary_from + self.salary_to) / 2
        elif self.salary_from:
            return float(self.salary_from)
        elif self.salary_to:
            return float(self.salary_to)
        return 0.0

    def __str__(self) -> str:
        salary_info = f"{self.salary_from}-{self.salary_to} {self.currency}" \
            if self.salary_from or self.salary_to else "Зарплата не указана"

        desc = self.description[:100] + "..." if len(self.description) > 100 else self.description

        return (f"Вакансия: {self.title}\n"
                f"Ссылка: {self.url}\n"
                f"Зарплата: {salary_info}\n"
                f"Описание: {desc}\n")

    def __eq__(self, other: 'Vacancy') -> bool:
        """Сравнение на равенство по зарплате"""
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.avg_salary == other.avg_salary

    def __lt__(self, other: 'Vacancy') -> bool:
        """Сравнение меньше по зарплате"""
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.avg_salary < other.avg_salary

    def __le__(self, other: 'Vacancy') -> bool:
        """Сравнение меньше или равно по зарплате"""
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.avg_salary <= other.avg_salary

    def __gt__(self, other: 'Vacancy') -> bool:
        """Сравнение больше по зарплате"""
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.avg_salary > other.avg_salary

    def __ge__(self, other: 'Vacancy') -> bool:
        """Сравнение больше или равно по зарплате"""
        if not isinstance(other, Vacancy):
            return NotImplemented
        return self.avg_salary >= other.avg_salary

    @classmethod
    def cast_to_object_list(cls, vacancies_data: List[Dict[str, Any]]) -> List['Vacancy']:
        """Преобразование данных из API в список объектов Vacancy"""
        vacancies = []
        for vacancy_data in vacancies_data:
            salary_data = vacancy_data.get('salary')

            if salary_data:
                salary_from = salary_data.get('from')
                salary_to = salary_data.get('to')
                currency = salary_data.get('currency', 'RUR')
            else:
                salary_from = salary_to = currency = None

            vacancy = cls(
                title=vacancy_data.get('name', 'Без названия'),
                url=vacancy_data.get('alternate_url', ''),
                salary_from=salary_from,
                salary_to=salary_to,
                currency=currency,
                description=vacancy_data.get('snippet', {}).get('requirement', ''),
                requirements=vacancy_data.get('snippet', {}).get('responsibility', ''),
                vacancy_id=vacancy_data.get('id')
            )
            vacancies.append(vacancy)
        return vacancies