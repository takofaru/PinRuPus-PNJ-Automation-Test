import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://localhost:8000"

def test_TC_FUNC_010_hapus_blocked_date(driver, db_connection, record_property):
    # Seeding Prasyarat
    with db_connection.cursor() as cursor:
        cursor.execute("INSERT INTO blocked_dates (tanggal_begin, tanggal_end, alasan) VALUES ('2027-12-31', '2027-12-31', 'Libur Buatan 010')")
        inserted_id = cursor.lastrowid
    db_connection.commit()

    driver.get(f"{APP_URL}/admin/blocked-dates")
    
    try:
        delete_btn = driver.find_element(By.XPATH, f"//form[@action='/admin/blocked-dates/delete'][.//input[@name='blocked_date_id' and @value='{inserted_id}']]//button")
        driver.execute_script("arguments[0].scrollIntoView(true);", delete_btn)
        time.sleep(1)
        delete_btn.click()
        
        WebDriverWait(driver, 5).until(EC.alert_is_present())
        driver.switch_to.alert.accept()
        time.sleep(2)
        
        with db_connection.cursor() as cursor:
            cursor.execute("SELECT id_blocked_date FROM blocked_dates WHERE id_blocked_date = %s", (inserted_id,))
            deleted_record = cursor.fetchone()
            
        record_property("ekspektasi_nilai", f"Hasil Kueri Pencarian ID {inserted_id} (harus None): {deleted_record}")
        assert deleted_record is None
    except Exception as e:
        pytest.fail(f"Gagal klik tombol delete: {e}")
