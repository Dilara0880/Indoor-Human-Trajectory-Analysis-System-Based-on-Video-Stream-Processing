import math
import time


class ReIDTracker:
    def __init__(self, max_distance=100, max_time_gap=2):

        self.active_tracks = {}   # track_id → (x, y, timestamp)
        self.id_map = {}          # new_id → old_id

        self.max_distance = max_distance
        self.max_time_gap = max_time_gap

    def _distance(self, p1, p2):
        return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)

    def update(self, tracks, timestamp):
        updated_tracks = []

        for track in tracks:
            tid = track["id"]
            x, y, w, h = track["bbox"]

            cx = x + w // 2
            cy = y + h // 2

            if tid in self.id_map:
                tid = self.id_map[tid]

            best_match = None
            best_dist = float("inf")

            for old_id, (px, py, pt) in self.active_tracks.items():

                if timestamp - pt > self.max_time_gap:
                    continue

                dist = self._distance((cx, cy), (px, py))

                if dist < self.max_distance and dist < best_dist:
                    best_match = old_id
                    best_dist = dist

            if best_match is not None:
                self.id_map[track["id"]] = best_match
                tid = best_match

            self.active_tracks[tid] = (cx, cy, timestamp)

            updated_tracks.append({
                "id": tid,
                "bbox": (x, y, w, h)
            })

        return updated_tracks


    # def update(self, tracks, timestamp):
    #     updated_tracks = []

    #     for track in tracks:
    #         original_id = track["id"]
    #         x, y, w, h = track["bbox"]

    #         cx = x + w // 2
    #         cy = y + h // 2

    #         best_match = None
    #         best_dist = float("inf")

    #         for old_id, (px, py, pt) in self.active_tracks.items():

    #             time_gap = timestamp - pt

    #             # 🔥 ужесточаем условия
    #             if time_gap > self.max_time_gap:
    #                 continue

    #             dist = self._distance((cx, cy), (px, py))

    #             # 🔥 добавляем более строгий фильтр
    #             if dist < self.max_distance and dist < best_dist and dist > 10:
    #                 best_match = old_id
    #                 best_dist = dist

    #         if best_match is not None:
    #             tid = best_match
    #         else:
    #             tid = original_id  # 🔥 не объединяем

    #         self.active_tracks[tid] = (cx, cy, timestamp)

    #         updated_tracks.append({
    #             "id": tid,
    #             "bbox": (x, y, w, h)
    #         })

    #     return updated_tracks