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

def test_TC_FUNC_024_gagal_submit_tanpa_bintang(db_connection, record_property):
    # --- SETUP ---
    with db_connection.cursor() as cursor:
        cursor.execute("INSERT INTO booking (user_id, ruangan_id, tanggal_penggunaan_ruang, waktu_mulai, waktu_selesai, tujuan, status) VALUES (%s, %s, '2027-01-01', '10:00', '12:00', 'Test Tanpa Bintang', 'completed')", (3, 1))
        b_id = cursor.lastrowid
        db_connection.commit()

    driver2 = get_new_browser()
    try:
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
        
        # Tanpa klik rating
        komentar = driver2.find_element(By.NAME, "komentar")
        driver2.execute_script("arguments[0].value='Test tanpa bintang'; ", komentar)
        
        submit = driver2.find_element(By.XPATH, "//form[@action='/feedback/store']//button[@type='submit']")
        # Gunakan js click untuk bypass html5 'required' validation di frontend
        driver2.execute_script("arguments[0].click();", submit)
        time.sleep(2)
        
        # Harus gagal / ditolak (reload form)
        record_property("ekspektasi_nilai", "Validasi menolak karena nilai bintang (1-5) diwajibkan")
        
        page_src = driver2.page_source.lower()
        is_error_shown = "rating" in page_src and ("wajib" in page_src or "required" in page_src or "harus" in page_src)
        
        assert is_error_shown, "Gagal: Form disubmit tanpa rating dan tidak ada pesan error validasi."
    finally:
        driver2.quit()
        try:
            with db_connection.cursor() as cursor:
                cursor.execute("DELETE FROM booking_logs WHERE booking_id = %s", (b_id,))
                cursor.execute("DELETE FROM feedback WHERE booking_id = %s", (b_id,))
                cursor.execute("DELETE FROM booking WHERE id_booking = %s", (b_id,))
                db_connection.commit()
        except Exception:
            pass
