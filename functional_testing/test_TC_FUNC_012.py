import pytest
from selenium.webdriver.common.by import By

APP_URL = "http://localhost:8000"

def test_TC_FUNC_012_akurasi_completed_booking(driver, db_connection, record_property):
    # Seeding
    with db_connection.cursor() as cursor:
        cursor.execute("SELECT id_user FROM users LIMIT 1")
        u_id = cursor.fetchone()['id_user']
        cursor.execute("SELECT id_ruangan FROM ruangan LIMIT 1")
        r_id = cursor.fetchone()['id_ruangan']
        cursor.execute("INSERT INTO booking (user_id, ruangan_id, tanggal_penggunaan_ruang, waktu_mulai, waktu_selesai, tujuan, status) VALUES (%s, %s, '2027-01-01', '10:00', '12:00', 'Test', 'completed')", (u_id, r_id))
        inserted_id = cursor.lastrowid
    db_connection.commit()
    
    driver.get(f"{APP_URL}/admin")
    widget_val = driver.find_element(By.XPATH, "//p[text()='Completed']/following-sibling::p").text
    
    with db_connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) as total FROM booking WHERE status='completed' AND deleted_at IS NULL")
        db_val = cursor.fetchone()['total']
        
    record_property("ekspektasi_nilai", f"Widget UI: {widget_val} | Database: {db_val}")
    
    # Soft Cleanup
    with db_connection.cursor() as cursor:
        cursor.execute("SET FOREIGN_KEY_CHECKS=0")
        cursor.execute("DELETE FROM booking WHERE id_booking = %s", (inserted_id,))
        cursor.execute("DELETE FROM booking_logs WHERE booking_id = %s", (inserted_id,))
        cursor.execute("SET FOREIGN_KEY_CHECKS=1")
    db_connection.commit()
        
    assert str(widget_val).strip() == str(db_val).strip()
