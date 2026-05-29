import os
import sys
import cv2

# =========================================================
# ROOT PATH
# =========================================================

ROOT_DIR = os.path.dirname(
    os.path.dirname(__file__)
)

sys.path.append(ROOT_DIR)

from detector.yolo_detector import load_model
from transaction.transaction_manager import TransactionManager

# =========================================================
# LOAD MODEL
# =========================================================

print("Loading YOLO + BotSort...")

MODEL_PATH = os.path.join(
    ROOT_DIR,
    "best_v5.pt"
)

detector = load_model(MODEL_PATH)

print("System Loaded.")

# =========================================================
# VIDEO FOLDER
# =========================================================

VIDEOS_DIR = os.path.join(
    ROOT_DIR,
    "videos"
)

OUTPUT_DIR = os.path.join(
    ROOT_DIR,
    "output",
    "annotated_videos"
)

os.makedirs(
    OUTPUT_DIR,
    exist_ok=True
)

video_files = sorted([
    f for f in os.listdir(VIDEOS_DIR)
    if f.endswith(".mp4")
])

print(f"\nFound {len(video_files)} videos.")

# =========================================================
# PROCESS VIDEOS
# =========================================================

for video_name in video_files:

    print("\n" + "=" * 60)
    print(f"VIDEO : {video_name}")
    print("=" * 60)

    video_path = os.path.join(
        VIDEOS_DIR,
        video_name
    )

    cap = cv2.VideoCapture(video_path)

    fps = int(
        cap.get(cv2.CAP_PROP_FPS)
    )

    width = int(
        cap.get(cv2.CAP_PROP_FRAME_WIDTH)
    )

    height = int(
        cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
    )

    total_frames = int(
        cap.get(cv2.CAP_PROP_FRAME_COUNT)
    )

    duration = round(
        total_frames / fps,
        1
    )

    print(f"FPS      : {fps}")
    print(f"Frames   : {total_frames}")
    print(f"Duration : {duration}s")

    # =====================================================
    # OUTPUT VIDEO
    # =====================================================

    output_video = os.path.join(
        OUTPUT_DIR,
        video_name.replace(
            ".mp4",
            "_result.mp4"
        )
    )

    writer = cv2.VideoWriter(
        output_video,
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (width, height)
    )

    # =====================================================
    # TRANSACTION MANAGER
    # =====================================================

    manager = TransactionManager()

    # =====================================================
    # FRAME LOOP
    # =====================================================

    while True:

        ret, frame = cap.read()

        if not ret:
            break

        detections = detector.detect(frame)

        frame_width = frame.shape[1]

        manager.update(
            detections,
            frame_width
        )

        # =================================================
        # CENTER LINE
        # =================================================

        center_x = width // 2

        cv2.line(
            frame,
            (center_x, 0),
            (center_x, height),
            (0, 255, 255),
            2
        )

        cv2.putText(
            frame,
            "CASHIER",
            (40, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 255),
            2
        )

        cv2.putText(
            frame,
            "CUSTOMER",
            (center_x + 20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 255),
            2
        )

        # =================================================
        # DRAW DETECTIONS
        # =================================================

        for det in detections:

            if "bbox" not in det:
                continue

            x1, y1, x2, y2 = det["bbox"]

            track_id = det.get(
                "track_id",
                "?"
            )

            label = det.get(
                "label",
                "?"
            )

            cv2.rectangle(
                frame,
                (int(x1), int(y1)),
                (int(x2), int(y2)),
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"ID:{track_id}",
                (
                    int(x1),
                    int(y1) - 30
                ),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

            cv2.putText(
                frame,
                f"Rs.{label}",
                (
                    int(x1),
                    int(y1) - 10
                ),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

        # =================================================
        # RUNNING TOTALS
        # =================================================

        incoming_total = manager.get_total(
            manager.incoming_notes
        )

        outgoing_total = manager.get_total(
            manager.outgoing_notes
        )

        net_total = (
            incoming_total -
            outgoing_total
        )

        cv2.putText(
            frame,
            f"Incoming : Rs.{incoming_total}",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            f"Outgoing : Rs.{outgoing_total}",
            (20, 110),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 0, 255),
            2
        )

        cv2.putText(
            frame,
            f"Net Paid : Rs.{net_total}",
            (20, 140),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 0),
            2
        )

        # =================================================
        # SAVE FRAME
        # =================================================

        writer.write(frame)

        cv2.imshow(
            "Currency Tracker",
            frame
        )

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    # =====================================================
    # SUMMARY
    # =====================================================

    manager.print_summary()

    cap.release()
    writer.release()

    print(
        f"\nSaved : {output_video}"
    )

# =========================================================
# CLOSE
# =========================================================

cv2.destroyAllWindows()