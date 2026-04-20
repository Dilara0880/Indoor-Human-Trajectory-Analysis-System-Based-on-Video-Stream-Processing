from sklearn.cluster import DBSCAN
import numpy as np


class TrajectoryClustering:
    def __init__(self, eps=50, min_samples=2):
        self.eps = eps
        self.min_samples = min_samples

    def cluster(self, trajectories):
        vectors = []
        track_ids = []

        for track_id, points in trajectories.items():
            if len(points) < 5:
                continue

            start = points[0]
            end = points[-1]

            vector = [start[0], start[1], end[0], end[1]]

            vectors.append(vector)
            track_ids.append(track_id)

        if len(vectors) == 0:
            return {}

        X = np.array(vectors)

        model = DBSCAN(eps=self.eps, min_samples=self.min_samples)
        labels = model.fit_predict(X)

        clusters = {}

        for i, label in enumerate(labels):
            clusters.setdefault(label, []).append(track_ids[i])

        return clusters