import streamlit as st
from datetime import datetime, date
from utils import get_data, save_data, GENERATORS

st.set_page_config(page_title="Scope of Work - AVR", page_icon="📋")

st.title("📋 กำหนดขอบเขตงาน (Scope of Work)")
st.markdown("ระบุรุ่นเครื่อง/AVR, มาตรฐานทดสอบ และผลลัพธ์ที่ต้องได้")

TEST_STANDARDS = [
    "IEC 60034-1",
    "IEEE 421.4",
    "IEEE 421.5",
    "NEMA MG1",
    "IEC 60255",
    "อื่นๆ (ระบุ)",
]
DELIVERABLES = [
    "Test Report",
    "Calibration Certificate",
    "Factory Acceptance Test (FAT) Report",
    "As-built Drawing",
    "Warranty Document",
]

with st.form("scope_form"):
    col1, col2 = st.columns(2)
    machine = col1.selectbox("เครื่องจักร/Generator", GENERATORS)
    avr_model = col2.text_input("รุ่น/Model AVR", placeholder="Ex. Basler DECS-200")
    avr_serial = st.text_input("Serial Number AVR (ถ้ามี)")

    standards = st.multiselect("มาตรฐานทดสอบ", TEST_STANDARDS)
    standards_other = ""
    if "อื่นๆ (ระบุ)" in standards:
        standards_other = st.text_input("ระบุมาตรฐานอื่นๆ")

    deliverables = st.multiselect("ผลลัพธ์ที่ต้องได้ (Deliverables)", DELIVERABLES)
    due_date = st.date_input("กำหนดส่งงาน", value=date.today())
    owner = st.text_input("ผู้รับผิดชอบงาน")
    notes = st.text_area("หมายเหตุ / รายละเอียดเพิ่มเติม")

    submitted = st.form_submit_button("💾 บันทึกขอบเขตงาน", type="primary")

    if submitted:
        if not avr_model or not owner:
            st.error("กรุณากรอกรุ่น AVR และผู้รับผิดชอบให้ครบ")
        else:
            all_standards = [s for s in standards if s != "อื่นๆ (ระบุ)"]
            if standards_other:
                all_standards.append(standards_other)
            record = {
                "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "Machine": machine,
                "AVR_Model": avr_model,
                "AVR_Serial": avr_serial,
                "Test_Standards": ", ".join(all_standards),
                "Deliverables": ", ".join(deliverables),
                "Due_Date": due_date.strftime("%Y-%m-%d"),
                "Owner": owner,
                "Notes": notes,
                "Status": "Open",
            }
            save_data("ScopeOfWork", record)
            st.success("✅ บันทึกขอบเขตงานเรียบร้อย")
            st.balloons()

with st.expander("📜 รายการขอบเขตงานทั้งหมด"):
    st.dataframe(get_data("ScopeOfWork"), use_container_width=True)
