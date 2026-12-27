import cv2
import sqlite3
import pyttsx3
import time
from datetime import datetime

engine = pyttsx3.init()
engine.setProperty('rate', 150)
engine.setProperty('volume', 1.0)

with open("names.txt") as file:
    names = file.read().splitlines()

recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read("trainer.yml")

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
camera = cv2.VideoCapture(0)
last_scan = {}

while True:
    success, frame = camera.read()
    if not success:
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)

    for (x, y, w, h) in faces:
        face = gray[y:y+h, x:x+w]
        label, confidence = recognizer.predict(face)

        if confidence < 70:
            name = names[label]
            color = (0, 255, 0)

            if time.time() - last_scan.get(name, 0) > 10:
                now = datetime.now()
                today = now.strftime("%d-%m-%Y")
                current_time = now.strftime("%I:%M %p")

                conn = sqlite3.connect("attendance.db")
                conn.execute("""CREATE TABLE IF NOT EXISTS attendance
                                (name TEXT, date TEXT, entry_time TEXT, exit_time TEXT, status TEXT)""")
                record = conn.execute(
                    "SELECT entry_time, exit_time FROM attendance WHERE name=? AND date=?",
                    (name, today)).fetchone()

                if record is None:
                    conn.execute("INSERT INTO attendance VALUES (?, ?, ?, ?, ?)",
                                 (name, today, current_time, None, "Present"))
                    message = f"Welcome {name}, entry marked"
                    print(name, "Entry:", current_time)
                elif record[1] is None:
                    conn.execute("UPDATE attendance SET exit_time=?, status=? WHERE name=? AND date=?",
                                 (current_time, "Left", name, today))
                    message = f"Goodbye {name}, exit marked"
                    print(name, "Exit:", current_time)
                else:
                    message = None
                    print(name, "already completed entry and exit today")

                conn.commit()
                conn.close()
                last_scan[name] = time.time()

                if message:
                    engine.say(message)
                    engine.runAndWait()
        else:
            name = "Unknown"
            color = (0, 0, 255)

        cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
        cv2.putText(frame, name, (x, y-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)

    cv2.imshow("FaceVision Attendance - Press Q to Exit", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

camera.release()
cv2.destroyAllWindows()