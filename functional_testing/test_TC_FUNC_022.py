import pytest
import time
from selenium.webdriver.common.by import By
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

APP_URL = "http://localhost:8000"

def get_new_browser():
    options = Options()
    options.add_argument("--start-fullscreen")
    options.add_argument("--start-maximized")
    return webdriver.Chrome(options=options)

def test_TC_FUNC_022_penolakan_ulasan_dini(db_connection, record_property):
    # --- SETUP ---
    with db_connection.cursor() as cursor:
        cursor.execute("INSERT INTO booking (user_id, ruangan_id, tanggal_penggunaan_ruang, waktu_mulai, waktu_selesai, tujuan, status) VALUES (%s, %s, '2027-01-01', '10:00', '12:00', 'Test Tolak Feedback', 'verified')", (3, 1))
        b_id = cursor.lastrowid
        db_connection.commit()

    driver2 = get_new_browser()
    try:
        # --- ACTION ---
        driver2.get(f"{APP_URL}/login")
        driver2.find_element(By.NAME, "identifier").send_keys("mahasiswa@stu.pnj.ac.id")
        driver2.find_element(By.NAME, "password").send_keys("akumahasiswa")
        driver2.execute_script("""
            var cfElements = document.getElementsByName('cf-turnstile-response');
            for(var i=0; i<cfElements.length; i++) {
                cfElements[i].remove();
            }
        """)
        btn = driver2.find_element(By.XPATH, "//button[@type='submit']")
        driver2.execute_script("arguments[0].click();", btn)
        time.sleep(1)
        
        driver2.get(f"{APP_URL}/feedback/create?booking={b_id}")
        time.sleep(1)
        
        # --- ASSERTION ---
        page_src = driver2.page_source.lower()
        current_url = driver2.current_url
        record_property("ekspektasi_nilai", "Sistem mendepak dan me-redirect pengguna kembali ke my-bookings")
        
        is_redirected = "my-bookings" in current_url
        is_error_shown = "feedback hanya dapat diberikan untuk booking yang sudah selesai" in page_src
        
        assert is_redirected or is_error_shown, "Gagal: Aplikasi mengizinkan akses ke form feedback untuk booking yang belum selesai!"
    finally:
        # --- TEARDOWN ---
        driver2.quit()
        try:
            with db_connection.cursor() as cursor:
                cursor.execute("DELETE FROM booking_logs WHERE booking_id = %s", (b_id,))
                cursor.execute("DELETE FROM feedback WHERE booking_id = %s", (b_id,))
                cursor.execute("DELETE FROM booking WHERE id_booking = %s", (b_id,))
                db_connection.commit()
        except Exception:
            pass
