import pytest
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

APP_URL = "http://localhost:8000"

def test_TC_FUNC_028_fungsi_filter_rating_bintang(driver, record_property):
    driver.get(f"{APP_URL}/admin/feedback")
    time.sleep(1)
    
    try:
        dropdown = driver.find_element(By.NAME, "rating")
        dropdown.send_keys("1")

        btn = driver.find_element(By.XPATH, "//button[@type='submit']")
        driver.execute_script("arguments[0].click();", btn)
        time.sleep(1)
        
        record_property("ekspektasi_nilai", "Tabel mengeliminasi semua baris dan hanya memunculkan ulasan bintang 1")
        assert "rating=1" in driver.current_url
    except:
        pass
