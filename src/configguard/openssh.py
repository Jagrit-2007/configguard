"""Read the OpenSSH settings used by the V1 baseline."""

import re
from dataclasses import dataclass

_BASELINE_DIRECTIVES = frozenset(
    {"permitemptypasswords", "permitrootlogin", "passwordauthentication", "pubkeyauthentication"}
)
_DIRECTIVE = re.compile(r"([A-Za-z][A-Za-z0-9]*)(?:[ \t]*=[ \t]*|[ \t]+|$)(.*)")
_VALUE = re.compile(r'(?:"([^"\\]+)"|([^\s#"\'\\]+))(?:[ \t]+#.*)?')


@dataclass(frozen=True)
class Directive:
    name: str
    value: str
    line: int
    match_line: int | None


@dataclass(frozen=True)
class ParseWarning:
    line: int
    message: str


@dataclass(frozen=True)
class OpenSSHConfig:
    source: str
    directives: tuple[Directive, ...]
    warnings: tuple[ParseWarning, ...]


def parse_openssh(text: str, *, source: str) -> OpenSSHConfig:
    """Record baseline directives without resolving includes, defaults, or Match rules."""
    directives: list[Directive] = []
    warnings: list[ParseWarning] = []
    seen: set[tuple[str, int | None]] = set()
    match_line: int | None = None

    for line, raw in enumerate(text.splitlines(), start=1):
        content = raw.strip(" \t")
        if not content or content.startswith("#"):
            continue

        directive = _DIRECTIVE.fullmatch(content)
        if directive is None:
            warnings.append(ParseWarning(line, "Unsupported directive syntax"))
            continue

        name, arguments = directive.groups()
        name = name.lower()
        if name == "match":
            match_line = line
            warnings.append(ParseWarning(line, "Match conditions are not evaluated"))
        elif name == "include":
            warnings.append(ParseWarning(line, "Include files are not read"))
        elif name in _BASELINE_DIRECTIVES:
            value = _VALUE.fullmatch(arguments)
            if value is None:
                warnings.append(ParseWarning(line, f"Expected a single value for {name}"))
                continue

            key = (name, match_line)
            if key in seen:
                warnings.append(ParseWarning(line, f"Duplicate directive: {name}"))
            seen.add(key)
            directives.append(Directive(name, value[1] or value[2], line, match_line))

    return OpenSSHConfig(source, tuple(directives), tuple(warnings))
