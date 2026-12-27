
from PySide6.QtCore import Qt
from PySide6.QtGui import QTextDocument
from PySide6.QtPrintSupport import QPrinter

from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QFileDialog,
    QMessageBox,
    QScrollArea,
    QSizePolicy
)


class ReportPage(QWidget):

    def __init__(self, summary, new_session_callback, home_callback):

        super().__init__()

        self.summary = summary
        self.new_session_callback = new_session_callback
        self.home_callback = home_callback

        self.setObjectName("reportPage")
        self.setAutoFillBackground(True)

        self.setStyleSheet("""
            QWidget#reportPage,
            QWidget#reportContent,
            QWidget#scrollContainer {
                background-color: #101827;
                color: white;
                font-family: Segoe UI;
            }

            QWidget {
                color: white;
                font-family: Segoe UI;
            }

            QLabel {
                background-color: transparent;
                border: none;
            }

            QLabel#heading {
                color: #27C6B5;
                font-size: 25px;
                font-weight: bold;
            }

            QLabel#subtitle {
                color: #AAB7C8;
                font-size: 12px;
            }

            QLabel#durationLabel {
                color: white;
                font-size: 15px;
                font-weight: bold;
                background-color: transparent;
            }

            QLabel#sectionHeading {
                color: #27C6B5;
                font-size: 16px;
                font-weight: bold;
                background-color: transparent;
            }

            QLabel#cardTitle {
                color: #AAB7C8;
                font-size: 11px;
                font-weight: bold;
                background-color: transparent;
            }

            QLabel#cardValue {
                color: #27C6B5;
                font-size: 21px;
                font-weight: bold;
                background-color: transparent;
            }

            QFrame#reportCard {
                background-color: #1B293B;
                border: 1px solid #304158;
                border-radius: 11px;
            }

            QLabel#reportNote {
                color: #AAB7C8;
                font-size: 11px;
                background-color: transparent;
            }

            QPushButton {
                background-color: #27C6B5;
                color: #101827;
                border: none;
                border-radius: 8px;
                padding: 9px 17px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #48DCCB;
            }

            QPushButton#secondary {
                background-color: #304158;
                color: white;
            }

            QPushButton#secondary:hover {
                background-color: #45617E;
            }

            QScrollArea {
                background-color: #101827;
                border: none;
            }

            QScrollArea QWidget {
                background-color: #101827;
            }

            QScrollBar:vertical {
                background-color: #101827;
                width: 7px;
                margin: 1px;
            }

            QScrollBar::handle:vertical {
                background-color: #344D67;
                border-radius: 3px;
                min-height: 25px;
            }

            QScrollBar::handle:vertical:hover {
                background-color: #27C6B5;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

        self.build_ui()
        self.update_report(summary)

    # ==================================================
    # CREATE REPORT CARD
    # ==================================================

    def create_card(self, title, initial_value):

        card = QFrame()
        card.setObjectName("reportCard")
        card.setFixedHeight(82)

        card.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )

        layout = QVBoxLayout(card)
        layout.setContentsMargins(10, 7, 10, 7)
        layout.setSpacing(3)

        title_label = QLabel(title)
        title_label.setObjectName("cardTitle")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        value_label = QLabel(initial_value)
        value_label.setObjectName("cardValue")
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(title_label)
        layout.addWidget(value_label)

        return card, value_label

    # ==================================================
    # BUILD UI
    # ==================================================

    def build_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 10, 20, 10)
        main_layout.setSpacing(5)

        # HEADER

        heading = QLabel("SESSION REPORT")
        heading.setObjectName("heading")
        heading.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel(
            "Your Real-Time Emotion and Posture Monitoring Summary"
        )
        subtitle.setObjectName("subtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        main_layout.addWidget(heading)
        main_layout.addWidget(subtitle)

        # SESSION DURATION

        self.duration_label = QLabel("Session Duration: 00:00")
        self.duration_label.setObjectName("durationLabel")
        self.duration_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        main_layout.addWidget(self.duration_label)

        # SCROLL AREA

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        scroll.setStyleSheet("""
            QScrollArea {
                background-color: #101827;
                border: none;
            }
        """)

        scroll.viewport().setStyleSheet(
            "background-color: #101827;"
        )

        # CONTENT WIDGET

        content = QWidget()
        content.setObjectName("reportContent")
        content.setAutoFillBackground(True)

        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(3, 3, 3, 3)
        content_layout.setSpacing(8)
        content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # MAIN STATISTICS

        stats_layout = QGridLayout()
        stats_layout.setSpacing(9)
        stats_layout.setContentsMargins(0, 0, 0, 0)

        self.average_card, self.average_value = self.create_card(
            "AVERAGE POSTURE SCORE", "0 / 100"
        )

        self.latest_card, self.latest_value = self.create_card(
            "LATEST POSTURE SCORE", "0 / 100"
        )

        self.samples_card, self.samples_value = self.create_card(
            "TOTAL SAMPLES", "0"
        )

        stats_layout.addWidget(self.average_card, 0, 0)
        stats_layout.addWidget(self.latest_card, 0, 1)
        stats_layout.addWidget(self.samples_card, 0, 2)

        stats_layout.setColumnStretch(0, 1)
        stats_layout.setColumnStretch(1, 1)
        stats_layout.setColumnStretch(2, 1)

        content_layout.addLayout(stats_layout)

        # CATEGORY HEADING

        section = QLabel("POSTURE CATEGORY SUMMARY")
        section.setObjectName("sectionHeading")

        content_layout.addWidget(section)

        # POSTURE DURATIONS

        duration_layout = QGridLayout()
        duration_layout.setSpacing(9)
        duration_layout.setContentsMargins(0, 0, 0, 0)

        self.good_card, self.good_value = self.create_card(
            "GOOD POSTURE", "00:00"
        )

        self.fair_card, self.fair_value = self.create_card(
            "FAIR POSTURE", "00:00"
        )

        self.improvement_card, self.improvement_value = self.create_card(
            "NEEDS IMPROVEMENT", "00:00"
        )

        self.poor_card, self.poor_value = self.create_card(
            "POOR POSTURE", "00:00"
        )

        duration_layout.addWidget(self.good_card, 0, 0)
        duration_layout.addWidget(self.fair_card, 0, 1)
        duration_layout.addWidget(self.improvement_card, 1, 0)
        duration_layout.addWidget(self.poor_card, 1, 1)

        duration_layout.setColumnStretch(0, 1)
        duration_layout.setColumnStretch(1, 1)

        content_layout.addLayout(duration_layout)

        # REPORT NOTE

        note = QLabel(
            "This report summarizes posture measurements collected "
            "during the monitoring session. Emotion and attention "
            "estimates are available on the live dashboard."
        )

        note.setObjectName("reportNote")
        note.setWordWrap(True)

        content_layout.addWidget(note)

        scroll.setWidget(content)
        main_layout.addWidget(scroll, 1)

        # FOOTER BUTTONS

        footer = QHBoxLayout()
        footer.setSpacing(8)

        home_button = QPushButton("HOME")
        home_button.setObjectName("secondary")
        home_button.clicked.connect(self.home_callback)

        pdf_button = QPushButton("EXPORT PDF")
        pdf_button.clicked.connect(self.export_pdf)

        new_button = QPushButton("START NEW SESSION")
        new_button.clicked.connect(self.new_session_callback)

        footer.addWidget(home_button)
        footer.addStretch()
        footer.addWidget(pdf_button)
        footer.addWidget(new_button)

        main_layout.addLayout(footer)

    # ==================================================
    # FORMAT DURATION
    # ==================================================

    @staticmethod
    def format_duration(seconds):

        seconds = max(0, int(seconds))

        minutes, secs = divmod(seconds, 60)
        hours, minutes = divmod(minutes, 60)

        if hours:
            return f"{hours:02d}:{minutes:02d}:{secs:02d}"

        return f"{minutes:02d}:{secs:02d}"

    # ==================================================
    # UPDATE REPORT
    # ==================================================

    def update_report(self, summary):

        self.summary = summary

        self.duration_label.setText(
            "Session Duration: " +
            self.format_duration(
                summary.get("session_duration", 0)
            )
        )

        self.average_value.setText(
            f'{summary.get("average_score", 0)} / 100'
        )

        self.latest_value.setText(
            f'{summary.get("latest_score", 0)} / 100'
        )

        self.samples_value.setText(
            str(summary.get("total_samples", 0))
        )

        self.good_value.setText(
            self.format_duration(summary.get("good", 0))
        )

        self.fair_value.setText(
            self.format_duration(summary.get("fair", 0))
        )

        self.improvement_value.setText(
            self.format_duration(
                summary.get("needs_improvement", 0)
            )
        )

        self.poor_value.setText(
            self.format_duration(summary.get("poor", 0))
        )

    # ==================================================
    # EXPORT PDF
    # ==================================================

    def export_pdf(self):

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Session Report",
            "EMOTRACK_AI_Session_Report.pdf",
            "PDF Files (*.pdf)"
        )

        if not file_path:
            return

        if not file_path.lower().endswith(".pdf"):
            file_path += ".pdf"

        s = self.summary

        html = f"""
        <html>
        <body style="font-family: Arial; color: #172033;">

            <h1 style="text-align:center; color:#138F83;">
                EMOTRACK AI
            </h1>

            <h2 style="text-align:center;">SESSION REPORT</h2>

            <h3>Session Overview</h3>

            <table width="100%" border="1"
                   cellspacing="0" cellpadding="9">

                <tr>
                    <th>Metric</th>
                    <th>Result</th>
                </tr>

                <tr>
                    <td>Session Duration</td>
                    <td>{self.format_duration(s.get("session_duration", 0))}</td>
                </tr>

                <tr>
                    <td>Average Posture Score</td>
                    <td>{s.get("average_score", 0)} / 100</td>
                </tr>

                <tr>
                    <td>Latest Posture Score</td>
                    <td>{s.get("latest_score", 0)} / 100</td>
                </tr>

                <tr>
                    <td>Total Samples</td>
                    <td>{s.get("total_samples", 0)}</td>
                </tr>

            </table>

            <h3>Posture Category Summary</h3>

            <table width="100%" border="1"
                   cellspacing="0" cellpadding="9">

                <tr>
                    <th>Category</th>
                    <th>Duration</th>
                </tr>

                <tr>
                    <td>Good</td>
                    <td>{self.format_duration(s.get("good", 0))}</td>
                </tr>

                <tr>
                    <td>Fair</td>
                    <td>{self.format_duration(s.get("fair", 0))}</td>
                </tr>

                <tr>
                    <td>Needs Improvement</td>
                    <td>{self.format_duration(s.get("needs_improvement", 0))}</td>
                </tr>

                <tr>
                    <td>Poor</td>
                    <td>{self.format_duration(s.get("poor", 0))}</td>
                </tr>

            </table>

            <p>
                Generated by EMOTRACK AI - Real-Time Emotion
                and Posture Detection System.
            </p>

        </body>
        </html>
        """

        document = QTextDocument()
        document.setHtml(html)

        printer = QPrinter(
            QPrinter.PrinterMode.HighResolution
        )

        printer.setOutputFormat(
            QPrinter.OutputFormat.PdfFormat
        )

        printer.setOutputFileName(file_path)

        document.print_(printer)

        QMessageBox.information(
            self,
            "PDF Exported",
            "Session report saved successfully."
        )
