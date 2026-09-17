import streamlit as st
from datetime import datetime
from utils import get_data, save_data

st.set_page_config(page_title="Vendor Management", page_icon="🏢")

st.title("🏢 หาผู้รับเหมา (Vendor Management)")
st.markdown("ทำ Vendor List, ตั้งเกณฑ์คัดเลือก และขอใบเสนอราคาอย่างน้อย 3 ราย")

tab1, tab2 = st.tabs(["📇 Vendor List", "📝 ขอใบเสนอราคา (RFQ)"])

with tab1:
    st.subheader("เพิ่มผู้รับเหมาใหม่")
    with st.form("vendor_form"):
        col1, col2 = st.columns(2)
        vendor_name = col1.text_input("ชื่อบริษัท")
        contact = col2.text_input("ผู้ติดต่อ / เบอร์โทร")
        experience = st.number_input("ประสบการณ์ (ปี)", min_value=0, step=1)
        equipment = st.text_area(
            "เครื่องมือ/อุปกรณ์ทดสอบที่มี",
            placeholder="Ex. AVR test bench, insulation resistance tester",
        )
        certification = st.text_input("ใบรับรอง/มาตรฐานที่ผ่าน")
        rating = st.slider("คะแนนประเมิน (1-5)", 1, 5, 3)
        submitted = st.form_submit_button("💾 เพิ่มผู้รับเหมา", type="primary")

        if submitted:
            if not vendor_name:
                st.error("กรุณาระบุชื่อบริษัท")
            else:
                record = {
                    "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "Vendor_Name": vendor_name,
                    "Contact": contact,
                    "Experience_Years": experience,
                    "Equipment": equipment,
                    "Certification": certification,
                    "Rating": rating,
                }
                save_data("Vendors", record)
                st.success("✅ เพิ่มผู้รับเหมาเรียบร้อย")

    st.subheader("📜 รายชื่อผู้รับเหมาทั้งหมด")
    vendors_df = get_data("Vendors")
    st.dataframe(vendors_df, use_container_width=True)

with tab2:
    st.subheader("ขอใบเสนอราคา (ควรมีอย่างน้อย 3 ราย)")
    vendors_df = get_data("Vendors")
    vendor_names = (
        vendors_df["Vendor_Name"].dropna().unique().tolist()
        if not vendors_df.empty and "Vendor_Name" in vendors_df.columns
        else []
    )

    if not vendor_names:
        st.info("ℹ️ ยังไม่มีผู้รับเหมาในระบบ กรุณาเพิ่มที่แท็บ Vendor List ก่อน")

    with st.form("rfq_form"):
        job_ref = st.text_input("อ้างอิงงาน (Job / AVR Model)")
        selected_vendors = st.multiselect(
            "เลือกผู้รับเหมาที่ขอใบเสนอราคา", vendor_names
        )
        if 0 < len(selected_vendors) < 3:
            st.warning("⚠️ ควรขอใบเสนอราคาอย่างน้อย 3 ราย")

        quote_vendor = st.selectbox(
            "ผู้รับเหมา (สำหรับบันทึกราคาที่ได้รับ)",
            selected_vendors if selected_vendors else vendor_names,
        )
        quote_amount = st.number_input("ราคาที่เสนอ (บาท)", min_value=0.0, step=100.0)
        quote_status = st.selectbox(
            "สถานะ",
            ["ขอใบเสนอราคาแล้ว", "ได้รับใบเสนอราคา", "คัดเลือกแล้ว", "ปฏิเสธ"],
        )
        submitted = st.form_submit_button("💾 บันทึก RFQ", type="primary")

        if submitted:
            if not job_ref or not quote_vendor:
                st.error("กรุณาระบุอ้างอิงงานและเลือกผู้รับเหมา")
            else:
                record = {
                    "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "Job_Ref": job_ref,
                    "Vendor_Name": quote_vendor,
                    "Requested_Vendors": ", ".join(selected_vendors),
                    "Quote_Amount": quote_amount,
                    "Status": quote_status,
                }
                save_data("RFQ", record)
                st.success("✅ บันทึก RFQ เรียบร้อย")

    st.subheader("📜 ประวัติ RFQ")
    st.dataframe(get_data("RFQ"), use_container_width=True)
