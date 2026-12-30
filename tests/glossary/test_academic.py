import pytest

from glossary.exports.academic import academic_work_url


@pytest.mark.parametrize(
    ("precedent_id", "url"),
    [
        ("ukim:17555:p111:cluster", "https://repository.ukim.mk/handle/20.500.12188/17555"),
        ("ugd:3", "https://eprints.ugd.edu.mk/3/"),
        ("uklo:4", "https://eprints.uklo.edu.mk/id/eprint/4/"),
        ("thesis:ug12916:p5", "https://eprints.ugd.edu.mk/12916/"),
        ("thesis:uk17561", "https://repository.ukim.mk/handle/20.500.12188/17561"),
        ("mickoski2021:p5", "https://repository.ukim.mk/handle/20.500.12188/16223"),
        ("book:win95:p5", "https://eprints.ugd.edu.mk/4230/"),
        ("F18L3S1", "https://finki.ukim.mk/subject/F18L3S1/"),
        ("book:unknown", None),
        ("thesis:xx1", None),
        ("other", None),
    ],
)
def test_academic_work_url(precedent_id: str, url: str | None) -> None:
    assert academic_work_url(precedent_id) == url
