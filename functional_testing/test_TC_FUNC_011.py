import pytest
from selenium.webdriver.common.by import By

APP_URL = "http://localhost:8000"

def test_TC_FUNC_011_akurasi_total_booking(driver, db_connection):
    driver.get(f"{APP_URL}/admin")
    
    widget_val = driver.find_element(By.XPATH, "//p[text()='Total Booking']/following-sibling::p").text
    
    with db_connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) as total FROM booking WHERE deleted_at IS NULL")
        db_val = cursor.fetchone()['total']
        
    record_property("ekspektasi_nilai", f"Widget UI: {widget_val} | Database: {db_val}")
    assert str(widget_val).strip() == str(db_val).strip()
