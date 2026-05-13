import cv2

@staticmethod
def get_color(track_id):
    return (
        int(track_id * 5) % 255,
        int(track_id * 21) % 255,
        int(track_id * 37) % 255
    )



def draw_bbox(frame, tracks):
    for track in tracks:
        x, y, w, h = track["bbox"]
        track_id = track["id"]

        color = get_color(track_id)

        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)

        cv2.putText(frame,
                    f"ID: {track_id}",
                    (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    color,
                    2)



def draw_trajectories(frame, trajectories):
    for track_id, points in trajectories.items():

        color = get_color(track_id)

        for i in range(1, len(points)):
            x1, y1, _ = points[i - 1]
            x2, y2, _ = points[i]

            cv2.line(frame, (x1, y1), (x2, y2), color, 2)