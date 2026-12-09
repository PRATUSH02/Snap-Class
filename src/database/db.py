from src.database.config import supabase
import bcrypt



def hash_pass(pwd):
    
    return bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()

def check_pass(pwd, hashed):
    
    return bcrypt.checkpw(pwd.encode(), hashed.encode())

def check_teacher_exists(username):
    
    response = supabase.table("teachers").select("username").eq("username", username).execute()
    return len(response.data) > 0 

def create_teacher(username, password, name):

    data = {
        "username": username,
        "password": hash_pass(password),
        "name": name
    }

    supabase.table("teachers").insert(
        data,
        returning="minimal"
    ).execute()

    return True

def teacher_login(username, password):
    response = supabase.table("teachers").select("*").eq("username", username).execute()
    if response.data:
        teacher = response.data[0]
        if check_pass(password, teacher['password']):
            return teacher
    return None

def get_all_students():
    response = supabase.table('students').select("*").execute()
    return response.data


def create_student(new_name, face_embedding=None, voice_embedding=None):
    data = {'name': new_name, 'face_embedding':face_embedding, "voice_embedding": voice_embedding}
    return supabase.table('students').insert(data).execute().data

def create_subject(subject_code, name, section, teacher_id):

    existing_subjects = (
        supabase.table("subjects")
        .select("subject_code, name, section")
        .eq("teacher_id", teacher_id)
        .execute()
    )

    matching_subjects = [
        subject for subject in existing_subjects.data
        if (
            subject["subject_code"] == subject_code
            or subject["name"].strip().lower() == name.strip().lower()
        )
    ]

    if matching_subjects:
        existing_sections = list(dict.fromkeys(
            subject["section"] for subject in matching_subjects
        ))
        return False, existing_sections

    data = {
        "subject_code": subject_code,
        "name": name,
        "section": section,
        "teacher_id": teacher_id
    }

    supabase.table("subjects").insert(
        data, returning="minimal"
    ).execute()

    return True, []


def get_teacher_subjects(teacher_id):
    response = supabase.table('subjects').select("*, subject_students(count), attendance_logs(timestamp)").eq("teacher_id", teacher_id).execute()
    subjects = response.data

    for sub in subjects:
        sub['total_students'] = sub.get("subject_students", [{}])[0].get('count', 0) if sub.get('subject_students') else 0
        attendance = sub.get('attendance_logs', [])
        unique_sessions = len(set(log['timestamp'] for log in attendance))
        sub['total_classes'] = unique_sessions


        sub.pop('subject_student', None)
        sub.pop('attendance_logs', None)

    return subjects

def enroll_student_to_subject(student_id, subject_id):
    data = {
        'student_id': student_id,
        'subject_id': subject_id
    }

    supabase.table('subject_students').insert(
        data,
        returning="minimal"
    ).execute()

    return True

def unenroll_student_to_subject(student_id, subject_id):
    
    return (
        supabase.table('subject_students')
        .delete()
        .eq('student_id', student_id)
        .eq('subject_id', subject_id)
        .execute()
        .data
    )

def get_student_subject(student_id):
    
    return (
        supabase.table('subject_students')
        .select('*, subjects(*)')
        .eq('student_id', student_id)
        .execute()
        .data
    )
    
def get_student_attendance(student_id):
    
    response = (
        supabase.table('attendance_logs')
        .select('*, subjects(*)')
        .eq('student_id', student_id)
        .execute()
    )
    return response.data

def get_subject_class_counts(subject_ids):

    if not subject_ids:
        return {}

    response = supabase.table('attendance_logs').select(
        'subject_id, timestamp'
    ).in_('subject_id', subject_ids).execute()

    session_map = {}

    for log in response.data:
        sid = log['subject_id']

        if sid not in session_map:
            session_map[sid] = set()

        session_map[sid].add(log['timestamp'])

    return {
        sid: len(timestamps)
        for sid, timestamps in session_map.items()
    }

def create_attendance(logs):

    supabase.table('attendance_logs').insert(
        logs,
        returning="minimal"
    ).execute()

    return True

def get_attendance_for_teacher(teacher_id):
    
    response = (
        supabase.table('attendance_logs')
        .select('*, subjects!inner(*)')
        .eq('subjects.teacher_id', teacher_id)
        .execute()
    )
    return response.data

def delete_subject(subject_id):

    supabase.table("attendance_logs").delete().eq(
        "subject_id", subject_id
    ).execute()

    supabase.table("subject_students").delete().eq(
        "subject_id", subject_id
    ).execute()

    supabase.table("subjects").delete().eq(
        "subject_id", subject_id
    ).execute()

    return True