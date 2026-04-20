from ultralytics import YOLO


class DetectorTracker:
    def __init__(self, model_path="models/yolo11n.pt", conf=0.5):
        self.model = YOLO(model_path)
        self.conf = conf

    def detect_and_track(self, frame):
        """
        Возвращает список объектов:
        {
            id: int,
            bbox: (x, y, w, h)
        }
        """

        results = self.model.track(
            frame,
            conf=self.conf,
            persist=True,  
            verbose=False
        )

        tracks = []

        for result in results:
            boxes = result.boxes

            if boxes is None:
                continue

            for box in boxes:
                cls = int(box.cls[0])

                if cls != 0:
                    continue

                track_id = int(box.id[0]) if box.id is not None else -1

                x1, y1, x2, y2 = map(int, box.xyxy[0])

                w = x2 - x1
                h = y2 - y1

                tracks.append({
                    "id": track_id,
                    "bbox": (x1, y1, w, h)
                })

        return tracks