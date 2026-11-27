"""Answer checking by normalised text match (no code is executed)."""

from __future__ import annotations

import re

_WS = re.compile(r"\s+")
# Remove spaces unless they sit between two word characters ("return x" keeps its space,
# "a + b" becomes "a+b").
_SPACE_NEAR_SYMBOL = re.compile(r"(?<=\W) | (?=\W)")


def normalize(code: str, lang: str | None = None) -> str:
    text = code.strip().replace("−", "-")
    text = text.replace("‘", "'").replace("’", "'").replace("“", '"').replace("”", '"')
    if lang == "python":
        # Python treats 'x' and "x" the same.
        text = text.replace("'", '"')
    text = _WS.sub(" ", text)
    # Apply twice so runs like "a ( b" fully collapse.
    text = _SPACE_NEAR_SYMBOL.sub("", text)
    text = _SPACE_NEAR_SYMBOL.sub("", text)
    return text


def matches(user: str, accepted: list[str] | str, lang: str | None = None) -> bool:
    if isinstance(accepted, str):
        accepted = [accepted]
    got = normalize(user, lang)
    return bool(got) and any(got == normalize(a, lang) for a in accepted)


def is_ordered(user_order: list[int]) -> bool:
    """user_order holds original step indexes in the order the user arranged them."""
    return user_order == sorted(user_order)
