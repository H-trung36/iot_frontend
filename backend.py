import json
import time
import firebase_admin
from firebase_admin import credentials, db
import paho.mqtt.client as mqtt
import requests
import joblib
import os


FIREBASE_SERVICE_ACCOUNT = "firebase_service_account.json"
DATABASE_URL = "https://iot-nhom32-default-rtdb.asia-southeast1.firebasedatabase.app/"  # Thay YOUR_PROJECT_ID
MQTT_BROKER = "broker.hivemq.com"
MQTT_TOPIC = "BTL_Nhom3/sensor"  # Thay sau khi có từ Thành viên 2
MODEL_PATH = "isolation_forest_model.pkl"  # Chưa có → dùng giả

TELEGRAM_API_TOKEN = "8586643951:AAHJ_GxtDYBNl7Lf_vAiDS9baefd9JmmJ2g"  
TELEGRAM_CHAT_ID = "-5261749094"       
# ======================================================

# Khởi tạo Firebase
try:
    if not firebase_admin._apps:
        cred = credentials.Certificate(FIREBASE_SERVICE_ACCOUNT)
        firebase_admin.initialize_app(cred, {'databaseURL': DATABASE_URL})
    print("Firebase kết nối thành công!")
except Exception as e:
    print(f"Lỗi Firebase: {e}")
    exit()

# Tải model (nếu chưa có → tạo giả)
if not os.path.exists(MODEL_PATH):
    print("Chưa có model → dùng giả (luôn báo bất thường nếu >40°C)")
    class FakeModel:
        def predict(self, X):
            temp = X[0][0]
            return [-1] if temp > 40 else [1]  # >40 là bất thường
    model = FakeModel()
else:
    model = joblib.load(MODEL_PATH)
    print("Model thật đã tải!")

# Gửi Telegram
def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_API_TOKEN}/sendMessage"
    try:
        requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": message})
        print(f"Đã gửi Telegram: {message}")
    except Exception as e:
        print(f"Lỗi gửi Telegram: {e}")

# MQTT Callbacks
def on_connect(client, userdata, flags, rc):
    print(f"MQTT kết nối: {mqtt.connack_string(rc)}")
    client.subscribe(MQTT_TOPIC)

def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode()
        print(f"Nhận MQTT: {payload}")
        data = json.loads(payload)
        temp = data.get("temperature")
        hum = data.get("humidity")

        # Lưu Firebase
        ref = db.reference('sensor_data')
        new_ref = ref.push({
            'temperature': temp,
            'humidity': hum,
            'timestamp': time.time(),
            'anomaly': False
        })

        # Dự đoán
        prediction = model.predict([[temp, hum]])
        is_anomaly = prediction[0] == -1

        # Cập nhật anomaly
        new_ref.update({'anomaly': is_anomaly})

        if is_anomaly:
            msg = f"BẤT THƯỜNG!\nNhiệt độ: {temp}°C\nĐộ ẩm: {hum}%"
            send_telegram(msg)

        print(f"→ Lưu Firebase | Anomaly: {is_anomaly}")

    except Exception as e:
        print(f"Lỗi xử lý: {e}")

# Kết nối MQTT
client = mqtt.Client()
client.on_connect = on_connect
client.on_message = on_message

print("Đang kết nối MQTT...")
client.connect(MQTT_BROKER, 1883, 60)
client.loop_start()

# Test gửi tin nhắn khởi động
send_telegram("Backend đã chạy! Hệ thống sẵn sàng.")

# Chạy vô hạn
print("Backend đang chạy... Nhấn Ctrl+C để dừng.")
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("Dừng backend.")
    client.loop_stop()