import cv2

class Preprocessor:
    def __init__(self, target_size=(640, 480)):
        self.target_size = target_size

    def process(self, frame):

        # --- resize ---
        frame_resized = cv2.resize(frame, self.target_size)

        # --- BGR -> RGB ---
        frame_rgb = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)

        # normalisation
        frame_norm = frame_rgb / 255.0
        return frame_norm
    

    