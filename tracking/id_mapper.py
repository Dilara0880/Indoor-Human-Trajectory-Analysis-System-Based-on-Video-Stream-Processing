class IDMapper:
    def __init__(self):
        self.id_map = {}
        self.next_id = 1

    def map(self, tracks):
        mapped_tracks = []

        for track in tracks:
            old_id = track["id"]

            if old_id not in self.id_map:
                self.id_map[old_id] = self.next_id
                self.next_id += 1

            new_id = self.id_map[old_id]

            mapped_tracks.append({
                "id": new_id,
                "bbox": track["bbox"]
            })

        return mapped_tracks