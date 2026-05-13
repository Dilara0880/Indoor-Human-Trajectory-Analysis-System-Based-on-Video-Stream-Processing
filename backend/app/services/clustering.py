from copy import deepcopy


def normalize_point(point: dict) -> dict | None:
    try:
        x = float(point['x'])
        y = float(point['y'])
    except (KeyError, TypeError, ValueError):
        return None

    return {
        **point,
        'x': x,
        'y': y,
    }


def normalize_trajectory(track: dict) -> list[dict]:
    trajectory = track.get('trajectory', [])

    if not isinstance(trajectory, list):
        return []

    return [point for point in (normalize_point(point) for point in trajectory) if point]


def get_track_features(track: dict) -> tuple[float, float, float, float] | None:
    trajectory = normalize_trajectory(track)

    if not trajectory:
        return None

    first_point = trajectory[0]
    last_point = trajectory[-1]

    return (
        first_point['x'],
        first_point['y'],
        last_point['x'],
        last_point['y'],
    )


def get_squared_distance(first: tuple[float, ...], second: tuple[float, ...]) -> float:
    return sum((first[index] - second[index]) ** 2 for index in range(len(first)))


def get_centroid(points: list[tuple[float, ...]]) -> tuple[float, ...]:
    dimensions = len(points[0])

    return tuple(
        sum(point[index] for point in points) / len(points)
        for index in range(dimensions)
    )


def choose_representative_track(
    cluster_items: list[tuple[dict, tuple[float, float, float, float]]],
    centroid: tuple[float, float, float, float],
) -> dict:
    return min(
        cluster_items,
        key=lambda item: get_squared_distance(item[1], centroid),
    )[0]


def compute_route_clusters(tracks: list[dict]) -> list[dict]:
    feature_items = [
        (track, features)
        for track in tracks
        if (features := get_track_features(track)) is not None
    ]

    if not feature_items:
        return []

    clusters_count = min(3, len(feature_items))
    centroids = [features for _, features in feature_items[:clusters_count]]
    assignments = [0 for _ in feature_items]

    for _ in range(20):
        next_assignments = [
            min(
                range(clusters_count),
                key=lambda cluster_index: get_squared_distance(features, centroids[cluster_index]),
            )
            for _, features in feature_items
        ]

        next_centroids = []

        for cluster_index in range(clusters_count):
            cluster_points = [
                features
                for assignment, (_, features) in zip(next_assignments, feature_items)
                if assignment == cluster_index
            ]
            next_centroids.append(
                get_centroid(cluster_points) if cluster_points else centroids[cluster_index]
            )

        if next_assignments == assignments and next_centroids == centroids:
            break

        assignments = next_assignments
        centroids = next_centroids

    clusters = []

    for cluster_index in range(clusters_count):
        cluster_items = [
            item
            for assignment, item in zip(assignments, feature_items)
            if assignment == cluster_index
        ]

        if not cluster_items:
            continue

        representative_track = choose_representative_track(cluster_items, centroids[cluster_index])
        track_ids = [item[0].get('track_id') for item in cluster_items]

        clusters.append({
            'cluster_id': cluster_index,
            'track_ids': track_ids,
            'tracks_count': len(track_ids),
            'representative_trajectory': representative_track.get('trajectory', []),
        })

    return clusters


def has_supported_clusters(data: dict) -> bool:
    clusters = data.get('clusters')

    if not isinstance(clusters, list) or not clusters:
        return False

    return all(
        isinstance(cluster, dict)
        and 'cluster_id' in cluster
        and isinstance(cluster.get('track_ids'), list)
        and 'tracks_count' in cluster
        for cluster in clusters
    )


def ensure_clusters(data: dict) -> dict:
    prepared_data = deepcopy(data)

    if has_supported_clusters(prepared_data):
        return prepared_data

    prepared_data['clusters'] = compute_route_clusters(prepared_data.get('tracks', []))

    return prepared_data
