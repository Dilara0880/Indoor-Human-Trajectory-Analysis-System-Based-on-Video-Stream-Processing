class LoiteringDetector:
    def __init__(self, time_threshold=3, distance_threshold=120):
        self.time_threshold = time_threshold
        self.distance_threshold = distance_threshold

        self.triggered_ids = set()  

    def update(self, trajectories):
        events = []

        for track_id, points in trajectories.items():

            if track_id in self.triggered_ids:
                continue

            if len(points) < 2:
                continue

            start = points[0]
            end = points[-1]

            duration = end[2] - start[2]

            dx = end[0] - start[0]
            dy = end[1] - start[1]
            dist = (dx**2 + dy**2) ** 0.5

            if duration > self.time_threshold and dist < self.distance_threshold:

                self.triggered_ids.add(track_id)

                events.append({
                    "track_id": track_id,
                    "type": "loitering",
                    "duration": round(duration, 2)
                })

        return events