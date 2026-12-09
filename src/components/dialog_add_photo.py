import streamlit as st
from src.database.db import enroll_student_to_subject
from src.database.config import supabase
from PIL import Image
import time




@st.dialog("Add Classroom Photos")
def add_photos_dialog():
    
    st.html("""
        <style>
            [data-testid="stDialog"] h2,
            [data-testid="stDialog"] h2 * {
                font-family: 'Climate Crisis', sans-serif !important;
                font-size: 23px !important;
                font-weight: 600 !important;
                color: rgb(41, 58, 139) !important;
                letter-spacing: 0.5px !important;
                line-height: 32px !important;
                margin: 0 0 .1px 0 !important;
            }
            [data-testid="stDialog"] [class*="st-key-upload_photos"] button {
                background-color: #EB459E !important;
                color: white !important;
                border: 1px solid #EB459E !important;
            }
        </style>
    """)
  
    st.info("Capture a classroom photo or upload existing photos to identify students for attendance.")
    
    if 'photo_tab' not in st.session_state:
        st.session_state.photo_tab = 'camera'
        
    t1 , t2 =st.columns(2)
    
    with t1:
        type_camera="primary" if st.session_state.photo_tab == 'camera' else 'tertiary'
        if st.button('Take Photo',type=type_camera,width='stretch'):
            st.session_state.photo_tab = 'camera'
            
    with t2:
            type_upload="secondary" if st.session_state.photo_tab == 'upload' else 'tertiary'
            if st.button('upload Photos',type=type_upload,width='stretch',key='upload_photos'):
                st.session_state.photo_tab = 'upload'
                
    if st.session_state.photo_tab == 'camera':
        cam_photo = st.camera_input('Take Snapshot',key='dialog_camera')
        
        if cam_photo:
            st.session_state.attendance_images.append(Image.open(cam_photo))
            st.toast("Photos uploaded successfully.", icon="✅")
            st.rerun()
            
    if st.session_state.photo_tab == 'upload':
        uploaded_files = st.file_uploader('Choose image files',type=['jpg','png','jpeg'],accept_multiple_files=True,key='dialog_photo')
        
        if uploaded_files:
            for f in uploaded_files:
                st.session_state.attendance_images.append(Image.open(f))
            st.toast('Photos Uploaded Successfully! 📸')
            st.rerun()
        