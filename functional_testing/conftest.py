import pytest
import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
import pymysql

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
    """Fixture untuk mengelola browser Chrome dan login sebelum tiap test."""
    options = webdriver.ChromeOptions()
    # options.add_argument('--headless') 
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    
    drv = webdriver.Chrome(options=options)
    drv.implicitly_wait(10)
    
    # Pre-condition: Login sebagai Admin berdasarkan parameter old_test
    drv.get(f"{APP_URL}/login")
    try:
        drv.find_element(By.NAME, "identifier").send_keys("admin@pnj.ac.id")
        drv.find_element(By.NAME, "password").send_keys("akuadmin")
        # Sesuaikan xpath sesuai old_test
        drv.find_element(By.XPATH, "//button[@type='submit']").click()
        time.sleep(2) # Beri jeda proses login
    except Exception as e:
        print("Login dilewati atau form tidak ditemukan:", e)
        
    yield drv
    drv.quit()

@pytest.fixture(autouse=True)
def report_generator(request, driver):
    """Fixture untuk generate report teks dan screenshot otomatis setelah tiap test."""
    yield 
    
    test_name = request.node.name
    os.makedirs("reports", exist_ok=True)
    os.makedirs("screenshots", exist_ok=True)
    
    screenshot_path = f"screenshots/{test_name}.png"
    try:
        driver.save_screenshot(screenshot_path)
    except Exception as e:
        screenshot_path = f"Gagal mengambil screenshot: {e}"
        
    # Menangkap status akhir eksekusi (Pass/Fail)
    if hasattr(request.node, 'rep_call'):
        if request.node.rep_call.passed:
            status = "PASSED - Sesuai dengan ekspektasi di test case."
        elif request.node.rep_call.failed:
            status = "FAILED - Tidak sesuai ekspektasi atau terjadi error."
            error_msg = str(request.node.rep_call.longrepr)
        else:
            status = "SKIPPED"
    else:
        # Bila gagal di tahap setup (misal login gagal total)
        status = "ERROR - Gagal pada tahap inisialisasi/setup test."

    report_path = f"reports/{test_name}.txt"
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(f"--- TEST REPORT ---\n")
        f.write(f"Test Name: {test_name}\n")
        f.write(f"Status Kesesuaian: {status}\n")
        for prop in request.node.user_properties:
            if prop[0] == 'ekspektasi_nilai':
                f.write(f"Nilai Aktual: {prop[1]}\n")
        if 'error_msg' in locals():
            f.write(f"Detail Error:\n{error_msg}\n\n")
        f.write(f"Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Screenshot: {screenshot_path}\n")

@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)
