import streamlit as st
from src.ui.base_layout import style_background_dashboard , style_base_layout
from src.components.header import header_dashboard
from src.components.footer import footer_dashboard
from src.database.db import get_student_attendance, get_student_subject, unenroll_student_to_subject, get_all_students, create_student ,get_subject_class_counts
from PIL import Image
import numpy as np
from src.pipeline.face_pipeline import predict_attendance , get_face_embeddings , train_classifier
from src.pipeline.voice_pipeline import get_voice_embedding
import time
from src.components.dialog_enroll import enroll_dialog
from src.components.subject_card import subject_card



@st.dialog("Confirm Unenrollment")
def confirm_unenroll_dialog(student_id, subject_id, subject_name):
    
    st.html("""
        <style>
            [data-testid="stDialog"] h2,
            [data-testid="stDialog"] h2 * {
                font-family: 'Climate Crisis', sans-serif !important;
                font-size: 24px !important;
                font-weight: 600 !important;
                color: rgb(41, 58, 139) !important;
                letter-spacing: 0.5px !important;
                line-height: 32px !important;
                margin: 0 0 0.1px 0 !important;
            }
        </style>
    """)

    st.warning(
        f"Are you sure you want to unenroll from {subject_name}?",
        icon="⚠️"
    )

    st.html(f"""
        <style>
            .st-key-confirm_unenroll_{subject_id} button {{
                background: #DC4545 !important;
                color: white !important;
                border: 1px solid #DC4545 !important;
                font-weight: 600 !important;
            }}

            .st-key-confirm_unenroll_{subject_id} button:hover {{
                background: #C93636 !important;
                border-color: #C93636 !important;
            }}
        </style>
    """)

    col1, col2 = st.columns(2, gap="small")

    with col1:
        if st.button(
            "Cancel",
            key=f"cancel_unenroll_{subject_id}",
            width="stretch",
            type="secondary",
            icon=":material/close:"
        ):
            st.rerun()

    with col2:
        if st.button(
            "Yes, Unenroll",
            key=f"confirm_unenroll_{subject_id}",
            width="stretch",
            type="primary",
            icon=":material/delete:"
        ):
            unenroll_student_to_subject(student_id, subject_id)

            st.toast(
                f"Successfully unenrolled from {subject_name}!",
                icon="✅"
            )

            st.rerun()

def student_dashboard():
    
    student_data = st.session_state.student_data
    student_id = student_data['student_id']
    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')
    with c1:
        header_dashboard()
    with c2:
        st.subheader(f"""Welcome, {student_data['name']} """)
        if st.button("Logout", type='secondary', key='teacherlogoutbtn', shortcut="control+backspace"):
            st.session_state['is_logged_in'] = False
            del st.session_state.student_data 
            st.toast("You have been logged out successfully.", icon="👋")
            st.rerun()
            
    st.space()
    
    c1 , c2 = st.columns(2)
    
    with c1:
        st.header('Your Enrolled Subjects')
    with c2:
        if st.button('Enroll in subject',type='primary',width='stretch'):
            enroll_dialog(student_id)
    
    st.divider()
    
    with st.spinner('Loading your enrolled subjects ... '):
        subjects = get_student_subject(student_id)
        logs = get_student_attendance(student_id)
    
    if not subjects:
        st.info("You haven't enrolled in any subjects yet. Click 'Enroll in subject' to get started.")
        footer_dashboard()
        return
    
    subject_ids = [
        sub_node['subjects']['subject_id']
        for sub_node in subjects
    ]

    class_counts = get_subject_class_counts(subject_ids)

    stats_map = {}

    for log in logs:
        sid = log['subject_id']

        if sid not in stats_map:
            stats_map[sid] = set()

        if log.get('is_present'):
            stats_map[sid].add(log['timestamp'])

    cols = st.columns(1)
    for i, sub_node in enumerate(subjects):
        sub = sub_node['subjects']
        sid = sub['subject_id']
  
        stats = {
            "total": class_counts.get(sid, 0),
            "attended": len(stats_map.get(sid, set()))
        }

        def unenroll_button():
            
            st.html(f"""
                <style>
                    .st-key-unenroll_{sid} button {{
                        background-color: #FEE2E2 !important;
                        color: #B91C1C !important;
                        border: 1px solid #FECACA !important;
                    }}

                    .st-key-unenroll_{sid} button:hover {{
                        background-color: #FECACA !important;
                        color: #991B1B !important;
                        transform: scale(1.01) !important;
                    }}
                </style>
            """)
            
            if st.button(
                "Unenroll from this course",
                type='tertiary',
                width='stretch',
                icon=':material/delete_forever:',
                key=f'unenroll_{sid}'
            ):
                confirm_unenroll_dialog(
                    student_id,
                    sid,
                    sub['name']
                )

        with cols[0]:

            subject_card(
                name = sub['name'],
                code =sub['subject_code'],
                section = sub['section'],
                stats = [
                    ('📅', 'Classes', stats['total']),
                    ('✅', 'Attended', stats['attended']),
                ],
                footer_callback=unenroll_button
            )
    
    footer_dashboard()

def student_screen():

    style_background_dashboard()
    style_base_layout()
    
    if "student_data" in st.session_state:
        student_dashboard()
        return
        
    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')
    with c1:
        header_dashboard()
    with c2:
        if st.button("Go back to Home", type='secondary', key='loginbackbtn', shortcut="control+backspace"):
            st.session_state['login_type'] = None
            st.rerun()

    st.header('Login using FaceID', text_alignment='center')
    st.space()
    st.space()
    
    show_registration = False
    
    photo_source = st.camera_input("Position your face in the center")
    if photo_source:
        img = np.array(Image.open(photo_source))
        
        with st.spinner('Scanning your face and verifying your identity...'):
            detected , all_ids , num_faces = predict_attendance(img)
    
            if num_faces == 0 :
                st.warning("No face detected. Please position your face in the center and try again.")
            elif num_faces > 1:
                st.warning("Multiple faces detected. Please make sure only one person is in the frame.")
            else:
                if detected:
                    student_id = list(detected.keys())[0]
                    all_students = get_all_students()
                    student = next((s for s in all_students if s['student_id'] == student_id),None)
                    
                    if student:
                        st.session_state.is_logged_in = True
                        st.session_state.user_role = 'student'
                        st.session_state.student_data = student
                        st.toast(f"Welcome back, {student['name']}!", icon="👋")                        
                        time.sleep(1)
                        st.rerun()
                        
                else:
                    st.info("Your face isn't registered yet. Please create a new student account to continue. 🧑🏻‍🎓")
                    show_registration = True
                    
    if show_registration:
        with st.container(border=True):
            st.header('Register new profile')
            new_name = st.text_input("Enter your name", placeholder='E.g. Student')
                    
            st.info("Voice recording is required to enable voice-based attendance in your classes.")
            
            audio_data =None
            
            try:
                audio_data = st.audio_input('Clearly say: "My name is [Your Name]. I am present."')
            except Exception as e:
                st.error("Unable to access audio recording. Please try again.")
           
            if st.button('Create Account', type='primary'):

                if not new_name.strip():
                    st.warning('Please enter your name!')

                elif not audio_data:
                    st.warning('Please record your voice to continue!')

                else:
                    with st.spinner('Creating your profile and setting up face and voice recognition...'):

                        img = np.array(Image.open(photo_source))
                        encodings = get_face_embeddings(img)

                        if not encodings:
                            st.error('Could not capture your facial features for registration.')

                        else:
                            face_emb = encodings[0].tolist()

                            voice_emb = get_voice_embedding(audio_data.getvalue())

                            if voice_emb is None or len(voice_emb) == 0:
                                st.error('Voice recording failed! Please record your voice again.')

                            else:
                                try:
                                    response_data = create_student(
                                        new_name.strip(),
                                        face_embedding=face_emb,
                                        voice_embedding=voice_emb
                                    )

                                    if response_data:
                                        try:
                                            train_classifier()
                                        except Exception:
                                            st.warning('Profile created, but face recognition training failed. Please contact your teacher.')

                                        st.session_state.is_logged_in = True
                                        st.session_state.user_role = 'student'
                                        st.session_state.student_data = response_data[0]

                                        st.toast(f"Your account has been created successfully. Welcome, {new_name.strip()}!", icon="🎉")
                                        time.sleep(1)
                                        st.rerun()

                                    else:
                                        st.error('Profile creation failed! Please try again.')

                                except Exception:
                                    st.error('Unable to create your profile. Please try again.')
                
                   
    footer_dashboard()