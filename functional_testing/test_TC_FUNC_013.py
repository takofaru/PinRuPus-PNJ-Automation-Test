import pytest
from selenium.webdriver.common.by import By

APP_URL = "http://localhost:8000"

def test_TC_FUNC_013_akurasi_total_ruangan(driver, db_connection, record_property):
    # Seeding
    with db_connection.cursor() as cursor:
        cursor.execute("INSERT INTO ruangan (nama_ruangan, kapasitas_min, kapasitas_max, jenis_ruangan, deskripsi_ruangan, status_ruangan) VALUES ('Ruang Test LBA', 5, 10, 'Diskusi', 'Test', 'available')")
        inserted_id = cursor.lastrowid
        
    driver.get(f"{APP_URL}/admin/dashboard")
    widget_val = driver.find_element(By.XPATH, "//p[text()='Total' and contains(@class, 'purple')]/following-sibling::p").text
    
    with db_connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) as total FROM ruangan")
        db_val = cursor.fetchone()['total']
        
    record_property("ekspektasi_nilai", f"Widget UI: {widget_val} | Database: {db_val}")
    
    # Cleanup
    with db_connection.cursor() as cursor:
        cursor.execute("DELETE FROM ruangan WHERE id_ruangan = %s", (inserted_id,))
        
    assert str(widget_val).strip() == str(db_val).strip()
