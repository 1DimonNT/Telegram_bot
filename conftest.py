import os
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
