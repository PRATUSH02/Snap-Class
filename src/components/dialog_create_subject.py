import streamlit as st
from src.database.db import create_subject



@st.dialog("Create New Subject")
def create_subject_dialog(teacher_id):

    st.html("""
        <style>
            [data-testid="stDialog"] h2,
            [data-testid="stDialog"] h2 * {
                font-family: 'Climate Crisis', sans-serif !important;
                font-size: 25px !important;
                font-weight: 600 !important;
                color: rgb(41, 58, 139) !important;
                letter-spacing: 0.5px !important;
                line-height: 32px !important;
                margin: 0 0 0.1px 0 !important;
            }
        </style>
    """)

    st.info("Enter the subject details below to create a new subject.")
    sub_id = st.text_input("Subject Code" , placeholder="CS101")
    sub_name = st.text_input("Subject Name", placeholder="Introduction to Artificial Intelligence")
    sub_section = st.text_input("Section" , placeholder="A")
    
    if st.button("Create Subject Now", type='primary', width='stretch'):
        if sub_id.strip() and sub_name.strip() and sub_section.strip():
            try:
                created, existing_sections = create_subject(
                    sub_id.strip(),
                    sub_name.strip(),
                    sub_section.strip(),
                    teacher_id
                )

                if created:
                    st.toast("Subject created successfully.", icon="📚")
                    st.rerun()
                else:
                    sections = ", ".join(existing_sections)
                    st.error(
                        f"You have already created this subject in Section: {sections}.\n"
                        "You cannot create the same subject in another section."
                    )

            except Exception:
                st.error("Unable to create the subject. Please try again.")

        else:
            st.warning("Please complete all fields before creating the subject.")