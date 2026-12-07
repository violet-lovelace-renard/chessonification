"""King-move modulation and pitch mapping for the pitched instruments."""

MODES = {
    "ionian": (0, 2, 4, 5, 7, 9, 11),
    "aeolian": (0, 2, 3, 5, 7, 8, 10),
    "mixolydian": (0, 2, 4, 5, 7, 9, 10),
    "dorian": (0, 2, 3, 5, 7, 9, 10),
    "lydian": (0, 2, 4, 6, 7, 9, 11),
    "phrygian": (0, 1, 3, 5, 7, 8, 10),
}
DIAGONAL_MODES = {
    (1, 1): "mixolydian", (-1, 1): "dorian",
    (1, -1): "phrygian", (-1, -1): "lydian",
}

Harmony = tuple[int, str, str]  # Tonic pitch class, current mode, underlying mode.
INITIAL_HARMONY: Harmony = (0, "ionian", "ionian")


def modulate(harmony: Harmony, dx: int, dy: int) -> Harmony:
    """Return harmony after a king move in player-relative coordinates."""
    tonic, mode, base_mode = harmony
    if dx == 0:
        tonic += 7 * dy
    elif dy == 0:
        major = base_mode == "ionian"
        if dx > 0:
            tonic += -3 if major else 4
        elif not major:
            tonic -= 1
        mode = base_mode = "aeolian" if major else "ionian"
    else:
        selected = DIAGONAL_MODES[dx, dy]
        mode = base_mode if mode == selected else selected
    return tonic % 12, mode, base_mode


def resolve_pitch(pitch: int, harmony: Harmony) -> int:
    """Map a C-major MIDI pitch to the same scale degree in the current key."""
    tonic, mode, _ = harmony
    pitch_class = pitch % 12
    degree = MODES["ionian"].index(pitch_class)
    # Use the tonic nearest C to keep the ensemble near its starting register.
    tonic_shift = tonic if tonic <= 6 else tonic - 12
    return pitch + tonic_shift + MODES[mode][degree] - pitch_class
