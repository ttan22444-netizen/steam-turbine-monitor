import pandas as pd
import streamlit as st
from streamlit_gsheets import GSheetsConnection

# --- เครื่องกำเนิดไฟฟ้าที่มี AVR (ใช้ร่วมกันทุกหน้า) ---
GENERATORS = [
    "Steam Turbine Generator 1N",
    "Steam Turbine Generator 2N",
    "Steam Turbine Generator 1",
    "Steam Turbine Generator 2",
]


def get_connection():
    return st.connection("gsheets", type=GSheetsConnection)


def get_data(worksheet):
    conn = get_connection()
    try:
        return conn.read(worksheet=worksheet, ttl="0")
    except Exception:
        return pd.DataFrame()


def save_data(worksheet, new_row):
    conn = get_connection()
    df = get_data(worksheet)
    updated_df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    conn.update(worksheet=worksheet, data=updated_df)
    return updated_df
