import json


class DataExporter:

    @staticmethod
    def export(trajectories, events, heatmap, clusters, output_path="output/result.json"):

        tracks_json = []

        for track_id, points in trajectories.items():
            track_data = {
                "track_id": track_id,
                "trajectory": [
                    {
                        "x": int(p[0]),
                        "y": int(p[1]),
                        "t": float(p[2])
                    }
                    for p in points
                ]
            }
            tracks_json.append(track_data)

        events_json = []

        for event in events:
            events_json.append({
                "track_id": event.get("track_id"),
                "type": event.get("type"),
                "duration": event.get("duration")
            })

        clusters_json = []
        for cluster in clusters:
            clusters_json.append({
                "cluster_id": cluster,
                "route_ids": clusters[cluster]
            })

        heatmap_json = heatmap.get_normalized().tolist()

        result = {
            "tracks": tracks_json,
            "events": events_json,
            "clusters": clusters_json,
            "heatmap": heatmap_json
        }

        with open(output_path, "w") as f:
            json.dump(result, f, indent=4)

        print(f"\n✔ Data saved to {output_path}")