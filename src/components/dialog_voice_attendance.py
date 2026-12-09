import streamlit as st
from src.pipeline.voice_pipeline import process_bulk_audio
from src.database.config import supabase
import datetime
import pandas as pd
from src.components.dialog_attendance_result import show_attendance_result



@st.dialog('Voice Attendance')
def voice_attendance_dialog(selected_subject_id):
    
    if st.session_state.get('voice_attendance_subject_id') != selected_subject_id:
        st.session_state.voice_attendance_results = None
        st.session_state.voice_attendance_subject_id = selected_subject_id
    
    st.info("Record classroom audio while students say a short phrase, such as 'I am present'. AI will identify enrolled students from their voices.")    
    audio_data = st.audio_input("Record Classroom audio")
    
    if st.button('Analyze Audio',width='stretch',type='primary'):
        
        if audio_data is None:
            st.warning("Please record audio first.")
            return
        
        with st.spinner('Analyzing voice recordings and identifying students...'):
            
            enrolled_res = supabase.table('subject_students').select("*, students(*)").eq('subject_id',selected_subject_id ).execute()
            enrolled_students = enrolled_res.data
            
            if not enrolled_students:
                st.warning('No students are enrolled in this course')
                return
            
            candidates_dict = {
                s['students']['student_id'] : s['students']['voice_embedding']
                for s in enrolled_students if s['students']['voice_embedding']
            }
            
            if not candidates_dict:
                st.warning("None of the enrolled students have registered their voice yet.")
                return
            
            audio_bytes = audio_data.read()
            
            detected_scores = process_bulk_audio(audio_bytes , candidates_dict)
            
            results, attendance_to_log  = [], []

            current_timestamp = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


            for node in enrolled_students:
                student = node['students']
                score = detected_scores.get(student['student_id'],0.0)
                is_present = bool(score>0)
                
                results.append({
                    "Name": student['name'],
                    "ID": student['student_id'],
                    "Source": score if is_present else "-",
                    "Status": "✅ Present" if is_present else "❌ Absent"
                })

                attendance_to_log.append({
                    'student_id': student['student_id'],
                    'subject_id': selected_subject_id,
                    'timestamp': current_timestamp,
                    'is_present': bool(is_present)
                })
                
            st.session_state.voice_attendance_results = (pd.DataFrame(results),attendance_to_log)
            
    if st.session_state.get('voice_attendance_results'):
        st.divider()
        df_results , logs = st.session_state.voice_attendance_results
        show_attendance_result(df_results , logs)