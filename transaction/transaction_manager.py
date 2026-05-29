class TransactionManager:

    def __init__(self):

        self.track_memory = {}

        self.incoming_notes = {}
        self.outgoing_notes = {}

        self.MIN_FRAMES = 5

        # IMPORTANT: prevent duplicate counting even if tracker glitches
        self.processed_ids = set()

    # =====================================================
    def update(self, detections, frame_width):

        center_line = frame_width // 2

        for det in detections:

            track_id = det.get("track_id")
            if track_id is None:
                continue

            label = str(det.get("label", "0"))
            center_x = det["center"][0]

            # =================================================
            # INIT TRACK
            # =================================================
            if track_id not in self.track_memory:

                self.track_memory[track_id] = {
                    "first_x": center_x,
                    "last_x": center_x,
                    "frames": 1,
                    "labels": [label],
                    "counted": False
                }
                continue

            track = self.track_memory[track_id]

            track["frames"] += 1
            track["last_x"] = center_x
            track["labels"].append(label)

            # wait stability
            if track["frames"] < self.MIN_FRAMES:
                continue

            if track["counted"]:
                continue

            # prevent duplicate processing
            if track_id in self.processed_ids:
                continue

            # =================================================
            # MAJORITY LABEL (VERY IMPORTANT FIX)
            # =================================================
            final_label = max(
                set(track["labels"]),
                key=track["labels"].count
            )

            # =================================================
            # DIRECTION DETECTION
            # =================================================
            start = track["first_x"]
            end = track["last_x"]

            # RIGHT → LEFT = CUSTOMER GIVES MONEY
            if start > center_line and end < center_line:

                self.incoming_notes[final_label] = (
                    self.incoming_notes.get(final_label, 0) + 1
                )

                direction = "INCOMING"

            # LEFT → RIGHT = CASHIER RETURNS
            elif start < center_line and end > center_line:

                self.outgoing_notes[final_label] = (
                    self.outgoing_notes.get(final_label, 0) + 1
                )

                direction = "OUTGOING"

            else:
                continue

            track["counted"] = True
            self.processed_ids.add(track_id)

            print(
                f"✓ ID {track_id} ₹{final_label} {direction}"
            )

    # =====================================================
    def get_total(self, notes):

        return sum(
            int(k) * v
            for k, v in notes.items()
        )

    # =====================================================
    def print_summary(self):

        incoming = self.get_total(self.incoming_notes)
        outgoing = self.get_total(self.outgoing_notes)

        net = incoming - outgoing

        print("\n── Transaction Summary ──")

        print("Incoming Notes:", self.incoming_notes)
        print("Outgoing Notes:", self.outgoing_notes)

        print(f"\nIncoming Total : Rs.{incoming}")
        print(f"Outgoing Total : Rs.{outgoing}")
        print(f"Net Paid       : Rs.{net}")