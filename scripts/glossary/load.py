"""Reading sources.yaml and terms/*.yaml into the model."""

import json
from pathlib import Path
from typing import NamedTuple

import jsonschema
import yaml

from glossary.fields import Fields
from glossary.findings import Finding, error, in_whole_file
from glossary.model import Entry, Glossary, Source
from glossary.parsing import parse_entry, parse_source
from glossary.text import one_line
from glossary.yaml12 import parse_yaml

LONGEST_MESSAGE = 200


class LoadedGlossary(NamedTuple):
    glossary: Glossary
    findings: list[Finding]


class _LoadedSources(NamedTuple):
    sources: dict[str, Source]
    findings: list[Finding]


class _LoadedTopic(NamedTuple):
    entries: tuple[Entry, ...]
    findings: list[Finding]


def load_glossary(root: Path) -> LoadedGlossary:
    """Read the glossary. An entry that does not fit schema.json is reported and left out."""
    sources, findings = _load_sources(root / "sources.yaml")
    checker = _entry_checker(root / "schema.json")
    topics: dict[str, tuple[Entry, ...]] = {}
    for path in sorted((root / "terms").glob("*.yaml")):
        topic = _load_topic(path, checker)
        topics[path.name] = topic.entries
        findings += topic.findings
    if not topics:
        findings.append(in_whole_file("terms/", "no term files found"))
    return LoadedGlossary(Glossary(sources, topics), findings)


def _load_sources(path: Path) -> _LoadedSources:
    try:
        data = parse_yaml(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exception:
        return _LoadedSources({}, [in_whole_file(path.name, one_line(str(exception)))])
    if not isinstance(data, dict):
        return _LoadedSources({}, [in_whole_file(path.name, "expected a mapping of source ids")])
    return _LoadedSources(
        {str(source_id): parse_source(Fields(fields)) for source_id, fields in data.items()}, []
    )


def _entry_checker(schema_path: Path) -> jsonschema.Draft202012Validator:
    """A validator for one entry; schema.json itself describes a whole file."""
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    return jsonschema.Draft202012Validator({"$ref": "#/$defs/entry", "$defs": schema["$defs"]})


def _load_topic(path: Path, checker: jsonschema.Draft202012Validator) -> _LoadedTopic:
    try:
        data = parse_yaml(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exception:
        return _LoadedTopic((), [in_whole_file(path.name, f"does not parse: {one_line(str(exception))}")])
    if not isinstance(data, list) or not data:
        return _LoadedTopic((), [in_whole_file(path.name, "expected a list of entries")])
    entries: list[Entry] = []
    findings: list[Finding] = []
    for number, item in enumerate(data, 1):
        problems = sorted(checker.iter_errors(item), key=_path_in_entry)
        if problems:
            where = str(item.get("id", f"entry {number}")) if isinstance(item, dict) else f"entry {number}"
            findings += [Finding(path.name, where, error(_message(problem))) for problem in problems]
        else:
            entries.append(parse_entry(Fields(item)))
    return _LoadedTopic(tuple(entries), findings)


def _path_in_entry(problem: jsonschema.ValidationError) -> list[str]:
    return [str(step) for step in problem.absolute_path]


def _message(problem: jsonschema.ValidationError) -> str:
    place = ".".join(_path_in_entry(problem))
    if place == "decided" and problem.validator == "type":
        return "decided: status 'reviewed' needs by and on; every other status needs null"
    # A long message starts with the whole value; what is wrong with it comes last.
    message = problem.message if len(problem.message) < LONGEST_MESSAGE else problem.message[-160:]
    return f"{place}: {message}" if place else message
