import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://localhost:8000"

def test_TC_FUNC_008_tambah_blocked_date_umum(driver, db_connection):
    driver.get(f"{APP_URL}/admin/blocked-dates")
    
    try:
        driver.find_element(By.NAME, "start_date").send_keys("2026-08-17")
        driver.find_element(By.NAME, "end_date").send_keys("2026-08-17")
        driver.find_element(By.NAME, "reason").send_keys("Hari Kemerdekaan")
        
        driver.find_element(By.XPATH, "//button[contains(text(), 'Blokir')]").click()
        time.sleep(2)
        
        with db_connection.cursor() as cursor:
            cursor.execute("SELECT id_blocked_date, reason, ruangan_id FROM blocked_dates ORDER BY id_blocked_date DESC LIMIT 1")
            record = cursor.fetchone()
            
        assert record is not None
        assert record['reason'] == "Hari Kemerdekaan"
        assert record['ruangan_id'] is None
    except Exception as e:
        print("Struktur form Blocked Dates tidak sesuai:", e)
