import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
from datetime import datetime

# --- ตั้งค่าหน้าเว็บ ---
st.set_page_config(page_title="Vibration Log", page_icon="🏭")

# --- เชื่อมต่อ Google Sheets ---
# ต้องตั้งค่า Secrets ใน Streamlit Cloud ก่อน (ดูขั้นตอนด้านล่าง)
conn = st.connection("gsheets", type=GSheetsConnection)

def get_data():
    try:
        # อ่านข้อมูลจาก Google Sheets (Worksheet ชื่อ 'Logs')
        return conn.read(worksheet="Logs", ttl="0")
    except:
        return pd.DataFrame()

def save_data(new_row):
    try:
        df = get_data()
        updated_df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        # บันทึกกลับลง Google Sheets
        conn.update(worksheet="Logs", data=updated_df)
        st.success("✅ บันทึกข้อมูลลง Cloud เรียบร้อย!")
        st.balloons()
    except Exception as e:
        st.error(f"เกิดข้อผิดพลาดในการบันทึก: {e}")

# --- รายชื่อเครื่องจักร ---
zone_2 = ["Steam Turbine Knife", "Steam Turbine Shredder"] + [f"Steam Turbine Milling {i}" for i in range(1, 6)] + ["Steam Turbine Pump 57 t/h", "Steam Turbine Pump 80 t/h", "Steam Turbine Pump 160 t/h", "Steam Turbine Generator 1N", "Steam Turbine Generator 2N"]
zone_3 = ["Steam Turbine Generator 1", "Steam Turbine Generator 2", "Steam Turbine Shredder"]

# --- หน้าจอโปรแกรม ---
st.title("🏭 Vibration Inspection (Cloud App)")
st.markdown("เข้าใช้งานได้ผ่านมือถือและคอมพิวเตอร์")

with st.sidebar:
    inspector = st.text_input("ชื่อผู้ตรวจสอบ", placeholder="Ex. Somchai")
    zone = st.radio("เลือกโซนโรงงาน", ["Factory Zone 2", "Factory Zone 3"])

if not inspector:
    st.warning("👈 กรุณาระบุชื่อผู้ตรวจสอบที่แถบด้านซ้าย")
    st.stop()

# เลือกรายการเครื่องจักรตามโซน
machines = zone_2 if zone == "Factory Zone 2" else zone_3

# ฟอร์มกรอกข้อมูล
with st.form("entry_form"):
    st.subheader(f"📍 Checklist: {zone}")
    
    # เก็บค่า Input
    inputs = {}
    col1, col2, col3 = st.columns([3, 2, 2])
    col1.markdown("**Machine**")
    col2.markdown("**DE / NDE (mm/s)**")
    col3.markdown("**Status**")

    for m in machines:
        st.markdown(f"**⚙️ {m}**")
        c1, c2 = st.columns(2)
        de = c1.number_input(f"DE - {m}", min_value=0.0, step=0.1, key=f"{m}_de")
        nde = c2.number_input(f"NDE - {m}", min_value=0.0, step=0.1, key=f"{m}_nde")
        status = st.selectbox(f"Status - {m}", ["Normal", "Warning", "Critical"], key=f"{m}_st")
        st.divider()
        inputs[m] = {"DE": de, "NDE": nde, "Status": status}

    submitted = st.form_submit_button("💾 บันทึกข้อมูลขึ้น Cloud", type="primary")

    if submitted:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        for m, vals in inputs.items():
            # บันทึกเฉพาะเครื่องที่มีการกรอกค่า หรือ สถานะผิดปกติ
            if vals["DE"] > 0 or vals["NDE"] > 0 or vals["Status"] != "Normal":
                record = {
                    "Timestamp": timestamp,
                    "Inspector": inspector,
                    "Zone": zone,
                    "Machine": m,
                    "DE": vals["DE"],
                    "NDE": vals["NDE"],
                    "Status": vals["Status"]
                }
                save_data(record)

# --- แสดงประวัติ ---
with st.expander("📜 ดูประวัติการบันทึก (Live Data)"):
    st.dataframe(get_data())