import pytest
import time
from selenium.webdriver.common.by import By

APP_URL = "http://localhost:8000"

def test_TC_FUNC_030_pencegahan_feedback_ganda(driver, db_connection, record_property):
    # --- SETUP ---
    # 1. Buat booking dummy dengan status completed
    # 2. Buat feedback dummy yang terkait dengan booking tersebut (simulasi sudah pernah isi feedback)
    with db_connection.cursor() as cursor:
        cursor.execute("INSERT INTO booking (user_id, ruangan_id, tanggal_penggunaan_ruang, waktu_mulai, waktu_selesai, tujuan, status) VALUES (%s, %s, '2027-01-01', '10:00', '12:00', 'Test Duplicate Feedback', 'completed')", (3, 1))
        dummy_b_id = cursor.lastrowid
        
        cursor.execute("INSERT INTO feedback (booking_id, user_id, rating, komentar, created_at, updated_at) VALUES (%s, %s, 5, 'Feedback pertama yang sah', NOW(), NOW())", (dummy_b_id, 3))
        db_connection.commit()

    try:
        # --- ACTION ---
        driver.delete_all_cookies()
        time.sleep(0.5)
        
        # Login sebagai mahasiswa (user_id 3)
        driver.get(f"{APP_URL}/login")
        time.sleep(1)
        driver.find_element(By.NAME, "identifier").send_keys("mahasiswa@stu.pnj.ac.id")
        driver.find_element(By.NAME, "password").send_keys("akumahasiswa")
        
        driver.execute_script("""
            var cfElements = document.getElementsByName('cf-turnstile-response');
            for(var i=0; i<cfElements.length; i++) {
                cfElements[i].remove();
            }
        """)
        
        btn = driver.find_element(By.XPATH, "//button[@type='submit']")
        driver.execute_script("arguments[0].click();", btn)
        time.sleep(3)
        
        # Akses form feedback untuk booking yang sudah diberi feedback
        driver.get(f"{APP_URL}/feedback/create?booking={dummy_b_id}")
        time.sleep(2)
        
        record_property("ekspektasi_nilai", "Aplikasi menolak akses atau menyembunyikan form jika booking sudah pernah diberi feedback")
        
        # --- ASSERTION ---
        # Sistem tidak boleh mengizinkan form feedback di-render kembali untuk booking ini
        page_source = driver.page_source.lower()
        
        is_form_accessible = "name=\"komentar\"" in page_source or "textarea" in page_source
        
        assert not is_form_accessible, "VULNERABILITY / BUG: Sistem mengizinkan pengguna memberikan feedback ganda untuk booking yang sama."
        
    finally:
        # --- TEARDOWN ---
        try:
            with db_connection.cursor() as cursor:
                cursor.execute("DELETE FROM booking_logs WHERE booking_id = %s", (dummy_b_id,))
                cursor.execute("DELETE FROM feedback WHERE booking_id = %s", (dummy_b_id,))
                cursor.execute("DELETE FROM booking WHERE id_booking = %s", (dummy_b_id,))
                db_connection.commit()
        except Exception:
            pass
