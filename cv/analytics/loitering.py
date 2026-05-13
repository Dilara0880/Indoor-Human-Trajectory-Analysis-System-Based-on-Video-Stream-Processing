import cv2


class LoiteringDetector:

    def __init__(
        self,
        time_threshold=20,
        area_threshold=12000,
        window_size=10,
        displacement_threshold=80
    ):

        self.time_threshold = time_threshold
        self.area_threshold = area_threshold
        self.window_size = window_size
        self.displacement_threshold = displacement_threshold

    
    def draw_final_loitering(self, frame, trajectories, events):

        for event in events:

            track_id = event["track_id"]

            if track_id not in trajectories:
                continue

            points = trajectories[track_id]

            if len(points) < 2:
                continue

            # trajectory
            for i in range(1, len(points)):

                x1, y1, _ = points[i - 1]
                x2, y2, _ = points[i]

                x1 = int(x1)
                y1 = int(y1)

                x2 = int(x2)
                y2 = int(y2)

                cv2.line(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    (0, 0, 255),
                    3
                )

            # center zone
            center_x, center_y = event["center"]

            radius = int(max(event["width"], event["height"]) / 2)

            cv2.circle(
                frame,
                (center_x, center_y),
                max(radius, 40),
                (0, 0, 255),
                3
            )

            # label
            cv2.putText(
                frame,
                f"LOITERING {event['duration']:.1f}s",
                (center_x - 60, center_y - 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 255),
                2
            )


    def update(self, trajectories):

        events = []

        for track_id, points in trajectories.items():

            # минимум точек
            if len(points) < 5:
                continue

            current_time = points[-1][2]

            # --- sliding window ---
            window_points = [
                p for p in points
                if current_time - p[2] <= self.window_size
            ]

            if len(window_points) < 5:
                continue

            start = window_points[0]
            end = window_points[-1]

            duration = end[2] - start[2]

            # --- minimum duration ---
            if duration < self.time_threshold:
                continue

            xs = [p[0] for p in window_points]
            ys = [p[1] for p in window_points]

            # --- movement area ---
            width = max(xs) - min(xs)
            height = max(ys) - min(ys)

            movement_area = width * height
            start_x, start_y, _ = window_points[0]
            end_x, end_y, _ = window_points[-1]

            dx = end_x - start_x
            dy = end_y - start_y

            displacement = (dx**2 + dy**2) ** 0.5

            # --- loitering condition ---
            is_loitering = (
                movement_area < self.area_threshold
                and displacement < self.displacement_threshold
            )

            if is_loitering:

                center_x = int(sum(xs) / len(xs))
                center_y = int(sum(ys) / len(ys))

                events.append({
                    "track_id": track_id,
                    "type": "loitering",
                    "active": True,
                    "duration": round(duration, 2),
                    "movement_area": round(movement_area, 2),
                    "center": (center_x, center_y),
                    "width": round(width, 2),
                    "height": round(height, 2)
                })

        return events