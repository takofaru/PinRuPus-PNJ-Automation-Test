from locust import HttpUser, task, between, TaskSet

class AdminTaskSkenario(TaskSet):

    # on_start DIKOSONGKAN karena server sudah menerima semua request tanpa login
    def on_start(self):
        pass

    def post_settings_form(self, payload, task_name):
        """Helper Form Settings"""
        default_form = {
            "library_open_time": "08:00AM",
            "library_close_time": "05:00PM",
            "min_booking_duration": "60",
            "max_booking_duration": "240",
            "break_start_weekday": "12:00PM",
            "break_end_weekday": "01:00PM",
            "operating_day_monday": "on",
            "operating_day_tuesday": "on",
            "operating_day_wednesday": "on",
            "operating_day_thursday": "on",
            "operating_day_friday": "on"
        }
        default_form.update(payload)
        self.client.post("/admin/settings", data=default_form, name=task_name)

    # =========================================================
    # JALUR 10 TASK PERFORMANCE TEST
    # =========================================================

    @task
    def tc_func_001_valid_hours(self):
        self.post_settings_form({
            "library_open_time": "08:00AM",
            "library_close_time": "05:00PM"
        }, "TC-001: POST Jam Operasional Valid")

    @task
    def tc_func_002_invalid_hours(self):
        self.post_settings_form({
            "library_open_time": "09:00AM",
            "library_close_time": "08:00AM"
        }, "TC-002: POST Jam Operasional Invalid")

    @task
    def tc_func_003_min_booking(self):
        self.post_settings_form({
            "min_booking_duration": "1"
        }, "TC-003: POST Min Booking Valid")

    @task
    def tc_func_004_max_booking(self):
        self.post_settings_form({
            "max_booking_duration": "480"
        }, "TC-004: POST Max Booking Valid")

    @task
    def tc_func_005_invalid_max_booking(self):
        self.post_settings_form({
            "max_booking_duration": "481"
        }, "TC-005: POST Max Booking Invalid")

    @task
    def tc_func_006_invalid_min_booking(self):
        self.post_settings_form({
            "min_booking_duration": "481"
        }, "TC-006: POST Min Booking Invalid")

    @task
    def tc_func_007_valid_break(self):
        self.post_settings_form({
            "break_start_weekday": "10:00AM",
            "break_end_weekday": "01:00PM"
        }, "TC-007: POST Jam Istirahat Valid")

    @task
    def tc_func_008_invalid_break(self):
        self.post_settings_form({
            "break_start_weekday": "01:00PM",
            "break_end_weekday": "11:00AM"
        }, "TC-008: POST Jam Istirahat Invalid")

    @task
    def tc_func_009_operating_days(self):
        self.post_settings_form({
            "operating_day_monday": "on",
            "operating_day_tuesday": "on",
            "operating_day_wednesday": "on",
            "operating_day_thursday": "on",
            "operating_day_friday": "on"
        }, "TC-009: POST Hari Operasional")

    @task
    def tc_func_010_blocked_dates(self):
        self.client.post("/admin/blocked-dates", data={
            "tanggal_begin": "2026-06-20",
            "tanggal_end": "2026-06-24",
            "alasan": "Ujian Akhir Semester"
        }, name="TC-010: POST Blocked Dates")


class LoadTester(HttpUser):
    tasks = [AdminTaskSkenario]
    wait_time = between(1, 3)
