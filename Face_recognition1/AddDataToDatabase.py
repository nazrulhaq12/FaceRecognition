import pandas as pd

# Load data from Excel
excel_file_path = 'students.xlsx'
df_students = pd.read_excel(excel_file_path, sheet_name='Students')

def get_student_info(student_id):
    student_info = df_students[df_students['StudentId'] == student_id]
    if not student_info.empty:
        return student_info.to_dict(orient='records')[0]
    return None

def update_student_info(student_id, field, value):
    df_students.loc[df_students['StudentId'] == student_id, field] = value
    df_students.to_excel(excel_file_path, sheet_name='Students', index=False)
