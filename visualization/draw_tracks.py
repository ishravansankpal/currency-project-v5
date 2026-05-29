# FILE 6: visualization/draw_tracks.py

import cv2

from configs.tracker_config import COUNTING_LINE_X

def draw_tracking(frame, detections):

h, w, _ = frame.shape

cv2.line(
    frame,
    (COUNTING_LINE_X, 0),
    (COUNTING_LINE_X, h),
    (0, 255, 255),
    2
)

for det in detections:

    x1, y1, x2, y2 = map(int, det["bbox"])

    label = f'ID {det["track_id"]} | Rs.{det["denomination"]}'

    cv2.rectangle(
        frame,
        (x1, y1),
        (x2, y2),
        (0, 255, 0),
        2
    )

    cv2.putText(
        frame,
        label,
        (x1, y1 - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 255, 0),
        2
    )

return frame
