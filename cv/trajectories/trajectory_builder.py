class TrajectoryBuilder:

    def __init__(self):

        self.trajectories = {}

    def update(self, tracks, timestamp):

        for track in tracks:

            track_id = track["id"]

            x, y, w, h = track["bbox"]

            cx = x + w // 2
            cy = y + h // 2

            point = (
                int(cx),
                int(cy),
                float(timestamp)
            )

            if track_id not in self.trajectories:
                self.trajectories[track_id] = []

            self.trajectories[track_id].append(point)

    def get_trajectories(self):

        return self.trajectories