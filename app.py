import streamlit as st
import pywhatkit as kit
import pandas as pd
import os
import time
from datetime import datetime

st.set_page_config(page_title="PyWhatKit WhatsApp Automator", layout="wide")
st.title("📱 Automated WhatsApp Messenger (Linux Edition)")

def log_message(target, msg_type, status, details=""):
    log_file = "delivery_logs.csv"
    new_data = pd.DataFrame([{
        "Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Recipient": target,
        "Type": msg_type,
        "Status": status,
        "Details": details
    }])
    if os.path.exists(log_file):
        new_data.to_csv(log_file, mode="a", header=False, index=False)
    else:
        new_data.to_csv(log_file, index=False)

tab1, tab2, tab3, tab4 = st.tabs([
    "1. Individual / Scheduled", 
    "2. Media Attachment", 
    "3. Bulk & Group Dispatch", 
    "4. Delivery Logs"
])

# --- TAB 1: INDIVIDUAL & SCHEDULED TEXT ---
with tab1:
    st.subheader("Send or Schedule Text Message")
    with st.form("single_msg_form", clear_on_submit=True):
        phone = st.text_input("Phone Number (with country code)", placeholder="+919876543210")
        message = st.text_area("Enter Message")
        send_mode = st.radio("Delivery Mode", ["Send Instantly", "Schedule for Future Time"])
        
        col1, col2 = st.columns(2)
        with col1:
            hour = st.number_input("Hour (24-hour format)", min_value=0, max_value=23, value=datetime.now().hour)
        with col2:
            minute = st.number_input("Minute", min_value=0, max_value=59, value=(datetime.now().minute + 2) % 60)
            
        submitted_1 = st.form_submit_button("Dispatch Text")

    if submitted_1:
        if not phone or not message:
            st.error("Phone number aur message dono zaroori hain.")
        else:
            try:
                if send_mode == "Send Instantly":
                    with st.spinner("Sending instant message..."):
                        kit.sendwhatmsg_instantly(phone, message, wait_time=15, tab_close=True, close_time=3)
                    st.success("Message sent successfully!")
                    log_message(phone, "Instant Text", "Sent")
                else:
                    st.info(f"Scheduled for {hour:02d}:{minute:02d}. Browser apne aap open hoga...")
                    kit.sendwhatmsg(phone, message, int(hour), int(minute), wait_time=15, tab_close=True, close_time=3)
                    st.success("Scheduled message sent!")
                    log_message(phone, f"Scheduled ({hour:02d}:{minute:02d})", "Sent")
            except Exception as e:
                st.error(f"Error: {e}")
                log_message(phone, "Text", "Failed", str(e))

# --- TAB 2: MEDIA ATTACHMENT ---
with tab2:
    st.subheader("Send Image with Caption")
    with st.form("media_form", clear_on_submit=True):
        target_id = st.text_input("Phone Number (+91...) OR WhatsApp Group ID", placeholder="+919876543210")
        caption = st.text_input("Image Caption (Optional)")
        uploaded_img = st.file_uploader("Upload Image", type=["png", "jpg", "jpeg"])
        submitted_2 = st.form_submit_button("Send Image")

    if submitted_2:
        if not target_id or not uploaded_img:
            st.error("Recipient aur Image dono select karein.")
        else:
            os.makedirs("temp_images", exist_ok=True)
            img_path = os.path.abspath(os.path.join("temp_images", uploaded_img.name))
            with open(img_path, "wb") as f:
                f.write(uploaded_img.getbuffer())
            
            try:
                with st.spinner("Sending image via WhatsApp Web..."):
                    kit.sendwhats_image(target_id, img_path, caption, wait_time=15, tab_close=True, close_time=3)
                st.success("Image sent successfully!")
                log_message(target_id, "Image Attachment", "Sent")
            except Exception as e:
                st.error(f"Failed: {e}")
                log_message(target_id, "Image Attachment", "Failed", str(e))

# --- TAB 3: BULK & GROUP DISPATCH ---
with tab3:
    st.subheader("Bulk Contacts (CSV) & Group Messaging")
    option = st.selectbox("Choose Workflow", ["Bulk Contacts via CSV", "WhatsApp Group Message"])
    
    if option == "Bulk Contacts via CSV":
        st.markdown("CSV file me `Name`, `Phone`, aur `Message` columns hone chahiye (`+91` ke saath).")
        with st.form("bulk_form"):
            csv_file = st.file_uploader("Upload CSV", type=["csv"])
            submitted_3 = st.form_submit_button("Start Bulk Dispatch")

        if submitted_3 and csv_file:
            df = pd.read_csv(csv_file)
            st.dataframe(df)
            progress = st.progress(0)
            for idx, row in df.iterrows():
                num = str(row["Phone"]).strip()
                if not num.startswith("+"):
                    num = "+" + num
                msg = str(row["Message"]).replace("{Name}", str(row["Name"]))
                try:
                    kit.sendwhatmsg_instantly(num, msg, wait_time=15, tab_close=True, close_time=3)
                    log_message(num, "Bulk CSV", "Sent")
                except Exception as e:
                    log_message(num, "Bulk CSV", "Failed", str(e))
                progress.progress((idx + 1) / len(df))
                time.sleep(3)
            st.success("Bulk campaign finished!")

    else:
        with st.form("group_form", clear_on_submit=True):
            group_id = st.text_input("WhatsApp Group Invite ID", placeholder="AB123CDEFGHijklmn")
            grp_msg = st.text_area("Group Message")
            submitted_4 = st.form_submit_button("Send to Group Instantly")

        if submitted_4:
            if group_id and grp_msg:
                try:
                    kit.sendwhatmsg_to_group_instantly(group_id, grp_msg, wait_time=15, tab_close=True, close_time=3)
                    st.success("Group message sent!")
                    log_message(group_id, "Group Message", "Sent")
                except Exception as e:
                    st.error(f"Error: {e}")
                    log_message(group_id, "Group Message", "Failed", str(e))

# --- TAB 4: DELIVERY LOGS ---
with tab4:
    st.subheader("Workflow Delivery Report")
    if os.path.exists("delivery_logs.csv"):
        st.dataframe(pd.read_csv("delivery_logs.csv"))
    else:
        st.info("Abhi tak koi message dispatch nahi hua hai.")
