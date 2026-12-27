import cv2
import numpy as np


class HeadPoseEstimator:

    def detect_head_pose(self, face_landmarks, frame_shape):

        landmark_indices = [
            1, 152, 33, 263, 61, 291
        ]

        height, width = frame_shape[:2]

        # Extract 2D facial coordinates

        image_points = []

        for index in landmark_indices:

            landmark = face_landmarks[index]

            x = landmark.x * width
            y = landmark.y * height

            image_points.append([x, y])

        image_points = np.array(
            image_points,
            dtype="double"
        )

        # Approximate 3D face model

        model_points = np.array([
            (0.0, 0.0, 0.0),
            (0.0, -330.0, -65.0),
            (-225.0, 170.0, -135.0),
            (225.0, 170.0, -135.0),
            (-150.0, -150.0, -125.0),
            (150.0, -150.0, -125.0)
        ], dtype="double")

        # Camera matrix

        focal_length = width

        center = (
            width / 2,
            height / 2
        )

        camera_matrix = np.array([
            [focal_length, 0, center[0]],
            [0, focal_length, center[1]],
            [0, 0, 1]
        ], dtype="double")

        distortion_coefficients = np.zeros(
            (4, 1),
            dtype="double"
        )

        # Estimate head rotation

        success, rotation_vector, translation_vector = (
            cv2.solvePnP(
                model_points,
                image_points,
                camera_matrix,
                distortion_coefficients,
                flags=cv2.SOLVEPNP_ITERATIVE
            )
        )

        if not success:

            return "Head Pose Unavailable"

        # Convert rotation vector into matrix

        rotation_matrix, _ = cv2.Rodrigues(
            rotation_vector
        )

        # Extract Euler angles

        angles = cv2.RQDecomp3x3(
            rotation_matrix
        )[0]

        pitch = angles[0]
        yaw = angles[1]
        roll = angles[2]

        # Classify head direction

        if yaw > 15:

            head_direction = "Head Turned Right"

        elif yaw < -15:

            head_direction = "Head Turned Left"

        elif roll > 15 or roll < -15:

            head_direction = "Head Tilted"

        elif pitch > 15:

            head_direction = "Looking Down"

        elif pitch < -15:

            head_direction = "Looking Up"

        else:

            head_direction = "Head Facing Forward"

        return head_direction