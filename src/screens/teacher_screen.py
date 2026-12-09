import streamlit as st
from src.ui.base_layout import style_background_dashboard, style_base_layout
from src.components.header import header_dashboard
from src.components.footer import footer_dashboard
from src.database.db import (
    check_teacher_exists,
    create_teacher,
    teacher_login,
    get_teacher_subjects,
    get_attendance_for_teacher,
    delete_subject
)
from src.components.dialog_create_subject import create_subject_dialog
from src.components.subject_card import subject_card
from src.components.dialog_share_subject import share_subject_dialog
from src.components.dialog_add_photo import add_photos_dialog
import numpy as np
import pandas as pd
from src.database.config import supabase
from src.pipeline.face_pipeline import predict_attendance
from datetime import datetime
from src.components.dialog_attendance_result import attendance_result_dialog
from src.components.dialog_voice_attendance import voice_attendance_dialog
import json
import base64
from pathlib import Path




def teacher_screen():

    style_background_dashboard()
    style_base_layout()

    if "teacher_data" in st.session_state:
        teacher_dashboard()
    elif 'teacher_login_type' not in st.session_state or st.session_state.teacher_login_type == "login":
        teacher_screen_login()
    elif st.session_state.teacher_login_type == "register":
        teacher_screen_register()


def teacher_dashboard():

    teacher_data = st.session_state.teacher_data

    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')

    with c1:
        header_dashboard()

    with c2:
        st.subheader(f"""Welcome, {teacher_data['name']} """)

        if st.button("Logout", type='secondary', key='teacherlogoutbtn', shortcut="control+backspace"):
            st.session_state['is_logged_in'] = False
            del st.session_state.teacher_data
            st.toast("You have been logged out successfully.", icon="👋")
            st.rerun()

    st.space()

    if "current_teacher_tab" not in st.session_state:
        st.session_state.current_teacher_tab = 'take_attendance'

    teacher_tabs_section()

    footer_dashboard()


def teacher_tabs_section():

    tab1, tab2, tab3 = st.columns(3)

    with tab1:
        type1 = "primary" if st.session_state.current_teacher_tab == 'take_attendance' else "tertiary"

        st.button(
            'Take Attendance',
            type=type1,
            width='stretch',
            icon=':material/ar_on_you:',
            on_click=lambda: setattr(st.session_state, 'current_teacher_tab', 'take_attendance')
        )

    with tab2:
        type2 = "primary" if st.session_state.current_teacher_tab == 'manage_subjects' else "tertiary"

        st.button(
            'Manage Subjects',
            type=type2,
            width='stretch',
            icon=':material/book_ribbon:',
            on_click=lambda: setattr(st.session_state, 'current_teacher_tab', 'manage_subjects')
        )

    with tab3:
        type3 = "primary" if st.session_state.current_teacher_tab == 'attendance_records' else "tertiary"

        st.button(
            'Attendance Records',
            type=type3,
            width='stretch',
            icon=':material/cards_stack:',
            on_click=lambda: setattr(st.session_state, 'current_teacher_tab', 'attendance_records')
        )

    st.divider()
    
    st.html("<div style='height: .1px;'></div>")

    if st.session_state.current_teacher_tab == "take_attendance":
        teacher_tab_take_attendance()

    elif st.session_state.current_teacher_tab == "manage_subjects":
        teacher_tab_manage_subjects()

    elif st.session_state.current_teacher_tab == "attendance_records":
        teacher_tab_attendance_records()


def teacher_tab_take_attendance():

    teacher_id = st.session_state.teacher_data['teacher_id']
    st.html("""
        <div style="
            font-family:'Climate Crisis',sans-serif;
            font-size:36px;
            font-weight:600;
            color:rgb(41,58,139);
            letter-spacing:-0.5px;
            line-height:1.3;
            margin:0 0 22px 0;
        ">
            Take AI Attendance
        </div>
    """)

    if 'attendance_images' not in st.session_state:
        st.session_state.attendance_images = []

    subjects = get_teacher_subjects(teacher_id)

    if not subjects:
        st.info("You haven't created any subjects yet. Create a subject to get started.")
        return

    subject_options = {
        f"{s['name']}  |  {s['subject_code']}  |  Section {s['section']}": s['subject_id']
        for s in subjects
    }

    image_path = Path(__file__).resolve().parents[2] / "assets" / "classroom.webp"

    with open(image_path, "rb") as image_file:
        image_base64 = base64.b64encode(image_file.read()).decode()

    with st.container(border=False, key="attendance-panel"):

        st.html(f"""
            <style>
                .attendance-step {{
                    display: flex;
                    align-items: center;
                    gap: 12px;
                    margin-bottom: 9px;
                    font-family: "Inter", "Segoe UI", sans-serif;
                    font-size: 15px;
                    font-weight: 600;
                    color: #374151;
                    line-height: 1.7;
                }}
                
                .st-key-attendance-panel {{
                    background: #FFFFFF !important;
                    border: 1px solid #D5DCFA !important;
                    border-radius: 16px !important;
                    padding: 18px 20px 12px 20px !important;
                }}

                .attendance-info-card {{
                    display: flex;
                    align-items: center;
                    justify-content: space-between;
                    gap: 22px;
                    background: transparent;
                    border: none;
                    border-radius: 0;
                    padding: 4px 4px 15px 4px;
                    margin: 0;
                    font-family: 'Inter', 'Segoe UI', sans-serif;
                }}

                .attendance-info-content {{
                    flex: 1;
                    min-width: 0;
                }}

                .attendance-info-image {{
                    width: 250px;
                    height: 175px;
                    flex-shrink: 0;
                    object-fit: cover;
                    border: none;
                    border-radius: 10px;
                    padding: 0;
                    background: transparent;
                }}
            </style>

            <div class="attendance-info-card">

                <div class="attendance-info-content">

                    <div style="
                        font-size:15px;
                        font-weight:700;
                        color:#293A8B;
                        margin-bottom:12px;
                    ">
                        📋 How to Take Attendance
                    </div>

                    <div class="attendance-step">
                        <span style="color:#5865F2;font-weight:750;">01</span>
                        Choose a subject.
                    </div>

                    <div class="attendance-step">
                        <span style="color:#5865F2;font-weight:750;">02</span>
                        Add classroom photos for Face Recognition.
                    </div>

                    <div class="attendance-step">
                        <span style="color:#5865F2;font-weight:750;">03</span>
                        Run Face or Voice Recognition.
                    </div>

                    <div class="attendance-step" style="margin-bottom:0;">
                        <span style="color:#5865F2;font-weight:750;">04</span>
                        Review and confirm attendance.
                    </div>

                </div>

                <img
                    class="attendance-info-image"
                    src="data:image/webp;base64,{image_base64}"
                />

            </div>
            
        """)
        
        st.html("""
            <div style="
                height:1px;
                background:#E0E5F5;
                margin: 0 -20px .1px -20px;
            "></div>
        """)

        col1, col2 = st.columns(
            [3, 1],
            vertical_alignment='center'
        )

        with col1:
            selected_subject_label = st.selectbox(
                'Select Subject',
                options=list(subject_options.keys()),
                index=0,
                label_visibility='collapsed'
            )

        with col2:
            if st.button(
                'Add Photos',
                type='primary',
                icon=':material/photo_prints:',
                width='stretch'
            ):
                add_photos_dialog()
                    
                    
                    
                    

    selected_subject_id = subject_options[selected_subject_label]
    has_photos = bool(st.session_state.attendance_images)

    if has_photos:

        st.html(f"""
            <div style="
                font-family:'Climate Crisis', sans-serif;
                font-size:26px;
                font-weight:600;
                color:rgb(41, 58,139);
                letter-spacing:-0.5px;
                line-height:46.8px;
                margin:0 0 22px 0;
            ">
                📷 {len(st.session_state.attendance_images)} {"Photo" if len(st.session_state.attendance_images) == 1 else "Photos"} Added — Ready for Analysis
            </div>
        """)
        gallery_cols = st.columns(4)

        for idx, img in enumerate(st.session_state.attendance_images):
            with gallery_cols[idx % 4]:
                st.image(img, width='stretch', caption=f'Photo {idx+1}')

    st.html("""
        <style>
            [data-testid="stImage"] {
                margin-bottom: -15px;
            }
        </style>
    """)


    st.divider()

    c1, c2, c3 = st.columns(3, vertical_alignment='center')

    with c1:

        if st.button(
            'Clear Photos',
            width='stretch',
            type='tertiary',
            icon=':material/delete:',
            disabled=not has_photos
        ):
            st.session_state.attendance_images = []
            st.toast("All photos have been cleared.", icon="🗑️")
            st.rerun()


    with c2:

        if st.button(
            'Face Recognition',
            width='stretch',
            type='secondary',
            icon=':material/face:',
            disabled=not has_photos
        ):
            st.session_state.run_face_recognition = True


    with c3:

        if st.button(
            'Voice Recognition',
            type='primary',
            width='stretch',
            icon=':material/mic:'
        ):
            voice_attendance_dialog(selected_subject_id)

    if st.session_state.pop("run_face_recognition", False):

        with st.spinner('Analyzing classroom photos and identifying students...'):

            all_detected_ids = {}

            for idx, img in enumerate(st.session_state.attendance_images):

                img_np = np.array(img.convert('RGB'))
                detected, _, _ = predict_attendance(img_np)

                if detected:

                    for sid in detected.keys():

                        student_id = int(sid)

                        all_detected_ids.setdefault(
                            student_id, []
                        ).append(f"Photo {idx+1}")

            enrolled_res = (
                supabase.table('subject_students')
                .select("*, students(*)")
                .eq('subject_id', selected_subject_id)
                .execute()
            )

            enrolled_students = enrolled_res.data

            if not enrolled_students:

                st.warning("No students are enrolled in this subject yet.")

            else:

                results, attendance_to_log = [], []

                current_timestamp = datetime.now().isoformat(
                    timespec='microseconds'
                )

                for node in enrolled_students:

                    student = node['students']

                    sources = all_detected_ids.get(
                        int(student['student_id']), []
                    )

                    is_present = len(sources) > 0

                    results.append({
                        "Name": student['name'],
                        "ID": student['student_id'],
                        "Source": ", ".join(sources) if is_present else "-",
                        "Status": "✅ Present" if is_present else "❌ Absent"
                    })

                    attendance_to_log.append({
                        'student_id': student['student_id'],
                        'subject_id': selected_subject_id,
                        'timestamp': current_timestamp,
                        'is_present': bool(is_present)
                    })

                attendance_result_dialog(
                    pd.DataFrame(results),
                    attendance_to_log
                )            



def teacher_tab_manage_subjects():

    teacher_id = st.session_state.teacher_data['teacher_id']

    subjects = get_teacher_subjects(teacher_id)

    title_col, action_col = st.columns(
        [2.2, 1],
        vertical_alignment='center'
    )

    with title_col:
        st.html("""
            <div style="
                font-family:'Climate Crisis', sans-serif;
                font-size:32px;
                font-weight:600;
                color:rgb(41, 58, 139);
                letter-spacing:-0.16px;
                line-height:1.3;
                margin:8px 0 8px 0;
                padding:0;
            ">
                Manage Subjects
            </div>
        """)

    with action_col:
        if st.button(
            'Create New Subject',
            width='stretch',
            type='primary',
            icon=':material/add:'
        ):
            create_subject_dialog(teacher_id)

    if subjects:

        st.html(f"""
            <style>
                .manage-summary-wrapper {{
                margin: 0 0 22px 0;
                border: 1px solid #E0E5FF;
                border-radius: 20px;
                background: #FFFFFF;
            }}

                .manage-summary-card {{
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    flex-wrap: wrap;
                    gap: 12px;
                    padding: 7px 16px;
                    border-radius: 18px;
                    background: linear-gradient(
                        110deg,
                        #F5F5FF 0%,
                        #FFFFFF 55%,
                        #F0F1FF 100%
                    );
                }}

                .manage-summary-text {{
                    font-family: "Inter", "Segoe UI", sans-serif;
                    font-size: 15px;
                    font-weight: 600;
                    color: #374151;
                    letter-spacing: 0.1px;
                    line-height: 1.7;
                }}

                .manage-summary-count {{
                    background: #F0F1FF;
                    color: #5865F2;
                    border: 1px solid #DDE0FF;
                    padding: 7px 14px;
                    border-radius: 10px;
                    font-size: 14px;
                    font-weight: 700;
                    white-space: nowrap;
                }}
            </style>

            <div class="manage-summary-wrapper">
                <div class="manage-summary-card">

                    <div class="manage-summary-text">
                        Manage your classes, share class links, and keep everything organized.
                    </div>

                    <div class="manage-summary-count">
                        {len(subjects):02d} Subjects
                    </div>

                </div>
            </div>
        """)

        for sub in subjects:

            stats = [
                ("🫂", "Students", sub['total_students']),
                ("🕰️", "Classes", sub['total_classes'])
            ]

            def share_btn():
                share_subject_dialog(
                    sub['class_join_id']
                )

            def delete_btn():
                confirm_delete_subject(
                    sub['subject_id'],
                    sub['name']
                )

            subject_card(
                name=sub['name'],
                code=sub['subject_code'],
                section=sub['section'],
                stats=stats,
                share_callback=share_btn,
                delete_callback=delete_btn
            )

    else:

        st.info(
            "You haven't created any subjects yet. Click 'Create New Subject' to get started.",
            icon="📚"
        )


@st.dialog("Delete Subject")
def confirm_delete_subject(subject_id, subject_name):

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

    teacher_id = st.session_state.teacher_data['teacher_id']

    subjects = get_teacher_subjects(teacher_id)

    subject = next(
        (s for s in subjects if s['subject_id'] == subject_id),
        None
    )

    if not subject:
        st.error("Subject not found.")
        return

    st.warning(
        "This action is permanent and cannot be undone.",
        icon="⚠️"
    )

    st.html("""
        <div style="
            background:#F5F6FF;
            border:1px solid #DDE1FF;
            border-radius:13px;
            padding:15px 17px;
            font-family:sans-serif;
            color:#343746;
        ">

            <div style="
                color:#5865F2;
                font-size:12px;
                font-weight:750;
                letter-spacing:0.8px;
                margin-bottom:13px;
            ">
                WILL BE DELETED
            </div>

            <div style="
                display:grid;
                grid-template-columns:1fr 1fr;
                gap:12px 16px;
                font-size:13.5px;
                line-height:1.5;
            ">

                <div style="
                    grid-column:1 / -1;
                    display:flex;
                    align-items:center;
                    gap:9px;
                ">
                    <span style="color:#5865F2;">●</span>
                    <span>
                        Class from Teacher & Student Dashboards
                    </span>
                </div>

                <div style="display:flex;align-items:center;gap:9px;">
                    <span style="color:#5865F2;">●</span>
                    <span>Attendance Records</span>
                </div>

                <div style="display:flex;align-items:center;gap:9px;">
                    <span style="color:#5865F2;">●</span>
                    <span>Student Enrollments</span>
                </div>

            </div>
        </div>
    """)

    st.caption(
        "Review and download attendance records before deleting this subject."
    )

    if st.button(
        "Review Attendance Records",
        key=f"review_attendance_{subject_id}",
        icon=":material/analytics:",
        width="stretch",
        type="secondary"
    ):

        subject_label = (
            f"{subject['name']} | {subject['subject_code']} "
            f"| Section {subject['section']}"
        )

        st.session_state["attendance_subject_filter"] = subject_label
        st.session_state.current_teacher_tab = "attendance_records"

        st.rerun()

    confirmation = st.text_input(
        "Type subject name to confirm",
        key=f"confirm_subject_name_{subject_id}",
        placeholder="Enter subject name"
    )


    is_verified = (
        confirmation.strip() == subject_name.strip()
    )

    if confirmation.strip() and not is_verified:
        st.error(
            "Incorrect subject name. Please enter the exact subject name.",
            icon="❌"
        )

    st.html(f"""
        <style>
            .st-key-delete_confirm_{subject_id} button {{
                background:#DC4545 !important;
                color:white !important;
                border:1px solid #DC4545 !important;
                font-weight:600 !important;
            }}

            .st-key-delete_confirm_{subject_id} button:hover {{
                background:#C93636 !important;
                border-color:#C93636 !important;
            }}

            .st-key-delete_confirm_{subject_id} button:disabled {{
                background:#F3CACA !important;
                border-color:#F3CACA !important;
                color:white !important;
                opacity:0.7 !important;
            }}
        </style>
    """)

    col1, col2 = st.columns(2, gap="small")

    with col1:

        if st.button(
            "Cancel",
            key=f"cancel_delete_{subject_id}",
            width="stretch",
            type="secondary",
            icon=":material/close:"
        ):
            st.rerun()

    with col2:

        if st.button(
            "Permanently Delete",
            key=f"delete_confirm_{subject_id}",
            type="primary",
            icon=":material/delete:",
            width="stretch",
            disabled=not is_verified
        ):

            try:

                delete_subject(subject_id)

                st.session_state["attendance_subject_filter"] = "All Subjects"

                st.toast(
                    "Subject deleted successfully!",
                    icon="✅"
                )

                st.rerun()

            except Exception as e:
                st.error(f"Unable to delete subject: {e}")
                                
def teacher_tab_attendance_records():

    teacher_id = st.session_state.teacher_data['teacher_id']
    records = get_attendance_for_teacher(teacher_id)

    data = []

    for r in records:

        ts = r.get('timestamp')

        data.append({
            "ts_group": ts,
            "subject_id": r['subject_id'],
            "Date & Time": (
                datetime.fromisoformat(ts).strftime("%Y-%m-%d %I:%M %p")
                if ts else "N/A"
            ),
            "Subject": r['subjects']['name'],
            "Code": r['subjects']['subject_code'],
            "Section": r['subjects']['section'],
            "is_present": bool(r.get('is_present', False))
        })

    df = pd.DataFrame(data)

    subject_options = {"All Subjects": None}
    teacher_subjects = get_teacher_subjects(teacher_id)

    for subject in teacher_subjects:

        label = (
            f"{subject['name']} | {subject['subject_code']} "
            f"| Section {subject['section']}"
        )

        subject_options[label] = subject['subject_id']

    st.html("""
        <style>
            h2 {
                color: rgb(41, 58, 139) !important;
            }
        </style>
    """)

    st.html("""
        <div style="
            font-family:'Climate Crisis',sans-serif;
            font-size:32px;
            font-weight:600;
            color:rgb(41,58,139);
            line-height:1.3;
            margin:0;
        ">
            Attendance Records
        </div>
    """)

    if st.session_state.get("attendance_subject_filter") not in subject_options:
        st.session_state["attendance_subject_filter"] = "All Subjects"

    selected_subject = st.selectbox(
        "Select Subject",
        options=list(subject_options.keys()),
        key="attendance_subject_filter",
        label_visibility="collapsed"
    )

    selected_subject_id = subject_options[selected_subject]

    if selected_subject_id is not None and not df.empty:
        df = df[df["subject_id"] == selected_subject_id]

    if df.empty:
        st.info("No attendance records available.")
        return

    selected_subject_name = (
        "All Subjects"
        if selected_subject_id is None
        else next(
            (
                subject['name']
                for subject in teacher_subjects
                if subject['subject_id'] == selected_subject_id
            ),
            "Selected Subject"
        )
    )

    summary = (
        df.groupby(
            ['ts_group', 'Date & Time', 'Subject', 'Code', 'Section']
        )
        .agg(
            Present_Count=('is_present', 'sum'),
            Total_Count=('is_present', 'count')
        )
        .reset_index()
    )

    summary['Attendance Stats'] = (
        "✅ "
        + summary['Present_Count'].astype(str)
        + " / "
        + summary['Total_Count'].astype(str)
        + " Students"
    )
    
    display_df = (
        summary.sort_values(by='ts_group', ascending=False)
        [['Date & Time', 'Subject', 'Code', 'Section', 'Attendance Stats']]
    )

    columns_json = json.dumps(display_df.columns.tolist())

    rows_json = json.dumps(
        display_df.fillna("").astype(str).values.tolist(),
        ensure_ascii=False
    )

    class_word = "Class" if len(summary) == 1 else "Classes"

    if selected_subject_name == "All Subjects":
        title_text = f"{len(summary)} {class_word} Conducted Across All Subjects"
    else:
        title_text = f"{selected_subject_name} — {len(summary)} {class_word} Conducted"

    title_json = json.dumps(title_text)

    st.iframe(
        f"""
        <!DOCTYPE html>
        <html>
        <head>

            <style>

                * {{
                    box-sizing: border-box;
                }}

                body {{
                    margin: 0;
                    padding: 0;
                    font-family: Arial, sans-serif;
                    background: transparent;
                }}

                .attendance-card {{
                    width: 100%;
                    border: 1px solid #C9D0EA;
                    border-radius: 11px;
                    overflow: hidden;
                    background: white;
                }}

                /* Top header */

                .card-header {{
                    min-height: 54px;
                    padding: 8px 14px;
                    background: #F4F6FF;
                    display: flex;
                    align-items: center;
                    justify-content: space-between;
                    gap: 10px;
                    border-bottom: 1px solid #DCE3FF;
                    border-radius: 10px 10px 0 0;
                }}

                .heading {{
                    font-size: 17px;
                    font-weight: 750;
                    color: #293A8B;
                    white-space: nowrap;
                    overflow: hidden;
                    text-overflow: ellipsis;
                }}

                .actions {{
                    display: flex;
                    align-items: center;
                    gap: 8px;
                    flex-shrink: 0;
                }}

                .action-btn {{
                    width: 35px;
                    height: 35px;
                    border: none;
                    border-radius: 9px;
                    color: white;
                    cursor: pointer;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                }}

                .download-btn {{
                    background: #D95AA8;
                }}

                .share-btn {{
                    background: #5865F2;
                }}

                .action-btn:hover {{
                    opacity: 0.88;
                }}

                /* Table */

                .table-wrapper {{
                    width: 100%;
                    overflow-x: auto;
                    border-radius: 0 0 10px 10px;
                    background: white;
                }}

                table {{
                    width: 100%;
                    border-collapse: collapse;
                    table-layout: fixed;
                    font-size: 14px;
                    color: #374151;
                }}

                th {{
                    background: #5865F2;
                    color: #FFFFFF;
                    font-weight: 500;
                    text-align: left;
                    padding: 11px 10px;
                    border-right: 1px solid #E5E7EB;
                    border-bottom: 1px solid #E5E7EB;
                }}

                td {{
                    padding: 11px 10px;
                    border-right: 1px solid #E5E7EB;
                    border-bottom: 1px solid #E5E7EB;
                    background: white;
                    overflow: hidden;
                    text-overflow: ellipsis;
                    white-space: nowrap;
                }}

                th:last-child,
                td:last-child {{
                    border-right: none;
                }}

                tbody tr:last-child td {{
                    border-bottom: none;
                }}

                th:nth-child(1), td:nth-child(1) {{ width: 23%; }}
                th:nth-child(2), td:nth-child(2) {{ width: 35%; }}
                th:nth-child(3), td:nth-child(3) {{ width: 12%; }}
                th:nth-child(4), td:nth-child(4) {{ width: 10%; }}
                th:nth-child(5), td:nth-child(5) {{ width: 20%; }}

            </style>

        </head>

        <body>

            <div class="attendance-card">

                <div class="card-header">

                    <div class="heading" id="heading"></div>

                    <div class="actions">

                        <button class="action-btn download-btn"
                            onclick="downloadImage()"
                            title="Download Attendance">

                            <svg width="18" height="18"
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                stroke-width="2"
                                stroke-linecap="round"
                                stroke-linejoin="round">

                                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                                <path d="M7 10l5 5 5-5M12 15V3"></path>

                            </svg>

                        </button>

                        <button class="action-btn share-btn"
                            onclick="shareImage()"
                            title="Share Attendance">

                            <svg width="18" height="18"
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                stroke-width="2"
                                stroke-linecap="round"
                                stroke-linejoin="round">

                                <circle cx="18" cy="5" r="3"></circle>
                                <circle cx="6" cy="12" r="3"></circle>
                                <circle cx="18" cy="19" r="3"></circle>
                                <path d="M8.7 10.7l6.6-4.4M8.7 13.3l6.6 4.4"></path>

                            </svg>

                        </button>

                    </div>

                </div>

                <div class="table-wrapper">

                    <table>

                        <thead>
                            <tr id="table-head"></tr>
                        </thead>

                        <tbody id="table-body"></tbody>

                    </table>

                </div>

            </div>

            <script>

                const columns = {columns_json};
                const rows = {rows_json};
                const title = {title_json};

                document.getElementById("heading").textContent = title;

                const tableHead = document.getElementById("table-head");
                const tableBody = document.getElementById("table-body");

                columns.forEach(column => {{

                    const th = document.createElement("th");
                    th.textContent = column;
                    tableHead.appendChild(th);

                }});

                rows.forEach(row => {{

                    const tr = document.createElement("tr");

                    row.forEach(value => {{

                        const td = document.createElement("td");
                        td.textContent = value;
                        tr.appendChild(td);

                    }});

                    tableBody.appendChild(tr);

                }});


                async function createAttendanceImage() {{

                    const padding = 16;
                    const titleHeight = 58;
                    const headerHeight = 48;
                    const rowHeight = 45;

                    const columnWidths = [210, 350, 110, 90, 200];

                    const tableWidth = columnWidths.reduce((a, b) => a + b, 0);
                    const width = tableWidth + padding * 2;

                    const height =
                        titleHeight +
                        headerHeight +
                        rows.length * rowHeight +
                        padding * 2;

                    const canvas = document.createElement("canvas");

                    canvas.width = width * 2;
                    canvas.height = height * 2;

                    const ctx = canvas.getContext("2d");
                    ctx.scale(2, 2);

                    // Background
                    ctx.fillStyle = "#FFFFFF";
                    ctx.fillRect(0, 0, width, height);

                    // Title block
                    ctx.fillStyle = "#F4F6FF";
                    ctx.strokeStyle = "#DCE3FF";
                    ctx.lineWidth = 1;

                    ctx.beginPath();
                    ctx.roundRect(
                        padding,
                        padding,
                        tableWidth,
                        titleHeight,
                        9
                    );
                    ctx.fill();
                    ctx.stroke();

                    // Title text
                    ctx.fillStyle = "#293A8B";
                    ctx.font = "bold 19px Arial";
                    ctx.textBaseline = "middle";

                    ctx.fillText(
                        title,
                        padding + 15,
                        padding + titleHeight / 2
                    );

                    // Table header
                    let y = padding + titleHeight;

                    ctx.fillStyle = "#5865F2";
                    ctx.fillRect(padding, y, tableWidth, headerHeight);

                    ctx.font = "bold 15px Arial";
                    ctx.fillStyle = "#FFFFFF";

                    let x = padding;

                    columns.forEach((column, i) => {{

                        ctx.fillText(column, x + 12, y + 27);
                        x += columnWidths[i];

                    }});

                    // Table rows
                    rows.forEach((row, index) => {{

                        y = padding + titleHeight + headerHeight + index * rowHeight;

                        // Alternate row background
                        ctx.fillStyle =
                            index % 2 === 0 ? "#FFFFFF" : "#E0E3FF";

                        ctx.fillRect(padding, y, tableWidth, rowHeight);

                        ctx.font = "14px Arial";
                        ctx.fillStyle = "#374151";

                        x = padding;

                        row.forEach((value, i) => {{

                            ctx.save();

                            ctx.beginPath();
                            ctx.rect(x + 10, y, columnWidths[i] - 20, rowHeight);
                            ctx.clip();

                            ctx.fillText(
                                String(value),
                                x + 12,
                                y + 27
                            );

                            ctx.restore();

                            x += columnWidths[i];

                        }});

                        // Row divider
                        ctx.strokeStyle = "#E5E7EB";
                        ctx.lineWidth = 1;

                        ctx.beginPath();
                        ctx.moveTo(padding, y + rowHeight);
                        ctx.lineTo(padding + tableWidth, y + rowHeight);
                        ctx.stroke();

                    }});

                    return new Promise(resolve => {{

                        canvas.toBlob(
                            blob => resolve(blob),
                            "image/png"
                        );

                    }});
                }}                

   

                async function downloadImage() {{

                    const blob = await createAttendanceImage();
                    const url = URL.createObjectURL(blob);

                    const a = document.createElement("a");
                    a.href = url;
                    a.download = "SnapClass_Attendance_Records.png";
                    a.click();

                    URL.revokeObjectURL(url);
                }}


                async function shareImage() {{

                    try {{

                        const blob = await createAttendanceImage();

                        const file = new File(
                            [blob],
                            "SnapClass_Attendance_Records.png",
                            {{type: "image/png"}}
                        );

                        if (
                            navigator.canShare &&
                            navigator.canShare({{files: [file]}})
                        ) {{

                            await navigator.share({{
                                files: [file],
                                title: "SnapClass Attendance Records"
                            }});

                        }} else {{

                            alert(
                                "Image sharing is not supported in this browser. Please download instead."
                            );

                        }}

                    }} catch (error) {{

                        console.log(error);

                    }}
                }}

            </script>

        </body>
        </html>
        """,
        height=110 + 55 + (len(display_df) * 42) + 4
    )


def login_teacher(username, password):

    if not username or not password:
        return False

    teacher = teacher_login(username, password)

    if teacher:

        st.session_state.user_role = 'teacher'
        st.session_state.teacher_data = teacher
        st.session_state.is_logged_in = True

        return True

    return False


def teacher_screen_login():

    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')

    with c1:
        header_dashboard()

    with c2:
        if st.button(
            "Go back to Home",
            type='secondary',
            key='teacherloginbackbtn',
            shortcut="control+backspace"
        ):
            st.session_state['login_type'] = None
            st.rerun()

    st.header('Login using password', text_alignment='center')

    st.space()
    st.space()

    teacher_username = st.text_input("Enter username", placeholder='@Teacher')

    teacher_pass = st.text_input(
        "Enter password",
        type='password',
        placeholder="Teacher@2026"
    )

    st.divider()
    
    btnc1, btnc2 = st.columns(2)

    with btnc1:

        if st.button(
            'Login',
            icon=':material/passkey:',
            shortcut='control+enter',
            width='stretch'
        ):

            if not teacher_username.strip() or not teacher_pass:
                st.warning("Please enter your username and password.")

            elif not check_teacher_exists(teacher_username.strip()):
                st.error("No account found with this username. Please create a teacher account.")

            elif login_teacher(teacher_username.strip(), teacher_pass):
                st.toast("Welcome back! You've successfully logged in.", icon="👋")

                import time
                time.sleep(1)

                st.rerun()

            else:
                st.error("Incorrect password. Please check your password and try again.")

    with btnc2:

        if st.button(
            'Register Instead',
            type="primary",
            icon=':material/passkey:',
            width='stretch'
        ):
            st.session_state.teacher_login_type = 'register'
            st.rerun()

    footer_dashboard()


def register_teacher(teacher_username, teacher_name, teacher_pass, teacher_pass_confirm):

    if not teacher_username or not teacher_name or not teacher_pass:
        return False, "Please fill in all required fields."

    if check_teacher_exists(teacher_username):
        return False, "This username is already taken. Please choose another one."

    if teacher_pass != teacher_pass_confirm:
        return False, "Passwords do not match. Please try again."

    try:
        create_teacher(teacher_username, teacher_pass, teacher_name)
        return True, "Your account has been created successfully. Please log in."

    except Exception as e:
        return False, "Something went wrong while creating your account. Please try again."


def teacher_screen_register():

    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')

    with c1:
        header_dashboard()

    with c2:
        if st.button(
            "Go back to Home",
            type='secondary',
            key='teacherregisterbackbtn',
            shortcut="control+backspace"
        ):
            st.session_state['login_type'] = None
            st.rerun()

    st.header('Register your teacher profile')

    st.space()
    st.space()

    teacher_username = st.text_input("Enter username", placeholder='@Teacher')

    teacher_name = st.text_input("Enter name", placeholder='Teacher')

    teacher_pass = st.text_input(
        "Enter password",
        type='password',
        placeholder="Teacher@2026"
    )

    teacher_pass_confirm = st.text_input(
        "Confirm your password",
        type='password',
        placeholder="Teacher@2026"
    )

    st.divider()

    btnc1, btnc2 = st.columns(2)

    with btnc1:

        if st.button(
            'Register now',
            icon=':material/passkey:',
            shortcut='control+enter',
            width='stretch'
        ):

            success, message = register_teacher(
                teacher_username,
                teacher_name,
                teacher_pass,
                teacher_pass_confirm
            )

            if success:
                st.success(message)

                import time
                time.sleep(2)

                st.session_state.teacher_login_type = "login"
                st.rerun()

            else:
                st.error(message)

    with btnc2:

        if st.button(
            'Login Instead',
            type="primary",
            icon=':material/passkey:',
            width='stretch'
        ):
            st.session_state.teacher_login_type = 'login'
            st.rerun()

    footer_dashboard()