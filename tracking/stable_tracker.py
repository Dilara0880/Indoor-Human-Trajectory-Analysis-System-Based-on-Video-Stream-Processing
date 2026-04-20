import math


class StableTracker:
    def __init__(self, max_distance=80):
        self.tracks = {}  # track_id → last position
        self.max_distance = max_distance

    def _distance(self, p1, p2):
        return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)

    def update(self, raw_tracks):

        stable_tracks = []

        for track in raw_tracks:
            track_id = track["id"]
            x, y, w, h = track["bbox"]

            cx = x + w // 2
            cy = y + h // 2

            if track_id not in self.tracks:
                self.tracks[track_id] = (cx, cy)
                stable_tracks.append(track)
                continue

            prev = self.tracks[track_id]
            dist = self._distance(prev, (cx, cy))

            if dist < self.max_distance:
                self.tracks[track_id] = (cx, cy)
                stable_tracks.append(track)
            else:
                continue

        return stable_tracks