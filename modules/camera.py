import cv2


class Camera:

    def __init__(self, camera_index=0):

        self.camera = cv2.VideoCapture(camera_index)

    def is_opened(self):

        return self.camera.isOpened()

    def read_frame(self):

        if not self.camera.isOpened():
            return False, None

        success, frame = self.camera.read()

        return success, frame

    def release(self):

        if self.camera.isOpened():
            self.camera.release()