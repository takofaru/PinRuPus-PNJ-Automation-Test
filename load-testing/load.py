from locust import HttpUser, task, between
from bs4 import BeautifulSoup
import random

# ==========================================
# KELAS DASAR (Fungsi Bantuan)
# ==========================================
class PenggunaDasar(HttpUser):
    abstract = True # Ini kelas abstrak, tidak akan dieksekusi langsung oleh Locust
    wait_time = between(1, 4)

    def get_csrf_token(self, url):
        """Mengambil token CSRF bawaan dari tag HTML"""
        response = self.client.get(url, name="[Bypass] GET Form CSRF")
        soup = BeautifulSoup(response.text, "html.parser")
        token_input = soup.find("input", {"name": "csrf_test_name"})
        return token_input["value"] if token_input else ""


# ==========================================
# 1. KELAS ADMIN (Akses Panel Dasbor & Setting)
# ==========================================
class AdminUser(PenggunaDasar):
    weight = 1 # Bobot rasio kemunculan (1 Admin)

    def on_start(self):
        """Proses Login Khusus Admin"""
        csrf_token = self.get_csrf_token("/login")
        self.client.post("/login", data={
            "identifier": "admin@pnj.ac.id",
            "password": "akuadmin",
            "csrf_test_name": csrf_token
        }, name="[Setup] Login Admin")

    @task(3)
    def cek_dashboard(self):
        self.client.get("/admin/dashboard", name="Admin: GET Dashboard")

    @task(2)
    def cek_feedback_masuk(self):
        rating = random.choice([1, 2, 5])
        self.client.get(f"/admin/feedback?rating={rating}", name="Admin: Filter Feedback")

    @task(1)
    def buka_settings(self):
        self.client.get("/admin/settings", name="Admin: GET Settings")


# ==========================================
# 2. KELAS MAHASISWA (Akses Publik & Kirim Feedback)
# ==========================================
class MahasiswaUser(PenggunaDasar):
    weight = 10 # Bobot rasio kemunculan (10 Mahasiswa)

    def on_start(self):
        """Proses Login Khusus Mahasiswa"""
        # Pilih email mahasiswa secara acak agar simulasi lebih realistis
        email_mhs = f"mahasiswa@stu.pnj.ac.id"
        csrf_token = self.get_csrf_token("/login")
        self.client.post("/login", data={
            "identifier": email_mhs,
            "password": "akumahasiswa",
            "csrf_test_name": csrf_token
        }, name="[Setup] Login Mahasiswa")

    @task(3)
    def lihat_detail_ruangan(self):
        ruangan_id = random.randint(1, 5)
        self.client.get(f"/ruangan/detail/{ruangan_id}", name="Mhsw: GET Detail Ruangan")

    @task(2)
    def kirim_feedback_positif(self):
        csrf = self.get_csrf_token("/feedback/create?booking=999")
        self.client.post("/feedback/store", data={
            "csrf_test_name": csrf,
            "booking_id": random.randint(100, 9000),
            "rating": 5,
            "comment": "Ruangannya sangat nyaman!"
        }, name="Mhsw: POST Feedback Positif")

    @task(1)
    def kirim_feedback_negatif(self):
        csrf = self.get_csrf_token("/feedback/create?booking=999")
        self.client.post("/feedback/store", data={
            "csrf_test_name": csrf,
            "booking_id": random.randint(9001, 9999),
            "rating": 1,
            "comment": "AC tidak dingin dan kotor."
        }, name="Mhsw: POST Feedback Negatif")
