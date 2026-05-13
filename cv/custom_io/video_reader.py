import cv2


class VideoReader:
    def __init__(self, source):
        self.source = source
        self.cap = cv2.VideoCapture(source)

        if not self.cap.isOpened():
            raise RuntimeError(
                f"Unable to open video source: {source}"
            )

        self.fps = self.cap.get(cv2.CAP_PROP_FPS)

        # Fallback for streams without FPS metadata
        if self.fps <= 0:
            self.fps = 30.0

        self.width = int(
            self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        )

        self.height = int(
            self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        )

        self.frame_count = int(
            self.cap.get(cv2.CAP_PROP_FRAME_COUNT)
        )

    def read(self):
        frame_index = 0

        try:
            while True:
                ret, frame = self.cap.read()

                # End of stream or read failure
                if not ret:
                    break

                # Skip corrupted frames
                if frame is None:
                    frame_index += 1
                    continue

                timestamp = frame_index / self.fps

                yield {
                    "frame_id": frame_index,
                    "timestamp": timestamp,
                    "frame": frame
                }

                frame_index += 1

        except cv2.error as e:
            raise RuntimeError(
                f"OpenCV video processing error: {e}"
            )

        finally:
            self.release()

    def release(self):
        if self.cap is not None:
            self.cap.release()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.release()