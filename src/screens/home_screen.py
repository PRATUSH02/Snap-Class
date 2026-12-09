
import streamlit as st
import base64

from src.components.header import header_home
from src.components.footer import footer_home
from src.ui.base_layout import style_base_layout, style_background_home

@st.cache_data
def get_image_base64(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode()



def home_screen():

    
    student_img = get_image_base64("assets/student.png")
    teacher_img = get_image_base64("assets/teacher.png")

    header_home()
    style_background_home()
    style_base_layout()

    col1, col2 = st.columns(2, gap="large")

    with col1:
        with st.container(key="student_card"):
            st.header("I'm a Student")

            st.markdown(
                f'<img src="data:image/png;base64,{student_img}" '
                'width="145" style="display:block;margin-left:15px">',
                unsafe_allow_html=True
            )

            if st.button(
                'Student Portal',
                type='primary',
                icon=':material/arrow_outward:',
                icon_position='right'
            ):
                st.session_state['login_type'] = 'student'
                st.rerun()
                

    with col2:
        with st.container(key="teacher_card"):
            st.header("I'm a Teacher")
            st.markdown("<div style='height: 25px;'></div>", unsafe_allow_html=True)
            st.markdown(
                f'<img src="data:image/webp;base64,{teacher_img}" '
                'width="145" height="105" style="display:block; margin-left:15px;object-fit:contain; position:relative; top:-2px;">',
                unsafe_allow_html=True
            )
            
            if st.button(
                'Teacher Portal',
                type='primary',
                icon=':material/arrow_outward:',
                icon_position='right'
            ):
                st.session_state['login_type'] = 'teacher'
                st.rerun()

    footer_home()
