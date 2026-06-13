import pytest
import time
from selenium.webdriver.common.by import By

APP_URL = "http://localhost:8000"

def test_TC_FUNC_027_fungsi_paginasi_tabel_admin_feedback(driver, db_connection, record_property):
    # --- 1. SETUP: Eksekusi banyak SQL untuk membuat data dummy ---
    penanda_dummy = "dummy_test_paginasi"
    jumlah_data_dummy = 100 # Sesuaikan agar melebihi limit 1 halaman aplikasi Anda
    
    with db_connection.cursor() as cursor:
        for i in range(jumlah_data_dummy):
            # Menggunakan dummy booking_id (angkanya dibesarkan agar tidak bentrok) dan user_id = 1
            query = """
                INSERT INTO feedback (booking_id, user_id, rating, komentar, created_at, updated_at) 
                VALUES (%s, %s, %s, %s, NOW(), NOW())
            """
            cursor.execute(query, (1, 1, 5, f"{penanda_dummy} baris ke-{i+1}"))
        db_connection.commit()

    # --- 2. ACTION & ASSERTION: Uji Paginasi lewat UI ---
    try:
        driver.get(f"{APP_URL}/admin/feedback")
        time.sleep(2) # Beri waktu ekstra agar tabel termuat penuh
        
        # Cari tombol navigasi ke halaman 2 (Bisa disesuaikan XPath-nya jika struktur HTML berbeda)
        btn_page_2 = driver.find_element(By.XPATH, "//a[contains(@href, 'page=2')]")
        
        # Scroll ke elemen jika tertutup footer/elemen lain, lalu klik
        driver.execute_script("arguments[0].scrollIntoView(true);", btn_page_2)
        time.sleep(0.5)
        driver.execute_script("arguments[0].click();", btn_page_2)
        time.sleep(1)
        
        record_property("ekspektasi_nilai", "Data halaman kedua berhasil termuat menggantikan halaman pertama")
        
        # Validasi URL berubah
        assert "page=2" in driver.current_url, "URL tidak berubah ke halaman 2 setelah diklik."
        
    except Exception as e:
        record_property("ekspektasi_nilai", "Test gagal: Tombol paginasi tidak ditemukan atau error lainnya.")
        raise e
        
    finally:
        # --- 3. TEARDOWN: Hapus kembali data dummy yang baru saja di-insert ---
        with db_connection.cursor() as cursor:
            # Menghapus spesifik hanya data yang komentar-nya mengandung penanda dummy kita
            cursor.execute("DELETE FROM feedback WHERE komentar LIKE %s", (f"{penanda_dummy}%",))
            db_connection.commit()
