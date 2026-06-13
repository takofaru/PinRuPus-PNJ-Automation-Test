import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://localhost:8000"

def test_TC_FUNC_010_hapus_blocked_date(driver, db_connection):
    driver.get(f"{APP_URL}/admin/blocked-dates")
    
    with db_connection.cursor() as cursor:
        cursor.execute("SELECT id_blocked_date FROM blocked_dates ORDER BY id_blocked_date DESC LIMIT 1")
        record = cursor.fetchone()
        
    if record:
        target_id = record['id_blocked_date']
        try:
            delete_btn = driver.find_element(By.XPATH, f"//form[@action='/admin/blocked-dates/delete'][.//input[@name='blocked_date_id' and @value='{target_id}']]//button")
            driver.execute_script("arguments[0].scrollIntoView(true);", delete_btn)
            time.sleep(1)
            delete_btn.click()
            
            WebDriverWait(driver, 5).until(EC.alert_is_present())
            driver.switch_to.alert.accept()
            
            time.sleep(2)
            
            with db_connection.cursor() as cursor:
                cursor.execute("SELECT id_blocked_date FROM blocked_dates WHERE id_blocked_date = %s", (target_id,))
                deleted_record = cursor.fetchone()
                
            assert deleted_record is None
        except Exception as e:
            print("Gagal klik tombol delete:", e)
