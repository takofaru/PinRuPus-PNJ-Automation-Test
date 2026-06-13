import pytest
from selenium.webdriver.common.by import By

APP_URL = "http://localhost:8000"

def test_TC_FUNC_017_akurasi_pending_users(driver, db_connection, record_property):
    # Seeding
    with db_connection.cursor() as cursor:
        cursor.execute("INSERT INTO users (id_role, nama, email, password, status) VALUES (3, 'Dummy User', 'dummy17@test.com', 'pass', 'pending kubaca')")
        inserted_id = cursor.lastrowid
    db_connection.commit()
        
    driver.get(f"{APP_URL}/admin/dashboard")
    widget_val = driver.find_element(By.XPATH, "//p[text()='Pending' and contains(@class, 'amber')]/following-sibling::p").text
    
    with db_connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) as total FROM users WHERE status='pending kubaca' AND deleted_at IS NULL")
        db_val = cursor.fetchone()['total']
        
    record_property("ekspektasi_nilai", f"Widget UI: {widget_val} | Database: {db_val}")
    
    # Soft Cleanup
    with db_connection.cursor() as cursor:
        cursor.execute("UPDATE users SET deleted_at = CURRENT_TIMESTAMP WHERE id_user = %s", (inserted_id,))
    db_connection.commit()
        
    assert str(widget_val).strip() == str(db_val).strip()
