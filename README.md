# EMOTRACK AI

### Real Time Emotion, Posture and Attention Monitoring System

EMOTRACK AI is a Python desktop application that uses computer vision to display facial expression indicators, head orientation, upper body posture and attention related signals through a webcam.

The application is built using Python, OpenCV, MediaPipe and PySide6. It includes a desktop dashboard, posture calibration, live analysis and session reporting.

## Project Overview

EMOTRACK AI captures webcam frames and processes them using computer vision models. The dashboard displays detected visual indicators and posture measurements while a session is running.

At the end of a session, the application generates a summary report containing posture scores and session analytics.

## Key Features

1. Facial landmark detection and expression related estimates
2. Head orientation estimation
3. Upper body posture analysis
4. Attention related indicators
5. Posture calibration and baseline setup
6. Live camera dashboard
7. Session analytics and report generation
8. Wellbeing reminders based on posture measurements

## Application Screenshots

### 1. Welcome Screen

![Welcome Screen](screenshots/01_welcome.png)

### 2. Camera Permission and Privacy Consent

![Camera Permission](screenshots/02_camera_consent.png)

### 3. Posture Calibration

![Posture Calibration](screenshots/03_posture_calibration.png)

### 4. Live Monitoring Dashboard

![Live Dashboard](screenshots/04_live_dashboard_demo_person.png)

The dashboard displays real time facial landmarks, head orientation, posture measurements and attention related indicators.

The webcam participant shown in this screenshot is fictional and has been used for demonstration purposes to protect privacy.

### 5. Session Report

![Session Report](screenshots/05_session_report.png)

The session report provides a summary of monitoring results, including average posture score, latest posture score, total samples and posture category durations.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.10 | Main programming language |
| OpenCV | Webcam access and image processing |
| MediaPipe | Face and pose landmark detection |
| NumPy | Numerical operations |
| PySide6 | Desktop graphical interface |
| Nuitka | Windows application packaging |

## Project Structure

The main project components are:

**main.py**

Starts the desktop application.

**dashboard/**

Contains the welcome, calibration, dashboard and report screens.

**modules/**

Contains camera handling, face analysis, expression estimation, head pose, posture analysis, attention and analytics logic.

**models/**

Contains the MediaPipe task model files.

**requirements.txt**

Contains the Python dependencies required to run the application.

## Installation and Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/sristithakur0909/EMOTRACK-AI.git
```

### Step 2: Open the Project Folder

```bash
cd EMOTRACK-AI
```

### Step 3: Create a Virtual Environment

```bash
py -3.10 -m venv venv
```

### Step 4: Activate the Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 6: Run the Application

```bash
python main.py
```

## Machine Learning Models

The application uses local MediaPipe task models stored in the models folder.

| Model File | Function |
|---|---|
| face_landmarker.task | Facial landmark and blendshape detection |
| pose_landmarker_lite.task | Human pose landmark detection |

Both model files should be available before starting the application.

## Application Workflow

1. Launch EMOTRACK AI.
2. Review the camera and privacy consent information.
3. Allow webcam access.
4. Complete posture calibration.
5. Start live monitoring.
6. View facial, head orientation, posture and attention indicators.
7. End the session.
8. Review the generated session report.

## Requirements

1. Windows operating system
2. Python 3.10
3. Webcam
4. Internet connection for initial dependency installation

Good lighting and a clear camera view can improve landmark detection.

## Important Notes and Limitations

1. Webcam frames are processed locally by the application.
2. Detection quality can change depending on lighting, camera position and landmark visibility.
3. Posture estimates depend on the visibility of body landmarks.
4. Facial expression and attention indicators are estimates and are not definitive measurements of a person's emotional state.
5. EMOTRACK AI is an educational workplace wellbeing prototype.
6. It is not a medical or psychological diagnostic tool.

## Future Scope

1. Improve detection accuracy and robustness.
2. Add more posture and movement indicators.
3. Extend session analytics and reporting.
4. Improve calibration and personalization.
5. Add further dashboard visualizations.

## Author

**Sristi Thakur**

GitHub: https://github.com/sristithakur0909

## License

This project is currently shared for educational and development purposes. No formal open source license has been specified.
