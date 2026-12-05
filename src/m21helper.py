import music21 as m21

def closedHiHat(offset: float, duration: float) -> m21.note.Unpitched:
    return m21.note.Unpitched(displayName="G5",
                              storedInstrument=m21.instrument.HiHatCymbal(),
                              quarterLength=duration,
                              notehead="x",
                              offset=offset)

def sideStick(offset: float, duration: float) -> m21.note.Unpitched:
    return m21.note.Unpitched(displayName="C5",
                              storedInstrument=m21.instrument.SnareDrum(),
                              quarterLength=duration,
                              notehead="x",
                              offset=offset)

def snare(offset: float, duration: float) -> m21.note.Unpitched:
    return m21.note.Unpitched(displayName="C5",
                              storedInstrument=m21.instrument.SnareDrum(),
                              quarterLength=duration,
                              offset=offset)

def kick(offset: float, duration: float) -> m21.note.Unpitched:
    return m21.note.Unpitched(displayName="E4",
                              storedInstrument=m21.instrument.BassDrum(),
                              quarterLength=duration,
                              offset=offset)

def lowTom(offset: float, duration: float) -> m21.note.Unpitched:
    return m21.note.Unpitched(displayName="A4",
                              storedInstrument=m21.instrument.TomTom(),
                              quarterLength=duration,
                              offset=offset)

def openHiHat(offset: float, duration: float) -> m21.note.Unpitched:
    return m21.note.Unpitched(displayName="G5",
                              storedInstrument=m21.instrument.HiHatCymbal(),
                              quarterLength=duration,
                              notehead="circle-x",
                              offset=offset)

noteMakerOfPitch = {
    42: closedHiHat,
    37: sideStick,
    38: snare,
    36: kick,
    45: lowTom,
    46: openHiHat
}

def makeDrumNote(pitch: int, offset: float, duration: float) -> m21.note.Unpitched:
    return noteMakerOfPitch[pitch](offset, duration)


def makePitchedNote(pitch: int, offset: float, duration: float) -> m21.note.Note:
    return m21.note.Note(pitch=pitch, quarterLength=duration, offset=offset)
