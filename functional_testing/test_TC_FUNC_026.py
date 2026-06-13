import pytest
import time
from selenium.webdriver.common.by import By

APP_URL = "http://localhost:8000"

def test_TC_FUNC_026_tampil_daftar_feedback_admin(driver, record_property):
    driver.get(f"{APP_URL}/admin/feedback")
    time.sleep(1)
    
    table = driver.find_elements(By.TAG_NAME, "table")
    record_property("ekspektasi_nilai", "Semua data ulasan yang dikirim pengguna masuk menderet")
    assert len(table) > 0
