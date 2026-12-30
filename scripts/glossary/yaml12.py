"""Reading YAML by the rules of version 1.2."""

import re

import yaml
from yaml.constructor import ConstructorError


class Yaml12Loader(yaml.SafeLoader):
    """Only true and false are booleans, dates stay strings, and a key that occurs twice is an error."""


def _construct_mapping(loader: Yaml12Loader, node: yaml.MappingNode) -> object:
    seen: set[str] = set()
    for key, _ in node.value:
        if not isinstance(key, yaml.ScalarNode):
            continue  # PyYAML itself reports a key that is a list or a mapping
        if key.value in seen:
            raise ConstructorError(None, None, f"duplicate key '{key.value}'", key.start_mark)
        seen.add(key.value)
    return loader.construct_mapping(node, deep=True)


Yaml12Loader.yaml_implicit_resolvers = {
    first_letter: [(tag, pattern) for tag, pattern in resolvers if not tag.endswith((":bool", ":timestamp"))]
    for first_letter, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}
Yaml12Loader.add_implicit_resolver("tag:yaml.org,2002:bool", re.compile(r"^(?:true|false)$"), list("tf"))
Yaml12Loader.add_constructor("tag:yaml.org,2002:map", _construct_mapping)


def parse_yaml(text: str) -> object:
    return yaml.load(text, Yaml12Loader)
