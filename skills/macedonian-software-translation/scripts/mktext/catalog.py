"""The rules with their levels and titles.

Those about a pattern are in wording.py and grammar.py, and those about terms are made from the glossary.
"""

from __future__ import annotations

from mktext.findings import Level, Message, Rule


def _error(english: str, macedonian: str) -> Rule:
    return Rule(Level.ERROR, Message(english, macedonian))


def _warning(english: str, macedonian: str) -> Rule:
    return Rule(Level.WARNING, Message(english, macedonian))


# placeholders and tags
MISSING_PLACEHOLDER = _error("Missing placeholder", "Недостасува резервирано место")
EXTRA_PLACEHOLDER = _error(
    "Placeholder that the English does not have", "Резервирано место што го нема во англискиот"
)
PLACEHOLDER_ORDER = _error("Placeholders in another order", "Резервирани места во друг редослед")
DIFFERENT_TAGS = _error("Tags differ from the English", "Ознаките се разликуваат од англиските")

# ICU messages, plural forms and files
BROKEN_ICU = _error("Broken ICU message", "Неисправна ICU-порака")
UNKNOWN_BRANCH = _error("Branch that the English does not have", "Гранка што ја нема во англискиот")
UNKNOWN_FORM = _error("Form that Macedonian does not have", "Форма што ја нема во македонскиот")
NO_FORM_OTHER = _error("The form „other“ is missing", "Недостасува формата „other“")
NO_FORM_ONE = _warning("The form „one“ is missing", "Недостасува формата „one“")
ONE_WITHOUT_NUMBER = _error("The form „one“ has no number", "Формата „one“ е без број")
PLURAL_HEADER = _warning("Wrong plural rule in the header", "Погрешно правило за множина во заглавието")
UNKNOWN_KEY = _error("Key that the English file does not have", "Клуч што го нема во англиската датотека")

# letters and words
LOOSE_ACCENT = _error("Accent separate from its letter", "Надреден знак одвоен од буквата")
MIXED_ALPHABETS = _error("Latin and Cyrillic mixed", "Измешани латиница и кирилица")
FOREIGN_LETTER = _error("Letter that Macedonian does not have", "Буква што ја нема во македонската азбука")
LATIN_VOWEL = _error("Word typed with a Latin letter", "Збор напишан со латинична буква")
ENGLISH_WORDS = _warning("English words left", "Останати англиски зборови")
UNTRANSLATED = _warning("Text still in English", "Текстот сѐ уште е на англиски")

# punctuation, spaces and capitals
QUOTATION_MARKS = _warning("Wrong quotation marks", "Погрешни наводници")
MISSING_END_SIGN = _warning("Missing sign at the end", "Недостасува знак на крајот")
EXTRA_END_SIGN = _warning("Extra sign at the end", "Непотребен знак на крајот")
MISSING_FULL_STOP = _warning("Missing full stop at the end", "Недостасува точка на крајот")
EXTRA_FULL_STOP = _warning("Extra full stop at the end", "Непотребна точка на крајот")
EXTRA_EXCLAMATION_MARK = _warning("Extra exclamation mark", "Непотребен извичник")
OUTER_SPACES = _error("Spaces at the start or the end", "Празни места на почетокот или на крајот")
SMALL_FIRST_LETTER = _warning("Small first letter", "Мала почетна буква")
