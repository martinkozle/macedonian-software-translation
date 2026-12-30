import pytest

from mktext.findings import BilingualError
from mktext.language import require_macedonian
from mktext.translation import TextPair

MACEDONIAN = ["Додај", "Избриши", "Отвори"]


def pairs(*translations: str) -> list[TextPair]:
    return [TextPair("key", "Add", translation) for translation in translations]


@pytest.mark.parametrize(
    ("translations", "declared"),
    [
        pytest.param(MACEDONIAN, "mk", id="macedonian"),
        pytest.param(MACEDONIAN, "", id="no-language-in-the-file"),
        pytest.param(MACEDONIAN, "en", id="wrong-language-in-the-file"),
        pytest.param(["Immich", *MACEDONIAN], "", id="with-a-name"),
        pytest.param(["Add", "Add", ""], "", id="nothing-translated"),
        pytest.param(["Immich"], "mk_MK", id="only-a-name"),
        pytest.param([*MACEDONIAN * 20, "Русский"], "mk", id="name-of-a-language"),
    ],
)
def test_macedonian(translations: list[str], declared: str) -> None:
    require_macedonian(pairs(*translations), declared)


@pytest.mark.parametrize(
    ("translations", "declared", "message"),
    [
        pytest.param(
            ["Hinzufügen"], "de", "Преводот не е на македонски; во датотеката пишува de", id="german"
        ),
        pytest.param(["Hinzufügen"], "", "Преводот не е на македонски", id="no-language-in-the-file"),
        pytest.param(
            ["Hinzufügen"] * 10, "mk", "Преводот не е на македонски", id="wrong-language-in-the-file"
        ),
        pytest.param(["Добавить", "Удалить", "Выход"], "", "Преводот не е на македонски", id="russian"),
        pytest.param(
            ["Hinzufügen"] * 60 + ["Русский"],
            "de-DE",
            "Преводот не е на македонски; во датотеката пишува de",
            id="with-a-name-in-cyrillic",
        ),
    ],
)
def test_other_language(translations: list[str], declared: str, message: str) -> None:
    with pytest.raises(BilingualError, match="not in Macedonian") as raised:
        require_macedonian(pairs(*translations), declared)
    assert raised.value.message.macedonian == message
