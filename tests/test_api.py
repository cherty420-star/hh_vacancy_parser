import pytest
import requests
from unittest.mock import patch, MagicMock
from src.api import HeadHunterAPI


def test_headhunter_api_initialization():
    """Тест инициализации класса HeadHunterAPI"""
    api = HeadHunterAPI()

    # Проверка приватных атрибутов
    assert hasattr(api, '_HeadHunterAPI__base_url')
    assert hasattr(api, '_HeadHunterAPI__headers')
    assert api._HeadHunterAPI__base_url == "https://api.hh.ru/vacancies"
    assert 'User-Agent' in api._HeadHunterAPI__headers


def test_connect_method():
    """Тест метода подключения"""
    api = HeadHunterAPI()

    # Проверяем, что метод connect существует
    assert hasattr(api, 'connect')

    # Вызываем метод
    session = api.connect()

    assert isinstance(session, requests.Session)
    assert session.headers['User-Agent'] == 'HH-User-Agent'


@patch('src.api.requests.Session')
def test_get_vacancies_success(mock_session_class):
    """Тест успешного получения вакансий"""
    # Мокаем ответ API
    mock_response = MagicMock()
    mock_response.json.return_value = {
        'items': [
            {'id': '1', 'name': 'Python Developer'},
            {'id': '2', 'name': 'Java Developer'}
        ]
    }
    mock_response.raise_for_status.return_value = None

    mock_session = MagicMock()
    mock_session.get.return_value = mock_response
    mock_session_class.return_value = mock_session

    api = HeadHunterAPI()
    vacancies = api.get_vacancies("Python")

    assert len(vacancies) == 2
    assert vacancies[0]['name'] == 'Python Developer'

    # Проверка параметров запроса
    mock_session.get.assert_called_once()
    call_args = mock_session.get.call_args
    assert call_args[0][0] == "https://api.hh.ru/vacancies"
    assert call_args[1]['params']['text'] == 'Python'
    assert call_args[1]['params']['area'] == 113


@patch('src.api.requests.Session')
def test_get_vacancies_empty_response(mock_session_class):
    """Тест получения пустого ответа"""
    mock_response = MagicMock()
    mock_response.json.return_value = {'items': []}
    mock_response.raise_for_status.return_value = None

    mock_session = MagicMock()
    mock_session.get.return_value = mock_response
    mock_session_class.return_value = mock_session

    api = HeadHunterAPI()
    vacancies = api.get_vacancies("NonExistentSkill")

    assert vacancies == []


@patch('src.api.requests.Session')
def test_get_vacancies_with_per_page(mock_session_class):
    """Тест получения вакансий с указанием количества"""
    mock_response = MagicMock()
    mock_response.json.return_value = {'items': []}
    mock_response.raise_for_status.return_value = None

    mock_session = MagicMock()
    mock_session.get.return_value = mock_response
    mock_session_class.return_value = mock_session

    api = HeadHunterAPI()
    api.get_vacancies("Python", per_page=50)

    call_args = mock_session.get.call_args
    assert call_args[1]['params']['per_page'] == 50


@patch('src.api.requests.Session')
def test_get_vacancies_api_error(mock_session_class):
    """Тест обработки ошибки API"""
    mock_session = MagicMock()
    mock_session.get.side_effect = requests.RequestException("Connection error")
    mock_session_class.return_value = mock_session

    api = HeadHunterAPI()
    vacancies = api.get_vacancies("Python")

    assert vacancies == []


@patch('src.api.requests.Session')
def test_get_vacancies_invalid_json(mock_session_class, capsys):
    """Тест обработки невалидного JSON"""
    mock_response = MagicMock()
    mock_response.json.side_effect = ValueError("Invalid JSON")
    mock_response.raise_for_status.return_value = None

    mock_session = MagicMock()
    mock_session.get.return_value = mock_response
    mock_session_class.return_value = mock_session

    api = HeadHunterAPI()
    vacancies = api.get_vacancies("Python")

    # Проверяем что возвращается пустой список
    assert vacancies == []

    # Проверяем что выведено сообщение об ошибке
    captured = capsys.readouterr()
    assert "Ошибка при декодировании JSON" in captured.out


def test_api_inheritance():
    """Тест наследования от абстрактного класса"""
    api = HeadHunterAPI()

    from src.abstract_classes import APIConnector
    assert isinstance(api, APIConnector)


@patch('src.api.requests.Session')
def test_get_vacancies_without_items_key(mock_session_class):
    """Тест когда в ответе нет ключа 'items'"""
    mock_response = MagicMock()
    mock_response.json.return_value = {}  # Нет ключа 'items'
    mock_response.raise_for_status.return_value = None

    mock_session = MagicMock()
    mock_session.get.return_value = mock_response
    mock_session_class.return_value = mock_session

    api = HeadHunterAPI()
    vacancies = api.get_vacancies("Python")

    assert vacancies == []


@patch('src.api.requests.Session')
def test_get_vacancies_status_code_error(mock_session_class):
    """Тест обработки ошибки статус-кода"""
    mock_response = MagicMock()
    mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")

    mock_session = MagicMock()
    mock_session.get.return_value = mock_response
    mock_session_class.return_value = mock_session

    api = HeadHunterAPI()
    vacancies = api.get_vacancies("Python")

    assert vacancies == []