# FILE 3: tracker/track_memory.py

class TrackMemory:

def __init__(self):

    self.memory = {}

def update_track(
        self,
        track_id,
        denomination,
        bbox,
        frame_number
):

    x1, y1, x2, y2 = bbox

    cx = int((x1 + x2) / 2)
    cy = int((y1 + y2) / 2)

    if track_id not in self.memory:

        self.memory[track_id] = {
            "denomination": denomination,
            "frames_seen": 1,
            "first_x": cx,
            "last_x": cx,
            "counted": False,
            "direction": None,
            "last_frame": frame_number
        }

    else:

        self.memory[track_id]["frames_seen"] += 1
        self.memory[track_id]["last_x"] = cx
        self.memory[track_id]["last_frame"] = frame_number

def get_track(self, track_id):

    return self.memory.get(track_id)

def all_tracks(self):

    return self.memory
