# FILE 4: transaction/direction_engine.py

from configs.tracker_config import COUNTING_LINE_X

class DirectionEngine:

def get_direction(self, track_info):

    start_x = track_info["first_x"]

    end_x = track_info["last_x"]

    if start_x < COUNTING_LINE_X and end_x > COUNTING_LINE_X:
        return "incoming"

    elif start_x > COUNTING_LINE_X and end_x < COUNTING_LINE_X:
        return "outgoing"

    return None
