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

def test_TC_FUNC_021_ketersediaan_form_ulasan(db_connection, record_property):
    # Setup booking status to finished
    with db_connection.cursor() as cursor:
        cursor.execute("UPDATE booking SET status = 'completed' LIMIT 1")
        cursor.execute("SELECT id_booking FROM booking WHERE status = 'completed' LIMIT 1")
        b_id = cursor.fetchone()['id_booking']
        db_connection.commit()

    driver2 = get_new_browser()
    try:
        driver2.get(f"{APP_URL}/login")
        driver2.find_element(By.NAME, "identifier").send_keys("mahasiswa@stu.pnj.ac.id")
        driver2.find_element(By.NAME, "password").send_keys("akumahasiswa")
        btn = driver2.find_element(By.XPATH, "//button[@type='submit']")
        driver2.execute_script("arguments[0].click();", btn)
        time.sleep(1)
        
        driver2.get(f"{APP_URL}/feedback/create?booking={b_id}")
        time.sleep(1)
        
        form_exists = len(driver2.find_elements(By.TAG_NAME, "form")) > 0
        record_property("ekspektasi_nilai", "Sistem menampilkan form input rating dan teks")
        assert form_exists
    finally:
        driver2.quit()
