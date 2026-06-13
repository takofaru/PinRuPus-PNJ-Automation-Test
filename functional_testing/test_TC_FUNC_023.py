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

def test_TC_FUNC_023_simpan_ulasan_valid(db_connection, record_property):
    # --- SETUP ---
    with db_connection.cursor() as cursor:
        cursor.execute("INSERT INTO booking (user_id, ruangan_id, tanggal_penggunaan_ruang, waktu_mulai, waktu_selesai, tujuan, status) VALUES (%s, %s, '2027-01-01', '10:00', '12:00', 'Test Simpan Feedback Valid', 'completed')", (3, 1))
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

        time.sleep(2)

        driver2.get(f"{APP_URL}/feedback/create?booking={b_id}")

        wait = WebDriverWait(driver2, 10)

        # Force check the radio button via JS because label click might be intercepted
        driver2.execute_script("document.getElementById('rating-5').checked = true;")

        komentar = driver2.find_element(By.NAME, "komentar")
        komentar.send_keys("Bagus sekali")

        submit = driver2.find_element(By.XPATH, "//form[@action='/feedback/store']//button[@type='submit']")
        driver2.execute_script("arguments[0].click();", submit)

        # Tunggu sampai redirect ke my-bookings (agar db terupdate)
        time.sleep(3)
        
        driver2.save_screenshot("/home/takofaru/Data/tugas/semester-4/lba-test/automation_test/functional_testing/test23_debug.png")
        print("URL AFTER SUBMIT:", driver2.current_url)
        print("PAGE SRC ERROR FLASH:", [line for line in driver2.page_source.split('\n') if 'error' in line.lower() or 'flash' in line.lower() or 'data tidak valid' in line.lower() or 'berhasil' in line.lower()])

        # --- ASSERTION ---
        with db_connection.cursor() as cursor:
            cursor.execute("SELECT id_feedback FROM feedback WHERE booking_id = %s", (b_id,))
            fb = cursor.fetchone()

        record_property("ekspektasi_nilai", "Sistem menyimpan nilai rating dan komentar utuh ke database")
        assert fb is not None, f"Gagal: Feedback tidak tersimpan. URL: {driver2.current_url}"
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
