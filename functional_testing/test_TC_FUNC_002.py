import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://localhost:8000"

def test_TC_FUNC_002_invalid_update_jam_tutup(driver, db_connection):
    driver.get(f"{APP_URL}/admin/settings")
    
    jam_buka_input = driver.find_element(By.NAME, "library_open_time")
    jam_tutup_input = driver.find_element(By.NAME, "library_close_time")
    
    jam_buka_input.clear()
    jam_buka_input.send_keys("10:00")
    jam_tutup_input.clear()
    jam_tutup_input.send_keys("09:00")
    
    try:
        driver.find_element(By.XPATH, "(//button[@type='submit'])[2]").click()
    except:
        driver.find_element(By.XPATH, "//button[contains(text(), 'Simpan Pengaturan')]").click()
    
    toast = WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.XPATH, "//*[contains(@class, 'toast-error') or contains(text(), 'setelah')]"))
    )
