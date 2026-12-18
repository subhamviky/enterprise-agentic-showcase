"""Allowed evidence labels for the Developer Studio. Data files use these atoms only."""

EVIDENCE = {
    "source-inspected": "The symbol or file was read at the pinned commit.",
    "offline-test": "A test or generator run completed offline, with no live model.",
    "emulator": "Checked against a local emulator, not a live cloud.",
    "recorded-cloud": "A recorded run against deployed cloud services.",
    "recording": "A recorded offline simulation replayed in the app.",
    "illustrative": "A shape or example, not a verified run.",
}

ALLOWED = frozenset(EVIDENCE)
