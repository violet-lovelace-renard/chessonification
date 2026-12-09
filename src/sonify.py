"""
Sonification methods used by the program.

Usage:
    from sonify import Sonifier
"""

from __future__ import annotations

import random

import chess
import music21 as m21

from music_constants import *
from harmony import INITIAL_HARMONY, modulate, MODES, resolve_pitch
from m21helper import *

class Sonifier:
    """
    Class providing sonification methods.
    """

    def __init__(self, board: chess.Board, midi_output: bool = True) -> None:
        self.ticks: int = 0
        self.board: chess.Board = board
        self.pendingHarmony = INITIAL_HARMONY

        self.whiteBishopMoves: int = 0
        self.blackBishopMoves: int = 0
        self.whiteBishopChord: int = 0
        self.blackBishopChord: int = 0

        primary = random.sample(range(8), 8)
        inverted = [7 - degree for degree in primary]
        self.knightRows = {
            "P": primary,
            "I": inverted,
            "R": primary[::-1],
            "IR": inverted[::-1],
        }
        self.knightForm: str = "P"
        self.activeKnightSquare: chess.Square | None = None
        self.activeKnightColor: chess.Color | None = None

        self.player = None
        if midi_output:
            from pygame import midi

            midi.init()
            self.player = midi.Output(0)  # Device id 0 = the computer
            for p in LIST_PIECES:
                self.player.set_instrument(DICT_INSTRUMENTS[p], DICT_CHANNELS[p])

        self.measure: Sonifier.Measure
        self.measureEvents: list[list[Sonifier.Event]]
        self.history: list[Sonifier.Measure] = []
        self._generateMeasure()

    def tick(self) -> None:
        # Determine which note in the measure to play
        sixteenth = self.ticks // FRAMES_OF_16TH
        subsixteenth = self.ticks % FRAMES_OF_16TH

        if self.player is not None and subsixteenth == 0:
            for event in self.measureEvents[sixteenth]:
                channel = DICT_CHANNELS[LIST_PIECES[event.pieceIndex]]
                if event.isOnset:
                    self.player.note_on(event.pitch, 127, channel)
                else:
                    self.player.note_off(event.pitch, 127, channel)

        self.ticks += 1

        # When done with this measure, end all notes and generate the next one
        if self.ticks == FRAMES_OF_16TH * 16:
            if self.player is not None:
                for event in self.measureEvents[-1]:
                    channel = DICT_CHANNELS[LIST_PIECES[event.pieceIndex]]
                    self.player.note_off(event.pitch, 127, channel)

            self.ticks = 0
            self._generateMeasure()

    def notifyOfMove(self, move: chess.Move, pieceType: chess.PieceType) -> None:
        """
        Note: should be called *before* the move is actually played so the
        move's player matches the current board's turn.
        """

        if pieceType == chess.KING:
            dx = chess.square_file(move.to_square) - chess.square_file(move.from_square)
            dy = chess.square_rank(move.to_square) - chess.square_rank(move.from_square)
            if self.board.turn == chess.BLACK:
                dx, dy = -dx, -dy
            self.pendingHarmony = modulate(self.pendingHarmony, dx, dy)

        if pieceType == chess.BISHOP and not move.promotion:
            if self.board.turn == chess.WHITE:
                self.whiteBishopMoves += 1
                distanceTraveled = chess.square_distance(move.from_square, move.to_square)
                self.whiteBishopChord = 0 if distanceTraveled < 3 else\
                                        1 if distanceTraveled < 5 else\
                                        2
            else:
                self.blackBishopMoves += 1
                distanceTraveled = chess.square_distance(move.from_square, move.to_square)
                self.blackBishopChord = 0 if distanceTraveled < 3 else\
                                        1 if distanceTraveled < 5 else\
                                        2

        # Stop the active knight if it is captured.
        if move.to_square == self.activeKnightSquare:
            self.activeKnightSquare = None
            self.activeKnightColor = None

        if pieceType == chess.KNIGHT and not move.promotion:
            dx = chess.square_file(move.to_square) - chess.square_file(move.from_square)
            dy = chess.square_rank(move.to_square) - chess.square_rank(move.from_square)

            if dx == 2:
                self.knightForm = "P"
            elif dy == 2:
                self.knightForm = "I"
            elif dx == -2:
                self.knightForm = "IR"
            elif dy == -2:
                self.knightForm = "R"

            self.activeKnightSquare = move.to_square
            self.activeKnightColor = self.board.turn

    def export(self, text: bool=True, sheet: bool=False, midi: bool=False) -> None:
        parts = self._initParts()

        for measureNumber, measure in enumerate(self.history):
            for pieceIndex, piece in enumerate(LIST_PIECES):
                if piece in ["K", "k"]:
                    continue
                
                # Drums combined into one part
                if piece in ["P", "p"]:
                    part = parts[DICT_INDICES["p"]]
                    assert(part)
                    for chord in measure.chordsPerPiece[pieceIndex]:
                        absoluteOffset = measureNumber * 4 + chord.onset / 4
                        quarterLength = chord.duration / 4
                        notes = [makeDrumNote(pitch, absoluteOffset, quarterLength)
                                for pitch in chord.pitches]
                        if len(notes) > 0:
                            part.insert(m21.percussion.PercussionChord(notes, offset=absoluteOffset))

                # All pitched instruments
                else:
                    part = parts[pieceIndex]
                    assert(part)
                    for chord in measure.chordsPerPiece[pieceIndex]:
                        absoluteOffset = measureNumber * 4 + chord.onset / 4
                        quarterLength = chord.duration / 4
                        notes = [makePitchedNote(pitch, absoluteOffset, quarterLength)
                                for pitch in chord.pitches]
                        if len(notes) > 0:
                            part.insert(m21.chord.Chord(notes, offset=absoluteOffset))

        partsFiltered: list[m21.stream.Part] = [part for part in parts if part]

        [part.makeMeasures(inPlace=True, refStreamOrTimeRange=parts[DICT_INDICES["p"]])
                for part in partsFiltered]
        [part.makeRests(inPlace=True, refStreamOrTimeRange=parts[DICT_INDICES["p"]])
                for part in partsFiltered]

        score = m21.stream.Score(partsFiltered)
        score.insert(0, m21.metadata.Metadata())
        score.metadata.title = "Refrain of Kings"
        score.metadata.composer = "Anne, Gabriel, and Violet"

        if text:
            score.show("text")
        if sheet:
            score.write(fp="out.xml")
        if midi:
            score.write("midi", fp="out.midi")

    def _initParts(self) -> list[m21.stream.Part | None]:
        def makePart(clef: m21.clef.Clef | None,
                     instrumentOrNameAbbreviationProgram:\
                            m21.instrument.Instrument | tuple[str, str, int | None])\
                -> m21.stream.Part | None:
            if not clef or not instrumentOrNameAbbreviationProgram:
                return None

            part = m21.stream.Part()
            part.append(clef)
            part.append(m21.meter.TimeSignature("4/4"))
            if isinstance(instrumentOrNameAbbreviationProgram, m21.instrument.Instrument):
                part.append(instrumentOrNameAbbreviationProgram)
            else:
                instrument = m21.instrument.Instrument(instrumentOrNameAbbreviationProgram[0])
                instrument.instrumentAbbreviation = instrumentOrNameAbbreviationProgram[1]
                instrument.midiProgram = instrumentOrNameAbbreviationProgram[2]
                part.append(instrument)
            part.append(m21.tempo.MetronomeMark(90))
            return part

        return [makePart(c, i) for c, i in [
            (None, None),  # King: no instrument
            (m21.clef.TrebleClef(), ("Lead Synth", "Ld Syn", 85)),
            (m21.clef.BassClef(), ("Bass Synth", "B Syn", 39)),
            (m21.clef.TrebleClef(), ("Choir Synth", "Ch Syn", 91)),
            (m21.clef.TrebleClef(), ("Sawtooth Synth", "Saw Syn", 81)),
            (m21.clef.PercussionClef(), ("Drums", "Drums", None)),

            (None, None),  # King: no instrument
            (m21.clef.TrebleClef(), m21.instrument.Trumpet()),
            (m21.clef.BassClef(), m21.instrument.AcousticBass()),
            (m21.clef.TrebleClef(), m21.instrument.Harp()),
            (m21.clef.TrebleClef(), m21.instrument.Violin()),
            (None, None)  # Shares the drum part
        ]]

    def _generateMeasure(self) -> None:
        measure = self.Measure()

        if not self.board.is_game_over():
            self._generatePawnNotes(measure)
            self._generateBishopNotes(measure)
            self._generateRookNotes(measure)
            self._generateKnightNotes(measure)
            self._generateQueenNotes(measure)

        self.measure = measure
        self.measureEvents = measure.asEvents()
        self.history.append(measure)

    def _generatePawnNotes(self, measure: Sonifier.Measure) -> None:
        for file in range(8):
            chord = []
            for rank in range(1, 7):  # Pawns can't be on the ends of board
                square = chess.square(file, rank)
                if self.board.piece_type_at(square) == chess.PAWN and\
                        self.board.color_at(square) != self.board.turn:
                    if self.board.color_at(square) == chess.WHITE:
                        chord.append(DICT_PAWN_PITCHES[rank])
                    else:
                        chord.append(DICT_PAWN_PITCHES[7 - rank])

            measure.addChord(DICT_INDICES["P"], Sonifier.Chord(chord, file * 2, 1))

    def _generateBishopNotes(self, measure: Sonifier.Measure) -> None:
        if self.board.turn != chess.WHITE:
            rhythm = LIST2_BISHOP_RHYTHMS[self.whiteBishopMoves % 3]
            arpeggio = LIST2_BISHOP_CHORDS[self.whiteBishopChord]
            sumDuration = 0
            for index, duration in enumerate(rhythm):
                pitch = resolve_pitch(arpeggio[index % len(arpeggio)], self.pendingHarmony)
                measure.addChord(DICT_INDICES["B"],
                                 Sonifier.Chord([pitch], sumDuration, duration))
                sumDuration += duration
        else:
            rhythm = LIST2_BISHOP_RHYTHMS[self.blackBishopMoves % 3]
            arpeggio = LIST2_BISHOP_CHORDS[self.blackBishopChord]
            sumDuration = 0
            for index, duration in enumerate(rhythm):
                pitch = resolve_pitch(arpeggio[index % len(arpeggio)], self.pendingHarmony)
                measure.addChord(DICT_INDICES["b"],
                                 Sonifier.Chord([pitch], sumDuration, duration))
                sumDuration += duration

    def _generateRookNotes(self, measure: Sonifier.Measure) -> None:
        pieceIndex = DICT_INDICES["R"] if self.board.turn != chess.WHITE\
                else DICT_INDICES["r"]

        rooks = self.board.pieces(chess.ROOK, not self.board.turn)
        if len(rooks) == 0:
            return

        square0 = list(rooks)[0]
        rank0 = chess.square_rank(square0) if self.board.turn != chess.WHITE\
                else 7 - chess.square_rank(square0)

        pitch0 = resolve_pitch(LIST_ROOK_PITCHES[rank0], self.pendingHarmony)
        measure.addChord(pieceIndex, Sonifier.Chord([pitch0], 0, 4))
        measure.addChord(pieceIndex, Sonifier.Chord([pitch0], 8, 4))

        if len(rooks) == 1:
            return

        square1 = list(rooks)[1]
        rank1 = chess.square_rank(square1) if self.board.turn != chess.WHITE\
                else 7 - chess.square_rank(square1)

        pitch1 = resolve_pitch(LIST_ROOK_PITCHES[rank1], self.pendingHarmony)
        measure.addChord(pieceIndex, Sonifier.Chord([pitch1], 4, 4))
        measure.addChord(pieceIndex, Sonifier.Chord([pitch1], 12, 4))

    def _generateKnightNotes(self, measure: Sonifier.Measure) -> None:
        if self.activeKnightSquare is None:
            return

        piece = self.board.piece_at(self.activeKnightSquare)
        if piece is None or piece.piece_type != chess.KNIGHT or\
                piece.color != self.activeKnightColor:
            return

        pieceIndex = DICT_INDICES[piece.symbol()]
        row = self.knightRows[self.knightForm]
        sumDuration = 0
        for degree, duration in zip(row, LIST_KNIGHT_RHYTHM):
            pitch = resolve_pitch(LIST_KNIGHT_PITCHES[degree], self.pendingHarmony)
            measure.addChord(pieceIndex,
                             Sonifier.Chord([pitch], sumDuration, duration))
            sumDuration += duration

    def _generateQueenNotes(self, measure: Sonifier.Measure) -> None:
        pieceIndex = DICT_INDICES["Q"] if self.board.turn != chess.WHITE\
                else DICT_INDICES["q"]

        queens = self.board.pieces(chess.QUEEN, not self.board.turn)
        if len(queens) == 0:
            return

        queen = list(queens)[0]
        rank = chess.square_rank(queen) if self.board.turn != chess.WHITE\
                else 7 - chess.square_rank(queen)
        file = chess.square_file(queen) if self.board.turn != chess.WHITE\
                else 7 - chess.square_file(queen)

        pitch = resolve_pitch(60 + MODES["ionian"][(rank + file) % 7],
                              self.pendingHarmony)
        currentSixteenth = 0
        previousDurationIndex = 0

        while currentSixteenth < 16:
            weights = LIST2_QUEEN_RHYTHM_WEIGHTS[previousDurationIndex][:]
            for i, duration in enumerate(LIST_QUEEN_RHYTHM_DURATIONS):
                if duration + currentSixteenth > 16:
                    weights[i] = 0

            durationIndex = random.choices(range(3), weights)[0]
            duration = LIST_QUEEN_RHYTHM_DURATIONS[durationIndex]
        
            measure.addChord(pieceIndex, Sonifier.Chord([pitch], currentSixteenth, duration))
            currentSixteenth += duration
            previousDurationIndex = durationIndex
            pitch += random.choices(LIST_QUEEN_INTERVALS, LIST_QUEEN_INTERVAL_WEIGHTS)[0]

    class Chord:
        """Always exists in the context of a particular instrument."""

        def __init__(self, pitches: list[int], onset: int,  duration: int) -> None:
            self.pitches = pitches
            self.onset = onset
            self.duration = duration

    class Event:
        """Always exists in the context of a particular time."""

        def __init__(self, pieceIndex: int, pitch: int, isOnset: bool) -> None:
            self.pieceIndex = pieceIndex
            self.pitch = pitch
            self.isOnset = isOnset

    class Measure:
        """Stores one measure of music, quantized to 16th notes."""

        def __init__(self) -> None:
            self.chordsPerPiece: list[list[Sonifier.Chord]] = [[] for _ in range(PIECES)]

        def addChord(self, pieceIndex: int, chord: Sonifier.Chord) -> None:
            self.chordsPerPiece[pieceIndex].append(chord)

        def asEvents(self) -> list[list[Sonifier.Event]]:
            """
            Return this Measure as a list of MIDI-style events for each time
            point in the measure. There is a 17th for the end of the measure.
            """

            result: list[list[Sonifier.Event]] = [[] for _ in range(17)]
            for piece in range(PIECES):
                for chord in self.chordsPerPiece[piece]:
                    for pitch in chord.pitches:
                        result[chord.onset].append(
                                Sonifier.Event(piece, pitch, isOnset=True))
                        result[chord.onset + chord.duration].append(
                                Sonifier.Event(piece, pitch, isOnset=False))
            return result
