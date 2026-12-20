import os

from dotenv import load_dotenv
from playwright.sync_api import Page, expect

load_dotenv()
BASE_URL = os.getenv("BASE_URL", "https://qa-scooter.praktikum-services.ru")


def open_order_form(page: Page) -> None:
    """Открывает сайт и первую страницу формы заказа."""
    page.goto(BASE_URL)
    page.get_by_role("button", name="Заказать").first.click()
    expect(page.get_by_text("Для кого самокат")).to_be_visible()


def fill_delivery_step(
    page: Page,
    phone: str = "+79991234567",
    leave_phone_empty: bool = False,
) -> None:
    """Заполняет первый шаг формы («Для кого самокат»)."""
    page.get_by_placeholder("Имя").fill("Алиса")
    page.get_by_placeholder("Фамилия").fill("Смирнова")
    page.get_by_placeholder("Адрес").fill("ул. Строителей, 1")
    page.get_by_placeholder("Станция метро").fill("Черёмушки")
    page.get_by_text("Новые Черёмушки").click()  # клик ждёт подсказку до 30 с
    if not leave_phone_empty:
        page.get_by_placeholder("Телефон").fill(phone)


def fill_rental_step(page: Page) -> None:
    """Заполняет второй шаг формы («Про аренду») и отправляет заказ."""
    expect(page.get_by_text("Про аренду")).to_be_visible()

    # Дата доставки — обязательное поле: открываем календарь и берём сегодняшнюю
    page.get_by_placeholder("Когда привезти самокат").click()
    page.locator(".react-datepicker__day--today").click()

    # Срок аренды — кастомный дропдаун (react-dropdown), не нативный <select>
    page.locator(".Dropdown-control").click()
    page.locator(".Dropdown-option", has_text="двое суток").click()

    # Отправляем заказ: кнопка формы, не из шапки — на странице их две
    page.get_by_role("button", name="Заказать").last.click()

    # Подтверждаем заказ в модальном окне
    confirm = page.get_by_role("button", name="Да", exact=True)
    expect(confirm).to_be_visible()
    confirm.click()


class TestOrder:

    def test_successful_order(self, page):
        open_order_form(page)
        fill_delivery_step(page)
        page.get_by_role("button", name="Далее").click()

        fill_rental_step(page)

        expect(page.get_by_text("Заказ оформлен")).to_be_visible()

    def test_empty_required_field(self, page):
        open_order_form(page)
        fill_delivery_step(page, leave_phone_empty=True)
        page.get_by_role("button", name="Далее").click()

        # Форма осталась на первом шаге и показала ошибку валидации
        expect(page.get_by_text("Для кого самокат")).to_be_visible()
        expect(page.get_by_text("Введите корректный номер")).to_be_visible()

    def test_invalid_phone_format(self, page):
        open_order_form(page)
        fill_delivery_step(page, phone="123")
        page.get_by_role("button", name="Далее").click()

        expect(page.get_by_text("Для кого самокат")).to_be_visible()
        expect(page.get_by_text("Введите корректный номер")).to_be_visible()
