"""Links to the academic works that precedents name in their id."""

REPOSITORIES = {
    "ukim": "https://repository.ukim.mk/handle/20.500.12188/{number}",
    "ugd": "https://eprints.ugd.edu.mk/{number}/",
    "uklo": "https://eprints.uklo.edu.mk/id/eprint/{number}/",
}
REPOSITORY_OF_THESIS = {"ug": "ugd", "uk": "ukim"}
WORKS = {
    "mickoski2021": "https://repository.ukim.mk/handle/20.500.12188/16223",
    "mickoski2009": "http://imj.ukim.edu.mk/CMS/Upload/MAKEDONSKI-JAZIK-LX-2009.pdf",
    "nkz2015": "https://www.stat.gov.mk/KlasifikaciiNomenklaturi/NKZ_2015.pdf",
    "book:win95": "https://eprints.ugd.edu.mk/4230/",
    "book:itech": "https://ukim.edu.mk/wp-content/uploads/2025/06/internet_tehnologii.pdf",
}


def academic_work_url(precedent_id: str) -> str | None:
    """The page of a work. The note of the source "academic" in sources.yaml explains the ids."""
    kind, _, rest = precedent_id.partition(":")
    number = rest.split(":")[0]
    if kind == "thesis":  # thesis:ug12916 and thesis:uk17561
        kind, number = REPOSITORY_OF_THESIS.get(number[:2], ""), number[2:]
    if kind in REPOSITORIES:
        return REPOSITORIES[kind].format(number=number)
    if kind.startswith("F18"):  # a course
        return f"https://finki.ukim.mk/subject/{kind}/"
    return WORKS.get(kind) or WORKS.get(f"{kind}:{number}")
