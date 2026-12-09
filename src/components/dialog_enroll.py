import streamlit as st
from src.database.db import enroll_student_to_subject
from src.database.config import supabase
import time
import html
import textwrap



@st.dialog("Enroll in Subject")
def enroll_dialog(student_id):
    
    st.html("""
        <style>
            [data-testid="stDialog"] h2,
            [data-testid="stDialog"] h2 * {
                font-family: 'Climate Crisis', sans-serif !important;
                font-size: 25px !important;
                font-weight: 800 !important;
                color: rgb(41, 58, 139) !important;
                letter-spacing: 0.5px !important;
                line-height: 32px !important;
                margin: 0 0 0.1px 0 !important;
            }
        </style>
    """)

    state_key = f"manual_enroll_subject_{student_id}"
    success_key = f"manual_enroll_success_{student_id}"
    
    st.info("Enter the Class Join ID shared by your teacher to enroll in the class.")

    class_join_id = st.text_input(
        'Class Join ID',
        placeholder='Eg. SC-2809271964AA4404B21B525B3DE6D4A8'
    )

    if st.button('Find Class', type='primary', width='stretch'):

        if class_join_id.strip():

            res = (
                supabase.table('subjects')
                .select('subject_id, name, subject_code, section, teacher_id')
                .eq('class_join_id', class_join_id.strip().upper())
                .execute()
            )

            if res.data:
                subject = res.data[0]

                teacher_res = (
                    supabase.table('teachers')
                    .select('name')
                    .eq('teacher_id', subject['teacher_id'])
                    .execute()
                )

                teacher_name = teacher_res.data[0]['name'] if teacher_res.data else "N/A"

                st.session_state[state_key] = {
                    'subject': subject,
                    'teacher_name': teacher_name,
                    'class_join_id': class_join_id.strip().upper()
                }

            else:
                st.session_state.pop(state_key, None)
                st.error("Invalid Class Join ID. Please check and try again.")

        else:
            st.warning("Please enter a Class Join ID.")

    if state_key in st.session_state:
        cached_class_id = st.session_state[state_key].get('class_join_id', '')

        if (
            not class_join_id.strip()
            or class_join_id.strip().upper() != cached_class_id
        ):
            st.session_state.pop(state_key, None)

    if state_key in st.session_state:

        class_data = st.session_state[state_key]
        subject = class_data['subject']

        check = (
            supabase.table('subject_students')
            .select('*')
            .eq('subject_id', subject['subject_id'])
            .eq('student_id', student_id)
            .execute()
        )

        if check.data:
            st.warning("You are already enrolled in this class.")
            st.session_state.pop(state_key, None)
        else:

            subject_name = html.escape(str(subject['name']))
            subject_code = html.escape(str(subject['subject_code']))
            section = html.escape(str(subject['section']))

            st.html(textwrap.dedent(f"""
                <style>
                    .subject-name-card {{
                        background: rgba(255,255,255,0.65);
                        border: 1px solid #DDE1FA;
                        border-radius: 11px;
                        padding: 12px 14px;
                        transition: all 0.25s ease;
                    }}

                    .subject-name-card:hover {{
                        background: #FFFFFF;
                        border-color: #8792FF;
                        box-shadow: 0 4px 12px rgba(88,101,242,0.13);
                        transform: translateY(-2px);
                    }}
                </style>

                <div style="
                    background: linear-gradient(135deg, #F0F1FF, #E5E8FF);
                    border: 1px solid #D5DAFF;
                    border-left: 5px solid #5865F2;
                    border-radius: 15px;
                    padding: 17px 19px;
                    margin: 5px 0 1px 0;
                    font-family: sans-serif;
                ">

                    <div style="
                        font-size: 19px;
                        font-weight: 750;
                        color: #293A8B;
                        letter-spacing: -0.4px;
                        margin-bottom: 2px;
                    ">
                        Class Details
                    </div>

                    <div style="
                        font-size: 10px;
                        font-weight: 750;
                        letter-spacing: 1px;
                        color: #747DA5;
                        margin-bottom: 6px;
                    ">
                        SUBJECT NAME
                    </div>

                    <div class="subject-name-card">
                        <div style="
                            font-size: 15px;
                            font-weight: 700;
                            color: #293A8B;
                            line-height: 1.5;
                            overflow-wrap: anywhere;
                        ">
                            {subject_name}
                        </div>
                    </div>

                    <div style="
                        display: grid;
                        grid-template-columns: 1fr 1fr;
                        gap: 12px;
                        margin-top: 14px;
                    ">

                        <div style="
                            background: rgba(255,255,255,0.7);
                            border: 1px solid #DDE1FA;
                            border-radius: 10px;
                            padding: 11px 12px;
                            min-width: 0;
                        ">
                            <div style="
                                font-size: 10px;
                                font-weight: 750;
                                letter-spacing: 0.8px;
                                color: #7B83A3;
                                margin-bottom: 5px;
                            ">
                                SUBJECT CODE
                            </div>

                            <div style="
                                font-size: 15px;
                                font-weight: 750;
                                color: #3F4FB5;
                                overflow-wrap: anywhere;
                            ">
                                {subject_code}
                            </div>
                        </div>

                        <div style="
                            background: rgba(255,255,255,0.7);
                            border: 1px solid #DDE1FA;
                            border-radius: 10px;
                            padding: 11px 12px;
                            min-width: 0;
                        ">
                            <div style="
                                font-size: 10px;
                                font-weight: 750;
                                letter-spacing: 0.8px;
                                color: #7B83A3;
                                margin-bottom: 5px;
                            ">
                                SECTION
                            </div>

                            <div style="
                                font-size: 15px;
                                font-weight: 750;
                                color: #3F4FB5;
                            ">
                                {section}
                            </div>
                        </div>

                    </div>
                </div>
            """))

            st.divider()

            st.markdown("Would you like to enroll in this class?")

            col1, col2 = st.columns(2)

            with col1:
                if st.button('No thanks', width='stretch'):
                    st.session_state.pop(state_key, None)
                    st.rerun()

            with col2:
                if st.button('Confirm Enrollment', type='primary', width='stretch'):

                    enroll_student_to_subject(student_id, subject['subject_id'])

                    st.session_state.pop(state_key, None)
                    st.session_state[success_key] = True
                    st.rerun()

        if st.session_state.get(success_key):
            st.success("Successfully enrolled in the class! ✅")
            time.sleep(1)
            st.session_state.pop(success_key, None)
            st.rerun()