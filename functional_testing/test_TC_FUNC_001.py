import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://localhost:8000"

def test_TC_FUNC_001_valid_update_jam_operasional(driver, db_connection, record_property):
    driver.get(f"{APP_URL}/admin/settings")
    
    jam_buka_input = driver.find_element(By.NAME, "library_open_time")
    jam_tutup_input = driver.find_element(By.NAME, "library_close_time")
    
    jam_buka_input.clear()
    jam_buka_input.send_keys("08:00AM")
    jam_tutup_input.clear()
    jam_tutup_input.send_keys("04:00PM")
    
    try:
        driver.find_element(By.XPATH, "(//button[@type='submit'])[2]").click()
        time.sleep(2)
    except:
        driver.find_element(By.XPATH, "//button[contains(text(), 'Simpan Pengaturan')]").click()
        time.sleep(2)
    
    toast = WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.XPATH, "//*[contains(@class, 'toast-success') or contains(text(), 'berhasil')]"))
    )
    
    with db_connection.cursor() as cursor:
        cursor.execute("SELECT setting_value FROM system_settings WHERE setting_key = 'library_open_time'")
        db_buka = cursor.fetchone()['setting_value']
        cursor.execute("SELECT setting_value FROM system_settings WHERE setting_key = 'library_close_time'")
        db_tutup = cursor.fetchone()['setting_value']
        
    record_property("ekspektasi_nilai", f"Input: 08:00 & 16:00 | Database: {db_buka} & {db_tutup}")
    assert db_buka.startswith("08:00")
    assert db_tutup.startswith("16:00")
