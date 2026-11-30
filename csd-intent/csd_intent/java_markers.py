"""Reads @Intent markers from Java test sources.

A claim is attested by an ``@Intent("INT-...")`` annotation on a method that also
carries a test annotation of its framework (``@Test`` and its JUnit Jupiter
siblings) and is declared in a top-level type or in a nested class marked
``@Nested``, the classes JUnit Jupiter runs. A method of any other nested class, or of
an anonymous or a local class, is never collected by a runner, so its marker is not
read. The source is tokenized first, so a marker inside a comment, a string or a
text block is never read.
"""

from __future__ import annotations

import re

__all__ = [
    "JAVA_TEST_ANNOTATIONS",
    "collect_java_markers",
]

# The annotations that make a method a test. A marker counts only beside one of
# them, as a Python marker counts only on a ``test_`` function: a method no runner
# collects attests nothing. Matched by simple name, so JUnit 4 and TestNG ``@Test``
# qualify as well.
JAVA_TEST_ANNOTATIONS = frozenset(
    {"Test", "ParameterizedTest", "RepeatedTest", "TestFactory", "TestTemplate"}
)

_MARKER = "Intent"
_CLAIM_ID_RE = re.compile(r"INT-[A-Z0-9-]+")

# Comments, literals, names and the punctuation a declaration header is made of.
# Whitespace and every other character fall between matches and are dropped. A
# comment or a text block left open runs to the end of the file, a string or a
# character literal left open to the end of its line, so every character is read
# once whatever the input.
_TOKEN_RE = re.compile(
    r"""
      (?P<comment>//[^\n]*|/\*[\s\S]*?(?:\*/|\Z))
    | (?P<text_block>\"\"\"(?:\\[\s\S]?|[^\\])*?(?:\"\"\"|\Z))
    | (?P<string>"(?:[^"\\\n]|\\.?)*"?)
    | (?P<char>'(?:[^'\\\n]|\\.?)*'?)
    | (?P<number>\d[\w.]*)
    | (?P<name>[^\W\d][\w$]*|\$[\w$]*)
    | (?P<punct>[@(){};=.])
    """,
    re.VERBOSE,
)

_MODIFIERS = frozenset(
    {
        "public",
        "protected",
        "private",
        "static",
        "final",
        "abstract",
        "default",
        "synchronized",
        "native",
        "strictfp",
    }
)
_MODIFIER_TOKENS = frozenset(("name", modifier) for modifier in _MODIFIERS)

# A header that reaches one of these before a parameter list declares a type, a
# field or a block: it is no method.
_HEADER_ENDS = frozenset({"{", "}", ";", "="})

# A brace that follows one of these and the type's name opens a type body.
_TYPE_KEYWORDS = frozenset({"class", "interface", "enum", "record"})

# The annotation that makes JUnit Jupiter run the tests of a nested class.
_NESTED = "Nested"

_Token = tuple[str, str]


def collect_java_markers(text: str) -> list[tuple[str, str]]:
    """Return ``(claim_id, method_name)`` for every marker on a test method in ``text``."""
    tokens: list[_Token] = [
        (match.lastgroup or "", match.group())
        for match in _TOKEN_RE.finditer(text)
        if match.lastgroup != "comment"
    ]
    found: list[tuple[str, str]] = []
    # One entry per open brace: True for the body of a type whose tests a runner
    # collects (a top-level type, or a nested class marked @Nested inside one), False
    # for any other block. A method counts only while every enclosing brace is True.
    braces: list[bool] = []
    type_pending = False
    nested_pending = False
    # The index of the type keyword that ends a header carrying @Nested.
    nested_at = -1
    i = 0
    while i < len(tokens):
        if _starts_annotation(tokens, i):
            annotations, claim_ids, i = _read_header(tokens, i)
            method, i = _read_method_name(tokens, i)
            if method is None and _NESTED in annotations:
                nested_at = i
            if method and claim_ids and annotations & JAVA_TEST_ANNOTATIONS and braces and all(braces):
                found.extend((claim_id, method) for claim_id in claim_ids)
            continue
        token = tokens[i]
        if token == ("punct", "{"):
            braces.append(type_pending and (not braces or nested_pending))
            type_pending = nested_pending = False
        elif token == ("punct", "}"):
            if braces:
                braces.pop()
        elif token == ("punct", ";"):
            type_pending = nested_pending = False
        elif _declares_type(tokens, i):
            type_pending = True
            nested_pending = nested_at == i
        i += 1
    return found


def _read_header(tokens: list[_Token], i: int) -> tuple[set[str], list[str], int]:
    """Read a declaration's annotations and modifiers, in any order, from ``tokens[i]``."""
    annotations: set[str] = set()
    claim_ids: list[str] = []
    while i < len(tokens):
        if _starts_annotation(tokens, i):
            name, arguments, i = _read_annotation(tokens, i)
            annotations.add(name)
            if name == _MARKER:
                claim_ids.extend(_claim_ids(arguments))
        elif tokens[i] in _MODIFIER_TOKENS:
            i += 1
        else:
            break
    return annotations, claim_ids, i


def _declares_type(tokens: list[_Token], i: int) -> bool:
    """Is ``tokens[i]`` a type keyword followed by the type's name?

    ``Foo.class`` is a literal, and ``record`` is also an ordinary name, as in
    ``record instanceof Foo``.
    """
    kind, value = tokens[i]
    if kind != "name" or value not in _TYPE_KEYWORDS:
        return False
    if i > 0 and tokens[i - 1] == ("punct", "."):
        return False
    return i + 1 < len(tokens) and tokens[i + 1][0] == "name" and tokens[i + 1][1] != "instanceof"


def _starts_annotation(tokens: list[_Token], i: int) -> bool:
    """Is ``tokens[i]`` the ``@`` of an annotation in use (``@interface`` declares one)?"""
    if tokens[i] != ("punct", "@") or i + 1 >= len(tokens):
        return False
    kind, value = tokens[i + 1]
    return kind == "name" and value != "interface"


def _read_annotation(tokens: list[_Token], i: int) -> tuple[str, list[_Token], int]:
    """Read the annotation at ``tokens[i]``: its simple name, its argument tokens, the next index."""
    i += 1
    name = tokens[i][1]
    i += 1
    # A qualified name: the simple name is its last segment.
    while i + 1 < len(tokens) and tokens[i] == ("punct", ".") and tokens[i + 1][0] == "name":
        name = tokens[i + 1][1]
        i += 2
    arguments: list[_Token] = []
    if i < len(tokens) and tokens[i] == ("punct", "("):
        depth = 0
        while i < len(tokens):
            token = tokens[i]
            i += 1
            if token == ("punct", "("):
                depth += 1
            elif token == ("punct", ")"):
                depth -= 1
                if depth == 0:
                    break
            arguments.append(token)
    return name, arguments, i


def _claim_ids(arguments: list[_Token]) -> list[str]:
    """The claim ids among an ``@Intent`` annotation's string literals."""
    ids: list[str] = []
    for kind, value in arguments:
        if kind == "string" and len(value) > 1 and value.endswith('"') and _CLAIM_ID_RE.fullmatch(value[1:-1]):
            ids.append(value[1:-1])
    return ids


def _read_method_name(tokens: list[_Token], i: int) -> tuple[str | None, int]:
    """Read past a header's type to the name before its parameter list.

    Returns ``(None, index)`` when the header declares something other than a method;
    the index is then the token that ends the header, a brace or a type keyword, left
    for the caller to read.
    """
    previous: _Token | None = None
    while i < len(tokens):
        if _starts_annotation(tokens, i):
            # An annotation on the return type; its own parentheses are no parameter list.
            _, _, i = _read_annotation(tokens, i)
            continue
        token = tokens[i]
        if token[0] == "punct" and token[1] in _HEADER_ENDS:
            return None, i
        if _declares_type(tokens, i):
            return None, i
        if token == ("punct", "("):
            if previous is not None and previous[0] == "name":
                return previous[1], i + 1
            return None, i + 1
        previous = token
        i += 1
    return None, i
