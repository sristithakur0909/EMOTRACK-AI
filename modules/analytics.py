import time
from collections import deque


class PostureAnalytics:

    def __init__(
        self,
        max_history=600,
        poor_threshold_seconds=10,
        alert_cooldown=180
    ):

        self.max_history = max_history
        self.poor_threshold_seconds = poor_threshold_seconds
        self.alert_cooldown = alert_cooldown

        self.reset()

    def reset(self):

        self.start_time = time.monotonic()
        self.last_update_time = None
        self.last_score = None

        self.good_duration = 0
        self.fair_duration = 0
        self.needs_improvement_duration = 0
        self.poor_duration = 0

        self.poor_start_time = None
        self.last_alert_time = None
        self.alert_active = False

        self.history = deque(maxlen=self.max_history)

    def update(self, score, status):

        now = time.monotonic()

        # Calculate duration using previous valid score.
        if self.last_update_time is not None and self.last_score is not None:

            elapsed = min(
                max(now - self.last_update_time, 0),
                1
            )

            if self.last_score >= 90:
                self.good_duration += elapsed

            elif self.last_score >= 75:
                self.fair_duration += elapsed

            elif self.last_score >= 50:
                self.needs_improvement_duration += elapsed

            else:
                self.poor_duration += elapsed

        self.last_update_time = now

        invalid_statuses = [
            "Not Available",
            "Insufficient Visibility",
            "Calibrating...",
            "Calibration Complete",
            "Not Calibrated"
        ]

        if score is None or status in invalid_statuses:

            self.last_score = None
            self.poor_start_time = None
            self.alert_active = False

            return

        score = max(0, min(100, int(score)))

        self.last_score = score

        self.history.append({
            "time": round(now - self.start_time, 1),
            "score": score,
            "status": status
        })

        if score < 50:

            if self.poor_start_time is None:
                self.poor_start_time = now

        else:

            self.poor_start_time = None
            self.alert_active = False

    def get_wellbeing_alert(self):

        if self.poor_start_time is None:
            return None

        now = time.monotonic()

        if now - self.poor_start_time < self.poor_threshold_seconds:
            return None

        if self.last_alert_time is not None:

            if now - self.last_alert_time < self.alert_cooldown:
                self.alert_active = True
                return None

        self.last_alert_time = now
        self.alert_active = True

        return (
            "Take a short comfort break. "
            "Relax your shoulders and sit comfortably."
        )

    def is_poor_posture(self):

        return (
            self.poor_start_time is not None
            and self.alert_active
        )

    def get_average_score(self):

        if not self.history:
            return 0

        scores = [
            item["score"]
            for item in self.history
        ]

        return round(sum(scores) / len(scores))

    def get_latest_score(self):

        if not self.history:
            return 0

        return self.history[-1]["score"]

    def get_history(self):

        return list(self.history)

    def get_durations(self):

        return {
            "Good": round(self.good_duration),
            "Fair": round(self.fair_duration),
            "Needs Improvement": round(
                self.needs_improvement_duration
            ),
            "Poor": round(self.poor_duration)
        }

    def get_session_duration(self):

        return round(time.monotonic() - self.start_time)