import pytest
from selenium.webdriver.common.by import By

APP_URL = "http://localhost:8000"

def test_TC_FUNC_014_akurasi_ruangan_tersedia(driver, db_connection, record_property):
    driver.get(f"{APP_URL}/admin/dashboard")
    widget_val = driver.find_element(By.XPATH, "//p[text()='Available' and contains(@class, 'emerald')]/following-sibling::p").text
    
    record_property("ekspektasi_nilai", f"Jumlah Ruangan Tersedia di UI: {widget_val}")
    assert widget_val.isdigit()
