import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import streamlit as st
import yaml
import tempfile
from app.excel_generator import ExcelGenerator

st.set_page_config(page_title="تبدیل YAML به گزارش Excel", layout="centered")

st.title("تبدیل YAML به گزارش حرفه‌ای Excel")
st.write("یک فایل YAML با ساختار مناسب آپلود کنید تا گزارش اکسل تولید شود.")

uploaded_file = st.file_uploader("انتخاب فایل YAML", type=["yaml", "yml"])

if uploaded_file is not None:
    try:
        yaml_data = yaml.safe_load(uploaded_file)
        st.success("فایل با موفقیت بارگذاری شد.")
        if st.button("تولید گزارش Excel"):
            with st.spinner("در حال تولید گزارش..."):
                excel_path = ExcelGenerator().create_excel(yaml_data)
                with open(excel_path, "rb") as f:
                    st.download_button(
                        label="دانلود فایل Excel",
                        data=f,
                        file_name="report.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
    except Exception as e:
        st.error(f"خطا در پردازش فایل: {e}")

st.markdown("---")
st.info("نمونه ساختار YAML و امکانات پیشرفته را در مستندات پروژه ببینید.") 