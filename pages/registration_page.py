import time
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
