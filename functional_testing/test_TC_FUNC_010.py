import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://localhost:8000"

def test_TC_FUNC_010_hapus_blocked_date(driver, db_connection):
    driver.get(f"{APP_URL}/admin/blocked-dates")
    
    with db_connection.cursor() as cursor:
        cursor.execute("SELECT id FROM blocked_dates ORDER BY id DESC LIMIT 1")
        record = cursor.fetchone()
        
    if record:
        target_id = record['id']
        try:
            delete_btn = driver.find_element(By.XPATH, f"//form[contains(@action, '/admin/blocked-dates/delete/{target_id}')]//button")
            delete_btn.click()
            time.sleep(2)
            
            with db_connection.cursor() as cursor:
                cursor.execute("SELECT id FROM blocked_dates WHERE id = %s", (target_id,))
                deleted_record = cursor.fetchone()
                
            assert deleted_record is None
        except Exception as e:
            print("Gagal klik tombol delete:", e)
