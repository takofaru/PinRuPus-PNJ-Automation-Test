import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://localhost:8000"

def test_TC_FUNC_006_invalid_update_jam_istirahat(driver, record_property):
    driver.get(f"{APP_URL}/admin/settings")
    
    break_start = driver.find_element(By.NAME, "break_start_weekday")
    break_end = driver.find_element(By.NAME, "break_end_weekday")
    
    break_start.clear()
    break_start.send_keys("01:00PM")
    break_end.clear()
    break_end.send_keys("12:00PM")
    
    try:
        driver.find_element(By.XPATH, "(//button[@type='submit'])[2]").click()
        time.sleep(2)
        toast = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.XPATH, "//*[@id='toast-error']/following-sibling::div//p"))
        )
    except:
        driver.find_element(By.XPATH, "//button[contains(text(), 'Simpan Pengaturan')]").click()
        time.sleep(2)
    
        toast = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.XPATH, "//*[@id='toast-error']/following-sibling::div//p"))
        )
    record_property("ekspektasi_nilai", f"Muncul pesan error: {toast.text}")
    assert "istirahat" in toast.text.lower()
