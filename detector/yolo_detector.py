from ultralytics import YOLO


class YOLODetector:

    def __init__(self, model_path):

        self.model = YOLO(model_path)

    def detect(self, frame):

        results = self.model.track(

            frame,

            persist=True,

            tracker="botsort.yaml",

            verbose=False

        )

        detections = []

        if len(results) == 0:
            return detections

        result = results[0]

        if result.boxes is None:
            return detections

        boxes = result.boxes

        for box in boxes:

            # -----------------------------------
            # TRACK ID
            # -----------------------------------

            if box.id is None:
                continue

            track_id = int(box.id[0])

            # -----------------------------------
            # CLASS
            # -----------------------------------

            cls_id = int(box.cls[0])

            label = result.names[cls_id]

            # -----------------------------------
            # CONFIDENCE
            # -----------------------------------

            conf = float(box.conf[0])

            # -----------------------------------
            # BOUNDING BOX
            # -----------------------------------

            x1, y1, x2, y2 = box.xyxy[0]

            x1 = int(x1)
            y1 = int(y1)
            x2 = int(x2)
            y2 = int(y2)

            # -----------------------------------
            # CENTER
            # -----------------------------------

            center_x = int((x1 + x2) / 2)
            center_y = int((y1 + y2) / 2)

            detections.append({

                "track_id": track_id,

                "label": label,

                "confidence": conf,

                "bbox": [x1, y1, x2, y2],

                "center": [center_x, center_y]

            })

        return detections


# ====================================================
# LOAD MODEL
# ====================================================

def load_model(model_path):

    return YOLODetector(model_path)