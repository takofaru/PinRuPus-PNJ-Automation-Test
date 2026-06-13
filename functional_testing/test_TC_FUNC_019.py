import pytest
import time
from selenium.webdriver.common.by import By

APP_URL = "http://localhost:8000"

def test_TC_FUNC_019_quick_links_manage_rooms(driver, record_property):
    driver.get(f"{APP_URL}/admin/dashboard")
    link = driver.find_element(By.XPATH, "//span[text()='Manage Rooms']/parent::a")
    driver.execute_script("arguments[0].scrollIntoView(true);", link)
    time.sleep(1)
    link.click()
    time.sleep(2)
    
    record_property("ekspektasi_nilai", f"URL Tujuan Akhir: {driver.current_url}")
    assert "/admin/rooms" in driver.current_url
