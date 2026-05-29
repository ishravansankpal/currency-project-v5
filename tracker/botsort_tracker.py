# tracker/botsort_tracker.py

from ultralytics import YOLO


class BotSortTracker:

    def __init__(self, model_path):

        self.model = YOLO(model_path)

    def track(self, frame):

        results = self.model.track(
            frame,
            persist=True,
            tracker="botsort.yaml",
            conf=0.40,
            iou=0.5,
            verbose=False
        )

        detections = []

        for result in results:

            if result.boxes is None:
                continue

            if result.boxes.id is None:
                continue

            for box in result.boxes:

                track_id = int(box.id[0])

                class_id = int(box.cls[0])

                label = self.model.names[class_id]

                conf = float(box.conf[0])

                x1, y1, x2, y2 = box.xyxy[0].tolist()

                cx = int((x1 + x2) / 2)
                cy = int((y1 + y2) / 2)

                detections.append({
                    "track_id": track_id,
                    "label": label,
                    "confidence": conf,
                    "bbox": [x1, y1, x2, y2],
                    "center": (cx, cy)
                })

        return detections
