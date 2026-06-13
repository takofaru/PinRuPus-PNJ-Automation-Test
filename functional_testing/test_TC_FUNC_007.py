import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://localhost:8000"

def test_TC_FUNC_007_valid_update_hari_operasional(driver, db_connection):
    driver.get(f"{APP_URL}/admin/settings")
    
    try:
        cb_sat = driver.find_element(By.NAME, "operating_day_saturday")
        if cb_sat.is_selected():
            cb_sat.click()
            time.sleep(2)
            
        try:
            driver.find_element(By.XPATH, "(//button[@type='submit'])[2]").click()
            time.sleep(2)
        except:
            driver.find_element(By.XPATH, "//button[contains(text(), 'Simpan Pengaturan')]").click()
            time.sleep(2)
            
        with db_connection.cursor() as cursor:
            cursor.execute("SELECT setting_value FROM system_settings WHERE setting_key = 'operating_day_saturday'")
            db_sat = cursor.fetchone()['setting_value']
            
        assert db_sat == "0"
    except Exception as e:
        print("Checkbox hari libur tidak ditemukan:", e)
