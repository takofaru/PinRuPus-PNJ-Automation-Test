import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://localhost:8000"

def test_TC_FUNC_007_update_hari_operasional(driver, db_connection, record_property):
    driver.get(f"{APP_URL}/admin/settings")
    
    # Hanya mengeklik sabtu dan minggu
    sabtu = driver.find_element(By.XPATH, "//input[@name='operating_day_saturday']")
    minggu = driver.find_element(By.XPATH, "//input[@name='operating_day_sunday']")
    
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
        cursor.execute("SELECT setting_value FROM system_settings WHERE setting_key = 'operating_day_saturday'")
        db_sabtu = cursor.fetchone()['setting_value']
        cursor.execute("SELECT setting_value FROM system_settings WHERE setting_key = 'operating_day_sunday'")
        db_minggu = cursor.fetchone()['setting_value']
        
    record_property("ekspektasi_nilai", f"Database Sabtu: {db_sabtu} | Minggu: {db_minggu}")
    assert db_sabtu == '0'
    assert db_minggu == '0'
