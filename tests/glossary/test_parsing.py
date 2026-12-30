from collections.abc import Callable

from glossary.model import (
    Confidence,
    Decision,
    Entry,
    Era,
    Evidence,
    Example,
    Form,
    KindOfEvidence,
    Precedent,
    Rejected,
    RejectionLevel,
    SourceKind,
)

FULL_ENTRY = """
keep_english: true
forms: {plural: снимки, invariable: true, gender: null, count: ''}
context: Buttons
status: reviewed
confidence: high
rejected: [{term: сејв, level: error, why: English}]
precedents:
  - {source: app, id: k1, en: Save it, mk: сними, supports: true, era: before, date: '2016-02', note: Old}
  - {source: app, id: k2, mk: сними, supports: false}
evidence: {counted: '2026-12-01', by_kind: [{kind: norm, finding: Yes, sources: [dictionary]}]}
examples: [{en: Save it, mk: зачувај го, where: button}]
see: [open]
decided: {by: Martin, on: 2026-12-28}
"""


def test_every_field_of_an_entry(make_entry: Callable[[str], Entry]) -> None:
    assert make_entry(FULL_ENTRY) == Entry(
        id="save",
        english="save",
        part_of_speech="verb",
        definition="To keep a file.",
        macedonian="зачувај",
        keep_english=True,
        forms=(Form("plural", "снимки"), Form("invariable", None)),
        context="Buttons",
        status="reviewed",
        confidence=Confidence.HIGH,
        reason="The usual word.",
        rejected=(Rejected("сејв", RejectionLevel.ERROR, "English"),),
        precedents=(
            Precedent(
                source="app",
                id="k1",
                english="Save it",
                macedonian="сними",
                supports=True,
                era=Era.BEFORE,
                date="2016-02",
                note="Old",
            ),
            Precedent(
                source="app",
                id="k2",
                english="",
                macedonian="сними",
                supports=False,
                era=None,
                date="",
                note="",
            ),
        ),
        evidence=Evidence("2026-12-01", (KindOfEvidence(SourceKind.NORM, "Yes", ("dictionary",)),)),
        examples=(Example("Save it", "зачувај го", "button"),),
        see=("open",),
        decided=Decision("Martin", "2026-12-28"),
    )


def test_optional_fields_may_be_absent(make_entry: Callable[[str], Entry]) -> None:
    entry = make_entry("")
    assert (entry.keep_english, entry.context, entry.evidence, entry.decided) == (False, "", None, None)
    assert (entry.forms, entry.rejected, entry.examples, entry.see) == ((), (), (), ())
