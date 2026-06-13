import pytest
import pymysql
import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By

APP_URL = "http://localhost:8000"

@pytest.fixture(scope="session")
def db_connection():
    connection = pymysql.connect(
        host='localhost',
        user='root',
        password='root',
        database='library_booking_app',
        cursorclass=pymysql.cursors.DictCursor
    )
    yield connection
    connection.close()

@pytest.fixture(scope="function")
def driver():
    options = Options()
    options.add_argument("--start-fullscreen")
    options.add_argument("--start-maximized")
    
    drv = webdriver.Chrome(options=options)
    
    # Login otomatis sebagai admin sebelum setiap fungsi tes
    drv.get(f"{APP_URL}/login")
    try:
        time.sleep(1)
        drv.find_element(By.NAME, "identifier").send_keys("admin@pnj.ac.id")
        drv.find_element(By.NAME, "password").send_keys("akuadmin")
        
        btn = drv.find_element(By.XPATH, "//button[@type='submit']")
        drv.execute_script("arguments[0].click();", btn)
        time.sleep(2)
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
    active_driver = getattr(request.node, 'active_driver', driver)
    try:
        active_driver.save_screenshot(screenshot_path)
    except Exception as e:
        screenshot_path = f"Gagal mengambil screenshot: {e}"
        
    # Tulis file laporan sederhana
    with open(f"reports/{test_name}_report.txt", "w") as f:
        f.write(f"=== TEST REPORT ===\n")
        f.write(f"Test Name : {test_name}\n")
        f.write(f"Screenshot: {screenshot_path}\n")
        f.write(f"Status    : Selesai dijalankan\n")
