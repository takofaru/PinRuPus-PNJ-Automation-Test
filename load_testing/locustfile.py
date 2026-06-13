from locust import HttpUser, task, between, TaskSet

class AdminUAT(TaskSet):
    def on_start(self):
        # Asumsi server menerima request tanpa sesi auth strict di test environment
        # Atau load test dijalankan pada environment yang meng-ignore auth middleware
        pass

    @task(3)
    def view_dashboard(self):
        with self.client.get("/admin", catch_response=True) as response:
            if response.status_code == 200:
                response.success()

    @task(1)
    def view_feedback_list(self):
        with self.client.get("/admin/feedback", catch_response=True) as response:
            if response.status_code == 200:
                response.success()

    @task(1)
    def update_settings(self):
        payload = {
            "library_open_time": "08:00",
            "library_close_time": "17:00",
            "min_booking_duration": "60",
            "max_booking_duration": "240",
            "break_start_weekday": "12:00",
            "break_end_weekday": "13:00",
            "operating_day_monday": "on",
            "operating_day_tuesday": "on",
            "operating_day_wednesday": "on",
            "operating_day_thursday": "on",
            "operating_day_friday": "on"
        }
        with self.client.post("/admin/settings/update", data=payload, catch_response=True) as response:
            # Server mungkin me-redirect 302 jika sukses
            if response.status_code in [200, 302]:
                response.success()

class MahasiswaUAT(TaskSet):
    @task(5)
    def browse_available_rooms(self):
        # Simulasi mahasiswa mencari ruang
        with self.client.get("/", catch_response=True) as response:
            if response.status_code == 200:
                response.success()

    @task(2)
    def view_booking_form(self):
        # Simulasi membuka halaman form pemesanan
        with self.client.get("/rooms/show?id_ruangan=1", catch_response=True) as response:
            if response.status_code == 200:
                response.success()

    @task(1)
    def view_feedback_form(self):
        # Simulasi membuka form ulasan pasca peminjaman
        with self.client.get("/feedback/create?booking=1", catch_response=True) as response:
            if response.status_code in [200, 302]:
                response.success()

class AdminLoadTester(HttpUser):
    tasks = [AdminUAT]
    wait_time = between(2, 5)
    weight = 1  # Rasio 1 Admin

class MahasiswaLoadTester(HttpUser):
    tasks = [MahasiswaUAT]
    wait_time = between(1, 3)
    weight = 5  # Rasio 5 Mahasiswa
