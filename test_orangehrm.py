import pytest
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# сайт для тестування
URL = "https://opensource-demo.orangehrmlive.com/web/index.php/auth/login"


@pytest.fixture(scope="class")
def driver():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")

    drv = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )
    drv.implicitly_wait(5)
    yield drv
    drv.quit()


class TestOrangeHRM:

    # тест 1 - перевірка успішного входу
    def test_login_success(self, driver):
        driver.get(URL)

        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.NAME, "username"))
        )

        driver.find_element(By.NAME, "username").send_keys("Admin")
        driver.find_element(By.NAME, "password").send_keys("admin123")
        driver.find_element(By.XPATH, "//button[@type='submit']").click()

        time.sleep(2)

        WebDriverWait(driver, 10).until(
            EC.url_contains("dashboard")
        )

        assert "dashboard" in driver.current_url
        assert "OrangeHRM" in driver.title

    # тест 2 - невірний пароль
    def test_login_wrong_password(self, driver):
        driver.get(URL)

        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.NAME, "username"))
        )

        driver.find_element(By.NAME, "username").clear()
        driver.find_element(By.NAME, "username").send_keys("Admin")
        driver.find_element(By.NAME, "password").clear()
        driver.find_element(By.NAME, "password").send_keys("qwerty123")
        driver.find_element(By.XPATH, "//button[@type='submit']").click()

        time.sleep(2)

        error = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.XPATH, "//p[contains(@class,'oxd-alert-content-text')]")
            )
        )

        assert error.is_displayed()
        assert "Invalid credentials" in error.text

    # тест 3 - перевірка що після входу відкривається дашборд
    def test_dashboard_after_login(self, driver):
        driver.get(URL)

        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.NAME, "username"))
        )

        driver.find_element(By.NAME, "username").clear()
        driver.find_element(By.NAME, "username").send_keys("Admin")
        driver.find_element(By.NAME, "password").clear()
        driver.find_element(By.NAME, "password").send_keys("admin123")
        driver.find_element(By.XPATH, "//button[@type='submit']").click()

        WebDriverWait(driver, 10).until(EC.url_contains("dashboard"))

        header = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.XPATH, "//h6[contains(@class,'oxd-topbar-header-breadcrumb')]")
            )
        )

        assert "/dashboard" in driver.current_url
        assert "Dashboard" in header.text

    # тест 4 - порожні поля
    def test_empty_fields(self, driver):
        driver.get(URL)

        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.NAME, "username"))
        )

        # нічого не вводимо, просто клікаємо
        driver.find_element(By.NAME, "username").clear()
        driver.find_element(By.NAME, "password").clear()
        driver.find_element(By.XPATH, "//button[@type='submit']").click()

        time.sleep(1)

        errors = driver.find_elements(
            By.XPATH, "//span[contains(@class,'oxd-input-field-error-message')]"
        )

        assert len(errors) >= 1
        assert any("Required" in e.text for e in errors)

    # тест 5 - перехід у розділ PIM
    def test_navigate_pim(self, driver):
        driver.get(URL)

        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.NAME, "username"))
        )

        driver.find_element(By.NAME, "username").clear()
        driver.find_element(By.NAME, "username").send_keys("Admin")
        driver.find_element(By.NAME, "password").clear()
        driver.find_element(By.NAME, "password").send_keys("admin123")
        driver.find_element(By.XPATH, "//button[@type='submit']").click()

        WebDriverWait(driver, 10).until(EC.url_contains("dashboard"))

        pim = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//span[text()='PIM']"))
        )
        pim.click()

        time.sleep(2)

        assert "pim" in driver.current_url.lower()
