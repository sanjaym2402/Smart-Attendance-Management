# import cv2
# import face_recognition
# import os
# from datetime import datetime, timedelta
# import openpyxl
# import matplotlib.pyplot as plt

# # Initialize known face encodings and names
# known_face_encodings = []
# known_face_names = []
# active_students_ai = {}  # Track students detected for AI
# active_students_toc = {}  # Track students detected for TOC
# toc_start_time = datetime.now() + timedelta(hours=1)  # TOC starts after 1 hour

# # Constants for total classes and attendance threshold
# TOTAL_CLASSES = {"AI": 50, "TOC": 50}  # Total classes for each subject
# ATTENDANCE_THRESHOLD = 0.85  # Minimum 85% attendance required

# # Load known faces from the "students" folder
# def load_known_faces(folder="students"):
#     if not os.path.exists(folder):
#         print(f"Folder '{folder}' not found. Please create it and add face images.")
#         return
#     for file in os.listdir(folder):
#         if file.endswith(('.jpg', '.png')):
#             try:
#                 image_path = os.path.join(folder, file)
#                 image = face_recognition.load_image_file(image_path)
#                 encodings = face_recognition.face_encodings(image)
#                 if encodings:  # Ensure a face encoding is found
#                     known_face_encodings.append(encodings[0])
#                     known_face_names.append(os.path.splitext(file)[0])
#                 else:
#                     print(f"No face found in {file}. Skipping.")
#             except Exception as e:
#                 print(f"Error processing {file}: {e}")

# # Mark attendance in the Excel sheet for specific subject
# def mark_attendance_in_excel(name, subject):
#     current_time = datetime.now()
#     date = current_time.strftime('%Y-%m-%d')
#     time = current_time.strftime('%H:%M:%S')

#     # Excel file name
#     file_name = "attendance_overview.xlsx"

#     # Check if the file exists
#     if not os.path.exists(file_name):
#         workbook = openpyxl.Workbook()
#         sheet = workbook.active
#         sheet.title = "Attendance"
#         sheet.append(["Date", "Name", "Subject", "In-Time"])
#         workbook.save(file_name)

#     # Open the Excel file and update attendance
#     workbook = openpyxl.load_workbook(file_name)
#     sheet = workbook["Attendance"]

#     # Handle attendance marking
#     for row in sheet.iter_rows(values_only=True):
#         if row[0] == date and row[1] == name and row[2] == subject:  # Already marked for subject
#             return  # Skip if already marked
#     # Add a new attendance record
#     sheet.append([date, name, subject, time])
#     workbook.save(file_name)

# # Generate a consolidated monthly report with pie charts
# def generate_monthly_report():
#     file_name = "attendance_overview.xlsx"
#     if not os.path.exists(file_name):
#         print(f"{file_name} does not exist. No data to generate a report.")
#         return

#     # Open the Excel file to read data
#     workbook = openpyxl.load_workbook(file_name)
#     sheet = workbook["Attendance"]

#     # Skip the header row and collect data for each student
#     students_report = {}
#     subjects = ["AI", "TOC"]  # Define the subjects being tracked
#     for row in sheet.iter_rows(values_only=True):
#         if row[0] == "Date":  # Skip the header row
#             continue

#         date, name, subject, in_time = row
#         if name not in students_report:
#             students_report[name] = {subject: 0 for subject in subjects}
#         students_report[name][subject] += 1

#     # Create a summary sheet if it doesn't exist
#     if "Summary" not in workbook.sheetnames:
#         summary_sheet = workbook.create_sheet("Summary")
#         summary_sheet.append(["Name", "Subject", "Classes Attended", "Total Classes", "Needed for 85%"])
#     else:
#         summary_sheet = workbook["Summary"]
#         # Clear old summary data
#         for row in summary_sheet.iter_rows(min_row=2, max_row=summary_sheet.max_row):
#             for cell in row:
#                 cell.value = None

#     # Populate the summary sheet with aggregated attendance data and generate pie charts
#     for name, attendance in students_report.items():
#         attended_counts = []
#         total_counts = []
#         labels = []

#         for subject, count in attendance.items():
#             total_classes = TOTAL_CLASSES.get(subject, 0)
#             required_classes = int((ATTENDANCE_THRESHOLD * total_classes) - count)
#             required_classes = max(0, required_classes)  # Ensure no negative values
#             summary_sheet.append([name, subject, count, total_classes, required_classes])

#             # Prepare data for the pie chart
#             attended_counts.append(count)
#             total_counts.append(total_classes)
#             labels.append(subject)

#         # Generate and save a pie chart for the student's attendance
#         colors = ['#ff9999', '#66b3ff']  # Color scheme for the pie chart
#         explode = [0.1 if count > 0 else 0 for count in attended_counts]  # Highlight attended subjects

#         plt.figure(figsize=(6, 6))
#         plt.pie(
#             attended_counts,
#             labels=labels,
#             autopct='%1.1f%%',
#             startangle=140,
#             colors=colors,
#             explode=explode
#         )
#         plt.title(f"{name}'s Attendance Breakdown")
#         pie_chart_file = f"{name}_attendance_pie_chart.png"
#         plt.savefig(pie_chart_file)
#         plt.close()
#         print(f"Pie chart for {name}'s attendance saved as {pie_chart_file}")

#     workbook.save(file_name)
#     print(f"Monthly summary report and pie charts saved in {file_name}")

# # Load known faces
# load_known_faces()

# # Check if known faces were loaded
# if len(known_face_encodings) == 0:
#     print("No known faces loaded. Please add images to the 'students' folder and restart.")
#     exit()

# # Initialize webcam
# video_capture = cv2.VideoCapture(0)

# print("Starting Face Recognition... Press 'a' to quit.")

# while True:
#     # Capture frame from webcam
#     ret, frame = video_capture.read()

#     if not ret:
#         print("Failed to access the webcam. Exiting...")
#         break

#     # Convert frame to RGB
#     rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

#     # Detect faces in the frame
#     face_locations = face_recognition.face_locations(rgb_frame, model='hog')  # Use 'hog' for faster detection
#     face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

#     for face_encoding, face_location in zip(face_encodings, face_locations):
#         # Compare the current face encoding with known encodings
#         matches = face_recognition.compare_faces(known_face_encodings, face_encoding, tolerance=0.5)
#         face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)

#         if len(face_distances) == 0:  # No known encodings to compare
#             continue

#         best_match_index = face_distances.argmin()
#         if matches[best_match_index]:
#             name = known_face_names[best_match_index]

#             current_time = datetime.now()

#             # Check if AI attendance should be marked
#             if name not in active_students_ai:
#                 mark_attendance_in_excel(name, subject="AI")
#                 active_students_ai[name] = current_time

#             # Check if TOC attendance should be marked
#             if current_time >= toc_start_time and name not in active_students_toc:
#                 mark_attendance_in_excel(name, subject="TOC")
#                 active_students_toc[name] = current_time

#             # Draw rectangle around the recognized face
#             top, right, bottom, left = face_location
#             cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
#             cv2.putText(frame, name, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
#         else:
#             # If face is unknown, draw a red rectangle
#             top, right, bottom, left = face_location
#             cv2.rectangle(frame, (left, top), (right, bottom), (0, 0, 255), 2)
#             cv2.putText(frame, "Unknown", (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)

#     # Display the video frame
#     cv2.imshow('Face Recognition Attendance', frame)

#     # Press 'q' to quit
#     if cv2.waitKey(1) == ord('q'):
#         break

# # Generate monthly reports with pie charts for all students when exiting
# generate_monthly_report()

# # Release resources
# video_capture.release()
# cv2.destroyAllWindows()


import cv2
import face_recognition
import os
from datetime import datetime, timedelta
import openpyxl
import matplotlib.pyplot as plt

# Initialize known face encodings and names
known_face_encodings = []
known_face_names = []
active_students_ai = {}
active_students_toc = {}

toc_start_time = datetime.now() + timedelta(hours=1)

# Constants
TOTAL_CLASSES = {"AI": 50, "TOC": 50}
ATTENDANCE_THRESHOLD = 0.85


# ---------------- LOAD FACES ----------------
def load_known_faces(folder="students"):
    if not os.path.exists(folder):
        print(f"Folder '{folder}' not found.")
        return

    for file in os.listdir(folder):
        if file.endswith(('.jpg', '.png')):
            try:
                image_path = os.path.join(folder, file)
                image = face_recognition.load_image_file(image_path)
                encodings = face_recognition.face_encodings(image)

                if encodings:
                    known_face_encodings.append(encodings[0])
                    known_face_names.append(os.path.splitext(file)[0])
                else:
                    print(f"No face found in {file}")

            except Exception as e:
                print(f"Error processing {file}: {e}")


# ---------------- MARK ATTENDANCE ----------------
def mark_attendance_in_excel(name, subject):
    current_time = datetime.now()
    date = current_time.strftime('%Y-%m-%d')
    time = current_time.strftime('%H:%M:%S')

    file_name = "attendance_overview.xlsx"

    if not os.path.exists(file_name):
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        sheet.title = "Attendance"
        sheet.append(["Date", "Name", "Subject", "In-Time"])
        workbook.save(file_name)

    workbook = openpyxl.load_workbook(file_name)
    sheet = workbook["Attendance"]

    # Prevent duplicate entry
    for row in sheet.iter_rows(values_only=True):
        if row[0] == date and row[1] == name and row[2] == subject:
            return

    sheet.append([date, name, subject, time])
    workbook.save(file_name)


# ---------------- GENERATE REPORT ----------------
def generate_monthly_report():
    file_name = "attendance_overview.xlsx"

    if not os.path.exists(file_name):
        print("No attendance file found!")
        return

    workbook = openpyxl.load_workbook(file_name)
    sheet = workbook["Attendance"]

    students_report = {}
    subjects = ["AI", "TOC"]

    for row in sheet.iter_rows(values_only=True):
        if row[0] == "Date":
            continue

        date, name, subject, _ = row

        if name not in students_report:
            students_report[name] = {sub: 0 for sub in subjects}

        students_report[name][subject] += 1

    if not students_report:
        print("No attendance data available!")
        return

    # Create Summary sheet
    if "Summary" not in workbook.sheetnames:
        summary_sheet = workbook.create_sheet("Summary")
        summary_sheet.append(["Name", "Subject", "Attended", "Total", "Required for 85%"])
    else:
        summary_sheet = workbook["Summary"]
        summary_sheet.delete_rows(2, summary_sheet.max_row)

    # Create charts folder
    os.makedirs("charts", exist_ok=True)

    # Generate report + charts
    for name, attendance in students_report.items():
        for subject, count in attendance.items():
            total = TOTAL_CLASSES[subject]
            required = max(0, int((ATTENDANCE_THRESHOLD * total) - count))

            summary_sheet.append([name, subject, count, total, required])

            # Pie chart (Present vs Absent)
            present = count
            absent = total - count

            labels = ["Present", "Absent"]
            sizes = [present, absent]
            colors = ["green", "red"]

            plt.figure(figsize=(6, 6))
            plt.pie(sizes, labels=labels, autopct='%1.1f%%', colors=colors)
            plt.title(f"{name} - {subject} Attendance")

            chart_path = f"charts/{name}_{subject}.png"
            plt.savefig(chart_path)
            plt.close()

            print(f"Chart saved: {chart_path}")

    workbook.save(file_name)
    print("✅ Report generated successfully!")


# ---------------- MAIN ----------------
load_known_faces()

if len(known_face_encodings) == 0:
    print("No known faces found!")
    exit()

video_capture = cv2.VideoCapture(0)

print("Starting Face Recognition... Press 'q' to quit.")

while True:
    ret, frame = video_capture.read()

    if not ret:
        print("Camera error!")
        break

    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    face_locations = face_recognition.face_locations(rgb_frame, model='hog')
    face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)

    for face_encoding, face_location in zip(face_encodings, face_locations):

        matches = face_recognition.compare_faces(known_face_encodings, face_encoding, tolerance=0.5)
        face_distances = face_recognition.face_distance(known_face_encodings, face_encoding)

        if len(face_distances) == 0:
            continue

        best_match_index = face_distances.argmin()

        if matches[best_match_index]:
            name = known_face_names[best_match_index]
            current_time = datetime.now()

            if name not in active_students_ai:
                mark_attendance_in_excel(name, "AI")
                active_students_ai[name] = current_time

            if current_time >= toc_start_time and name not in active_students_toc:
                mark_attendance_in_excel(name, "TOC")
                active_students_toc[name] = current_time

            top, right, bottom, left = face_location
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            cv2.putText(frame, name, (left, top - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

        else:
            top, right, bottom, left = face_location
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 0, 255), 2)
            cv2.putText(frame, "Unknown", (left, top - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)

    cv2.imshow('Face Recognition Attendance', frame)

    if cv2.waitKey(1) == ord('q'):
        break


# After closing camera
generate_monthly_report()

video_capture.release()
cv2.destroyAllWindows()