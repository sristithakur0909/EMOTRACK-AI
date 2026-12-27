# EMOTRACK AI
### Real-Time Emotion, Posture & Attention Monitoring System

EMOTRACK AI is a Python-based desktop application designed to analyze facial-expression indicators, head orientation, upper-body posture, and attention-related signals in real time using a webcam.

Built with Python, OpenCV, MediaPipe, and PySide6, the application combines computer vision and interactive desktop visualization to provide a real-time overview of workplace wellbeing indicators.

---

## Project Overview

EMOTRACK AI captures live webcam frames and processes them through computer vision models to estimate different visual and behavioral indicators.

The application provides a desktop dashboard where users can view detection results, monitor posture-related measurements, observe attention indicators, and review session analytics.

## Key Features

- **Real-Time Facial Expression Analysis:** Detects facial landmarks and uses facial blendshape information to estimate expression-related indicators.
- **Head Pose Estimation:** Estimates head orientation, including directional movement.
- **Posture Analysis:** Evaluates upper-body posture using MediaPipe pose landmarks.
- **Attention Monitoring:** Provides attention-related indicators based on visual information.
- **Posture Calibration:** Establishes a baseline to support personalized posture assessment.
- **Live Dashboard:** Displays webcam output and real-time analysis results.
- **Session Analytics:** Tracks session-related measurements and generates a summary.
- **Wellbeing Reminders:** Displays reminders based on monitoring results.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.10 | Core programming language |
| OpenCV | Webcam access and image processing |
| MediaPipe | Face and pose landmark detection |
| NumPy | Numerical computations |
| PySide6 | Desktop graphical user interface |
| Nuitka | Windows executable packaging |

## Project Architecture

```text
EMOTRACK-AI/
│
├── main.py
│
├── dashboard/
│   ├── interface.py
│   ├── welcome_page.py
│   ├── calibration_page.py
│   └── report_page.py
│
├── modules/
│   ├── camera.py
│   ├── face_analysis.py
│   ├── expression_estimator.py
│   ├── head_pose.py
│   ├── posture_analysis.py
│   ├── attention.py
│   └── analytics.py
│
├── models/
│   ├── face_landmarker.task
│   └── pose_landmarker_lite.task
│
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/sristithakur0909/EMOTRACK-AI.git
```

### 2. Navigate to the Project Directory

```bash
cd EMOTRACK-AI
```

### 3. Create a Virtual Environment

```bash
py -3.10 -m venv venv
```

### 4. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 6. Run the Application

```bash
python main.py
```

## Machine Learning Models

The application uses MediaPipe task models stored locally in the `models/` directory.

| Model | Function |
|---|---|
| `face_landmarker.task` | Facial landmark and blendshape detection |
| `pose_landmarker_lite.task` | Human pose landmark detection |

Ensure both model files are present before launching the application.

## Application Workflow

1. Launch the EMOTRACK AI desktop application.
2. Open the welcome screen.
3. Grant the required consent to proceed.
4. Allow access to the webcam.
5. Complete posture calibration.
6. Start real-time monitoring.
7. Observe facial-expression indicators, head orientation, posture, and attention-related results.
8. Review session analytics and the generated report.

## Requirements

- Windows operating system
- Python 3.10
- Webcam
- Internet connection for initial dependency installation

A compatible webcam and adequate lighting are recommended for reliable landmark detection.

## Important Notes & Limitations

- The application processes webcam input locally.
- Detection quality may vary depending on lighting, camera positioning, and visibility of the user.
- Posture estimation depends on the visibility and quality of detected body landmarks.
- Facial-expression and attention indicators are estimates and should not be treated as definitive measurements of a person's emotional state or mental condition.
- This application is a workplace wellbeing prototype, not a medical diagnostic or clinical assessment tool.

## Future Scope

Potential improvements include:

- Enhanced detection accuracy and robustness.
- Additional posture and movement indicators.
- Extended session analytics and reporting.
- Improved personalization and calibration.
- Additional visualization and monitoring features.

## Author

**Sristi Thakur**

GitHub: https://github.com/sristithakur0909

## License

This project is currently available for educational and development purposes. No formal open-source license has been specified.