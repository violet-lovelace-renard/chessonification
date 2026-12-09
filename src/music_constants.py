"""Constants used by the Pygame-independent sonification engine."""

FPS = 60
BPM = 90
FRAMES_OF_16TH = int(1 / BPM * 60 * FPS / 4)

PIECES = 12
LIST_PIECES = ["k", "q", "r", "b", "n", "p",
               "K", "Q", "R", "B", "N", "P"]
DICT_INDICES: dict[str, int] = {
    "k": 0, "q": 1, "r": 2, "b": 3, "n": 4, "p": 5,
    "K": 6, "Q": 7, "R": 8, "B": 9, "N": 10, "P": 11,
}

DICT_INSTRUMENTS: dict[str, int] = {
    "k": 0, "q": 85, "r": 39, "b": 91, "n": 81, "p": 0,
    "K": 0, "Q": 56, "R": 32, "B": 46, "N": 40, "P": 0,
}

DICT_CHANNELS: dict[str, int] = {
    "k": 0, "q": 0, "r": 1, "b": 2, "n": 3, "p": 9,
    "K": 0, "Q": 4, "R": 5, "B": 6, "N": 7, "P": 9,
}

DICT_PAWN_PITCHES: dict[int, int] = {
    1: 42, 2: 37, 3: 38, 4: 36, 5: 45, 6: 46,
}

LIST2_BISHOP_RHYTHMS = [
    [2, 2, 4, 2, 2, 4],
    [4, 2, 2, 4, 2, 2],
    [8, 4, 4],
    [4, 4, 8],
]

LIST2_BISHOP_CHORDS = [
    [60, 64, 67],
    [65, 69, 72],
    [67, 71, 74],
]

LIST_ROOK_PITCHES = [48, 52, 55, 59, 48, 52, 55, 59]
LIST_KNIGHT_PITCHES = [60, 62, 64, 65, 67, 69, 71, 72]
LIST_KNIGHT_RHYTHM = [3, 1, 1, 3, 3, 1, 1, 3]
LIST_QUEEN_RHYTHM_DURATIONS = [4, 2, 1]

LIST2_QUEEN_RHYTHM_WEIGHTS = [
    [.4, .45, .15],
    [.35, .45, .2],
    [.25, .45, .3],
]

LIST_QUEEN_INTERVALS = [-2, -1, 0, 1, 2]
LIST_QUEEN_INTERVAL_WEIGHTS = [.1, .3, .2, .3, .1]
