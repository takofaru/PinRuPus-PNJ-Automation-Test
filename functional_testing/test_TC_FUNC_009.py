import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://localhost:8000"

def test_TC_FUNC_009_tambah_blocked_date_spesifik(driver, db_connection, record_property):
    # Seeding
    with db_connection.cursor() as cursor:
        cursor.execute("INSERT INTO ruangan (nama_ruangan, kapasitas_min, kapasitas_max, jenis_ruangan, deskripsi_ruangan, status_ruangan) VALUES ('Ruang Test 009', 5, 10, 'Diskusi', 'Test', 'available')")
        inserted_room_id = cursor.lastrowid
    db_connection.commit()

    driver.get(f"{APP_URL}/admin/blocked-dates")
    
    try:
        driver.execute_script("document.getElementsByName('tanggal_begin')[0].value = '2026-10-10';")
        driver.execute_script("document.getElementsByName('tanggal_end')[0].value = '2026-10-10';")
        driver.find_element(By.XPATH, "(//textarea[@name='alasan'])[2]").send_keys("Perbaikan Ruang Diskusi 009")
        
        driver.find_element(By.XPATH, f"//input[@type='checkbox' and @value='{inserted_room_id}']").click()
        time.sleep(2)
        
        driver.find_element(By.XPATH, "//button[contains(.,'Blokir Tanggal')]").click()
        time.sleep(2)

        driver.find_element(By.XPATH, "//button[contains(.,'Ya, Blokir Tanggal')]").click()
        time.sleep(2)
        
        with db_connection.cursor() as cursor:
            cursor.execute("SELECT id_blocked_date, alasan, ruangan_id FROM blocked_dates ORDER BY id_blocked_date DESC LIMIT 1")
            record = cursor.fetchone()
            
        record_property("ekspektasi_nilai", f"Database Alasan: {record['alasan']} | Ruangan_id: {record['ruangan_id']}")
        assert "Perbaikan" in record['alasan']
        assert str(record['ruangan_id']) == str(inserted_room_id)
        
        # Cleanup
        with db_connection.cursor() as cursor:
            cursor.execute("SET FOREIGN_KEY_CHECKS=0")
            cursor.execute("DELETE FROM blocked_dates WHERE id_blocked_date = %s", (record['id_blocked_date'],))
            cursor.execute("DELETE FROM ruangan WHERE id_ruangan = %s", (inserted_room_id,))
            cursor.execute("SET FOREIGN_KEY_CHECKS=1")
        db_connection.commit()
    except Exception as e:
        pytest.fail(f"Test gagal: {e}")
