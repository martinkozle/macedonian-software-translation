"""The output of the two commands."""

import io
import sys


def use_utf8() -> None:
    """Print Cyrillic also on Windows, which uses another encoding for pipes."""
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8")
