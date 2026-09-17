import streamlit as st
from datetime import datetime
from utils import get_data, save_data

st.set_page_config(page_title="Spare Parts", page_icon="🔧")

st.title("🔧 จัดหาอะไหล่ (Spare Parts Procurement)")
st.markdown("ทำ Spare Parts List พร้อม part number, แหล่งซื้อ และ lead time เพื่อวางแผนสต๊อกสำรอง")

with st.form("spare_form"):
    col1, col2 = st.columns(2)
    part_number = col1.text_input("Part Number")
    part_name = col2.text_input("ชื่ออะไหล่")
    machine = st.text_input("ใช้กับเครื่อง/AVR Model")
    qty = st.number_input("จำนวนที่ต้องการ", min_value=0, step=1)
    source_type = st.selectbox(
        "แหล่งซื้อ", ["ตัวแทนจำหน่ายตรง (OEM)", "อะไหล่ทดแทน (Alternative)"]
    )
    supplier = st.text_input("Supplier")
    unit_price = st.number_input("ราคาต่อหน่วย (บาท)", min_value=0.0, step=10.0)
    lead_time = st.number_input("Lead Time (วัน)", min_value=0, step=1)
    stock_qty = st.number_input("จำนวนสต๊อกปัจจุบัน", min_value=0, step=1)
    reorder_point = st.number_input("จุดสั่งซื้อซ้ำ (Reorder Point)", min_value=0, step=1)

    submitted = st.form_submit_button("💾 บันทึกอะไหล่", type="primary")

    if submitted:
        if not part_number or not part_name:
            st.error("กรุณากรอก Part Number และชื่ออะไหล่")
        else:
            status = "⚠️ ต้องสั่งซื้อ" if stock_qty <= reorder_point else "✅ พร้อมใช้งาน"
            record = {
                "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "Part_Number": part_number,
                "Part_Name": part_name,
                "Machine": machine,
                "Qty_Needed": qty,
                "Source_Type": source_type,
                "Supplier": supplier,
                "Unit_Price": unit_price,
                "Lead_Time_Days": lead_time,
                "Stock_Qty": stock_qty,
                "Reorder_Point": reorder_point,
                "Status": status,
            }
            save_data("SpareParts", record)
            st.success("✅ บันทึกรายการอะไหล่เรียบร้อย")

st.subheader("📜 Spare Parts List")
parts_df = get_data("SpareParts")
st.dataframe(parts_df, use_container_width=True)

if not parts_df.empty and "Status" in parts_df.columns:
    low_stock = parts_df[parts_df["Status"].astype(str).str.contains("ต้องสั่งซื้อ", na=False)]
    if not low_stock.empty:
        st.warning(
            f"⚠️ มีอะไหล่ {len(low_stock)} รายการที่สต๊อกต่ำกว่าจุดสั่งซื้อ ควรสั่งซื้อเพิ่ม"
        )
