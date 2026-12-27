# EMOTRACK AI

Real-time desktop prototype for webcam-based facial-expression indicators, head orientation, upper-body posture estimation and session analytics.

## Quick start

```powershell
py -3.10 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

See [BACKEND_GUIDE.md](BACKEND_GUIDE.md) for the architecture, calibration, reminders and run instructions.

The application uses a local webcam and MediaPipe task models in `models/`. Posture estimation adapts to the visible upper body and does not require hips or arms for its main score. The outputs are wellbeing estimates, not medical diagnoses.
