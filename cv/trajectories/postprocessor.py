import math


class TrajectoryPostprocessor:
    """
    Trajectory postprocessing module.

    Implements:
    1. Trajectory smoothing
    2. Abnormal jump suppression
    3. Spatial-temporal trajectory fragment merging
    """

    def __init__(
        self,
        smoothing_alpha=0.8,
        max_jump_distance=100,
        max_merge_distance=200,
        max_time_gap=1.0,
        min_direction_similarity=0.8,
        min_trajectory_length=5
    ):

        # exponential moving average coefficient
        self.smoothing_alpha = smoothing_alpha

        # maximum allowed displacement
        self.max_jump_distance = max_jump_distance

        # maximum spatial distance for merging
        self.max_merge_distance = max_merge_distance

        # maximum temporal gap for merging
        self.max_time_gap = max_time_gap

        # minimum cosine similarity
        self.min_direction_similarity = (
            min_direction_similarity
        )

        # minimum trajectory length
        self.min_trajectory_length = (
            min_trajectory_length
        )

    # =====================================================
    # MAIN PIPELINE
    # =====================================================

    def process(self, trajectories):

        trajectories = self._smooth_trajectories(
            trajectories
        )

        trajectories = self._filter_abnormal_jumps(
            trajectories
        )

        trajectories = self._merge_fragments(
            trajectories
        )

        return trajectories

    # =====================================================
    # 1. TRAJECTORY SMOOTHING
    # =====================================================

    def _smooth_trajectories(
        self,
        trajectories
    ):

        smoothed = {}

        for track_id, points in trajectories.items():

            if len(points) < 2:

                smoothed[track_id] = points
                continue

            smooth_points = [points[0]]

            prev_x, prev_y, prev_t = points[0]

            for i in range(1, len(points)):

                curr_x, curr_y, curr_t = points[i]

                smooth_x = self.smoothing_alpha * curr_x + (1 - self.smoothing_alpha) * prev_x
                smooth_y = self.smoothing_alpha * curr_y + (1 - self.smoothing_alpha) * prev_y
                
                smooth_point = (int(smooth_x), int(smooth_y), curr_t)

                smooth_points.append(smooth_point)

                prev_x = smooth_x
                prev_y = smooth_y

            smoothed[track_id] = smooth_points

        return smoothed

    # =====================================================
    # 2. ABNORMAL JUMP SUPPRESSION
    # =====================================================

    def _filter_abnormal_jumps(
        self,
        trajectories
    ):

        filtered = {}

        for track_id, points in trajectories.items():

            if len(points) < 2:

                filtered[track_id] = points
                continue

            stable_points = [points[0]]

            for i in range(1, len(points)):

                prev_x, prev_y, prev_t = (
                    stable_points[-1]
                )

                curr_x, curr_y, curr_t = (
                    points[i]
                )

                distance = self._distance(
                    (prev_x, prev_y),
                    (curr_x, curr_y)
                )

                # suppress abnormal displacement
                if distance > self.max_jump_distance:

                    stable_points.append(
                        (
                            prev_x,
                            prev_y,
                            curr_t
                        )
                    )

                else:

                    stable_points.append(
                        (
                            curr_x,
                            curr_y,
                            curr_t
                        )
                    )

            filtered[track_id] = stable_points

        return filtered

    # =====================================================
    # 3. TRAJECTORY FRAGMENT MERGING
    # =====================================================

    def _merge_fragments(
        self,
        trajectories
    ):

        if len(trajectories) <= 1:
            return trajectories

        merged = {}

        used_tracks = set()

        track_ids = list(
            trajectories.keys()
        )

        for i in range(len(track_ids)):

            track_id_1 = track_ids[i]

            if track_id_1 in used_tracks:
                continue

            traj_1 = trajectories[track_id_1]

            # ignore short noisy fragments
            if (
                len(traj_1)
                <
                self.min_trajectory_length
            ):

                merged[track_id_1] = traj_1
                continue

            merged_trajectory = traj_1.copy()

            end_x, end_y, end_t = traj_1[-1]

            direction_1 = (
                self._direction_vector(
                    traj_1
                )
            )

            for j in range(i + 1, len(track_ids)):

                track_id_2 = track_ids[j]

                if track_id_2 in used_tracks:
                    continue

                traj_2 = trajectories[track_id_2]

                if (
                    len(traj_2)
                    <
                    self.min_trajectory_length
                ):
                    continue

                start_x, start_y, start_t = (
                    traj_2[0]
                )

                spatial_distance = (
                    self._distance(
                        (end_x, end_y),
                        (start_x, start_y)
                    )
                )

                temporal_gap = (
                    start_t - end_t
                )

                direction_2 = (
                    self._direction_vector(
                        traj_2
                    )
                )

                direction_similarity = (
                    self._cosine_similarity(
                        direction_1,
                        direction_2
                    )
                )

                merge_condition = (

                    spatial_distance
                    <
                    self.max_merge_distance

                    and

                    0 < temporal_gap
                    <
                    self.max_time_gap

                    and

                    direction_similarity
                    >
                    self.min_direction_similarity
                )

                if merge_condition:

                    merged_trajectory.extend(
                        traj_2
                    )

                    used_tracks.add(
                        track_id_2
                    )

            merged[track_id_1] = (
                merged_trajectory
            )

        return merged

    # =====================================================
    # HELPERS
    # =====================================================

    def _distance(self, p1, p2):

        return math.sqrt(
            (p1[0] - p2[0]) ** 2
            +
            (p1[1] - p2[1]) ** 2
        )

    def _direction_vector(
        self,
        trajectory
    ):

        if len(trajectory) < 3:

            return (0, 0)

        x1, y1, _ = trajectory[0]

        x2, y2, _ = trajectory[-1]

        return (
            x2 - x1,
            y2 - y1
        )

    def _cosine_similarity(
        self,
        v1,
        v2
    ):

        dot_product = (
            v1[0] * v2[0]
            +
            v1[1] * v2[1]
        )

        norm1 = math.sqrt(
            v1[0] ** 2
            +
            v1[1] ** 2
        )

        norm2 = math.sqrt(
            v2[0] ** 2
            +
            v2[1] ** 2
        )

        if norm1 == 0 or norm2 == 0:
            return 0

        return (
            dot_product
            /
            (norm1 * norm2)
        )