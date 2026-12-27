class ExpressionEstimator:

    def detect_expression(self, blendshapes):

        scores = {
            category.category_name: category.score
            for category in blendshapes
        }

        smile_left = scores.get(
            "mouthSmileLeft", 0
        )

        smile_right = scores.get(
            "mouthSmileRight", 0
        )

        jaw_open = scores.get(
            "jawOpen", 0
        )

        blink_left = scores.get(
            "eyeBlinkLeft", 0
        )

        blink_right = scores.get(
            "eyeBlinkRight", 0
        )

        eye_wide_left = scores.get(
            "eyeWideLeft", 0
        )

        eye_wide_right = scores.get(
            "eyeWideRight", 0
        )

        # Calculate average scores

        smile_score = (
            smile_left + smile_right
        ) / 2

        blink_score = (
            blink_left + blink_right
        ) / 2

        eye_wide_score = (
            eye_wide_left + eye_wide_right
        ) / 2

        # Classify facial expression

        if blink_score > 0.60:

            expression = "Eyes Closed"

        elif smile_score > 0.45:

            expression = "Smiling"

        elif jaw_open > 0.55 and eye_wide_score > 0.35:

            expression = "Surprised-like"

        elif jaw_open > 0.45:

            expression = "Mouth Open"

        else:

            expression = "Neutral"

        return expression