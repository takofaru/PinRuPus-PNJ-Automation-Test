import requests
session = requests.Session()
data = {
    "tanggal_begin": "2026-06-20",
    "tanggal_end": "2026-06-24",
    "alasan": "Ujian Akhir Semester"
}
headers = {"Referer": "http://localhost:8000/admin/blocked-dates"}
response = session.post("http://localhost:8000/admin/blocked-dates/confirm", data=data, headers=headers)
print("Status code:", response.status_code)
print("Text:", response.text[:200])
