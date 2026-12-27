from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QProgressBar,
    QScrollArea,
    QSizePolicy
)

from PySide6.QtCore import Qt


class CalibrationPage(QWidget):

    def __init__(
        self,
        start_callback,
        back_callback,
        continue_callback
    ):

        super().__init__()

        self.start_callback = start_callback
        self.back_callback = back_callback
        self.continue_callback = continue_callback

        self.setStyleSheet("""
            QWidget {
                background-color: #07111F;
                color: white;
                font-family: Segoe UI;
            }

            QLabel {
                background: transparent;
            }

            QFrame#header {
                background-color: #0D1D30;
                border: 1px solid #1B3A50;
                border-radius: 13px;
            }

            QFrame#cameraPanel,
            QFrame#controlPanel {
                background-color: #10243A;
                border: 1px solid #24445B;
                border-radius: 14px;
            }

            QLabel#camera {
                background-color: #081321;
                border: 2px solid #35D6C5;
                border-radius: 12px;
            }

            QLabel#sectionTitle {
                color: #35D6C5;
                font-size: 23px;
                font-weight: bold;
            }

            QLabel#muted {
                color: #91A8BB;
                font-size: 12px;
            }

            QLabel#status {
                color: #35D6C5;
                font-size: 12px;
                font-weight: bold;
                background-color: #0A1A2B;
                border-radius: 8px;
                padding: 9px;
            }

            QPushButton {
                border: none;
                border-radius: 8px;
                padding: 10px;
                font-size: 12px;
                font-weight: bold;
            }

            QPushButton#primary {
                background-color: #35D6C5;
                color: #07111F;
            }

            QPushButton#primary:hover {
                background-color: #75F2E3;
            }

            QPushButton#secondary {
                background-color: #203A51;
                color: white;
            }

            QPushButton#secondary:hover {
                background-color: #31536D;
            }

            QPushButton:disabled {
                background-color: #304252;
                color: #8293A1;
            }

            QProgressBar {
                background-color: #071321;
                border: 1px solid #31516A;
                border-radius: 6px;
                height: 15px;
                text-align: center;
                color: white;
                font-size: 10px;
            }

            QProgressBar::chunk {
                background-color: #35D6C5;
                border-radius: 5px;
            }

            QScrollArea {
                border: none;
                background: transparent;
            }

            QScrollBar:vertical {
                background: #07111F;
                width: 7px;
            }

            QScrollBar::handle:vertical {
                background: #31536D;
                border-radius: 3px;
                min-height: 25px;
            }
        """)

        self.build_ui()

    # ==================================================
    # BUILD UI
    # ==================================================

    def build_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 14, 20, 12)
        main_layout.setSpacing(10)

        # HEADER

        header_panel = QFrame()
        header_panel.setObjectName("header")
        header_panel.setFixedHeight(58)

        header = QHBoxLayout(header_panel)
        header.setContentsMargins(18, 5, 18, 5)

        logo = QLabel("✦  EMOTRACK AI")
        logo.setStyleSheet("""
            color: #35D6C5;
            font-size: 20px;
            font-weight: bold;
        """)

        step = QLabel("STEP 01  /  CALIBRATION")
        step.setStyleSheet("""
            color: #A2B7C8;
            font-size: 11px;
        """)

        header.addWidget(logo)
        header.addStretch()
        header.addWidget(step)

        main_layout.addWidget(header_panel)

        # PAGE TITLE

        title = QLabel("POSTURE CALIBRATION")
        title.setObjectName("sectionTitle")

        subtitle = QLabel(
            "Let's establish your natural upright sitting position."
        )
        subtitle.setObjectName("muted")

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # SCROLLABLE CONTENT

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        content_widget = QWidget()

        content = QHBoxLayout(content_widget)
        content.setContentsMargins(2, 2, 8, 2)
        content.setSpacing(14)

        # CAMERA PANEL

        camera_panel = QFrame()
        camera_panel.setObjectName("cameraPanel")
        camera_panel.setMinimumWidth(0)

        camera_layout = QVBoxLayout(camera_panel)
        camera_layout.setContentsMargins(13, 13, 13, 13)
        camera_layout.setSpacing(8)

        camera_heading = QLabel("LIVE CAMERA PREVIEW")
        camera_heading.setStyleSheet("""
            color: white;
            font-size: 14px;
            font-weight: bold;
        """)

        camera_hint = QLabel(
            "Position yourself comfortably in front of the webcam."
        )
        camera_hint.setObjectName("muted")
        camera_hint.setWordWrap(True)

        self.camera_label = QLabel("INITIALIZING CAMERA...")
        self.camera_label.setObjectName("camera")

        self.camera_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.camera_label.setMinimumSize(0, 0)
        self.camera_label.setMaximumHeight(440)

        self.camera_label.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )

        legend = QLabel(
            "● Yellow: Nose       ● Cyan: Shoulders"
        )
        legend.setStyleSheet("""
            color: #A7B8C8;
            font-size: 11px;
        """)

        camera_layout.addWidget(camera_heading)
        camera_layout.addWidget(camera_hint)
        camera_layout.addWidget(self.camera_label, 1)
        camera_layout.addWidget(legend)

        content.addWidget(camera_panel, 3)

        # CONTROL PANEL

        control_panel = QFrame()
        control_panel.setObjectName("controlPanel")
        control_panel.setMinimumWidth(260)
        control_panel.setMaximumWidth(430)

        controls = QVBoxLayout(control_panel)
        controls.setContentsMargins(15, 14, 15, 14)
        controls.setSpacing(9)

        control_heading = QLabel("CALIBRATION GUIDE")
        control_heading.setObjectName("sectionTitle")
        control_heading.setStyleSheet("""
            color: #35D6C5;
            font-size: 19px;
            font-weight: bold;
        """)

        controls.addWidget(control_heading)

        instruction = QLabel(
            "Follow these simple instructions to calibrate "
            "your natural sitting posture."
        )

        instruction.setWordWrap(True)
        instruction.setObjectName("muted")

        controls.addWidget(instruction)

        # INSTRUCTION STEPS

        steps = [
            (
                "01",
                "Sit comfortably",
                "Keep your back in a natural upright position."
            ),
            (
                "02",
                "Face the screen",
                "Keep your head facing forward."
            ),
            (
                "03",
                "Stay in position",
                "Remain still while the system collects samples."
            ),
            (
                "04",
                "Complete calibration",
                "Wait until the progress indicator finishes."
            ),
        ]

        for number, heading, description in steps:

            row = QHBoxLayout()
            row.setSpacing(9)

            number_label = QLabel(number)
            number_label.setFixedSize(34, 34)

            number_label.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            number_label.setStyleSheet("""
                color: #35D6C5;
                background-color: #071321;
                border: 1px solid #35D6C5;
                border-radius: 8px;
                font-weight: bold;
            """)

            text_layout = QVBoxLayout()
            text_layout.setSpacing(2)

            step_title = QLabel(heading)
            step_title.setWordWrap(True)
            step_title.setStyleSheet("""
                color: white;
                font-size: 12px;
                font-weight: bold;
            """)

            step_description = QLabel(description)
            step_description.setWordWrap(True)
            step_description.setStyleSheet("""
                color: #91A8BB;
                font-size: 10px;
            """)

            text_layout.addWidget(step_title)
            text_layout.addWidget(step_description)

            row.addWidget(number_label)
            row.addLayout(text_layout, 1)

            controls.addLayout(row)

        # CALIBRATION PROGRESS

        progress_title = QLabel("CALIBRATION PROGRESS")
        progress_title.setStyleSheet("""
            color: #DCEAF2;
            font-size: 11px;
            font-weight: bold;
        """)

        controls.addWidget(progress_title)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("%p%")

        controls.addWidget(self.progress_bar)

        # STATUS

        self.status_label = QLabel(
            "Ready to begin calibration."
        )

        self.status_label.setObjectName("status")
        self.status_label.setWordWrap(True)

        controls.addWidget(self.status_label)

        # BUTTONS

        self.start_button = QPushButton("START CALIBRATION")
        self.start_button.setObjectName("primary")
        self.start_button.clicked.connect(
            self.start_callback
        )

        self.continue_button = QPushButton(
            "CONTINUE TO DASHBOARD  →"
        )

        self.continue_button.setObjectName("primary")
        self.continue_button.setEnabled(False)

        self.continue_button.clicked.connect(
            self.continue_callback
        )

        self.back_button = QPushButton("← BACK TO HOME")
        self.back_button.setObjectName("secondary")
        self.back_button.clicked.connect(
            self.back_callback
        )

        controls.addWidget(self.start_button)
        controls.addWidget(self.continue_button)
        controls.addWidget(self.back_button)

        content.addWidget(control_panel, 2)

        scroll.setWidget(content_widget)

        main_layout.addWidget(scroll, 1)

        # FOOTER

        footer = QLabel(
            "EMOTRACK AI  •  POSTURE BASELINE CONFIGURATION"
        )

        footer.setStyleSheet("""
            color: #617C91;
            font-size: 10px;
        """)

        main_layout.addWidget(footer)