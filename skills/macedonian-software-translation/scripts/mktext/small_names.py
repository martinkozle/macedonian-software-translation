"""Names that English writes with a capital letter everywhere and Macedonian does not."""

from __future__ import annotations

import re

_MONTHS = "January February March April May June July August September October November December".split()
_DAYS = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
_LANGUAGES = frozenset(
    "Afrikaans Albanian Arabic Armenian Azerbaijani Basque Belarusian Bengali Bosnian Breton Bulgarian "
    "Catalan Chinese Corsican Croatian Czech Danish Dutch English Esperanto Estonian Filipino Finnish "
    "French Galician Georgian German Greek Gujarati Hebrew Hindi Hungarian Icelandic Indonesian Irish "
    "Italian Japanese Kannada Kazakh Khmer Korean Kurdish Kyrgyz Lao Latin Latvian Lithuanian "
    "Luxembourgish Macedonian Malay Malayalam Maltese Marathi Mongolian Montenegrin Nepali Norwegian "
    "Occitan Pashto Persian Polish Portuguese Punjabi Romanian Romansh Russian Sanskrit Serbian Sinhala "
    "Slovak Slovenian Somali Spanish Swahili Swedish Tajik Tamil Tatar Telugu Thai Tibetan Turkish "
    "Turkmen Ukrainian Urdu Uzbek Vietnamese Welsh Yiddish Zulu".split()
)
_NAMES = _LANGUAGES.union(_MONTHS, _DAYS, (name[:3] for name in _MONTHS + _DAYS), ["Sept"])
_IN_BRACKETS = re.compile(r"\([^)]*\)")
_WORD = re.compile(r"[^\W\d_]+")


def is_small_name(english: str) -> bool:
    """Whether the text is only a month, a day or a language, or a format of a date such as "F j, Y"."""
    words = _WORD.findall(_IN_BRACKETS.sub(" ", english))
    return all(word in _NAMES or len(set(word)) == 1 for word in words)
