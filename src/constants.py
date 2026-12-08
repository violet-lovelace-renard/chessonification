import pygame

pygame.font.init()

def _squareMaker(size: float, transparent: bool=False) -> pygame.Surface:
    return pygame.Surface((size, size),
                          flags=pygame.SRCALPHA if transparent else 0)

COLOR_BACKGROUND = pygame.Color.from_hex("#323232")
COLOR_LIGHT_SQUARE = pygame.Color.from_hex("#debfff")
COLOR_LIGHT_SQUARE_TRANSPARENT = pygame.Color.from_hex("#debfff80")
COLOR_DARK_SQUARE = pygame.Color.from_hex("#8128e0")
COLOR_DARK_SQUARE_TRANSPARENT = pygame.Color.from_hex("#8128e080")
COLOR_BOARD_OVERLAY_TRANSPARENT = pygame.Color.from_hex("#4A4A4B80")
COLOR_TURN_INDICATOR = pygame.Color.from_hex("#ae63ff")
COLOR_PROMOTE_MENU_WHITE = pygame.Color.from_hex("#260c42")
COLOR_PROMOTE_MENU_BLACK = pygame.Color.from_hex("#f9f4ff")
COLOR_TEXT = pygame.Color.from_hex("#ffffff")
COLOR_NONE = pygame.Color.from_hex("#00000000")

FONT_BODY = pygame.Font(size=100)

TEXT_WHITE_WINS = FONT_BODY.render("White wins!", antialias=True,
                                   color=COLOR_TEXT)
TEXT_BLACK_WINS = FONT_BODY.render("Black wins!", antialias=True,
                                   color=COLOR_TEXT)
TEXT_DRAW = FONT_BODY.render("Draw...", antialias=True,
                             color=COLOR_TEXT)
RESULT_HEIGHT = TEXT_WHITE_WINS.height

SQUARE_SIZE = 96

SURFACE_LIGHT_SQUARE = _squareMaker(SQUARE_SIZE)
SURFACE_LIGHT_SQUARE.fill(COLOR_LIGHT_SQUARE)
SURFACE_LIGHT_SQUARE_TRANSPARENT = _squareMaker(SQUARE_SIZE, transparent=True)
SURFACE_LIGHT_SQUARE_TRANSPARENT.fill(COLOR_LIGHT_SQUARE_TRANSPARENT)

SURFACE_DARK_SQUARE = _squareMaker(SQUARE_SIZE)
SURFACE_DARK_SQUARE.fill(COLOR_DARK_SQUARE)
SURFACE_DARK_SQUARE_TRANSPARENT = _squareMaker(SQUARE_SIZE, transparent=True)
SURFACE_DARK_SQUARE_TRANSPARENT.fill(COLOR_DARK_SQUARE_TRANSPARENT)

EXIT_BUTTON_SIZE = SQUARE_SIZE / 2
EXIT_BUTTON_CORNER_DISTANCE = 5
EXIT_BUTTON_PADDING = 10
EXIT_X_SIZE = EXIT_BUTTON_SIZE - 2 * EXIT_BUTTON_PADDING
EXIT_BUTTON_POSITION = [SQUARE_SIZE, SQUARE_SIZE]

SURFACE_EXIT_BUTTON = _squareMaker(EXIT_BUTTON_SIZE)
SURFACE_EXIT_BUTTON.fill(COLOR_DARK_SQUARE)
d = EXIT_BUTTON_CORNER_DISTANCE
s = EXIT_X_SIZE
xPoints = [[d, 0], [s/2, s/2-d], [s-d, 0],
           [s, d], [s/2+d, s/2], [s, s-d],
           [s-d, s], [s/2, s/2+d], [d, s],
           [0, s-d], [s/2-d, s/2], [0, d]]
xPoints = [(x + EXIT_BUTTON_PADDING, y + EXIT_BUTTON_PADDING)
                for [x, y] in xPoints]
pygame.draw.polygon(SURFACE_EXIT_BUTTON, COLOR_LIGHT_SQUARE, xPoints)

TURN_INDICATOR_SIZE = 30
TURN_INDICATOR_MARGIN = 30
SURFACE_TURN_INDICATOR = _squareMaker(TURN_INDICATOR_SIZE, transparent=True)
SURFACE_TURN_INDICATOR.fill(COLOR_NONE)
pygame.draw.circle(SURFACE_TURN_INDICATOR, COLOR_TURN_INDICATOR,
                   [TURN_INDICATOR_SIZE / 2, TURN_INDICATOR_SIZE / 2],
                   TURN_INDICATOR_SIZE / 2)

SURFACE_BOARD_OVERLAY = _squareMaker(SQUARE_SIZE * 8, True)
SURFACE_BOARD_OVERLAY.fill(COLOR_BOARD_OVERLAY_TRANSPARENT)

SURFACE_PROMOTE_MENU_WHITE = pygame.Surface((SQUARE_SIZE * 4.5, SQUARE_SIZE * 1.5))
SURFACE_PROMOTE_MENU_WHITE.fill(COLOR_PROMOTE_MENU_WHITE)
SURFACE_PROMOTE_MENU_BLACK = pygame.Surface((SQUARE_SIZE * 4.5, SQUARE_SIZE * 1.5))
SURFACE_PROMOTE_MENU_BLACK.fill(COLOR_PROMOTE_MENU_BLACK)

DICT_PIECES: dict[str, pygame.Surface] = {
    "k": pygame.image.load_sized_svg("assets/bK.svg", (SQUARE_SIZE, SQUARE_SIZE)),
    "q": pygame.image.load_sized_svg("assets/bQ.svg", (SQUARE_SIZE, SQUARE_SIZE)),
    "r": pygame.image.load_sized_svg("assets/bR.svg", (SQUARE_SIZE, SQUARE_SIZE)),
    "b": pygame.image.load_sized_svg("assets/bB.svg", (SQUARE_SIZE, SQUARE_SIZE)),
    "n": pygame.image.load_sized_svg("assets/bN.svg", (SQUARE_SIZE, SQUARE_SIZE)),
    "p": pygame.image.load_sized_svg("assets/bP.svg", (SQUARE_SIZE, SQUARE_SIZE)),

    "K": pygame.image.load_sized_svg("assets/wK.svg", (SQUARE_SIZE, SQUARE_SIZE)),
    "Q": pygame.image.load_sized_svg("assets/wQ.svg", (SQUARE_SIZE, SQUARE_SIZE)),
    "R": pygame.image.load_sized_svg("assets/wR.svg", (SQUARE_SIZE, SQUARE_SIZE)),
    "B": pygame.image.load_sized_svg("assets/wB.svg", (SQUARE_SIZE, SQUARE_SIZE)),
    "N": pygame.image.load_sized_svg("assets/wN.svg", (SQUARE_SIZE, SQUARE_SIZE)),
    "P": pygame.image.load_sized_svg("assets/wP.svg", (SQUARE_SIZE, SQUARE_SIZE)),
}

FPS = 60
BPM = 90  # = quarter note
FRAMES_OF_16TH = int(1/BPM * 60 * FPS / 4)

# 1:1 correspondence between pieces and their indices.
PIECES = 12
LIST_PIECES = ["k", "q", "r", "b", "n", "p",
               "K", "Q", "R", "B", "N", "P"]
DICT_INDICES: dict[str, int] = {
    "k": 0,
    "q": 1,
    "r": 2,
    "b": 3,
    "n": 4,
    "p": 5,

    "K": 6,
    "Q": 7,
    "R": 8,
    "B": 9,
    "N": 10,
    "P": 11,
}

# White is more orchestral/acoustic, Black is more synth/electric
DICT_INSTRUMENTS: dict[str, int] = {
    "k": 0,   # No actual instrument
    "q": 85,  # Synth lead (voice)
    "r": 39,  # Synth bass 2 (Yamaha DX7)
    "b": 91,  # Synth pad 4 (choir)
    "n": 81,  # Synth lead 2 (sawtooth)
    "p": 0,   # No actual instrument (drum channel)

    "K": 0,   # No actual instrument
    "Q": 56,  # Trumpet
    "R": 32,  # Acoustic bass
    "B": 46,  # Orchestral harp
    "N": 40,  # Violin
    "P": 0,   # No actual instrument (drum channel)
}

DICT_CHANNELS: dict[str, int] = {
    "k": 0,
    "q": 0,
    "r": 1,
    "b": 2,
    "n": 3,
    "p": 9,  # Drum channel

    "K": 0,
    "Q": 4,
    "R": 5,
    "B": 6,
    "N": 7,
    "P": 9,  # Drum channel
}

# Map pawn rank -> drum MIDI pitch.
DICT_PAWN_PITCHES: dict[int, int] = {
    1: 42,  # Closed hi-hat
    2: 37,  # Side stick
    3: 38,  # Snare
    4: 36,  # Kick
    5: 45,  # Low tom
    6: 46,  # Open hi-hat
}

# In 16th-durations.
LIST2_BISHOP_RHYTHMS = [
    [2, 2, 4, 2, 2, 4],
    [4, 2, 2, 4, 2, 2],
    [8, 4, 4],
    [4, 4, 8],
]

LIST2_BISHOP_CHORDS = [
    [60, 64, 67],  # I
    [65, 69, 72],  # IV
    [67, 71, 74],  # V
]

# Map rank -> scale degree (C3 major)
LIST_ROOK_PITCHES = [
    48, 52, 55, 59,
    48, 52, 55, 59,
]

LIST_KNIGHT_PITCHES = [
    60, 62, 64, 65, 67, 69, 71, 72,
]

LIST_KNIGHT_RHYTHM = [
    3, 1, 1, 3, 3, 1, 1, 3,
]

LIST_QUEEN_RHYTHM_DURATIONS = [
    4, 2, 1  # Quarter, eighth, sixteenth note durations
]

LIST2_QUEEN_RHYTHM_WEIGHTS = [
    [.4,  .45, .15],
    [.35, .45, .2],
    [.25, .45, .3]
]

LIST_QUEEN_INTERVALS = [
    -2, -1, +0, +1, +2
]

LIST_QUEEN_INTERVAL_WEIGHTS = [
    .1, .3, .2, .3, .1
]
