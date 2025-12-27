# fake_anomaly.py
import firebase_admin, time, random
from firebase_admin import credentials, db

cred = credentials.Certificate("firebase_service_account.json")
firebase_admin.initialize_app(cred, {
    'databaseURL': "https://iot-nhom32-default-rtdb.asia-southeast1.firebasedatabase.app/"
})

ref = db.reference('sensor_data')
ref.delete()

# 30 điểm bình thường
for _ in range(30):
    temp = round(random.gauss(28, 3), 1)
    hum = round(random.gauss(60, 8), 1)
    ref.push({'temperature': temp, 'humidity': hum, 'timestamp': time.time() - random.randint(0, 3600), 'anomaly': False})

# 5 điểm bất thường
anomalies = [
    (42.3, 35.1, "14:25"), (48.7, 28.4, "15:10"), (22.1, 88.9, "16:05"),
    (30.5, 12.3, "17:30"), (39.9, 45.0, "18:15")
]
for temp, hum, t_str in anomalies:
    fake_time = time.time() - random.randint(0, 3600)
    ref.push({'temperature': temp, 'humidity': hum, 'timestamp': fake_time, 'anomaly': True})

print("Dữ liệu giả đã tạo – mở Dashboard!")