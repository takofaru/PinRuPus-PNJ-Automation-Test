import pytest
from selenium.webdriver.common.by import By

APP_URL = "http://localhost:8000"

def test_TC_FUNC_017_akurasi_suspended_users(driver, db_connection):
    driver.get(f"{APP_URL}/admin/dashboard")
    
    # Berdasarkan ekspektasi TC-017, widget Suspended Users harus ada
    # Test ini dirancang untuk FAIL karena widget tersebut tidak ada di UI (bug implementasi UI)
    widget = driver.find_element(By.XPATH, "//p[contains(text(), 'Suspended')]/following-sibling::p")
    widget_val = widget.text
    
    with db_connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) as total FROM users WHERE status='suspended' AND role='user'")
        db_val = cursor.fetchone()['total']
        
    assert str(widget_val).strip() == str(db_val).strip()
