
import math

from PySide6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout,
    QHBoxLayout, QFrame, QApplication
)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import (
    QPainter, QColor, QPen, QRadialGradient
)


class FaceVisual(QWidget):

    def __init__(self):
        super().__init__()

        self.setMinimumSize(300, 340)
        self.angle = 0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(40)

    def animate(self):
        self.angle = (self.angle + 2) % 360
        self.update()

    def paintEvent(self, event):

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        cx = self.width() / 2
        cy = self.height() / 2

        # Glow
        gradient = QRadialGradient(cx, cy, 180)
        gradient.setColorAt(0, QColor(39, 198, 181, 65))
        gradient.setColorAt(1, QColor(16, 24, 39, 0))

        painter.setBrush(gradient)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(
            int(cx - 180), int(cy - 180), 360, 360
        )

        # Outer rings
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(39, 198, 181, 90), 1.5))
        painter.drawEllipse(
            int(cx - 125), int(cy - 125), 250, 250
        )

        painter.save()
        painter.translate(cx, cy)
        painter.rotate(self.angle)

        painter.setPen(QPen(QColor(39, 198, 181), 3))
        painter.drawArc(-145, -145, 290, 290, 20 * 16, 75 * 16)
        painter.drawArc(-145, -145, 290, 290, 200 * 16, 65 * 16)

        painter.restore()

        # Face
        painter.setPen(QPen(QColor(39, 198, 181), 2.5))
        painter.setBrush(QColor(23, 59, 70))

        painter.drawEllipse(
            int(cx - 65), int(cy - 95), 130, 190
        )

        # Eyes
        painter.setBrush(QColor(242, 182, 109))
        painter.setPen(Qt.PenStyle.NoPen)

        painter.drawEllipse(int(cx - 38), int(cy - 25), 12, 7)
        painter.drawEllipse(int(cx + 26), int(cy - 25), 12, 7)

        # Nose
        painter.setPen(QPen(QColor(39, 198, 181), 2))
        painter.drawLine(
            int(cx), int(cy - 12),
            int(cx - 5), int(cy + 25)
        )

        # Smile
        painter.drawArc(
            int(cx - 22), int(cy + 25),
            44, 22, 200 * 16, 140 * 16
        )

        # Scanning dots
        painter.setBrush(QColor(39, 198, 181))
        painter.setPen(Qt.PenStyle.NoPen)

        for i in range(22):
            a = math.radians(i * 360 / 22)
            x = cx + 105 * math.cos(a)
            y = cy + 105 * math.sin(a)

            painter.drawEllipse(int(x), int(y), 4, 4)

        painter.end()


class WelcomePage(QWidget):

    def __init__(self, start_callback):
        super().__init__()

        self.start_callback = start_callback

        self.setAttribute(
            Qt.WidgetAttribute.WA_StyledBackground, True
        )

        self.setStyleSheet("""
            WelcomePage {
                background-color: #101827;
            }

            QLabel {
                background: transparent;
                color: #F5F1E8;
            }

            QFrame#header {
                background-color: #19263A;
                border: 1px solid #33435A;
                border-radius: 14px;
            }

            QFrame#feature {
                background-color: #19263A;
                border: 1px solid #34465D;
                border-radius: 13px;
            }

            QFrame#feature:hover {
                border: 1px solid #27C6B5;
                background-color: #203249;
            }

            QPushButton#start {
                background-color: #27C6B5;
                color: #101827;
                border: none;
                border-radius: 11px;
                padding: 16px 25px;
                font-size: 15px;
                font-weight: bold;
            }

            QPushButton#start:hover {
                background-color: #62E0D1;
            }

            QPushButton#exit {
                background-color: transparent;
                color: #D6DFE9;
                border: 1px solid #526176;
                border-radius: 9px;
                padding: 11px 20px;
                font-size: 12px;
                font-weight: bold;
            }

            QPushButton#exit:hover {
                background-color: #34465D;
                color: white;
            }
        """)

        self.build_ui()

    def build_ui(self):

        main = QVBoxLayout(self)
        main.setContentsMargins(38, 24, 38, 22)
        main.setSpacing(16)

        # HEADER

        header_panel = QFrame()
        header_panel.setObjectName("header")
        header_panel.setFixedHeight(68)

        header = QHBoxLayout(header_panel)
        header.setContentsMargins(22, 8, 22, 8)

        logo = QLabel("✦  EMOTRACK AI")
        logo.setStyleSheet("""
            color: #27C6B5;
            font-size: 23px;
            font-weight: bold;
        """)

        header.addWidget(logo)
        header.addStretch()

        header_status = QLabel("●  INTELLIGENT COMPUTER VISION")
        header_status.setStyleSheet("""
            color: #B8C6D9;
            font-size: 11px;
            font-weight: bold;
            letter-spacing: 1px;
        """)

        header.addWidget(header_status)

        main.addWidget(header_panel)

        # HERO SECTION

        hero = QHBoxLayout()
        hero.setSpacing(25)

        left = QVBoxLayout()
        left.setSpacing(15)

        tag = QLabel("✦  NEXT GENERATION AI EXPERIENCE")
        tag.setStyleSheet("""
            color: #27C6B5;
            font-size: 12px;
            font-weight: bold;
            letter-spacing: 2px;
        """)

        left.addSpacing(15)
        left.addWidget(tag)

        welcome = QLabel("WELCOME TO")
        welcome.setStyleSheet("""
            color: #F5F1E8;
            font-size: 25px;
            font-weight: 500;
        """)

        left.addWidget(welcome)

        title = QLabel("EMOTRACK AI")
        title.setStyleSheet("""
            color: #27C6B5;
            font-size: 55px;
            font-weight: bold;
        """)

        left.addWidget(title)

        subtitle = QLabel(
            "Understand Beyond\nExpressions."
        )
        subtitle.setStyleSheet("""
            color: #F5F1E8;
            font-size: 27px;
            font-weight: 600;
        """)

        left.addWidget(subtitle)

        description = QLabel(
            "Explore real-time facial expression analysis, "
            "body posture monitoring and head orientation "
            "through intelligent computer vision."
        )

        description.setWordWrap(True)
        description.setMaximumWidth(540)

        description.setStyleSheet("""
            color: #B8C6D9;
            font-size: 15px;
        """)

        left.addWidget(description)
        left.addSpacing(12)

        self.start_button = QPushButton(
            "START ANALYSIS     →"
        )

        self.start_button.setObjectName("start")
        self.start_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.start_button.setFixedWidth(245)

        self.start_button.clicked.connect(
            self.start_callback
        )

        left.addWidget(self.start_button)
        left.addStretch()

        hero.addLayout(left, 3)

        # RIGHT VISUAL PANEL

        right_panel = QFrame()
        right_panel.setStyleSheet("""
            QFrame {
                background-color: #19263A;
                border: 1px solid #34465D;
                border-radius: 20px;
            }
        """)

        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(12, 18, 12, 18)
        right_layout.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        visual_heading = QLabel("AI FACIAL SCANNER")
        visual_heading.setStyleSheet("""
            color: #27C6B5;
            font-size: 13px;
            font-weight: bold;
            letter-spacing: 2px;
        """)

        visual_heading.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        right_layout.addWidget(visual_heading)

        self.face_visual = FaceVisual()

        right_layout.addWidget(
            self.face_visual,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        visual_caption = QLabel(
            "FACE  •  EXPRESSION  •  ANALYSIS"
        )

        visual_caption.setStyleSheet("""
            color: #B8C6D9;
            font-size: 11px;
            letter-spacing: 1px;
        """)

        visual_caption.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        right_layout.addWidget(visual_caption)

        hero.addWidget(right_panel, 2)

        main.addLayout(hero, 1)

        # FEATURES

        feature_layout = QHBoxLayout()
        feature_layout.setSpacing(14)

        features = [
            ("◉", "EMOTION ANALYSIS",
             "Facial expression estimation"),

            ("⌖", "POSTURE MONITORING",
             "Body posture detection"),

            ("◎", "HEAD ORIENTATION",
             "Head movement analysis"),

            ("◈", "ATTENTION TRACKING",
             "Head direction monitoring"),
        ]

        for symbol, heading, description in features:

            card = QFrame()
            card.setObjectName("feature")
            card.setMinimumHeight(105)

            layout = QVBoxLayout(card)
            layout.setContentsMargins(15, 12, 15, 12)

            icon = QLabel(symbol)
            icon.setStyleSheet("""
                color: #27C6B5;
                font-size: 23px;
                font-weight: bold;
            """)

            name = QLabel(heading)
            name.setStyleSheet("""
                color: #F5F1E8;
                font-size: 12px;
                font-weight: bold;
            """)

            info = QLabel(description)
            info.setStyleSheet("""
                color: #B8C6D9;
                font-size: 11px;
            """)

            layout.addWidget(icon)
            layout.addWidget(name)
            layout.addWidget(info)

            feature_layout.addWidget(card)

        main.addLayout(feature_layout)

        # FOOTER

        footer = QHBoxLayout()

        footer_text = QLabel(
            "POWERED BY PYTHON  •  OPENCV  •  MEDIAPIPE"
        )

        footer_text.setStyleSheet("""
            color: #9BAAC0;
            font-size: 10px;
            letter-spacing: 1px;
        """)

        self.exit_button = QPushButton("EXIT APPLICATION")
        self.exit_button.setObjectName("exit")
        self.exit_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.exit_button.clicked.connect(QApplication.quit)

        footer.addWidget(footer_text)
        footer.addStretch()
        footer.addWidget(self.exit_button)

        main.addLayout(footer)
