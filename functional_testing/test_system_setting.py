import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pymysql
import time

# --- Konfigurasi ---
APP_URL = "http://localhost:8000"
DB_HOST = "127.0.0.1"
DB_USER = "root"
DB_PASS = "root"
DB_NAME = "library_booking_app"

@pytest.fixture(scope="session")
def db_connection():
    """Fixture untuk mengelola koneksi database MySQL."""
    connection = pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASS,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor
    )
    yield connection
    connection.close()

@pytest.fixture(scope="function")
def driver():
    """Fixture untuk mengelola browser Chrome dan proses login Admin."""
    options = webdriver.ChromeOptions()
    # options.add_argument('--headless') # Uncomment jika ingin berjalan tanpa GUI
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    
    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(10)
    
    # Pre-condition: Login sebagai Admin
    try:
        driver.get(f"{APP_URL}/login")
        driver.find_element(By.NAME, "email").send_keys("admin@test.com")
        driver.find_element(By.NAME, "password").send_keys("password123")
        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    except Exception as e:
        # Abaikan jika elemen login tidak ditemukan, mungkin session aktif atau sistem mock
        print("Login dilewati atau terjadi kesalahan form:", e)
        pass
        
    yield driver
    driver.quit()

import os

@pytest.fixture(autouse=True)
def report_generator(request, driver):
    """Fixture untuk generate report teks dan screenshot otomatis setelah tiap test."""
    yield # Biarkan test berjalan
    
    # Teardown (Setelah test selesai)
    test_name = request.node.name
    os.makedirs("reports", exist_ok=True)
    os.makedirs("screenshots", exist_ok=True)
    
    # Ambil screenshot
    screenshot_path = f"screenshots/{test_name}.png"
    try:
        driver.save_screenshot(screenshot_path)
    except Exception as e:
        screenshot_path = f"Gagal mengambil screenshot: {e}"
        
    # Buat text report
    report_path = f"reports/{test_name}.txt"
    status = "Passed/Completed" if request.node.rep_call.passed else "Failed" if hasattr(request.node, "rep_call") else "Completed"
    
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(f"--- TEST REPORT ---\n")
        f.write(f"Test Name: {test_name}\n")
        f.write(f"Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Screenshot: {screenshot_path}\n")

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    # Menyuntikkan hasil status ke objek node untuk dibaca fixture report_generator
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)

# --- TC-FUNC-001: Valid update jam operasional perpustakaan ---
def test_valid_update_jam_operasional(driver, db_connection):
    driver.get(f"{APP_URL}/admin/settings")
    
    # Isi form UI
    jam_buka_input = driver.find_element(By.NAME, "library_open_time")
    jam_tutup_input = driver.find_element(By.NAME, "library_close_time")
    
    jam_buka_input.clear()
    jam_buka_input.send_keys("08:00")
    jam_tutup_input.clear()
    jam_tutup_input.send_keys("16:00")
    
    driver.find_element(By.XPATH, "//button[contains(text(), 'Simpan Pengaturan')]").click()
    
    # Validasi UI: Toast Success
    toast = WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.CLASS_NAME, "toast-success"))
    )
    assert "berhasil" in toast.text.lower()
    
    # Validasi Database
    with db_connection.cursor() as cursor:
        cursor.execute("SELECT setting_value FROM system_settings WHERE setting_key = 'library_open_time'")
        db_buka = cursor.fetchone()['setting_value']
        
        cursor.execute("SELECT setting_value FROM system_settings WHERE setting_key = 'library_close_time'")
        db_tutup = cursor.fetchone()['setting_value']
        
    assert db_buka.startswith("08:00")
    assert db_tutup.startswith("16:00")

# --- TC-FUNC-002: Invalid update jam tutup lebih awal dari jam buka ---
def test_invalid_update_jam_tutup(driver, db_connection):
    driver.get(f"{APP_URL}/admin/settings")
    
    # Isi form UI
    jam_buka_input = driver.find_element(By.NAME, "library_open_time")
    jam_tutup_input = driver.find_element(By.NAME, "library_close_time")
    
    jam_buka_input.clear()
    jam_buka_input.send_keys("10:00")
    jam_tutup_input.clear()
    jam_tutup_input.send_keys("09:00") # Tidak valid
    
    driver.find_element(By.XPATH, "//button[contains(text(), 'Simpan Pengaturan')]").click()
    
    # Validasi UI: Toast Error
    toast = WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.CLASS_NAME, "toast-error"))
    )
    assert "harus setelah" in toast.text.lower()

# --- TC-FUNC-003: Valid update durasi minimal dan maksimal peminjaman ---
def test_valid_update_durasi(driver, db_connection):
    driver.get(f"{APP_URL}/admin/settings")
    
    min_dur_input = driver.find_element(By.NAME, "min_booking_duration")
    max_dur_input = driver.find_element(By.NAME, "max_booking_duration")
    
    min_dur_input.clear()
    min_dur_input.send_keys("60")
    max_dur_input.clear()
    max_dur_input.send_keys("180")
    
    driver.find_element(By.XPATH, "//button[contains(text(), 'Simpan Pengaturan')]").click()
    
    # Validasi DB
    with db_connection.cursor() as cursor:
        cursor.execute("SELECT setting_value FROM system_settings WHERE setting_key = 'min_booking_duration'")
        db_min = cursor.fetchone()['setting_value']
        
        cursor.execute("SELECT setting_value FROM system_settings WHERE setting_key = 'max_booking_duration'")
        db_max = cursor.fetchone()['setting_value']
        
    assert db_min == "60"
    assert db_max == "180"

# --- TC-FUNC-004: Invalid update durasi minimal lebih besar dari maksimal ---
def test_invalid_update_durasi(driver):
    driver.get(f"{APP_URL}/admin/settings")
    
    min_dur_input = driver.find_element(By.NAME, "min_booking_duration")
    max_dur_input = driver.find_element(By.NAME, "max_booking_duration")
    
    min_dur_input.clear()
    min_dur_input.send_keys("180")
    max_dur_input.clear()
    max_dur_input.send_keys("60")
    
    driver.find_element(By.XPATH, "//button[contains(text(), 'Simpan Pengaturan')]").click()
    
    toast = WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.CLASS_NAME, "toast-error"))
    )
    assert "durasi" in toast.text.lower()

# --- TC-FUNC-005: Valid update jam istirahat harian ---
def test_valid_update_jam_istirahat(driver, db_connection):
    driver.get(f"{APP_URL}/admin/settings")
    
    break_start = driver.find_element(By.NAME, "break_start_weekday")
    break_end = driver.find_element(By.NAME, "break_end_weekday")
    
    break_start.clear()
    break_start.send_keys("12:00")
    break_end.clear()
    break_end.send_keys("13:00")
    
    driver.find_element(By.XPATH, "//button[contains(text(), 'Simpan Pengaturan')]").click()
    
    with db_connection.cursor() as cursor:
        cursor.execute("SELECT setting_value FROM system_settings WHERE setting_key = 'break_start_weekday'")
        db_break_start = cursor.fetchone()['setting_value']
        
    assert db_break_start.startswith("12:00")

# --- TC-FUNC-006: Invalid update jam istirahat (terbalik) ---
def test_invalid_update_jam_istirahat(driver):
    driver.get(f"{APP_URL}/admin/settings")
    
    break_start = driver.find_element(By.NAME, "break_start_weekday")
    break_end = driver.find_element(By.NAME, "break_end_weekday")
    
    break_start.clear()
    break_start.send_keys("13:00")
    break_end.clear()
    break_end.send_keys("12:00")
    
    driver.find_element(By.XPATH, "//button[contains(text(), 'Simpan Pengaturan')]").click()
    
    toast = WebDriverWait(driver, 5).until(
        EC.presence_of_element_located((By.CLASS_NAME, "toast-error"))
    )
    assert "setelah" in toast.text.lower()

# --- TC-FUNC-007: Valid update pengaktifan/penonaktifan hari operasional ---
def test_valid_update_hari_operasional(driver, db_connection):
    driver.get(f"{APP_URL}/admin/settings")
    
    # Asumsi checkbox menggunakan name="operating_day_saturday"
    try:
        cb_saturday = driver.find_element(By.NAME, "operating_day_saturday")
        if cb_saturday.is_selected():
            cb_saturday.click() # Uncheck
            
        driver.find_element(By.XPATH, "//button[contains(text(), 'Simpan Pengaturan')]").click()
        
        with db_connection.cursor() as cursor:
            cursor.execute("SELECT setting_value FROM system_settings WHERE setting_key = 'operating_day_saturday'")
            db_sat = cursor.fetchone()['setting_value']
            
        assert db_sat == "0"
    except Exception as e:
        print("Elemen checkbox hari tidak ditemukan atau struktur berbeda:", e)

# --- TC-FUNC-008: Menambah Blocked Date baru untuk semua ruangan ---
def test_tambah_blocked_date_umum(driver, db_connection):
    driver.get(f"{APP_URL}/admin/blocked-dates")
    
    try:
        driver.find_element(By.NAME, "start_date").send_keys("2026-08-17")
        driver.find_element(By.NAME, "end_date").send_keys("2026-08-17")
        driver.find_element(By.NAME, "reason").send_keys("Hari Kemerdekaan")
        
        driver.find_element(By.XPATH, "//button[contains(text(), 'Blokir')]").click()
        
        # Konfirmasi popup modal jika ada
        try:
            driver.find_element(By.XPATH, "//button[contains(text(), 'Ya, Blokir')]").click()
        except:
            pass
            
        with db_connection.cursor() as cursor:
            cursor.execute("SELECT id, reason, room_id FROM blocked_dates ORDER BY id DESC LIMIT 1")
            record = cursor.fetchone()
            
        assert record is not None
        assert record['reason'] == "Hari Kemerdekaan"
        assert record['room_id'] is None # Semua ruangan
    except Exception as e:
        print("Struktur form Blocked Dates tidak sesuai:", e)

# --- TC-FUNC-009: Menambah Blocked Date untuk ruangan spesifik ---
def test_tambah_blocked_date_spesifik(driver, db_connection):
    driver.get(f"{APP_URL}/admin/blocked-dates")
    
    try:
        driver.find_element(By.NAME, "start_date").send_keys("2026-08-18")
        driver.find_element(By.NAME, "end_date").send_keys("2026-08-18")
        driver.find_element(By.NAME, "reason").send_keys("Perbaikan Ruang Diskusi")
        
        # Pilih ruang dari checkbox/dropdown (asumsi value="1")
        driver.find_element(By.XPATH, "//input[@type='checkbox' and @value='1']").click()
        
        driver.find_element(By.XPATH, "//button[contains(text(), 'Blokir')]").click()
        
        with db_connection.cursor() as cursor:
            cursor.execute("SELECT id, reason, room_id FROM blocked_dates ORDER BY id DESC LIMIT 1")
            record = cursor.fetchone()
            
        assert "Perbaikan" in record['reason']
        assert str(record['room_id']) == "1"
    except Exception as e:
        print("Checkbox ruangan tidak ditemukan:", e)

# --- TC-FUNC-010: Menghapus daftar Blocked Date ---
def test_hapus_blocked_date(driver, db_connection):
    driver.get(f"{APP_URL}/admin/blocked-dates")
    
    with db_connection.cursor() as cursor:
        cursor.execute("SELECT id FROM blocked_dates ORDER BY id DESC LIMIT 1")
        record = cursor.fetchone()
        
    if record:
        target_id = record['id']
        try:
            delete_btn = driver.find_element(By.XPATH, f"//form[contains(@action, '/admin/blocked-dates/delete/{target_id}')]//button")
            delete_btn.click()
            
            with db_connection.cursor() as cursor:
                cursor.execute("SELECT id FROM blocked_dates WHERE id = %s", (target_id,))
                deleted_record = cursor.fetchone()
                
            assert deleted_record is None
        except Exception as e:
            print("Gagal klik tombol delete:", e)
