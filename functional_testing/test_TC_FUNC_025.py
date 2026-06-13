import pytest
import time
from selenium.webdriver.common.by import By
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://localhost:8000"

def get_new_browser():
    options = Options()
    options.add_argument("--start-fullscreen")
    options.add_argument("--start-maximized")
    return webdriver.Chrome(options=options)

def test_TC_FUNC_025_gagal_submit_komentar_melebihi_batas(db_connection, record_property):
    # --- SETUP ---
    with db_connection.cursor() as cursor:
        cursor.execute("INSERT INTO booking (user_id, ruangan_id, tanggal_penggunaan_ruang, waktu_mulai, waktu_selesai, tujuan, status) VALUES (%s, %s, '2027-01-01', '10:00', '12:00', 'Test Komentar Panjang', 'completed')", (3, 1))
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
                
        wait = WebDriverWait(driver2, 10)

        # Force check the radio button via JS
        driver2.execute_script("document.getElementById('rating-5').checked = true;")
        
        komentar = driver2.find_element(By.NAME, "komentar")
        panjang_teks = "A" * 1500
        driver2.execute_script(f"arguments[0].value='{panjang_teks}'; ", komentar)
        
        submit = driver2.find_element(By.XPATH, "//form[@action='/feedback/store']//button[@type='submit']")
        driver2.execute_script("arguments[0].click();", submit)
        time.sleep(2)
        
        record_property("ekspektasi_nilai", "Peringatan tertampil di UI atau ditolak back-end agar database tak error")
        page_src = driver2.page_source.lower()
        
        # Harus ada error batas karakter atau fallback ke data tidak valid
        is_error_shown = ("karakter" in page_src and ("maksimal" in page_src or "max" in page_src)) or ("data tidak valid" in page_src)
        assert is_error_shown, "Gagal: Form disubmit dengan komentar > batas karakter dan tidak ada pesan error."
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
