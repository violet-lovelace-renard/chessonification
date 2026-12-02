"""
Sonification methods used by the program.

Usage:
    from sonify import Sonifier
"""

import chess
import music21 as m21
from pygame import midi

from constants import *
from m21helper import *

class Sonifier:
    """
    Class providing sonification methods.
    """

    def __init__(self, board: chess.Board) -> None:
        midi.init()

        self.ticks = 0
        self.board = board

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

        if subsixteenth == 0:
            for event in self.measureEvents[sixteenth]:
                channel = DICT_CHANNELS[LIST_PIECES[event.pieceIndex]]
                if event.isOnset:
                    self.player.note_on(event.pitch, 127, channel)
                else:
                    self.player.note_off(event.pitch, 127, channel)

        self.ticks += 1

        # When done with this measure, end all notes and generate the next one
        if self.ticks == FRAMES_OF_16TH * 16:
            for event in self.measureEvents[-1]:
                channel = DICT_CHANNELS[LIST_PIECES[event.pieceIndex]]
                self.player.note_off(event.pitch, 127, channel)

            self.ticks = 0
            self._generateMeasure()

    def export(self, text: bool=True, sheet: bool=False, midi: bool=False) -> None:
        part = m21.stream.Part()
        part.append(m21.clef.PercussionClef())
        part.append(m21.meter.TimeSignature("4/4"))

        instrument = m21.instrument.Instrument("Drums")
        instrument.instrumentAbbreviation = "Drums"
        part.append(instrument)

        for measureNumber, measure in enumerate(self.history):
            for chord in measure.chordsPerPiece[DICT_INDICES["p"]]:
                absoluteOffset = measureNumber * 4 + chord.onset / 4
                quarterLength = chord.duration / 4
                notes = [makeDrumNote(pitch, absoluteOffset, quarterLength)
                         for pitch in chord.pitches]
                if len(notes) > 0:
                    part.insert(m21.percussion.PercussionChord(notes,
                                                               offset=absoluteOffset))
            for chord in measure.chordsPerPiece[DICT_INDICES["P"]]:
                absoluteOffset = measureNumber * 4 + chord.onset / 4
                quarterLength = chord.duration / 4
                notes = [makeDrumNote(pitch, absoluteOffset, quarterLength)
                            for pitch in chord.pitches]
                if len(notes) > 0:
                    part.insert(m21.percussion.PercussionChord(notes,
                                                               offset=absoluteOffset))

        part.makeMeasures(inPlace=True)
        part.makeRests(inPlace=True)

        score = m21.stream.Score([part])
        score.makeRests(inPlace=True, fillGaps=True)
        score.insert(0, m21.metadata.Metadata())
        score.metadata.title = "Refrain of Kings"
        score.metadata.composer = "Anne, Gabriel, and Violet"

        if text:
            score.show("text")
        if sheet:
            score.write(fp="out.xml")
        if midi:
            score.write("midi", fp="out.midi")

    def _generateMeasure(self) -> None:
        measure = self.Measure()

        self._generatePawnNotes(measure)

        self.measure = measure
        self.measureEvents = measure.asEvents()
        self.history.append(measure)

    def _generatePawnNotes(self, measure: Sonifier.Measure) -> None:
            for file in range(8):
                whiteChord = []
                blackChord = []
                for rank in range(1, 7):  # Pawns can't be on the ends of board
                    square = chess.square(file, rank)
                    if self.board.piece_type_at(square) == chess.PAWN:
                        if self.board.color_at(square) == chess.WHITE:
                            whiteChord.append(DICT_PAWN_PITCHES[rank])
                        else:
                            blackChord.append(DICT_PAWN_PITCHES[7 - rank])
            
                measure.addChord(DICT_INDICES["P"], Sonifier.Chord(whiteChord, file * 2, 1))
                measure.addChord(DICT_INDICES["p"], Sonifier.Chord(blackChord, file * 2 + 1, 1))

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
