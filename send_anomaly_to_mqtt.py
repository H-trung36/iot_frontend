import paho.mqtt.client as mqtt
import json
import time

# --- Cấu hình ---
# Đảm bảo các thông số này khớp với file backend.py
MQTT_BROKER = "broker.hivemq.com"
MQTT_TOPIC = "BTL_Nhom3/sensor" 

# Dữ liệu bất thường để gửi đi (nhiệt độ > 40°C)
anomaly_data = {
    "temperature": 50.0,
    "humidity": 20.0
}

# --- Logic gửi ---
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("MQTT kết nối thành công!")
        payload = json.dumps(anomaly_data)
        client.publish(MQTT_TOPIC, payload)
        print(f"Đã gửi dữ liệu bất thường đến topic '{MQTT_TOPIC}': {payload}")
        # Ngắt kết nối sau khi gửi
        client.disconnect()
    else:
        print(f"Kết nối MQTT thất bại, mã lỗi: {rc}")

print(f"Đang kết nối đến MQTT Broker: {MQTT_BROKER}...")
client.on_connect = on_connect
client.connect(MQTT_BROKER, 1883, 60)

# Bắt đầu vòng lặp để xử lý callbacks và tự động ngắt kết nối
client.loop_forever()
