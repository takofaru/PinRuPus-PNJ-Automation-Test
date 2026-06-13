import pytest
from selenium.webdriver.common.by import By

APP_URL = "http://localhost:8000"

def test_TC_FUNC_018_render_recent_bookings(driver, record_property):
    driver.get(f"{APP_URL}/admin/dashboard")
    rows = driver.find_elements(By.XPATH, "//h2[contains(text(), 'Recent Bookings')]/following-sibling::div//tbody/tr")
    
    record_property("ekspektasi_nilai", f"Jumlah Baris Render: {len(rows)} (Maks: 10)")
    assert len(rows) <= 10
