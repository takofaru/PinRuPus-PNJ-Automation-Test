from locust import HttpUser, task, between, TaskSet

class AdminTaskSkenario(TaskSet):

    # on_start DIKOSONGKAN karena server sudah menerima semua request tanpa login
    def on_start(self):
        pass

    def post_settings_form(self, payload, task_name, expected_text="Pengaturan berhasil disimpan"):
        """Helper Form Settings yang akan menangkap (catch) response dan mengecek pesan sukses/error"""
        default_form = {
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
        default_form.update(payload)
        
        # Gunakan catch_response=True agar Locust membiarkan kita mengevaluasi string di dalam response HTML
        # Tambahkan headers Referer agar fungsi back() dari PHP meredirect kembali ke halaman /admin/settings
        headers = {"Referer": f"{self.user.host}/admin/settings"}
        with self.client.post("/admin/settings/update", data=default_form, headers=headers, name=task_name, catch_response=True) as response:
            if expected_text in response.text:
                response.success()
            else:
                response.failure(f"Expected text '{expected_text}' not found in response")

    # =========================================================
    # JALUR 10 TASK PERFORMANCE TEST DENGAN VALIDASI RESPONSE
    # =========================================================

    @task
    def tc_func_001_valid_hours(self):
        self.post_settings_form({
            "library_open_time": "08:00",
            "library_close_time": "17:00"
        }, "TC-001: POST Jam Operasional Valid", "Pengaturan berhasil disimpan")

    @task
    def tc_func_002_invalid_hours(self):
        self.post_settings_form({
            "library_open_time": "09:00",
            "library_close_time": "08:00"
        }, "TC-002: POST Jam Operasional Invalid", "Jam tutup harus setelah jam buka")

    @task
    def tc_func_003_min_booking(self):
        self.post_settings_form({
            "min_booking_duration": "1"
        }, "TC-003: POST Min Booking Valid", "Pengaturan berhasil disimpan")

    @task
    def tc_func_004_max_booking(self):
        self.post_settings_form({
            "max_booking_duration": "480"
        }, "TC-004: POST Max Booking Valid", "Pengaturan berhasil disimpan")

    @task
    def tc_func_005_invalid_max_booking(self):
        self.post_settings_form({
            "max_booking_duration": "481"
        }, "TC-005: POST Max Booking Invalid", "Durasi maksimal tidak boleh lebih dari 8 jam")

    @task
    def tc_func_006_invalid_min_booking(self):
        # Karena di load.py sebelumnya menggunakan 481, dan max default adalah 240,
        # maka ini akan memicu error "Durasi minimal tidak boleh lebih dari maksimal"
        self.post_settings_form({
            "min_booking_duration": "481"
        }, "TC-006: POST Min Booking Invalid", "Durasi minimal tidak boleh lebih dari maksimal")

    @task
    def tc_func_007_valid_break(self):
        self.post_settings_form({
            "break_start_weekday": "10:00",
            "break_end_weekday": "13:00"
        }, "TC-007: POST Jam Istirahat Valid", "Pengaturan berhasil disimpan")

    @task
    def tc_func_008_invalid_break(self):
        self.post_settings_form({
            "break_start_weekday": "13:00",
            "break_end_weekday": "11:00"
        }, "TC-008: POST Jam Istirahat Invalid", "Jam selesai istirahat harus setelah jam mulai")

    @task
    def tc_func_009_operating_days(self):
        self.post_settings_form({
            "operating_day_monday": "on",
            "operating_day_tuesday": "on",
            "operating_day_wednesday": "on",
            "operating_day_thursday": "on",
            "operating_day_friday": "on"
        }, "TC-009: POST Hari Operasional", "Pengaturan berhasil disimpan")

    @task
    def tc_func_010_blocked_dates(self):
        headers = {"Referer": f"{self.user.host}/admin/blocked-dates"}
        with self.client.post("/admin/blocked-dates/confirm", data={
            "tanggal_begin": "2026-06-20",
            "tanggal_end": "2026-06-24",
            "alasan": "Ujian Akhir Semester"
        }, headers=headers, name="TC-010: POST Blocked Dates", catch_response=True) as response:
            if "Tanggal berhasil diblokir" in response.text:
                response.success()
            else:
                response.failure("Expected 'Tanggal berhasil diblokir' not found in response")


class LoadTester(HttpUser):
    tasks = [AdminTaskSkenario]
    wait_time = between(1, 3)
