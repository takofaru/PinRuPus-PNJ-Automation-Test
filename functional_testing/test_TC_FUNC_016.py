import pytest
from selenium.webdriver.common.by import By

APP_URL = "http://localhost:8000"

def test_TC_FUNC_016_akurasi_active_users(driver, db_connection, record_property):
    # Seeding
    with db_connection.cursor() as cursor:
        cursor.execute("INSERT INTO users (id_role, nama, email, password, status) VALUES (3, 'Dummy User', 'dummy16@test.com', 'pass', 'active')")
        inserted_id = cursor.lastrowid
        
    driver.get(f"{APP_URL}/admin/dashboard")
    widget_val = driver.find_element(By.XPATH, "//p[text()='Active' and contains(@class, 'cyan')]/following-sibling::p").text
    
    with db_connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) as total FROM users WHERE status='active'")
        db_val = cursor.fetchone()['total']
        
    record_property("ekspektasi_nilai", f"Widget UI: {widget_val} | Database: {db_val}")
    
    # Cleanup
    with db_connection.cursor() as cursor:
        cursor.execute("DELETE FROM users WHERE id_user = %s", (inserted_id,))
        
    assert str(widget_val).strip() == str(db_val).strip()
