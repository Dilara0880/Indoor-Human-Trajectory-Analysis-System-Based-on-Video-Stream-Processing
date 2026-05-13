import json


class DataExporter:

    @staticmethod
    def export(
        trajectories,
        events,
        heatmap,
        clusters,
        output_path="output/result.json"
    ):

        # --- trajectories ---
        tracks_json = []

        for track_id, points in trajectories.items():

            track_data = {
                "track_id": int(track_id),

                "trajectory": [
                    {
                        "x": float(x),
                        "y": float(y),
                        "t": float(t)
                    }
                    for x, y, t in points
                ],

                "trajectory_length": len(points)
            }

            tracks_json.append(track_data)

        # --- events ---
        events_json = []

        for event in events:

            events_json.append({
                "track_id": int(event.get("track_id", -1)),
                "type": str(event.get("type", "")),
                "duration": float(
                    event.get("duration", 0)
                )
            })

        # --- clusters ---
        clusters_json = []

        for cluster_id, cluster_data in clusters.items():

            cluster_entry = {

                "cluster_id": int(
                    cluster_data.get(
                        "cluster_id",
                        cluster_id
                    )
                ),

                "representative_track": int(
                    cluster_data.get(
                        "representative_track",
                        -1
                    )
                ),

                "tracks_count": int(
                    cluster_data.get(
                        "tracks_count",
                        0
                    )
                ),

                "track_ids": [
                    int(track_id)
                    for track_id in cluster_data.get(
                        "track_ids",
                        []
                    )
                ],

                "trajectories": {}
            }

            cluster_trajectories = (
                cluster_data.get(
                    "trajectories",
                    {}
                )
            )

            for track_id, points in (
                cluster_trajectories.items()
            ):

                cluster_entry["trajectories"][
                    str(track_id)
                ] = [

                    {
                        "x": float(point["x"]),
                        "y": float(point["y"]),
                        "t": float(point["t"])
                    }

                    for point in points
                ]

            clusters_json.append(cluster_entry)

        # --- heatmap ---
        heatmap_json = (
            heatmap
            .get_normalized()
            .tolist()
        )

        # --- final result ---
        result = {

            "tracks": tracks_json,

            "events": events_json,

            "clusters": clusters_json,

            "heatmap": heatmap_json
        }

        # --- save ---
        with open(output_path, "w") as f:

            json.dump(
                result,
                f,
                indent=4
            )

        print(
            f"\n✔ Data saved to {output_path}"
        )