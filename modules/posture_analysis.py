"""Adaptive upper-body posture estimation using MediaPipe Pose landmarks.

The analyzer deliberately does not require hip, elbow or wrist landmarks.
A normal laptop webcam can therefore provide a useful estimate from the
face/nose and shoulders without asking the user to repeatedly reposition.
"""
import math
import time
import numpy as np


class PostureAnalyzer:
    def __init__(self):
        self.baseline = None
        self.calibration_active = False
        self.calibration_start_time = None
        self.calibration_duration = 3.0
        self.calibration_samples = []
        self.left_elbow_angle = None
        self.right_elbow_angle = None
        self.last_measurements = None

    @staticmethod
    def _visible(landmarks, index, threshold=0.35):
        try:
            p = landmarks[index]
            return getattr(p, "visibility", 1.0) >= threshold
        except (IndexError, TypeError, AttributeError):
            return False

    def start_calibration(self):
        self.calibration_active = True
        self.calibration_start_time = time.monotonic()
        self.calibration_samples = []
        self.baseline = None

    def calculate_measurements(self, landmarks):
        # Shoulders are the minimum reliable body reference for a laptop view.
        if not (self._visible(landmarks, 11) and self._visible(landmarks, 12)):
            return None

        ls, rs = landmarks[11], landmarks[12]
        mid_x = (ls.x + rs.x) / 2.0
        mid_y = (ls.y + rs.y) / 2.0
        shoulder_width = math.hypot(rs.x - ls.x, rs.y - ls.y)
        if shoulder_width < 0.015:
            return None

        nose_gap = None
        nose_offset = None
        if self._visible(landmarks, 0, 0.25):
            nose = landmarks[0]
            nose_gap = (mid_y - nose.y) / shoulder_width
            nose_offset = (nose.x - mid_x) / shoulder_width

        shoulder_unevenness = abs(ls.y - rs.y) / shoulder_width
        shoulder_angle = math.degrees(math.atan2(rs.y - ls.y, rs.x - ls.x))

        return {
            "head_gap": nose_gap,
            "nose_offset": nose_offset,
            "shoulder_unevenness": shoulder_unevenness,
            "shoulder_angle": shoulder_angle,
        }

    def finish_calibration(self):
        if len(self.calibration_samples) < 5:
            self.calibration_active = False
            return False
        names = ("head_gap", "nose_offset", "shoulder_unevenness", "shoulder_angle")
        baseline = {}
        for name in names:
            vals = [s[name] for s in self.calibration_samples if s[name] is not None]
            baseline[name] = float(np.median(vals)) if vals else None
        self.baseline = baseline
        self.calibration_active = False
        return True

    def detect_posture(self, landmarks, head_direction="Unknown"):
        m = self.calculate_measurements(landmarks)
        if m is None:
            return "Shoulders Not Visible", "Insufficient Visibility"
        self.last_measurements = m

        if self.calibration_active:
            self.calibration_samples.append(m)
            elapsed = time.monotonic() - self.calibration_start_time
            if elapsed >= self.calibration_duration:
                return ("Calibration Complete", "Complete") if self.finish_calibration() else ("Calibration Needs Better View", "Failed")
            return "Calibrating Baseline...", "In Progress"

        if self.baseline is None:
            return "Calibration Required", "Not Calibrated"

        posture = "Comfortable Sitting"
        head_diff = None
        if m["head_gap"] is not None and self.baseline.get("head_gap") is not None:
            head_diff = self.baseline["head_gap"] - m["head_gap"]
        nose_shift = None
        if m["nose_offset"] is not None and self.baseline.get("nose_offset") is not None:
            nose_shift = abs(m["nose_offset"] - self.baseline["nose_offset"])

        if head_diff is not None and head_diff > 0.14:
            posture = "Possible Slouch"
        elif m["shoulder_unevenness"] > max(0.16, (self.baseline.get("shoulder_unevenness") or 0) + 0.10):
            posture = "Uneven Shoulders"
        elif nose_shift is not None and nose_shift > 0.22:
            posture = "Leaning Sideways"
        elif abs(m["shoulder_angle"] - (self.baseline.get("shoulder_angle") or 0)) > 12:
            posture = "Shoulder Tilt"
        return posture, "Calibrated"

    def calculate_elbow_angle(self, shoulder, elbow, wrist):
        a = np.array([shoulder.x - elbow.x, shoulder.y - elbow.y])
        b = np.array([wrist.x - elbow.x, wrist.y - elbow.y])
        denominator = np.linalg.norm(a) * np.linalg.norm(b)
        if denominator == 0:
            return None
        return round(math.degrees(math.acos(float(np.clip(np.dot(a, b) / denominator, -1.0, 1.0)))))

    def get_arm_status(self, landmarks):
        self.left_elbow_angle = self.right_elbow_angle = None
        if all(self._visible(landmarks, i) for i in (11, 13, 15)):
            self.left_elbow_angle = self.calculate_elbow_angle(landmarks[11], landmarks[13], landmarks[15])
        if all(self._visible(landmarks, i) for i in (12, 14, 16)):
            self.right_elbow_angle = self.calculate_elbow_angle(landmarks[12], landmarks[14], landmarks[16])
        if self.left_elbow_angle is not None and self.right_elbow_angle is not None:
            return "Both Arms Visible"
        if self.left_elbow_angle is not None:
            return "Left Arm Visible"
        if self.right_elbow_angle is not None:
            return "Right Arm Visible"
        return "Arms Partially Visible (optional)"

    def get_elbow_angles(self):
        left = f"{self.left_elbow_angle}°" if self.left_elbow_angle is not None else "N/A"
        right = f"{self.right_elbow_angle}°" if self.right_elbow_angle is not None else "N/A"
        return left, right

    def get_posture_score(self, landmarks):
        if self.baseline is None:
            return 0, "Not Available"
        m = self.calculate_measurements(landmarks)
        if m is None:
            return 0, "Insufficient Visibility"

        penalty = 0.0
        # Only use features available in both baseline and current frame.
        if m["head_gap"] is not None and self.baseline.get("head_gap") is not None:
            penalty += min(abs(self.baseline["head_gap"] - m["head_gap"]) * 95, 35)
        if m["nose_offset"] is not None and self.baseline.get("nose_offset") is not None:
            penalty += min(abs(self.baseline["nose_offset"] - m["nose_offset"]) * 65, 25)
        base_uneven = self.baseline.get("shoulder_unevenness") or 0.0
        penalty += min(max(0.0, m["shoulder_unevenness"] - base_uneven) * 100, 20)
        base_angle = self.baseline.get("shoulder_angle") or 0.0
        angle_delta = abs(m["shoulder_angle"] - base_angle)
        angle_delta = min(angle_delta, abs(180 - angle_delta), abs(360 - angle_delta))
        penalty += min(angle_delta * 0.8, 20)

        score = max(0, min(100, round(100 - penalty)))
        if score >= 90:
            status = "Good Alignment"
        elif score >= 75:
            status = "Fair Alignment"
        elif score >= 50:
            status = "Needs Improvement"
        else:
            status = "Poor Alignment"
        return score, status
