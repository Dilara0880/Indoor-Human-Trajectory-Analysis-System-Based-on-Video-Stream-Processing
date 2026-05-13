class TrajectoryStabilizer:

    def __init__(self, alpha=0.6):

        self.alpha = alpha

    def process(self, trajectories):

        stabilized = {}

        for track_id, points in trajectories.items():

            if len(points) < 2:
                stabilized[track_id] = points
                continue

            smooth_points = [points[0]]

            prev_x, prev_y, prev_t = points[0]

            for i in range(1, len(points)):

                curr_x, curr_y, curr_t = points[i]

                smooth_x = (
                    self.alpha * curr_x
                    +
                    (1 - self.alpha) * prev_x
                )

                smooth_y = (
                    self.alpha * curr_y
                    +
                    (1 - self.alpha) * prev_y
                )

                smooth_point = (
                    int(smooth_x),
                    int(smooth_y),
                    curr_t
                )

                smooth_points.append(smooth_point)

                prev_x = smooth_x
                prev_y = smooth_y

            stabilized[track_id] = smooth_points

        return stabilized