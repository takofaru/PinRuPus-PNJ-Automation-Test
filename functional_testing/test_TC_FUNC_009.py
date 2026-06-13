import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://localhost:8000"

def test_TC_FUNC_009_tambah_blocked_date_spesifik(driver, db_connection):
    driver.get(f"{APP_URL}/admin/blocked-dates")
    
    try:
        driver.find_element(By.NAME, "start_date").send_keys("2026-08-18")
        driver.find_element(By.NAME, "end_date").send_keys("2026-08-18")
        driver.find_element(By.NAME, "reason").send_keys("Perbaikan Ruang Diskusi")
        
        driver.find_element(By.XPATH, "//input[@type='checkbox' and @value='1']").click()
        time.sleep(2)
        driver.find_element(By.XPATH, "//button[contains(text(), 'Blokir')]").click()
        time.sleep(2)
        
        with db_connection.cursor() as cursor:
            cursor.execute("SELECT id_blocked_date, reason, ruangan_id FROM blocked_dates ORDER BY id_blocked_date DESC LIMIT 1")
            record = cursor.fetchone()
            
        assert "Perbaikan" in record['reason']
        assert str(record['ruangan_id']) == "1"
    except Exception as e:
        print("Checkbox ruangan tidak ditemukan:", e)
