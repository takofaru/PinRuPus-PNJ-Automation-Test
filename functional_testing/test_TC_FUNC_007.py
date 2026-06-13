import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://localhost:8000"

def test_TC_FUNC_007_update_hari_operasional(driver, db_connection, record_property):
    driver.get(f"{APP_URL}/admin/settings")
    
    # Hanya mengeklik sabtu dan minggu
    sabtu = driver.find_element(By.XPATH, "//input[@name='operational_days[]' and @value='Saturday']")
    minggu = driver.find_element(By.XPATH, "//input[@name='operational_days[]' and @value='Sunday']")
    
    if sabtu.is_selected():
        sabtu.click()
    if minggu.is_selected():
        minggu.click()
        
    try:
        driver.find_element(By.XPATH, "(//button[@type='submit'])[2]").click()
        time.sleep(2)
    except:
        driver.find_element(By.XPATH, "//button[contains(text(), 'Simpan Pengaturan')]").click()
        time.sleep(2)
        
    with db_connection.cursor() as cursor:
        cursor.execute("SELECT setting_value FROM system_settings WHERE setting_key = 'operational_days'")
        db_days = cursor.fetchone()['setting_value']
        
    record_property("ekspektasi_nilai", f"Database (Hari Buka): {db_days}")
    assert "Saturday" not in db_days
    assert "Sunday" not in db_days
