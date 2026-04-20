class TrajectoryBuilder:
    def __init__(self, max_length=100, smooth_factor=0.8):
        self.trajectories = {}
        self.max_length = max_length
        self.smooth_factor = smooth_factor

    def _is_valid_step(self, prev, curr, max_step=80):
        dx = curr[0] - prev[0]
        dy = curr[1] - prev[1]
        dist = (dx**2 + dy**2) ** 0.5
        return dist < max_step
    

    def _smooth(self, prev, curr):
        x = int(prev[0] * self.smooth_factor + curr[0] * (1 - self.smooth_factor))
        y = int(prev[1] * self.smooth_factor + curr[1] * (1 - self.smooth_factor))
        return x, y

    def update(self, tracks, timestamp):
        for track in tracks:
            tid = track["id"]
            x, y, w, h = track["bbox"]

            cx = x + w // 2
            cy = y + h // 2

            if tid not in self.trajectories:
                self.trajectories[tid] = [(cx, cy, timestamp)]
                continue

            prev = self.trajectories[tid][-1]

            if not self._is_valid_step(prev, (cx, cy)):
                continue  

            smoothed = self._smooth(prev, (cx, cy))

            self.trajectories[tid].append((smoothed[0], smoothed[1], timestamp))

            if len(self.trajectories[tid]) > self.max_length:
                self.trajectories[tid].pop(0)

    def get_trajectories(self):
        return self.trajectories