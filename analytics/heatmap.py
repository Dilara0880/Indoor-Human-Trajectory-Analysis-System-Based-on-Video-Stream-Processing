import numpy as np
import cv2


class Heatmap:
    def __init__(self, width, height, grid_size=20):
        self.grid_size = grid_size

        self.cell_w = width // grid_size
        self.cell_h = height // grid_size

        self.map = np.zeros((grid_size, grid_size), dtype=np.float32)

    def update(self, tracks):
        for track in tracks:
            x, y, w, h = track["bbox"]

            cx = x + w // 2
            cy = y + h // 2

            gx = min(cx // self.cell_w, self.grid_size - 1)
            gy = min(cy // self.cell_h, self.grid_size - 1)

            self.map[int(gy), int(gx)] += 1

    def get_normalized(self):
        if self.map.max() == 0:
            return self.map
        return self.map / self.map.max()

    def draw(self, frame):
        heatmap = self.get_normalized()
        heatmap = (heatmap * 255).astype(np.uint8)

        heatmap = cv2.resize(heatmap, (frame.shape[1], frame.shape[0]))
        heatmap = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)

        overlay = cv2.addWeighted(frame, 0.7, heatmap, 0.3, 0)
        return overlay