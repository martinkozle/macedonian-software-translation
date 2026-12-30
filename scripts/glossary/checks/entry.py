"""Rules for one entry on its own."""

from collections.abc import Collection, Iterator

from glossary.checks.suggestion import did_you_mean
from glossary.findings import Problem, error, warning
from glossary.model import Confidence, Entry, Era, Evidence, Precedent, RejectionLevel, SourceKind
from glossary.text import has_word, mixed_scripts, normalized
from glossary.verbs import verb_of

# Later translations may be AI output and are no independent evidence.
CUTOFF = "2022-11-30"


def check_entry(entry: Entry, known_sources: Collection[str]) -> Iterator[Problem]:
    yield from _kept_english(entry)
    yield from _confidence(entry)
    for precedent in entry.precedents:
        yield from _precedent_source(precedent, known_sources)
        yield from _precedent_date(precedent)
    if entry.evidence:
        yield from _evidence_kinds(entry.evidence)
        yield from _evidence_sources(entry.evidence, known_sources)
    yield from _preferred_and_rejected(entry)
    yield from _scripts(entry)
    yield from _verb_forms(entry)
    yield from _examples(entry)


def _kept_english(entry: Entry) -> Iterator[Problem]:
    if entry.keep_english and normalized(entry.macedonian) != normalized(entry.english):
        yield warning("keep_english is true but mk differs from en")


def _confidence(entry: Entry) -> Iterator[Problem]:
    if entry.confidence is Confidence.HIGH and not entry.precedents:
        yield warning("high confidence without a precedent")


def _precedent_source(precedent: Precedent, known_sources: Collection[str]) -> Iterator[Problem]:
    if precedent.source not in known_sources:
        suggestion = did_you_mean(precedent.source, known_sources)
        yield error(f"unknown source '{precedent.source}'{suggestion}")


def _precedent_date(precedent: Precedent) -> Iterator[Problem]:
    if not precedent.date:
        return
    name = f"precedent {precedent.source} {precedent.id}"
    if precedent.era not in (Era.BEFORE, Era.AFTER):
        yield error(f"{name}: a date needs the era before or after")
        return
    # The date may be only a year or a month, so compare as much of the cut-off.
    is_later = precedent.date > CUTOFF[: len(precedent.date)]
    if is_later != (precedent.era is Era.AFTER):
        yield error(f"{name}: date {precedent.date} does not fit the era {precedent.era.value}")


def _evidence_kinds(evidence: Evidence) -> Iterator[Problem]:
    kinds = [item.kind for item in evidence.by_kind]
    if len(kinds) != len(set(kinds)):
        yield error("evidence: a kind of source occurs twice; put its finding in one place")
    if kinds != sorted(kinds, key=list(SourceKind).index):
        yield warning("evidence: the kinds are not in the order of schema.json")


def _evidence_sources(evidence: Evidence, known_sources: Collection[str]) -> Iterator[Problem]:
    for item in evidence.by_kind:
        for source in item.sources:
            if source not in known_sources:
                yield error(f"evidence: unknown source '{source}'")
        # The finding for software rests on counts.tsv, not on single sources.
        if not item.sources and item.kind is not SourceKind.SOFTWARE:
            yield warning(f"evidence: '{item.kind.value}' names no source")


def _preferred_and_rejected(entry: Entry) -> Iterator[Problem]:
    for rejected in entry.rejected:
        if normalized(rejected.term) == normalized(entry.macedonian):
            yield error(f"'{rejected.term}' is both preferred and rejected")


def _scripts(entry: Entry) -> Iterator[Problem]:
    for problem in mixed_scripts(entry.macedonian):
        yield error(f"mk: {problem}")
    for form in entry.forms:
        for problem in mixed_scripts(form.text or ""):
            yield error(f"forms.{form.name}: {problem}")


def _verb_forms(entry: Entry) -> Iterator[Problem]:
    """The forms that the grammar checks of the skill need, once the entry gives any imperative."""
    given = {form.name for form in entry.forms}
    is_complete = given >= {"perfective", "imperfective"}
    if entry.part_of_speech == "verb" and "user_form" in given and not (is_complete or verb_of(entry)):
        yield warning("forms: verbs.tsv needs both the perfective and the imperfective")


def _examples(entry: Entry) -> Iterator[Problem]:
    wrong_terms = [rejected.term for rejected in entry.terms_rejected_as(RejectionLevel.ERROR)]
    for number, example in enumerate(entry.examples):
        place = f"examples[{number}]"
        text = example.macedonian
        for problem in mixed_scripts(text):
            yield error(f"{place}: {problem}")
        for term in wrong_terms:
            if has_word(term, text):
                yield error(f"{place}: uses '{term}', which this entry marks as an error")
        if '"' in text or "”" in text:
            yield warning(f"{place}: use the quotation marks „ and “")
        if "..." in text:
            yield warning(f"{place}: use the single character …")
