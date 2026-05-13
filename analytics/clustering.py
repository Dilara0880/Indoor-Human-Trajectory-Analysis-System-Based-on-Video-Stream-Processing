from sklearn.cluster import DBSCAN
import numpy as np
import cv2


class TrajectoryClustering:

    def __init__(
        self,
        eps=1.2,
        min_samples=2,
        min_route_size=3
    ):

        self.eps = eps
        self.min_samples = min_samples
        self.min_route_size = min_route_size


    def build_feature_vector(self, points):

        start_x, start_y, _ = points[0]
        end_x, end_y, _ = points[-1]
        dx = end_x - start_x
        dy = end_y - start_y

        norm = (dx ** 2 + dy ** 2) ** 0.5

        if norm > 0:
            dx /= norm
            dy /= norm

        vector = [
            start_x,
            start_y,
            end_x,
            end_y,
            dx,
            dy
        ]

        return vector

    def cluster(self, trajectories):

        vectors = []
        track_ids = []

        for track_id, points in trajectories.items():

            if len(points) < 5:
                continue

            vector = self.build_feature_vector(
                points
            )
            vectors.append(vector)
            track_ids.append(track_id)

        if len(vectors) == 0:
            return {}

        X = np.array(vectors)
        X_mean = X.mean(axis=0)
        X_std = X.std(axis=0) + 1e-6
        X = (X - X_mean) / X_std

        model = DBSCAN(
            eps=self.eps,
            min_samples=self.min_samples
        )

        labels = model.fit_predict(X)
        clusters = {}

        for i, label in enumerate(labels):

            label = int(label)

            clusters.setdefault(
                label,
                []
            ).append(track_ids[i])

        return clusters

    def get_representative_trajectory(
        self,
        trajectories,
        track_ids
    ):

        vectors = []
        valid_track_ids = []

        for track_id in track_ids:

            if track_id not in trajectories:
                continue

            points = trajectories[track_id]

            if len(points) < 5:
                continue

            vector = self.build_feature_vector(
                points
            )

            vectors.append(vector)

            valid_track_ids.append(track_id)

        if len(vectors) == 0:
            return None

        X = np.array(vectors)
        center = np.mean(X, axis=0)
        min_distance = float("inf")

        representative_track_id = None

        for i, vector in enumerate(X):

            distance = np.linalg.norm(
                vector - center
            )

            if distance < min_distance:

                min_distance = distance

                representative_track_id = (
                    valid_track_ids[i]
                )

        return representative_track_id

    def draw_clusters(
        self,
        frame,
        trajectories,
        clusters
    ):
        cluster_colors = {}

        for label in clusters.keys():

            cluster_colors[label] = (
                int(label * 73) % 255,
                int(label * 37) % 255,
                int(label * 17) % 255
            )

        for label, track_ids in clusters.items():

            if label == -1:
                continue
            if len(track_ids) < self.min_route_size:
                continue

            representative_track = (
                self.get_representative_trajectory(
                    trajectories,
                    track_ids
                )
            )

            if representative_track is None:
                continue

            points = trajectories[
                representative_track
            ]

            color = cluster_colors[label]
            thickness = min(
                8,
                max(3, len(track_ids))
            )

            for i in range(1, len(points)):

                x1, y1, _ = points[i - 1]
                x2, y2, _ = points[i]

                cv2.line(
                    frame,
                    (int(x1), int(y1)),
                    (int(x2), int(y2)),
                    color,
                    thickness
                )

            start_x, start_y, _ = points[0]
            cv2.circle(
                frame,
                (int(start_x), int(start_y)),
                10,
                (0, 255, 0),
                -1
            )

            end_x, end_y, _ = points[-1]

            cv2.circle(
                frame,
                (int(end_x), int(end_y)),
                10,
                (0, 0, 255),
                -1
            )

            if len(points) > 10:

                arrow_start = points[-10]

                arrow_end = points[-1]

                cv2.arrowedLine(
                    frame,
                    (
                        int(arrow_start[0]),
                        int(arrow_start[1])
                    ),
                    (
                        int(arrow_end[0]),
                        int(arrow_end[1])
                    ),
                    color,
                    thickness,
                    tipLength=0.3
                )

            label_text = (
                f"Route {label} "
                f"(n={len(track_ids)})"
            )

            cv2.putText(
                frame,
                label_text,
                (
                    int(end_x) + 10,
                    int(end_y)
                ),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                color,
                2
            )

        return frame


    def cluster_statistics(
        self,
        clusters,
        trajectories
    ):

        cluster_data = {}

        for label, track_ids in clusters.items():

            if label == -1:
                continue

            if len(track_ids) < self.min_route_size:
                continue

            representative_track = (
                self.get_representative_trajectory(
                    trajectories,
                    track_ids
                )
            )

            if representative_track is None:
                continue

            cluster_trajectories = {}

            for track_id in track_ids:

                if track_id not in trajectories:
                    continue

                cluster_trajectories[track_id] = [
                    {
                        "x": float(x),
                        "y": float(y),
                        "t": float(t)
                    }
                    for x, y, t in trajectories[track_id]
                ]

            cluster_data[int(label)] = {

                "cluster_id": int(label),

                "representative_track": int(
                    representative_track
                ),

                "tracks_count": len(track_ids),

                "track_ids": [
                    int(tid)
                    for tid in track_ids
                ],

                "trajectories": cluster_trajectories
            }

        return cluster_data