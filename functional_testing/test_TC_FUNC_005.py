import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://localhost:8000"

def test_TC_FUNC_005_valid_update_jam_istirahat(driver, db_connection):
    driver.get(f"{APP_URL}/admin/settings")
    
    break_start = driver.find_element(By.NAME, "break_start_weekday")
    break_end = driver.find_element(By.NAME, "break_end_weekday")
    
    break_start.clear()
    break_start.send_keys("12:00PM")
    break_end.clear()
    break_end.send_keys("01:00AM")
    
    try:
        driver.find_element(By.XPATH, "(//button[@type='submit'])[2]").click()
        time.sleep(2)
    except:
        driver.find_element(By.XPATH, "//button[contains(text(), 'Simpan Pengaturan')]").click()
        time.sleep(2)
    
    with db_connection.cursor() as cursor:
        cursor.execute("SELECT setting_value FROM system_settings WHERE setting_key = 'break_start_weekday'")
        db_break_start = cursor.fetchone()['setting_value']
        
    assert db_break_start.startswith("12:00")
