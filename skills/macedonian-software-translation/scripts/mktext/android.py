"""Read and pair the strings.xml files of Android."""

from __future__ import annotations

import re
from collections import defaultdict
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, replace
from xml.etree.ElementTree import Element

from mktext import catalog
from mktext.android_text import read_string
from mktext.findings import BilingualError, Message
from mktext.plurals import PLURAL_FORMS, english_for_one, wrong_form
from mktext.translation import LocatedFinding, TextPair, Translation, unknown_key
from mktext.xml_tree import local_name, parse_xml

_REFERENCE = re.compile(r"[@?](?:[\w.]+:)?\w+/[\w.]+")


@dataclass(frozen=True)
class AndroidText:
    key: str
    """The name of the resource, with the number of the item in a <string-array>."""
    text: str
    quantity: str = ""
    """Such as "one"; empty outside <plurals>."""
    is_translatable: bool = True

    @property
    def full_key(self) -> str:
        return f"{self.key} [{self.quantity}]" if self.quantity else self.key


def parse_android(source: bytes) -> list[AndroidText]:
    root = parse_xml(source)
    if local_name(root) != "resources":
        raise BilingualError(
            "an .xml file has to be an Android file with a <resources> element",
            "Датотеката .xml треба да е од Android, со елемент <resources>",
        )
    return [text for resource in root for text in _texts(resource)]


def _texts(resource: Element) -> Iterator[AndroidText]:
    product = resource.get("product", "")
    key = resource.get("name", "") + (f" ({product})" if product else "")
    is_translatable = resource.get("translatable", "").lower() != "false"
    kind = local_name(resource)
    if kind == "string":
        yield _read(resource, key, is_translatable=is_translatable)
    elif kind == "string-array":
        for index, item in enumerate(resource):
            yield _read(item, f"{key}[{index}]", is_translatable=is_translatable)
    elif kind == "plurals":
        for item in resource:
            yield _read(item, key, item.get("quantity", "other"), is_translatable=is_translatable)


def _read(element: Element, key: str, quantity: str = "", *, is_translatable: bool) -> AndroidText:
    is_reference = bool(_REFERENCE.fullmatch((element.text or "").strip()))  # such as @string/ok
    return AndroidText(key, read_string(element), quantity, is_translatable and not is_reference)


def compare_android(english: Sequence[AndroidText], macedonian: Sequence[AndroidText]) -> Translation:
    """Pair the texts by their names. Each plural form is compared with an English form."""
    english_texts = {text.full_key: text for text in english}
    pairs: list[TextPair] = []
    findings: list[LocatedFinding] = []
    for text in macedonian:
        source = english_texts.get(replace(text, quantity="other").full_key if text.quantity else text.key)
        if source is None:
            findings.append(unknown_key(text.key))
        elif text.text and text.is_translatable and source.is_translatable:
            one = english_texts.get(text.full_key, source)
            pair = TextPair(text.full_key, english_for_one(one.text, source.text), text.text)
            if text.quantity and text.quantity not in PLURAL_FORMS:
                findings.append(LocatedFinding(pair.key, wrong_form(), pair))
            else:
                pairs.append(pair)
    findings += _missing_forms(english_texts, macedonian)
    return Translation(
        pairs, list(dict.fromkeys(findings)), untranslated=_count_untranslated(english, macedonian)
    )


def _missing_forms(
    english: Mapping[str, AndroidText], macedonian: Iterable[AndroidText]
) -> Iterator[LocatedFinding]:
    """Each <plurals> needs "other", without which the app stops, and "one"."""
    forms: defaultdict[str, set[str]] = defaultdict(set)
    for text in macedonian:
        if text.quantity:
            forms[text.key].add(text.quantity)
    for key, quantities in forms.items():
        if "other" not in quantities:
            message = Message('there is no form "other"', "Нема форма „other“")
            yield LocatedFinding(key, catalog.NO_FORM_OTHER.finding(message, missing="other"))
        if "one" not in quantities and f"{key} [one]" in english:
            message = Message(
                'there is no form "one", which 1, 21, 31 and 101 need',
                "Нема форма „one“, а таа е потребна за 1, 21, 31 и 101",
            )
            yield LocatedFinding(key, catalog.NO_FORM_ONE.finding(message, missing="one"))


def _count_untranslated(english: Iterable[AndroidText], macedonian: Iterable[AndroidText]) -> int:
    translated = {text.full_key for text in macedonian if text.text or not text.is_translatable}
    return sum(
        text.full_key not in translated
        for text in english
        if text.text and text.is_translatable and text.quantity in PLURAL_FORMS | {""}
    )
