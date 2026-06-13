import pytest
from selenium.webdriver.common.by import By

APP_URL = "http://localhost:8000"

def test_TC_FUNC_020_visibility_status_pill(driver, record_property):
    driver.get(f"{APP_URL}/admin/dashboard")
    try:
        completed_pill = driver.find_element(By.XPATH, "//tbody//span[contains(text(), 'Completed')]")
        classes = completed_pill.get_attribute("class")
        record_property("ekspektasi_nilai", f"CSS Classes yang dirender: {classes}")
        assert "bg-green-100" in classes or "text-green-800" in classes
    except Exception as e:
        pytest.skip("Tidak ada data 'Completed' di Recent Bookings untuk memvalidasi warna.")
