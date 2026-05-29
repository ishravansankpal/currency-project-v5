import os
import sys
import cv2

# ROOT PATH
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

    fps = int(cap.get(cv2.CAP_PROP_FPS))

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

    # ==========================================
    # NEW TRANSACTION MANAGER
    # ==========================================

    manager = TransactionManager()

    # ==========================================
    # FRAME LOOP
    # ==========================================

    while True:

        ret, frame = cap.read()

        if not ret:
            break

        # ======================================
        # DETECT NOTES
        # ======================================

        detections = detector.detect(frame)

        # ======================================
        # FRAME WIDTH
        # ======================================

        frame_width = frame.shape[1]

        # ======================================
        # UPDATE TRANSACTION
        # ======================================

        manager.update(
            detections,
            frame_width
        )

        # ======================================
        # SHOW WINDOW
        # ======================================

        cv2.imshow(
            "Currency Tracker",
            frame
        )

        key = cv2.waitKey(1)

        if key == ord("q"):
            break

    # ==========================================
    # FINAL SUMMARY
    # ==========================================

    manager.print_summary()

    cap.release()

# =========================================================
# CLOSE WINDOWS
# =========================================================

cv2.destroyAllWindows()