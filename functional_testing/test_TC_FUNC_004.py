import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://localhost:8000"

def test_TC_FUNC_004_invalid_update_durasi(driver, record_property):
    driver.get(f"{APP_URL}/admin/settings")
    
    min_dur = driver.find_element(By.NAME, "min_booking_duration")
    max_dur = driver.find_element(By.NAME, "max_booking_duration")
    
    min_dur.clear()
    min_dur.send_keys("180")
    max_dur.clear()
    max_dur.send_keys("60")
    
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
    assert "durasi" in toast.text.lower()
