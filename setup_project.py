#!/usr/bin/env python3
"""
Установочный скрипт для создания проекта qa-guru-telegram-notifications
Запуск: python setup_project.py
"""

import os


def create_directory(path):
    """Создает директорию, если она не существует"""
    if not os.path.exists(path):
        os.makedirs(path)
        print(f"✅ Создана папка: {path}")
    else:
        print(f"⚠️ Папка уже существует: {path}")


def create_file(filepath, content):
    """Создает файл с содержимым"""
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ Создан файл: {filepath}")


def main():
    print("=" * 60)
    print("🚀 Начинаем создание проекта qa-guru-telegram-notifications")
    print("=" * 60)

    # Создаем корневые файлы
    print("\n📁 Создание корневых файлов...")

    # .gitignore
    gitignore_content = """.venv/
__pycache__/
*.pyc
.pytest_cache/
allure-results/
allure-report/
.idea/
.vscode/
.env
.DS_Store
*.log
notifications/*.json
"""
    create_file(".gitignore", gitignore_content)

    # .env.example
    env_example_content = """# Telegram Bot settings
TELEGRAM_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
"""
    create_file(".env.example", env_example_content)

    # requirements.txt
    requirements_content = """pytest==9.0.2
allure-pytest==2.15.3
selenium==4.41.0
webdriver-manager==4.0.2
python-dotenv==1.2.2
requests==2.32.5
"""
    create_file("requirements.txt", requirements_content)

    # pytest.ini
    pytest_ini_content = """[pytest]
addopts = -v --strict-markers
markers =
    smoke: smoke tests
    regression: regression tests
"""
    create_file("pytest.ini", pytest_ini_content)

    # conftest.py
    conftest_content = '''import os
import pytest
import allure
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.firefox.options import Options as FirefoxOptions

# Загружаем .env файл
load_dotenv()


def pytest_addoption(parser):
    """Добавляем кастомные опции командной строки"""
    parser.addoption(
        "--base-url",
        action="store",
        default="https://demoqa.com",
        help="Base URL for tests"
    )
    parser.addoption(
        "--selenoid-url",
        action="store",
        default="https://ru.selenoid.autotests.cloud/wd/hub",
        help="Selenoid URL (with credentials in .env)"
    )
    parser.addoption(
        "--browser",
        action="store",
        default="chrome",
        choices=["chrome", "firefox"],
        help="Browser to use"
    )
    parser.addoption(
        "--browser-version",
        action="store",
        default="128.0",
        help="Browser version"
    )
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Run in headless mode"
    )
    parser.addoption(
        "--window-size",
        action="store",
        default="1920,1080",
        help="Window size (width,height)"
    )


@pytest.fixture(scope="session")
def base_url(request):
    return request.config.getoption("--base-url")


@pytest.fixture(scope="session")
def selenoid_url(request):
    raw_url = request.config.getoption("--selenoid-url")
    user = os.getenv("SELENOID_USER", "")
    password = os.getenv("SELENOID_PASSWORD", "")

    if user and password and "ru.selenoid.autotests.cloud" in raw_url:
        from urllib.parse import urlparse, urlunparse
        parsed = urlparse(raw_url)
        netloc = f"{user}:{password}@{parsed.hostname}"
        if parsed.port:
            netloc += f":{parsed.port}"
        return urlunparse((parsed.scheme, netloc, parsed.path, parsed.params, parsed.query, parsed.fragment))
    return raw_url


@pytest.fixture(scope="session")
def browser_name(request):
    return request.config.getoption("--browser")


@pytest.fixture(scope="session")
def browser_version(request):
    return request.config.getoption("--browser-version")


@pytest.fixture(scope="session")
def headless_mode(request):
    return request.config.getoption("--headless")


@pytest.fixture(scope="session")
def window_size(request):
    return request.config.getoption("--window-size")


@pytest.fixture(scope="function")
def driver(request, selenoid_url, browser_name, browser_version, headless_mode, window_size):
    is_jenkins = 'JENKINS_URL' in os.environ or 'JENKINS_HOME' in os.environ
    use_remote = is_jenkins or "selenoid" in selenoid_url

    if browser_name == "chrome":
        chrome_options = Options()

        if headless_mode or is_jenkins:
            chrome_options.add_argument("--headless=new")

        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument(f"--window-size={window_size}")

        if use_remote:
            selenoid_capabilities = {
                "browserName": "chrome",
                "browserVersion": browser_version,
                "selenoid:options": {
                    "enableVNC": True,
                    "enableVideo": True,
                    "videoName": f"{request.node.name}.mp4"
                }
            }
            chrome_options.capabilities.update(selenoid_capabilities)

            driver = webdriver.Remote(
                command_executor=selenoid_url,
                options=chrome_options
            )
        else:
            from selenium.webdriver.chrome.service import Service
            from webdriver_manager.chrome import ChromeDriverManager
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=chrome_options)

    elif browser_name == "firefox":
        firefox_options = FirefoxOptions()

        if headless_mode or is_jenkins:
            firefox_options.add_argument("--headless")

        firefox_options.add_argument(f"--window-size={window_size}")

        if use_remote:
            selenoid_capabilities = {
                "browserName": "firefox",
                "browserVersion": browser_version,
                "selenoid:options": {
                    "enableVNC": True,
                    "enableVideo": True,
                    "videoName": f"{request.node.name}.mp4"
                }
            }
            firefox_options.capabilities.update(selenoid_capabilities)

            driver = webdriver.Remote(
                command_executor=selenoid_url,
                options=firefox_options
            )
        else:
            from selenium.webdriver.firefox.service import Service
            from webdriver_manager.firefox import GeckoDriverManager
            service = Service(GeckoDriverManager().install())
            driver = webdriver.Firefox(service=service, options=firefox_options)
    else:
        raise ValueError(f"Browser {browser_name} not supported")

    driver.implicitly_wait(10)
    driver.test_name = request.node.name
    driver.session_id = driver.session_id

    yield driver

    # Вложения для Allure
    allure.attach(
        driver.get_screenshot_as_png(),
        name=f"{driver.test_name}_screenshot",
        attachment_type=allure.attachment_type.PNG
    )
    allure.attach(
        driver.current_url,
        name=f"{driver.test_name}_current_url",
        attachment_type=allure.attachment_type.TEXT
    )
    allure.attach(
        driver.title,
        name=f"{driver.test_name}_page_title",
        attachment_type=allure.attachment_type.TEXT
    )

    driver.quit()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Хук для скриншота при падении"""
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call" and rep.failed:
        if "driver" in item.fixturenames:
            driver = item.funcargs["driver"]
            allure.attach(
                driver.get_screenshot_as_png(),
                name=f"{item.name}_failure_screenshot",
                attachment_type=allure.attachment_type.PNG
            )
'''
    create_file("conftest.py", conftest_content)

    # Создаем папки
    print("\n📁 Создание структуры папок...")
    create_directory("pages")
    create_directory("tests")
    create_directory("data")
    create_directory("utils")
    create_directory("notifications")

    # pages/__init__.py
    create_file("pages/__init__.py", "")

    # pages/registration_page.py
    registration_page_content = '''import time
import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import ElementClickInterceptedException, ElementNotInteractableException


class RegistrationPage:
    FORM_PATH = "/automation-practice-form"

    FIRST_NAME = (By.ID, "firstName")
    LAST_NAME = (By.ID, "lastName")
    EMAIL = (By.ID, "userEmail")
    GENDER_MALE = (By.XPATH, "//label[text()='Male']")
    MOBILE = (By.ID, "userNumber")
    HOBBIES_SPORTS = (By.XPATH, "//label[text()='Sports']")
    ADDRESS = (By.ID, "currentAddress")
    STATE = (By.ID, "state")
    CITY = (By.ID, "city")
    SUBMIT = (By.ID, "submit")

    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, 10)

    @allure.step("Открыть страницу регистрации")
    def open(self):
        url = f"{self.base_url}{self.FORM_PATH}"
        self.driver.get(url)
        self.wait.until(EC.presence_of_element_located((By.ID, "firstName")))
        self.driver.execute_script("""
            var footer = document.querySelector('footer');
            if (footer) footer.remove();
            var fixedban = document.getElementById('fixedban');
            if (fixedban) fixedban.remove();
        """)
        time.sleep(0.5)
        return self

    @allure.step("Заполнить имя: {first_name}")
    def fill_first_name(self, first_name):
        element = self.wait.until(EC.visibility_of_element_located(self.FIRST_NAME))
        element.send_keys(first_name)
        return self

    @allure.step("Заполнить фамилию: {last_name}")
    def fill_last_name(self, last_name):
        self.driver.find_element(*self.LAST_NAME).send_keys(last_name)
        return self

    @allure.step("Заполнить email: {email}")
    def fill_email(self, email):
        self.driver.find_element(*self.EMAIL).send_keys(email)
        return self

    @allure.step("Выбрать пол: Мужской")
    def select_male_gender(self):
        self.driver.find_element(*self.GENDER_MALE).click()
        return self

    @allure.step("Заполнить телефон: {mobile}")
    def fill_mobile(self, mobile):
        self.driver.find_element(*self.MOBILE).send_keys(mobile)
        return self

    @allure.step("Выбрать хобби: Спорт")
    def select_sports_hobby(self):
        element = self.driver.find_element(*self.HOBBIES_SPORTS)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        time.sleep(0.3)
        element.click()
        return self

    @allure.step("Заполнить адрес: {address}")
    def fill_address(self, address):
        element = self.driver.find_element(*self.ADDRESS)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        time.sleep(0.3)
        element.send_keys(address)
        return self

    @allure.step("Выбрать штат: {state}")
    def select_state(self, state):
        element = self.driver.find_element(*self.STATE)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        time.sleep(0.3)
        try:
            element.click()
        except (ElementClickInterceptedException, ElementNotInteractableException):
            self.driver.execute_script("arguments[0].click();", element)
        self.wait.until(EC.element_to_be_clickable((By.XPATH, f"//div[text()='{state}']"))).click()
        return self

    @allure.step("Выбрать город: {city}")
    def select_city(self, city):
        element = self.driver.find_element(*self.CITY)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
        time.sleep(0.3)
        try:
            element.click()
        except (ElementClickInterceptedException, ElementNotInteractableException):
            self.driver.execute_script("arguments[0].click();", element)
        self.wait.until(EC.element_to_be_clickable((By.XPATH, f"//div[text()='{city}']"))).click()
        return self

    @allure.step("Нажать кнопку Submit")
    def submit(self):
        submit_btn = self.driver.find_element(*self.SUBMIT)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", submit_btn)
        time.sleep(0.3)
        try:
            submit_btn.click()
        except (ElementClickInterceptedException, ElementNotInteractableException):
            self.driver.execute_script("arguments[0].click();", submit_btn)
        return self
'''
    create_file("pages/registration_page.py", registration_page_content)

    # tests/__init__.py
    create_file("tests/__init__.py", "")

    # tests/test_registration.py
    test_registration_content = '''import allure
from pages.registration_page import RegistrationPage
from data.user import User, Gender, Hobby


@allure.title('Успешная регистрация студента')
@allure.description('Тест проверяет успешное заполнение формы регистрации на demoqa.com')
@allure.severity(allure.severity_level.CRITICAL)
def test_student_registration(driver, base_url):
    user = User(
        first_name='Alex',
        last_name='Egorov',
        email='alex@egorov.com',
        gender=Gender.MALE,
        mobile='1234567890',
        birth_day=15,
        birth_month='March',
        birth_year=1995,
        subjects=['Maths'],
        hobbies=[Hobby.SPORTS],
        picture='tests/photo.jpg',
        address='Some street 1',
        state='NCR',
        city='Delhi'
    )

    allure.attach(
        f"First Name: {user.first_name}\\n"
        f"Last Name: {user.last_name}\\n"
        f"Email: {user.email}\\n"
        f"Gender: {user.gender.value}\\n"
        f"Mobile: {user.mobile}\\n"
        f"Address: {user.address}\\n"
        f"State: {user.state}\\n"
        f"City: {user.city}\\n",
        name="test_data",
        attachment_type=allure.attachment_type.TEXT
    )

    with allure.step('Открыть страницу регистрации'):
        registration_page = RegistrationPage(driver, base_url)
        registration_page.open()
        allure.attach(driver.get_screenshot_as_png(), name="page_opened", attachment_type=allure.attachment_type.PNG)

    with allure.step('Заполнить персональные данные'):
        registration_page.fill_first_name(user.first_name)
        registration_page.fill_last_name(user.last_name)
        registration_page.fill_email(user.email)
        registration_page.select_male_gender()
        registration_page.fill_mobile(user.mobile)

    with allure.step('Выбрать хобби'):
        registration_page.select_sports_hobby()

    with allure.step('Заполнить адрес'):
        registration_page.fill_address(user.address)

    with allure.step('Выбрать штат и город'):
        registration_page.select_state(user.state)
        registration_page.select_city(user.city)

    with allure.step('Отправить форму'):
        registration_page.submit()
        allure.attach(driver.get_screenshot_as_png(), name="form_submitted", attachment_type=allure.attachment_type.PNG)

    with allure.step('Проверить результат регистрации'):
        assert "Thanks for submitting the form" in driver.page_source, "Не найдено сообщение об успешной регистрации"
        allure.attach(driver.get_screenshot_as_png(), name="registration_success", attachment_type=allure.attachment_type.PNG)
'''
    create_file("tests/test_registration.py", test_registration_content)

    # tests/photo.jpg (создаем пустой файл)
    with open("tests/photo.jpg", 'wb') as f:
        f.write(b'')
    print("✅ Создан файл: tests/photo.jpg")

    # data/__init__.py
    create_file("data/__init__.py", "")

    # data/user.py
    user_content = '''from dataclasses import dataclass
from enum import Enum


class Gender(Enum):
    MALE = 'Male'
    FEMALE = 'Female'
    OTHER = 'Other'


class Hobby(Enum):
    SPORTS = 'Sports'
    READING = 'Reading'
    MUSIC = 'Music'


@dataclass
class User:
    first_name: str
    last_name: str
    email: str
    gender: Gender
    mobile: str
    birth_day: int
    birth_month: str
    birth_year: int
    subjects: list
    hobbies: list
    picture: str
    address: str
    state: str
    city: str

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'
'''
    create_file("data/user.py", user_content)

    # utils/__init__.py
    create_file("utils/__init__.py", "")

    # utils/helpers.py
    helpers_content = '''"""Вспомогательные функции для тестов"""
import allure


def attach_screenshot(driver, name="screenshot"):
    """Добавляет скриншот в Allure отчет"""
    allure.attach(
        driver.get_screenshot_as_png(),
        name=name,
        attachment_type=allure.attachment_type.PNG
    )


def attach_text(content, name="text"):
    """Добавляет текст в Allure отчет"""
    allure.attach(
        content,
        name=name,
        attachment_type=allure.attachment_type.TEXT
    )
'''
    create_file("utils/helpers.py", helpers_content)

    print("\n" + "=" * 60)
    print("✅ Проект успешно создан!")
    print("=" * 60)
    print("\n📌 Следующие шаги:")
    print("1. Создайте виртуальное окружение: python -m venv .venv")
    print("2. Активируйте его: .venv\\Scripts\\activate (Windows) или source .venv/bin/activate (Linux/Mac)")
    print("3. Установите зависимости: pip install -r requirements.txt")
    print("4. Создайте файл .env на основе .env.example и укажите:")
    print("   - TELEGRAM_TOKEN — токен вашего бота")
    print("   - TELEGRAM_CHAT_ID — ID чата для уведомлений")
    print("5. Создайте Telegram бота через @BotFather")
    print("6. Запустите тест: pytest tests/test_registration.py -v --alluredir=allure-results")
    print("7. Сгенерируйте Allure отчет: allure generate allure-results -o allure-report --clean")
    print("8. Настройте Jenkins с отправкой уведомлений")
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()