import streamlit as st
import firebase_admin
from firebase_admin import credentials, db
import pandas as pd
import plotly.express as px
import time


FIREBASE_SERVICE_ACCOUNT = "firebase_service_account.json"
DATABASE_URL = "https://iot-nhom32-default-rtdb.asia-southeast1.firebasedatabase.app/"
# ===================================================

# Khởi tạo Firebase
if not firebase_admin._apps:
    cred = credentials.Certificate(FIREBASE_SERVICE_ACCOUNT)
    firebase_admin.initialize_app(cred, {'databaseURL': DATABASE_URL})

def get_data():
    ref = db.reference('sensor_data')
    data = ref.get()
    if data:
        df = pd.DataFrame.from_dict(data, orient='index')
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s')
        df.sort_values('timestamp', inplace=True)
        return df
    return pd.DataFrame()

# ===================== UI =====================
st.title("Phát Hiện Bất Thường Môi Trường")

# Placeholder
temp_ph = st.empty()
hum_ph = st.empty()
alert_ph = st.empty()
scatter_ph = st.empty()
table_ph = st.empty()
anomaly_list_ph = st.empty()

# Lấy dữ liệu
df = get_data()

if df.empty:
    with alert_ph.container():
        st.warning("Chưa có dữ liệu. Đang chờ...")
else:
    latest = df.iloc[-1]

    # === 1. Metric mới nhất ===
    col1, col2 = st.columns(2)
    with col1:
        with temp_ph.container():
            st.metric("Nhiệt độ", f"{latest['temperature']}°C")
    with col2:
        with hum_ph.container():
            st.metric("Độ ẩm", f"{latest['humidity']}%")

    # === 2. Cảnh báo ===
    with alert_ph.container():
        if latest['anomaly']:
            st.error("BẤT THƯỜNG!")
        else:
            st.success("Hệ thống ổn định")

    # === 3. Biểu đồ SCATTER 2D ===
    with scatter_ph.container():
        fig = px.scatter(
            df,
            x='temperature',
            y='humidity',
            color='anomaly',
            color_discrete_map={False: '#1f77b4', True: '#d62728'},
            size_max=15,
            hover_data={'timestamp': '|%H:%M:%S'},
            title="Phân bố cảm biến: Bình thường (xanh) vs Bất thường (đỏ)",
            labels={'temperature': 'Nhiệt độ (°C)', 'humidity': 'Độ ẩm (%)'}
        )
        fig.update_traces(marker=dict(size=10, opacity=0.8))
        fig.update_layout(showlegend=True, legend_title="Trạng thái")
        st.plotly_chart(fig, use_container_width=True, key="scatter_chart")

    # === 4. Bảng chi tiết các điểm bất thường ===
    anomalies = df[df['anomaly']].copy()
    if not anomalies.empty:
        # Định dạng thời gian: HH:MM
        anomalies['time_str'] = anomalies['timestamp'].dt.strftime('%H:%M')
        # Tạo cột hiển thị đẹp
        anomalies['info'] = anomalies.apply(
            lambda row: f"**Nhiệt độ:** {row['temperature']}°C | **Độ ẩm:** {row['humidity']}% | **Thời gian:** {row['time_str']}",
            axis=1
        )
        # Hiển thị dưới dạng danh sách đẹp
        with anomaly_list_ph.container():
            st.subheader("Danh sách các điểm bất thường")
            for _, row in anomalies.iterrows():
                st.markdown(f"- {row['info']}")
    else:
        with anomaly_list_ph.container():
            st.info("Không có điểm bất thường nào.")

    # === 5. Bảng dữ liệu thô (tùy chọn) ===
    with table_ph.container():
        st.subheader("Bảng dữ liệu các điểm bất thường")
        if not anomalies.empty:
            display_df = anomalies[['timestamp', 'temperature', 'humidity']].copy()
            display_df['Thời gian'] = display_df['timestamp'].dt.strftime('%H:%M:%S %d/%m')
            display_df = display_df[['Thời gian', 'temperature', 'humidity']].rename(columns={
                'temperature': 'Nhiệt độ (°C)',
                'humidity': 'Độ ẩm (%)'
            })
            st.dataframe(display_df, use_container_width=True)
        else:
            st.info("Không có dữ liệu bất thường.")

# TỰ ĐỘNG CẬP NHẬT
time.sleep(10)
st.rerun()