import sys
import time
from pathlib import Path

import cv2
import mediapipe as mp

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QStackedWidget,
    QProgressBar,
    QSizePolicy,
    QScrollArea,
    QMessageBox,
)

from modules.camera import Camera
from modules.face_analysis import FaceAnalyzer
from modules.expression_estimator import ExpressionEstimator
from modules.head_pose import HeadPoseEstimator
from modules.posture_analysis import PostureAnalyzer
from modules.attention import AttentionEstimator
from modules.analytics import PostureAnalytics

from dashboard.welcome_page import WelcomePage
from dashboard.calibration_page import CalibrationPage
from dashboard.report_page import ReportPage


# ======================================================
# MODEL PATHS - SOURCE + NUITKA EXE
# ======================================================

if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):

    # PyInstaller
    BASE_DIR = Path(sys._MEIPASS)

elif "__compiled__" in globals():

    # Nuitka standalone EXE
    BASE_DIR = Path(sys.argv[0]).resolve().parent

else:

    # Normal Python execution
    BASE_DIR = Path(__file__).resolve().parent.parent


MODEL_DIR = BASE_DIR / "models"

FACE_MODEL = MODEL_DIR / "face_landmarker.task"
POSE_MODEL = MODEL_DIR / "pose_landmarker_lite.task"

print("Application directory:", BASE_DIR)
print("Face model:", FACE_MODEL, FACE_MODEL.exists())
print("Pose model:", POSE_MODEL, POSE_MODEL.exists())


# ======================================================
# MAIN WINDOW
# ======================================================

class MainWindow(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("EMOTRACK AI")
        self.resize(1280, 800)
        self.setMinimumSize(800, 600)

        self.consent_granted = False

        if not self.show_privacy_consent():
            QTimer.singleShot(0, self.close)
            return

        self.consent_granted = True

        # INITIALIZE DETECTION MODULES

        self.camera = Camera(0)

        self.face_analyzer = FaceAnalyzer(FACE_MODEL)
        self.expression_estimator = ExpressionEstimator()
        self.head_pose_estimator = HeadPoseEstimator()
        self.posture_analyzer = PostureAnalyzer()
        self.attention_estimator = AttentionEstimator()

        self.analytics = PostureAnalytics()

        self.pose_landmarker = None
        self.last_timestamp = 0

        # SESSION VARIABLES

        self.session_start_time = None
        self.session_active = False

        self.last_dashboard_update = 0
        self.dashboard_update_interval = 0.5

        self.smoothed_score = None

        # WELLBEING REMINDER VARIABLES

        self.poor_posture_start_time = None
        self.invalid_posture_start_time = None

        self.reminder_threshold = 10
        self.invalid_grace_period = 3

        # LOAD POSE MODEL

        if POSE_MODEL.exists():

            pose_base = mp.tasks.BaseOptions(
                model_asset_path=str(POSE_MODEL)
            )

            pose_options = mp.tasks.vision.PoseLandmarkerOptions(
                base_options=pose_base,
                running_mode=mp.tasks.vision.RunningMode.VIDEO,
                num_poses=1
            )

            self.pose_landmarker = (
                mp.tasks.vision.PoseLandmarker.create_from_options(
                    pose_options
                )
            )

            print("Pose model loaded successfully.")

        else:

            print("ERROR: Pose model not found:", POSE_MODEL)

        # CREATE PAGES

        self.pages = QStackedWidget()
        self.setCentralWidget(self.pages)

        self.welcome_page = WelcomePage(
            start_callback=self.show_calibration
        )

        self.calibration_page = CalibrationPage(
            start_callback=self.start_posture_calibration,
            back_callback=self.show_welcome,
            continue_callback=self.show_dashboard
        )

        self.dashboard_page = self.create_dashboard()

        self.report_page = ReportPage(
            {},
            new_session_callback=self.start_new_session,
            home_callback=self.show_welcome
        )

        self.pages.addWidget(self.welcome_page)
        self.pages.addWidget(self.calibration_page)
        self.pages.addWidget(self.dashboard_page)
        self.pages.addWidget(self.report_page)

        self.pages.setCurrentWidget(self.welcome_page)

        # CAMERA TIMER

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_frame)

        if self.camera.is_opened():

            self.timer.start(30)

        else:

            print("ERROR: Camera could not be opened.")

            QMessageBox.warning(
                self,
                "Camera Error",
                "Camera could not be opened.\n\n"
                "Please check your webcam connection and try again."
            )

    # ==================================================
    # PRIVACY CONSENT
    # ==================================================

    def show_privacy_consent(self):

        consent = QMessageBox(self)

        consent.setWindowTitle(
            "EMOTRACK AI - Camera Permission"
        )

        consent.setIcon(
            QMessageBox.Icon.Information
        )

        consent.setText(
            "CAMERA AND PRIVACY CONSENT"
        )

        consent.setInformativeText(
            "EMOTRACK AI requires webcam access to perform "
            "real-time facial expression, head pose, attention "
            "and posture analysis.\n\n"

            "PLEASE READ THE FOLLOWING:\n\n"

            "1. Camera frames are processed locally by this application.\n\n"

            "2. This application does not automatically save webcam recordings.\n\n"

            "3. Session analytics are maintained during the active session.\n\n"

            "4. PDF reports are saved only when you explicitly export them.\n\n"

            "5. Facial expression estimates are not medical or psychological diagnoses.\n\n"

            "6. You can close the application whenever you wish.\n\n"

            "Do you agree to allow camera access?"
        )

        consent.setStandardButtons(
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No
        )

        consent.setDefaultButton(
            QMessageBox.StandardButton.No
        )

        consent.setStyleSheet("""
            QMessageBox {
                background-color: #101827;
            }

            QLabel {
                color: #F5F1E8;
                font-size: 12px;
                min-width: 430px;
            }

            QPushButton {
                background-color: #27C6B5;
                color: #101827;
                padding: 9px 22px;
                border-radius: 6px;
                font-weight: bold;
                min-width: 80px;
            }

            QPushButton:hover {
                background-color: #62E0D1;
            }
        """)

        result = consent.exec()

        return (
            result == QMessageBox.StandardButton.Yes
        )

    # ==================================================
    # DASHBOARD DESIGN
    # ==================================================

    def create_dashboard(self):

        page = QWidget()

        page.setStyleSheet("""
            QWidget {
                background-color: #101827;
                color: #F5F1E8;
                font-family: Segoe UI;
            }

            QLabel {
                background: transparent;
            }

            QFrame#header,
            QFrame#cameraPanel,
            QFrame#resultCard {
                background-color: #19263A;
                border: 1px solid #34465D;
                border-radius: 13px;
            }

            QLabel#camera {
                background-color: #071321;
                border: 2px solid #27C6B5;
                border-radius: 12px;
            }

            QLabel#cardTitle {
                color: #B8C6D9;
                font-size: 12px;
                font-weight: bold;
            }

            QLabel#cardValue {
                color: #27C6B5;
                font-size: 15px;
                font-weight: bold;
            }

            QProgressBar {
                background-color: #071321;
                border: none;
                border-radius: 5px;
                height: 11px;
                text-align: center;
            }

            QProgressBar::chunk {
                background-color: #27C6B5;
                border-radius: 5px;
            }

            QPushButton {
                background-color: #24364D;
                color: #F5F1E8;
                border: none;
                border-radius: 9px;
                padding: 9px 14px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #344D67;
            }

            QPushButton#home {
                background-color: #27C6B5;
                color: #101827;
            }

            QPushButton#home:hover {
                background-color: #62E0D1;
            }

            QPushButton#reset {
                background-color: #34465D;
                color: #F5F1E8;
                padding: 6px 10px;
            }

            QPushButton#endSession {
                background-color: #C85C65;
                color: white;
            }

            QScrollArea {
                border: none;
                background: transparent;
            }

            QScrollBar:vertical {
                background: #101827;
                width: 7px;
                margin: 2px;
                border-radius: 3px;
            }

            QScrollBar::handle:vertical {
                background: #52677F;
                min-height: 25px;
                border-radius: 3px;
            }

            QScrollBar::handle:vertical:hover {
                background: #27C6B5;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

        root_layout = QVBoxLayout(page)
        root_layout.setContentsMargins(14, 10, 14, 10)
        root_layout.setSpacing(8)

        # HEADER

        header_panel = QFrame()
        header_panel.setObjectName("header")
        header_panel.setFixedHeight(55)

        header = QHBoxLayout(header_panel)
        header.setContentsMargins(18, 5, 18, 5)

        logo = QLabel("✦  EMOTRACK AI")

        logo.setStyleSheet("""
            color: #27C6B5;
            font-size: 21px;
            font-weight: bold;
        """)

        live_status = QLabel("●  LIVE ANALYSIS")

        live_status.setStyleSheet("""
            color: #27C6B5;
            font-size: 12px;
            font-weight: bold;
        """)

        header.addWidget(logo)
        header.addStretch()
        header.addWidget(live_status)

        root_layout.addWidget(header_panel)

        # HEADING

        heading = QLabel("INTELLIGENT MONITORING STUDIO")

        heading.setStyleSheet("""
            color: #F5F1E8;
            font-size: 20px;
            font-weight: bold;
        """)

        subtitle = QLabel(
            "Real-time facial expression, posture and attention analysis"
        )

        subtitle.setStyleSheet("""
            color: #B8C6D9;
            font-size: 12px;
        """)

        root_layout.addWidget(heading)
        root_layout.addWidget(subtitle)

        # MAIN CONTENT

        content_widget = QWidget()

        content = QHBoxLayout(content_widget)
        content.setContentsMargins(2, 2, 2, 2)
        content.setSpacing(12)

        # CAMERA PANEL

        camera_panel = QFrame()
        camera_panel.setObjectName("cameraPanel")
        camera_panel.setMinimumWidth(0)

        camera_layout = QVBoxLayout(camera_panel)
        camera_layout.setContentsMargins(12, 12, 12, 12)
        camera_layout.setSpacing(8)

        camera_heading = QLabel("LIVE CAMERA FEED")

        camera_heading.setStyleSheet("""
            color: #27C6B5;
            font-size: 15px;
            font-weight: bold;
        """)

        self.dashboard_camera_label = QLabel(
            "WAITING FOR CAMERA..."
        )

        self.dashboard_camera_label.setObjectName("camera")

        self.dashboard_camera_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.dashboard_camera_label.setMinimumSize(0, 0)
        self.dashboard_camera_label.setMaximumHeight(440)

        self.dashboard_camera_label.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )

        camera_hint = QLabel(
            "Green: Face | Cyan: Shoulders and arms | Yellow: Nose"
        )

        camera_hint.setWordWrap(True)

        camera_hint.setStyleSheet("""
            color: #B8C6D9;
            font-size: 11px;
        """)

        camera_layout.addWidget(camera_heading)
        camera_layout.addWidget(self.dashboard_camera_label, 1)
        camera_layout.addWidget(camera_hint)

        content.addWidget(camera_panel, 3)

        # RESULT PANEL

        result_scroll = QScrollArea()

        result_scroll.setWidgetResizable(True)

        result_scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        result_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        result_scroll.setFrameShape(QFrame.Shape.NoFrame)

        result_scroll.setMinimumWidth(250)
        result_scroll.setMaximumWidth(420)

        result_widget = QWidget()
        result_widget.setMinimumWidth(0)

        result_panel = QVBoxLayout(result_widget)

        result_panel.setContentsMargins(3, 3, 8, 3)
        result_panel.setSpacing(8)

        result_heading = QLabel("ANALYSIS RESULTS")

        result_heading.setStyleSheet("""
            color: #27C6B5;
            font-size: 17px;
            font-weight: bold;
        """)

        result_panel.addWidget(result_heading)

        self.emotion_value = self.create_result_card(
            result_panel,
            "◉  EMOTION ANALYSIS",
            "Waiting..."
        )

        self.posture_value = self.create_result_card(
            result_panel,
            "⌖  BODY POSTURE",
            "Waiting..."
        )

        self.head_pose_value = self.create_result_card(
            result_panel,
            "◎  HEAD ORIENTATION",
            "Waiting..."
        )

        self.attention_value = self.create_result_card(
            result_panel,
            "◈  ATTENTION STATUS",
            "Waiting..."
        )

        self.arm_value = self.create_result_card(
            result_panel,
            "↗  ARM ANALYSIS",
            "Left elbow: N/A\nRight elbow: N/A\nArms: Waiting...",
            min_height=105
        )

        # POSTURE SCORE CARD

        score_card = QFrame()
        score_card.setObjectName("resultCard")

        score_layout = QVBoxLayout(score_card)
        score_layout.setContentsMargins(11, 8, 11, 8)
        score_layout.setSpacing(5)

        score_title = QLabel("★  OVERALL POSTURE SCORE")
        score_title.setObjectName("cardTitle")

        self.score_value = QLabel("-- / 100")

        self.score_value.setStyleSheet("""
            color: #27C6B5;
            font-size: 22px;
            font-weight: bold;
        """)

        self.score_status = QLabel("Waiting for calibration...")
        self.score_status.setWordWrap(True)

        self.score_status.setStyleSheet("""
            color: #B8C6D9;
            font-size: 11px;
        """)

        self.score_progress = QProgressBar()
        self.score_progress.setRange(0, 100)
        self.score_progress.setValue(0)
        self.score_progress.setTextVisible(False)

        score_layout.addWidget(score_title)
        score_layout.addWidget(self.score_value)
        score_layout.addWidget(self.score_status)
        score_layout.addWidget(self.score_progress)

        result_panel.addWidget(score_card)

        # LIVE ANALYTICS CARD

        analytics_card = QFrame()
        analytics_card.setObjectName("resultCard")

        analytics_layout = QVBoxLayout(analytics_card)
        analytics_layout.setContentsMargins(11, 8, 11, 8)
        analytics_layout.setSpacing(6)

        analytics_heading = QLabel(
            "◈  LIVE POSTURE ANALYTICS"
        )

        analytics_heading.setObjectName("cardTitle")

        self.reminder_label = QLabel("")
        self.reminder_label.setWordWrap(True)
        self.reminder_label.setMinimumHeight(0)

        self.reminder_label.setStyleSheet("""
            color: #F5F1E8;
            background-color: #6B3D2E;
            border: 1px solid #E9A23B;
            border-radius: 7px;
            padding: 8px;
            font-size: 11px;
            font-weight: bold;
        """)

        self.reminder_label.setVisible(False)

        self.average_score_label = QLabel("Average Score: --")

        self.average_score_label.setStyleSheet("""
            color: #27C6B5;
            font-size: 13px;
            font-weight: bold;
        """)

        self.latest_score_label = QLabel("Latest Score: --")

        self.latest_score_label.setStyleSheet("""
            color: #F5F1E8;
            font-size: 12px;
        """)

        self.history_label = QLabel(
            "Score History: Waiting for data..."
        )

        self.history_label.setWordWrap(True)

        self.history_label.setStyleSheet("""
            color: #B8C6D9;
            font-size: 11px;
        """)

        self.duration_label = QLabel(
            "Good: 0s | Fair: 0s\n"
            "Needs Improvement: 0s | Poor: 0s"
        )

        self.duration_label.setWordWrap(True)

        self.duration_label.setStyleSheet("""
            color: #B8C6D9;
            font-size: 11px;
        """)

        self.reset_analytics_button = QPushButton(
            "RESET ANALYTICS"
        )

        self.reset_analytics_button.setObjectName("reset")
        self.reset_analytics_button.setFixedHeight(30)

        self.reset_analytics_button.clicked.connect(
            self.reset_analytics
        )

        analytics_layout.addWidget(analytics_heading)
        analytics_layout.addWidget(self.reminder_label)
        analytics_layout.addWidget(self.average_score_label)
        analytics_layout.addWidget(self.latest_score_label)
        analytics_layout.addWidget(self.history_label)
        analytics_layout.addWidget(self.duration_label)
        analytics_layout.addWidget(self.reset_analytics_button)

        result_panel.addWidget(analytics_card)
        result_panel.addStretch()

        result_scroll.setWidget(result_widget)

        content.addWidget(result_scroll, 2)

        root_layout.addWidget(content_widget, 1)

        # FOOTER

        footer = QHBoxLayout()

        home_button = QPushButton("← HOME")
        home_button.setObjectName("home")
        home_button.clicked.connect(self.show_welcome)

        end_session_button = QPushButton("END SESSION")
        end_session_button.setObjectName("endSession")
        end_session_button.clicked.connect(self.end_session)

        exit_button = QPushButton("EXIT APPLICATION")
        exit_button.clicked.connect(self.close)

        footer.addWidget(home_button)
        footer.addStretch()
        footer.addWidget(end_session_button)
        footer.addWidget(exit_button)

        root_layout.addLayout(footer)

        return page
            # ==================================================
    # RESULT CARD CREATION
    # ==================================================

    def create_result_card(
        self,
        layout,
        heading,
        initial,
        min_height=55
    ):

        card = QFrame()
        card.setObjectName("resultCard")
        card.setMinimumHeight(min_height)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(11, 7, 11, 7)
        card_layout.setSpacing(4)

        title = QLabel(heading)
        title.setObjectName("cardTitle")

        value = QLabel(initial)
        value.setObjectName("cardValue")
        value.setWordWrap(True)

        card_layout.addWidget(title)
        card_layout.addWidget(value)

        layout.addWidget(card)

        return value

    # ==================================================
    # SMOOTH POSTURE SCORE
    # ==================================================

    def smooth_posture_score(self, new_score):

        if self.smoothed_score is None:

            self.smoothed_score = float(new_score)

        else:

            smoothing_factor = 0.20

            self.smoothed_score = (
                smoothing_factor * new_score
                + (1 - smoothing_factor) * self.smoothed_score
            )

        return round(self.smoothed_score)

    # ==================================================
    # UPDATE POSTURE SCORE DISPLAY
    # ==================================================

    def update_score_display(self, score, status):

        invalid_statuses = [
            "Not Available",
            "Insufficient Visibility",
            "Calibrating...",
            "Calibration Complete",
            "Not Calibrated"
        ]

        if status in invalid_statuses:

            self.score_status.setText(status)

            if status in [
                "Not Available",
                "Insufficient Visibility"
            ]:

                self.score_value.setText("-- / 100")
                self.score_progress.setValue(0)

            return

        self.score_value.setText(f"{score} / 100")
        self.score_status.setText(status)

        self.score_progress.setValue(
            max(0, min(100, int(score)))
        )

        if score >= 90:
            color = "#27C6B5"

        elif score >= 75:
            color = "#F2B66D"

        elif score >= 50:
            color = "#E9A23B"

        else:
            color = "#E76F6F"

        self.score_value.setStyleSheet(
            f"""
            color: {color};
            font-size: 22px;
            font-weight: bold;
            """
        )

        self.score_progress.setStyleSheet(
            f"""
            QProgressBar {{
                background-color: #071321;
                border: none;
                border-radius: 5px;
                height: 11px;
            }}

            QProgressBar::chunk {{
                background-color: {color};
                border-radius: 5px;
            }}
            """
        )

    # ==================================================
    # UPDATE ANALYTICS DISPLAY
    # ==================================================

    def update_analytics_display(self):

        average = self.analytics.get_average_score()
        latest = self.analytics.get_latest_score()

        history = self.analytics.get_history()
        durations = self.analytics.get_durations()

        if history:

            self.average_score_label.setText(
                f"Average Score: {average}/100"
            )

            self.latest_score_label.setText(
                f"Latest Score: {latest}/100"
            )

            recent_scores = [
                str(item["score"])
                for item in history[-10:]
            ]

            self.history_label.setText(
                "Recent Scores: " + "  |  ".join(recent_scores)
            )

        else:

            self.average_score_label.setText("Average Score: --")
            self.latest_score_label.setText("Latest Score: --")

            self.history_label.setText(
                "Score History: Waiting for data..."
            )

        good = durations.get(
            "Good", durations.get("good", 0)
        )

        fair = durations.get(
            "Fair", durations.get("fair", 0)
        )

        needs = durations.get(
            "Needs Improvement",
            durations.get("needs_improvement", 0)
        )

        poor = durations.get(
            "Poor", durations.get("poor", 0)
        )

        self.duration_label.setText(
            f"Good: {good}s  |  Fair: {fair}s\n"
            f"Needs Improvement: {needs}s  |  Poor: {poor}s"
        )

    # ==================================================
    # WELLBEING REMINDER
    # ==================================================

    def check_wellbeing_reminder(self, score, status):

        if not self.session_active:
            return

        invalid_statuses = [
            "Not Available",
            "Insufficient Visibility",
            "Calibrating...",
            "Calibration Complete",
            "Not Calibrated"
        ]

        now = time.monotonic()

        if score is None or status in invalid_statuses:

            if self.invalid_posture_start_time is None:

                self.invalid_posture_start_time = now

            invalid_duration = (
                now - self.invalid_posture_start_time
            )

            if invalid_duration >= self.invalid_grace_period:

                self.poor_posture_start_time = None

                self.reminder_label.clear()
                self.reminder_label.setVisible(False)

            return

        self.invalid_posture_start_time = None

        if score < 50:

            if self.poor_posture_start_time is None:

                self.poor_posture_start_time = now

            poor_duration = (
                now - self.poor_posture_start_time
            )

            if poor_duration >= self.reminder_threshold:

                self.reminder_label.setText(
                    "⚠ WELLBEING REMINDER\n"
                    "Your posture needs attention. "
                    "Relax your shoulders, sit comfortably "
                    "and take a short comfort break if needed."
                )

                self.reminder_label.setVisible(True)

        else:

            self.poor_posture_start_time = None

            self.reminder_label.clear()
            self.reminder_label.setVisible(False)

    # ==================================================
    # RESET ANALYTICS
    # ==================================================

    def reset_analytics(self):

        self.analytics.reset()

        self.session_start_time = time.monotonic()
        self.session_active = True

        self.smoothed_score = None

        self.poor_posture_start_time = None
        self.invalid_posture_start_time = None

        self.reminder_label.clear()
        self.reminder_label.setVisible(False)

        self.update_analytics_display()

    # ==================================================
    # SESSION MANAGEMENT
    # ==================================================

    def end_session(self):

        if not self.session_active:
            return

        self.analytics.update(None, "Not Available")

        session_duration = (
            time.monotonic() - self.session_start_time
            if self.session_start_time is not None
            else 0
        )

        history = self.analytics.get_history()
        durations = self.analytics.get_durations()

        summary = {
            "session_duration": session_duration,

            "average_score": self.analytics.get_average_score(),

            "latest_score": self.analytics.get_latest_score(),

            "total_samples": len(history),

            "good": durations.get(
                "Good", durations.get("good", 0)
            ),

            "fair": durations.get(
                "Fair", durations.get("fair", 0)
            ),

            "needs_improvement": durations.get(
                "Needs Improvement",
                durations.get("needs_improvement", 0)
            ),

            "poor": durations.get(
                "Poor", durations.get("poor", 0)
            )
        }

        self.session_active = False

        self.poor_posture_start_time = None
        self.invalid_posture_start_time = None

        self.reminder_label.clear()
        self.reminder_label.setVisible(False)

        self.report_page.update_report(summary)

        self.pages.setCurrentWidget(self.report_page)

    def start_new_session(self):

        self.analytics.reset()

        self.reminder_label.clear()
        self.reminder_label.setVisible(False)

        self.poor_posture_start_time = None
        self.invalid_posture_start_time = None

        self.smoothed_score = None
        self.last_dashboard_update = 0

        self.session_start_time = time.monotonic()
        self.session_active = True

        self.update_analytics_display()

        self.pages.setCurrentWidget(self.dashboard_page)

    # ==================================================
    # PAGE NAVIGATION
    # ==================================================

    def show_welcome(self):

        self.pages.setCurrentWidget(self.welcome_page)

    def show_calibration(self):

        self.pages.setCurrentWidget(self.calibration_page)

    def show_dashboard(self):

        if self.posture_analyzer.baseline is None:

            self.calibration_page.status_label.setText(
                "Please complete calibration first."
            )

            return

        self.analytics.reset()

        self.smoothed_score = None
        self.last_dashboard_update = 0

        self.poor_posture_start_time = None
        self.invalid_posture_start_time = None

        self.reminder_label.clear()
        self.reminder_label.setVisible(False)

        self.session_start_time = time.monotonic()
        self.session_active = True

        self.update_analytics_display()

        self.pages.setCurrentWidget(self.dashboard_page)

    # ==================================================
    # START POSTURE CALIBRATION
    # ==================================================

    def start_posture_calibration(self):

        if self.pose_landmarker is None:

            self.calibration_page.status_label.setText(
                "Pose model could not be loaded. Check model file."
            )

            return

        self.posture_analyzer.start_calibration()

        self.smoothed_score = None

        self.calibration_page.progress_bar.setValue(0)

        self.calibration_page.continue_button.setEnabled(False)

        self.calibration_page.status_label.setText(
            "Calibration started. Sit upright and look forward."
        )

    # ==================================================
    # DRAW FACE LANDMARKS
    # ==================================================

    def draw_face_landmarks(self, frame, face_landmarks):

        if not face_landmarks:
            return

        height, width = frame.shape[:2]

        for face in face_landmarks:

            for landmark in face:

                x = int(landmark.x * width)
                y = int(landmark.y * height)

                cv2.circle(
                    frame,
                    (x, y),
                    2,
                    (0, 255, 0),
                    -1,
                    cv2.LINE_AA
                )

    # ==================================================
    # DRAW UPPER BODY SKELETON
    # ==================================================

    def draw_pose_landmarks(self, frame, landmarks):

        if not landmarks:
            return

        height, width = frame.shape[:2]

        indices = [
            0, 11, 12, 13, 14, 15, 16, 23, 24
        ]

        visible = {}

        for index in indices:

            point = landmarks[index]

            if point.visibility >= 0.5:

                x = int(point.x * width)
                y = int(point.y * height)

                visible[index] = (x, y)

        connections = [
            (11, 12),
            (11, 13),
            (13, 15),
            (12, 14),
            (14, 16),
            (11, 23),
            (12, 24),
            (23, 24),
            (0, 11),
            (0, 12),
        ]

        for start, end in connections:

            if start in visible and end in visible:

                cv2.line(
                    frame,
                    visible[start],
                    visible[end],
                    (255, 255, 0),
                    3,
                    cv2.LINE_AA
                )

        for index, position in visible.items():

            color = (
                (0, 255, 255)
                if index in [0, 23, 24]
                else (255, 255, 0)
            )

            cv2.circle(
                frame,
                position,
                7,
                color,
                -1,
                cv2.LINE_AA
            )

            cv2.circle(
                frame,
                position,
                2,
                (255, 255, 255),
                -1,
                cv2.LINE_AA
            )

    # ==================================================
    # UPDATE CAMERA FRAME
    # ==================================================

    def update_frame(self):

        success, frame = self.camera.read_frame()

        if not success or frame is None:
            return

        timestamp = int(time.monotonic() * 1000)

        if timestamp <= self.last_timestamp:
            timestamp = self.last_timestamp + 1

        self.last_timestamp = timestamp

        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        # FACE DETECTION

        face_results = self.face_analyzer.detect(
            rgb_frame,
            timestamp
        )

        face_detected = (
            face_results is not None
            and len(face_results.face_landmarks) > 0
        )

        head_direction = "No Face"
        emotion = "Face Not Detected"

        attention = self.attention_estimator.detect_attention(
            head_direction
        )

        if face_detected:

            self.draw_face_landmarks(
                frame,
                face_results.face_landmarks
            )

            face_landmarks = face_results.face_landmarks[0]

            head_direction = (
                self.head_pose_estimator.detect_head_pose(
                    face_landmarks,
                    frame.shape
                )
            )

            if face_results.face_blendshapes:

                blendshapes = face_results.face_blendshapes[0]

                emotion = (
                    self.expression_estimator.detect_expression(
                        blendshapes
                    )
                )

            attention = (
                self.attention_estimator.detect_attention(
                    head_direction
                )
            )

        # BODY AND ARM DETECTION

        posture = "Body Not Detected"
        arm_status = "Arms Not Detected"

        left_angle_text = "N/A"
        right_angle_text = "N/A"

        posture_score = None
        posture_score_status = "Insufficient Visibility"

        if self.pose_landmarker is not None:

            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb_frame
            )

            pose_results = (
                self.pose_landmarker.detect_for_video(
                    mp_image,
                    timestamp
                )
            )

            if pose_results.pose_landmarks:

                pose_landmarks = pose_results.pose_landmarks[0]

                self.draw_pose_landmarks(
                    frame,
                    pose_landmarks
                )

                posture, calibration_status = (
                    self.posture_analyzer.detect_posture(
                        pose_landmarks,
                        head_direction
                    )
                )

                arm_status = (
                    self.posture_analyzer.get_arm_status(
                        pose_landmarks
                    )
                )

                left_angle_text, right_angle_text = (
                    self.posture_analyzer.get_elbow_angles()
                )

                # POSTURE SCORE

                if calibration_status == "Calibrated":

                    posture_score, posture_score_status = (
                        self.posture_analyzer.get_posture_score(
                            pose_landmarks
                        )
                    )

                    posture_score = self.smooth_posture_score(
                        posture_score
                    )

                elif calibration_status == "In Progress":

                    posture_score_status = "Calibrating..."

                elif calibration_status == "Complete":

                    posture_score_status = "Calibration Complete"

                elif calibration_status == "Not Calibrated":

                    posture_score_status = "Not Calibrated"

                # CALIBRATION PAGE UPDATES

                if self.pages.currentWidget() == self.calibration_page:

                    if calibration_status == "In Progress":

                        self.calibration_page.status_label.setText(
                            "Collecting posture samples. Please stay upright."
                        )

                    elif calibration_status == "Complete":

                        self.calibration_page.status_label.setText(
                            "Calibration completed successfully!"
                        )

                        self.calibration_page.progress_bar.setValue(100)

                        self.calibration_page.continue_button.setEnabled(
                            True
                        )

                    elif calibration_status == "Failed":

                        self.calibration_page.status_label.setText(
                            "Calibration failed. Please try again."
                        )

                    elif calibration_status == "Not Calibrated":

                        if not self.posture_analyzer.calibration_active:

                            self.calibration_page.status_label.setText(
                                "Press START CALIBRATION to begin."
                            )

                    if self.posture_analyzer.calibration_active:

                        elapsed = (
                            time.monotonic()
                            - self.posture_analyzer.calibration_start_time
                        )

                        progress = int(
                            min(
                                100,
                                elapsed
                                / self.posture_analyzer.calibration_duration
                                * 100
                            )
                        )

                        self.calibration_page.progress_bar.setValue(
                            progress
                        )

            else:

                if self.pages.currentWidget() == self.calibration_page:

                    self.calibration_page.status_label.setText(
                        "Keep your face and both shoulders visible in the camera."
                    )

        # DASHBOARD UPDATE

        if self.pages.currentWidget() == self.dashboard_page:

            current_time = time.monotonic()

            if (
                current_time - self.last_dashboard_update
                >= self.dashboard_update_interval
            ):

                self.last_dashboard_update = current_time

                self.emotion_value.setText(emotion)
                self.posture_value.setText(posture)
                self.head_pose_value.setText(head_direction)
                self.attention_value.setText(attention)

                self.arm_value.setText(
                    f"Left elbow: {left_angle_text}\n"
                    f"Right elbow: {right_angle_text}\n"
                    f"{arm_status}"
                )

                self.update_score_display(
                    posture_score,
                    posture_score_status
                )

                if self.session_active:

                    invalid_statuses = [
                        "Not Available",
                        "Insufficient Visibility",
                        "Calibrating...",
                        "Calibration Complete",
                        "Not Calibrated"
                    ]

                    if (
                        posture_score is not None
                        and posture_score_status not in invalid_statuses
                    ):

                        self.analytics.update(
                            posture_score,
                            posture_score_status
                        )

                    else:

                        self.analytics.update(
                            None,
                            posture_score_status
                        )

                    self.update_analytics_display()

                    self.check_wellbeing_reminder(
                        posture_score,
                        posture_score_status
                    )

        # DISPLAY CAMERA

        display_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        height, width, channels = display_frame.shape

        image = QImage(
            display_frame.data,
            width,
            height,
            channels * width,
            QImage.Format.Format_RGB888
        ).copy()

        pixmap = QPixmap.fromImage(image)

        if self.pages.currentWidget() == self.calibration_page:

            label = self.calibration_page.camera_label

            label.setPixmap(
                pixmap.scaled(
                    label.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

        elif self.pages.currentWidget() == self.dashboard_page:

            label = self.dashboard_camera_label

            label.setPixmap(
                pixmap.scaled(
                    label.size(),
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

    # ==================================================
    # CLEANUP
    # ==================================================

    def closeEvent(self, event):

        if hasattr(self, "timer"):
            self.timer.stop()

        if hasattr(self, "camera") and self.camera is not None:
            self.camera.release()

        if hasattr(self, "face_analyzer"):
            self.face_analyzer.close()

        if (
            hasattr(self, "pose_landmarker")
            and self.pose_landmarker is not None
        ):
            self.pose_landmarker.close()

        event.accept()


# ======================================================
# APPLICATION ENTRY POINT
# ======================================================

if __name__ == "__main__":

    app = QApplication(sys.argv)

    app.setApplicationName("EMOTRACK AI")
    app.setOrganizationName("EMOTRACK AI")

    window = MainWindow()
    window.showMaximized()

    sys.exit(app.exec())