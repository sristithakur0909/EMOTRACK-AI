from pathlib import Path

import mediapipe as mp


class FaceAnalyzer:

    def __init__(self, model_path):

        self.landmarker = None

        model_path = Path(model_path)

        if model_path.exists():

            base_options = mp.tasks.BaseOptions(
                model_asset_path=str(model_path)
            )

            options = mp.tasks.vision.FaceLandmarkerOptions(
                base_options=base_options,
                running_mode=mp.tasks.vision.RunningMode.VIDEO,
                num_faces=1,
                output_face_blendshapes=True
            )

            self.landmarker = (
                mp.tasks.vision.FaceLandmarker.create_from_options(
                    options
                )
            )

    def is_loaded(self):

        return self.landmarker is not None

    def detect(self, rgb_frame, timestamp):

        if self.landmarker is None:
            return None

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_frame
        )

        results = self.landmarker.detect_for_video(
            mp_image,
            timestamp
        )

        return results

    def close(self):

        if self.landmarker is not None:

            self.landmarker.close()
            self.landmarker = None