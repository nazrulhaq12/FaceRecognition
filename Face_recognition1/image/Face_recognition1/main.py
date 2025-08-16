import cv2
import numpy as np
import pandas as pd
import pickle
from datetime import datetime
import face_recognition
import os
import cvzone

# Load the Excel file
excel_file = "students.xlsx"
df = pd.read_excel(excel_file, sheet_name='Students')

# Function to get student info by ID
def get_student_info(student_id):
    student = df[df['StudentID'] == student_id].to_dict('records')
    return student[0] if student else None

# Function to update student info
def update_student_info(student_id, column, value):
    df.loc[df['StudentID'] == student_id, column] = value
    df.to_excel(excel_file, sheet_name='Students', index=False)

cap = cv2.VideoCapture(0)
cap.set(3, 640)
cap.set(4, 480)

imgBackground = cv2.imread('Resource/Backgound.jpg')
folderModePath = 'Resource/modes'
modePathList = os.listdir(folderModePath)
imgModeList = []

for path in modePathList:
    img = cv2.imread(os.path.join(folderModePath, path))
    if img is not None:
        img = cv2.resize(img, (546, 480))
        imgModeList.append(img)

print("Loading Encode Files...")
file = open('EncodeFile.p', 'rb')
encodelistKnownwithid = pickle.load(file)
file.close()
encodelistKnown, studentids = encodelistKnownwithid

modeType = 0
counter = 0
id = -1
imgstudent = None

# Variables for attendance tracking
today_date = datetime.now().strftime("%Y-%m-%d")
morning_attendance_marked = False
evening_attendance_marked = False

while True:
    success, img = cap.read()
    imgs = cv2.resize(img, (0, 0), None, 0.25, 0.25)
    imgs = cv2.cvtColor(imgs, cv2.COLOR_BGR2RGB)
    imgBackground[240:240 + 480, 55:55 + 640] = img
    faceCurFrame = face_recognition.face_locations(imgs)
    encodeCurframe = face_recognition.face_encodings(imgs, faceCurFrame)

    imgBackground[240:240 + 480, 700:700 + 578] = imgModeList[modeType]

    if faceCurFrame:
        for encodeFace, faceLoc in zip(encodeCurframe, faceCurFrame):
            matches = face_recognition.compare_faces(encodelistKnown, encodeFace)
            faceid = face_recognition.face_distance(encodelistKnown, encodeFace)

            matchIndex = np.argmin(faceid)

            if matches[matchIndex]:
                y1, x2, y2, x1 = faceLoc
                y1, x2, y2, x1 = y1 * 4, x2 * 4, y2 * 4, x1 * 4
                bbox = (x1 + 55, y1 + 240, x2 - x1, y2 - y1)
                imgBackground = cvzone.cornerRect(imgBackground.copy(), bbox, rt=0)
                if counter == 0:
                    cvzone.putTextRect(imgBackground, "Loading....", (275, 400))
                    cv2.imshow("Face Attendance", imgBackground)
                    id = studentids[matchIndex]
                    cv2.waitKey(1)

                    counter = 1
                    modeType = 1

        if counter != 0:
            if counter == 1:
                # Get the data
                studentinfo = get_student_info(id)
                print(studentinfo)

                if studentinfo:
                    # Assuming student image file is stored locally
                    imgstudent = cv2.imread(f'image/{id}.jpg')

                    # Update data of attendance only if not already marked for today
                    if not morning_attendance_marked or not evening_attendance_marked:
                        datetimeObject = datetime.strptime(studentinfo['Last_Attendance'], "%Y-%m-%d %H:%M:%S")
                        studentinfo['Total_Attendance'] += 1

                        secondElapsed = (datetime.now() - datetimeObject).total_seconds()
                        print(secondElapsed)
                        if secondElapsed > 21600:  # 6 hours in seconds
                            # Update total attendance and last attendance time
                            update_student_info(id, 'Total_Attendance', studentinfo['Total_Attendance'])
                            update_student_info(id, 'Last_Attendance', datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

                            # Mark morning or evening attendance
                            if datetime.now().hour < 12:
                                morning_attendance_marked = True
                            else:
                                evening_attendance_marked = True

                            # Display student details and image
                            modeType = 2
                            cv2.putText(imgBackground, str(studentinfo['Name']), (860, 570),
                                        cv2.FONT_HERSHEY_COMPLEX, 1, (50, 50, 50), 1)
                            cv2.putText(imgBackground, str(id), (860, 625),
                                        cv2.FONT_HERSHEY_COMPLEX, 1, (50, 50, 50), 1)
                            cv2.putText(imgBackground, str(studentinfo['Class']),
                                        (860, 675), cv2.FONT_HERSHEY_COMPLEX,
                                        1, (50, 50, 50), 1)
                            (w, h), _ = cv2.getTextSize(studentinfo['Name'], cv2.FONT_HERSHEY_COMPLEX, 1, 1)
                            offset = (578 - w) // 2
                            cv2.putText(imgBackground, str(studentinfo['Name']), (700 + offset, 445),
                                        cv2.FONT_HERSHEY_COMPLEX, 1, (50, 50, 50), 1)

                            if imgstudent is not None:
                                imgBackground[320:545, 820:1100] = cv2.resize(imgstudent, (280, 225))

                        else:
                            modeType = 3
                            counter = 0
                            imgBackground[240:240 + 480, 700:700 + 578] = imgModeList[modeType]

                    else:
                        modeType = 3
                        counter = 0
                        imgBackground[240:240 + 480, 700:700 + 578] = imgModeList[modeType]

            counter += 1
            if counter >= 20:
                counter = 0
                modeType = 0
                studentinfo = None
                imgstudent = None
                imgBackground[240:240 + 480, 700:700 + 578] = imgModeList[modeType]

    else:
        modeType = 0
        counter = 0

    cv2.imshow("Face Attendance", imgBackground)
    key = cv2.waitKey(1)
    if key == ord('q'):  # Press 'q' to quit
        break

cap.release()
cv2.destroyAllWindows()
