import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://localhost:8000"

def test_TC_FUNC_003_valid_update_durasi(driver, db_connection):
    driver.get(f"{APP_URL}/admin/settings")
    
    min_dur = driver.find_element(By.NAME, "min_booking_duration")
    max_dur = driver.find_element(By.NAME, "max_booking_duration")
    
    min_dur.clear()
    min_dur.send_keys("60")
    max_dur.clear()
    max_dur.send_keys("180")
    
    try:
        driver.find_element(By.XPATH, "(//button[@type='submit'])[2]").click()
        time.sleep(2)
    except:
        driver.find_element(By.XPATH, "//button[contains(text(), 'Simpan Pengaturan')]").click()
        time.sleep(2)
    
    with db_connection.cursor() as cursor:
        cursor.execute("SELECT setting_value FROM system_settings WHERE setting_key = 'min_booking_duration'")
        db_min = cursor.fetchone()['setting_value']
        cursor.execute("SELECT setting_value FROM system_settings WHERE setting_key = 'max_booking_duration'")
        db_max = cursor.fetchone()['setting_value']
        
    assert db_min == "60"
    assert db_max == "180"
