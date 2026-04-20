class Tracker:
    def __init__(self):
        self.next_id = 0

    def update(self, detections):
        tracks = []

        for det in detections:
            tracks.append({
                "id": self.next_id,
                "bbox": det
            })
            self.next_id += 1

        return tracks