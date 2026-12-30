"""Runs the checker of the skill for the web page and gives the result as JSON.

In the browser the page calls `review_as_json`. The build runs this file as a script for the example.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path

from mktext.findings import BilingualError, Level, Message
from mktext.review import review_files


def review_as_json(paths: Sequence[str]) -> str:
    """The fields of a Review, or only `problem`, the reason why the files cannot be read."""
    try:
        review = review_files([Path(path) for path in paths])
    except BilingualError as error:
        return _to_json({"problem": asdict(error.message)})
    except (OSError, ValueError) as error:
        return _to_json({"problem": asdict(Message(str(error), str(error)))})
    return _to_json(asdict(review))


def _to_json(content: dict[str, object]) -> str:
    return json.dumps(content, default=_level_name, ensure_ascii=False)


def _level_name(value: object) -> str:
    if isinstance(value, Level):
        return value.value
    raise TypeError(f"{type(value).__name__} has no form in JSON")


if __name__ == "__main__":
    sys.stdout.buffer.write(review_as_json(sys.argv[1:]).encode())
