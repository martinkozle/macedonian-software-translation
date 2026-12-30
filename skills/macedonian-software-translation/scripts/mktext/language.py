"""Find out that a translation is not in Macedonian, before it is checked as if it were."""

from __future__ import annotations

import re
from collections.abc import Iterable, Sequence

from mktext.findings import BilingualError
from mktext.letters import ALPHABET, letters_of
from mktext.translation import TextPair

_LEAST_CYRILLIC = 0.02
"""The part of the texts with a Cyrillic letter. A list of languages has a few in any translation."""
_MOST_FOREIGN = 0.04
"""The part of the texts with a Cyrillic letter that Macedonian does not have, such as „ы“ or „ћ“."""
_FEW_TEXTS = 10
"""So few texts can be names and code only. Then the language that the file gives is believed."""
_MACEDONIAN_CODE = re.compile(r"mkd?(?![a-z])", re.IGNORECASE)
_OTHER_CODE = re.compile(r"[a-z]{2,3}(?![a-z])", re.IGNORECASE)


def require_macedonian(pairs: Iterable[TextPair], declared: str) -> None:
    """Raise BilingualError if the translations are in another language. `declared` is what the file says."""
    texts = [pair.macedonian for pair in pairs if pair.macedonian and pair.macedonian != pair.english]
    says_macedonian = bool(_MACEDONIAN_CODE.match(declared))
    if not texts or _is_macedonian(texts) or (says_macedonian and len(texts) < _FEW_TEXTS):
        return
    code = None if says_macedonian else _OTHER_CODE.match(declared)
    raise BilingualError(
        "the translation is not in Macedonian" + (f"; the file says {code[0]}" if code else ""),
        "Преводот не е на македонски" + (f"; во датотеката пишува {code[0]}" if code else ""),
    )


def _is_macedonian(texts: Sequence[str]) -> bool:
    letters = [found for found in (letters_of("CYRILLIC", text) for text in texts) if found]
    foreign = sum(not ALPHABET.issuperset("".join(found).lower()) for found in letters)
    return len(letters) >= _LEAST_CYRILLIC * len(texts) and foreign <= _MOST_FOREIGN * len(texts)
