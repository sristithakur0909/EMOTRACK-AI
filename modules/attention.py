class AttentionEstimator:

    def detect_attention(self, head_direction):

        if head_direction == "Head Facing Forward":

            return "Facing Screen"

        elif head_direction == "Head Turned Left":

            return "Looking Left"

        elif head_direction == "Head Turned Right":

            return "Looking Right"

        elif head_direction == "Looking Down":

            return "Looking Down"

        elif head_direction == "Looking Up":

            return "Looking Up"

        elif head_direction == "Head Tilted":

            return "Head Tilted"

        elif head_direction == "No Face":

            return "Face Not Detected"

        else:

            return "Attention Unavailable"