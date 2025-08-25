import streamlit as st
from automation_suite import file_organizer, system_monitor

def run_dashboard():
    st.title("Automation Suite Dashboard")

    st.header("File Organizer")
    src = st.text_input("Source Folder", "")
    dest = st.text_input("Destination Folder", "")
    if st.button("Organize Files"):
        if src and dest:
            file_organizer.organize_downloads(src, dest)
            st.success(f"Files organized from {src} → {dest}")

    st.header("System Monitor")
    log_path = st.text_input("Log File Path", "system.log")
    if st.button("Log System Stats"):
        system_monitor.log_system_stats(log_path)
        st.success(f"System stats logged to {log_path}")
