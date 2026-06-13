import pytest
from selenium.webdriver.common.by import By

APP_URL = "http://localhost:8000"

def test_TC_FUNC_016_akurasi_active_users(driver, db_connection):
    driver.get(f"{APP_URL}/admin/dashboard")
    
    widget_val = driver.find_element(By.XPATH, "//p[text()='Active' and contains(@class, 'cyan')]/following-sibling::p").text
    
    with db_connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) as total FROM users WHERE status='active' AND role='user'")
        db_val = cursor.fetchone()['total']
        
    assert str(widget_val).strip() == str(db_val).strip()
