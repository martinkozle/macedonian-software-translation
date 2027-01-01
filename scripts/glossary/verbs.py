"""The forms of the verbs, for the grammar checks of the skill."""

from glossary.model import Entry, Glossary, Verb

_SHORT_PRONOUNS = frozenset({"се", "го", "ја", "ги"})


def all_verbs(glossary: Glossary) -> list[Verb]:
    """Each verb once: those of the entries and those of verbs.yaml."""
    of_entries = [verb for entry in glossary.entries() if (verb := verb_of(entry))]
    by_imperative = {verb.imperative: verb for verb in (*glossary.other_verbs, *of_entries)}
    return sorted(by_imperative.values(), key=lambda verb: verb.imperative)


def verb_of(entry: Entry) -> Verb | None:
    """The verb of an entry without its object: „прекини“ for „прекини ја врската“.

    None if a form is not given, if the term is a pair such as „вклучи/исклучи“, or if the button already has
    the plural, as „дознајте повеќе“ does.
    """
    if entry.part_of_speech != "verb":
        return None
    forms = {form.name: form.text or "" for form in entry.forms}
    imperative = _verb_in(forms.get("imperative", entry.macedonian))
    imperative_plural = _verb_in(forms.get("user_form", ""))
    perfective = _verb_in(forms.get("perfective", ""))
    imperfective = _verb_in(forms.get("imperfective", ""))
    if imperative in (imperfective, f"{imperfective}ј"):
        # The button has the imperfective verb: „печати“, „следи“, „прелистувај“.
        perfective = imperfective
    words = (imperative, imperative_plural, perfective, imperfective)
    if imperative == imperative_plural or not all(word.isalpha() for word in words):
        return None
    return Verb(*words)


def _verb_in(phrase: str) -> str:
    """„прекине“ in „ја прекине врската“, or "" if the phrase is empty. The checker looks for lowercase."""
    return next((word for word in phrase.lower().split() if word not in _SHORT_PRONOUNS), "")
