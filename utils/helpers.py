"""Вспомогательные функции для тестов"""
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
