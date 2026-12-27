# FaceVision-Attendance-System

Face recognition based staff attendance system with entry and exit tracking, working hours calculation, and a live dashboard.

## Features
- Register staff face samples using webcam
- Train face recognition model with OpenCV LBPH
- Automatic entry and exit marking
- Working hours calculation
- Live dashboard with today's present and absent staff
- Search staff by name
- Complete attendance history stored in SQLite

## Tech Stack
- Python
- OpenCV
- Flask
- SQLite
- HTML, CSS

## How to Run
1. Install dependencies
   pip install opencv-contrib-python flask numpy pillow

2. Collect face samples
   py collect.py

3. Train the model
   py train.py

4. Start the dashboard
   py app.py

5. Open in browser
   http://127.0.0.1:5000

6. Start face recognition in a new terminal
   py recognize.py

## Note
Add your own logo and background image inside the static folder as college_logo.png and college_bg.jpg
