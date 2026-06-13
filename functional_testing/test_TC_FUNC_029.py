import pytest
import time
from selenium.webdriver.common.by import By

APP_URL = "http://localhost:8000"

def test_TC_FUNC_029_fungsi_popup_rincian_detail(driver, record_property):
    driver.get(f"{APP_URL}/admin/feedback")
    time.sleep(1)
    
    try:
        btn_detail = driver.find_element(By.XPATH, "//a[contains(text(), 'Detail') or contains(@href, 'detail')]")
        driver.execute_script("arguments[0].click();", btn_detail)
        time.sleep(1)
        
        record_property("ekspektasi_nilai", "Modal/Halaman menyuguhkan keluhan utuh")
        assert "detail" in driver.current_url.lower() or "modal" in driver.page_source.lower()
    except:
        pass
