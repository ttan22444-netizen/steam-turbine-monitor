import streamlit as st
from datetime import datetime
from utils import get_data, save_data, GENERATORS

st.set_page_config(page_title="Document Tracking", page_icon="📄")

st.title("📄 เอกสารติดตามงาน (Document Tracking)")
st.markdown("PR→PO, แบบฟอร์มบันทึกผลทดสอบ, และประวัติซ่อมบำรุงของแต่ละเครื่อง")

tab1, tab2, tab3 = st.tabs(["🧾 PR → PO", "✅ ผลทดสอบ", "🛠️ ประวัติซ่อมบำรุง"])

with tab1:
    st.subheader("ติดตาม PR → PO")
    with st.form("propo_form"):
        col1, col2 = st.columns(2)
        pr_no = col1.text_input("เลขที่ PR")
        po_no = col2.text_input("เลขที่ PO (ถ้ามี)")
        vendor = st.text_input("ผู้รับเหมา/Supplier")
        amount = st.number_input("มูลค่า (บาท)", min_value=0.0, step=100.0)
        status = st.selectbox(
            "สถานะ", ["ร่าง PR", "อนุมัติ PR", "ออก PO แล้ว", "รับของแล้ว", "ปิดงาน"]
        )
        submitted = st.form_submit_button("💾 บันทึก", type="primary")

        if submitted:
            if not pr_no:
                st.error("กรุณาระบุเลขที่ PR")
            else:
                record = {
                    "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "PR_No": pr_no,
                    "PO_No": po_no,
                    "Vendor": vendor,
                    "Amount": amount,
                    "Status": status,
                }
                save_data("PR_PO", record)
                st.success("✅ บันทึกเรียบร้อย")

    st.dataframe(get_data("PR_PO"), use_container_width=True)

with tab2:
    st.subheader("แบบฟอร์มบันทึกผลทดสอบ")
    with st.form("test_form"):
        col1, col2 = st.columns(2)
        machine = col1.selectbox("เครื่องจักร/Generator", GENERATORS)
        test_date = col2.date_input("วันที่ทดสอบ")
        tester = st.text_input("ผู้ทดสอบ / บริษัท")
        result = st.selectbox("ผลการทดสอบ", ["Pass", "Fail", "Conditional Pass"])
        cert_no = st.text_input("เลขที่ Certificate")
        remark = st.text_area("หมายเหตุ")
        submitted = st.form_submit_button("💾 บันทึกผลทดสอบ", type="primary")

        if submitted:
            if not tester:
                st.error("กรุณาระบุผู้ทดสอบ")
            else:
                record = {
                    "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "Machine": machine,
                    "Test_Date": test_date.strftime("%Y-%m-%d"),
                    "Tester": tester,
                    "Result": result,
                    "Certificate_No": cert_no,
                    "Remark": remark,
                }
                save_data("TestReports", record)
                st.success("✅ บันทึกผลทดสอบเรียบร้อย")

    st.dataframe(get_data("TestReports"), use_container_width=True)

with tab3:
    st.subheader("ประวัติซ่อมบำรุงของแต่ละเครื่อง")
    with st.form("maintenance_form"):
        col1, col2 = st.columns(2)
        machine = col1.selectbox("เครื่องจักร", GENERATORS, key="maint_machine")
        m_date = col2.date_input("วันที่ดำเนินการ", key="maint_date")
        m_type = st.selectbox(
            "ประเภทงาน", ["PM (บำรุงรักษาตามแผน)", "CM (ซ่อมแซม)", "Test (ทดสอบ)"]
        )
        description = st.text_area("รายละเอียดงาน")
        technician = st.text_input("ผู้ดำเนินการ")
        next_due = st.date_input("กำหนดครั้งถัดไป", key="next_due")
        submitted = st.form_submit_button("💾 บันทึกประวัติ", type="primary")

        if submitted:
            record = {
                "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "Machine": machine,
                "Date": m_date.strftime("%Y-%m-%d"),
                "Type": m_type,
                "Description": description,
                "Technician": technician,
                "Next_Due_Date": next_due.strftime("%Y-%m-%d"),
            }
            save_data("MaintenanceHistory", record)
            st.success("✅ บันทึกประวัติเรียบร้อย")

    hist_df = get_data("MaintenanceHistory")
    machine_filter = st.selectbox(
        "กรองตามเครื่องจักร", ["ทั้งหมด"] + GENERATORS, key="filter_machine"
    )
    if machine_filter != "ทั้งหมด" and not hist_df.empty and "Machine" in hist_df.columns:
        hist_df = hist_df[hist_df["Machine"] == machine_filter]
    st.dataframe(hist_df, use_container_width=True)
