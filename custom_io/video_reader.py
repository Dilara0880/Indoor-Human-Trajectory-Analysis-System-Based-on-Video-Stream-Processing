import cv2


class VideoReader:
    def __init__(self, path):
        self.cap = cv2.VideoCapture(path)

        if not self.cap.isOpened():
            raise Exception("Ошибка открытия видео")

    def read(self):
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            yield frame

        self.cap.release()