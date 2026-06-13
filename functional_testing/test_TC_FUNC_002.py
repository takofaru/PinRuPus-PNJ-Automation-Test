import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://localhost:8000"

def test_TC_FUNC_002_invalid_update_jam_operasional(driver, db_connection, record_property):
    driver.get(f"{APP_URL}/admin/settings")
    
    jam_buka = driver.find_element(By.NAME, "library_open_time")
    jam_tutup = driver.find_element(By.NAME, "library_close_time")
    
    jam_buka.clear()
    jam_buka.send_keys("10:00AM")
    jam_tutup.clear()
    jam_tutup.send_keys("09:00AM")
    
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
    assert "jam tutup" in toast.text.lower() or "waktu" in toast.text.lower()
