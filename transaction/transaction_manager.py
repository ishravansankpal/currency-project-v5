# transaction/transaction_manager.py

class TransactionManager:

    def __init__(self):

        self.track_memory = {}

        self.incoming_notes = {}
        self.outgoing_notes = {}

        self.MIN_FRAMES = 5

    # =====================================================
    # UPDATE
    # =====================================================
    def update(self, detections, frame_width):

        center_line = frame_width // 2

        for det in detections:

            track_id = det["track_id"]
            label = str(det["label"])
            center_x = det["center"][0]

            # -----------------------------------------
            # NEW TRACK
            # -----------------------------------------
            if track_id not in self.track_memory:

                self.track_memory[track_id] = {

                    "label_history": [label],

                    "first_x": center_x,

                    "last_x": center_x,

                    "frames_seen": 1,

                    "counted": False
                }

                continue

            # -----------------------------------------
            # EXISTING TRACK
            # -----------------------------------------
            track = self.track_memory[track_id]

            track["frames_seen"] += 1
            track["last_x"] = center_x
            track["label_history"].append(label)

            # wait until stable
            if track["frames_seen"] < self.MIN_FRAMES:
                continue

            if track["counted"]:
                continue

            # -----------------------------------------
            # Majority Label
            # -----------------------------------------
            final_label = max(
                set(track["label_history"]),
                key=track["label_history"].count
            )

            # -----------------------------------------
            # Side Detection
            # -----------------------------------------
            start_side = (
                "RIGHT"
                if track["first_x"] > center_line
                else "LEFT"
            )

            end_side = (
                "RIGHT"
                if track["last_x"] > center_line
                else "LEFT"
            )

            # -----------------------------------------
            # RIGHT -> LEFT = INCOMING
            # -----------------------------------------
            if start_side == "RIGHT" and end_side == "LEFT":

                track["counted"] = True

                self.incoming_notes[final_label] = (
                    self.incoming_notes.get(final_label, 0) + 1
                )

                print(
                    f"✓ ID {track_id} "
                    f"₹{final_label} "
                    f"RIGHT→LEFT "
                    f"INCOMING"
                )

            # -----------------------------------------
            # LEFT -> RIGHT = OUTGOING
            # -----------------------------------------
            elif start_side == "LEFT" and end_side == "RIGHT":

                track["counted"] = True

                self.outgoing_notes[final_label] = (
                    self.outgoing_notes.get(final_label, 0) + 1
                )

                print(
                    f"✓ ID {track_id} "
                    f"₹{final_label} "
                    f"LEFT→RIGHT "
                    f"OUTGOING"
                )

    # =====================================================
    # TOTAL
    # =====================================================
    def get_total(self, notes):

        total = 0

        for denomination, count in notes.items():

            total += int(denomination) * count

        return total

    # =====================================================
    # SUMMARY
    # =====================================================
    def print_summary(self):

        incoming_total = self.get_total(
            self.incoming_notes
        )

        outgoing_total = self.get_total(
            self.outgoing_notes
        )

        net_total = incoming_total - outgoing_total

        print("\n")
        print("── Transaction Summary ──")

        print("\nIncoming Notes:")
        print(self.incoming_notes)

        print("\nOutgoing Notes:")
        print(self.outgoing_notes)

        print(f"\nIncoming Total : Rs.{incoming_total}")
        print(f"Outgoing Total : Rs.{outgoing_total}")
        print(f"Net Paid       : Rs.{net_total}")