from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
import re
from typing import Iterable


@dataclass(frozen=True)
class Finding:
    severity: str
    code: str
    message: str
    line: int | None = None

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class Report:
    path: str
    findings: tuple[Finding, ...]

    @property
    def errors(self) -> int:
        return sum(item.severity == "error" for item in self.findings)

    @property
    def warnings(self) -> int:
        return sum(item.severity == "warning" for item in self.findings)

    @property
    def passed(self) -> bool:
        return self.errors == 0

    def to_dict(self) -> dict[str, object]:
        return {
            "path": self.path,
            "passed": self.passed,
            "errors": self.errors,
            "warnings": self.warnings,
            "findings": [item.to_dict() for item in self.findings],
        }


def _normalise_heading(value: str) -> str:
    value = re.sub(r"[`*_]", "", value).strip().lower()
    value = value.replace("&", "and")
    return re.sub(r"\s+", " ", value)


def _parse_front_matter(lines: list[str]) -> tuple[dict[str, object], int]:
    if not lines or lines[0].strip() != "---":
        return {}, 0

    end = next((index for index, line in enumerate(lines[1:], 1) if line.strip() == "---"), -1)
    if end == -1:
        return {}, -1

    metadata: dict[str, object] = {}
    active_list: str | None = None
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        list_match = re.match(r"^\s*-\s+(.+?)\s*$", line)
        if list_match and active_list:
            current = metadata.setdefault(active_list, [])
            if isinstance(current, list):
                current.append(list_match.group(1).strip("'\""))
            continue
        key_match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*?)\s*$", line)
        if not key_match:
            active_list = None
            continue
        key, raw_value = key_match.groups()
        if raw_value:
            metadata[key] = raw_value.strip("'\"")
            active_list = None
        else:
            metadata[key] = []
            active_list = key
    return metadata, end


def _has_any_heading(headings: Iterable[str], candidates: Iterable[str]) -> bool:
    values = tuple(headings)
    return any(any(candidate in heading for candidate in candidates) for heading in values)


def check_model_card(path: str | Path) -> Report:
    card_path = Path(path)
    findings: list[Finding] = []

    if not card_path.exists():
        return Report(str(card_path), (Finding("error", "file-not-found", "Model card does not exist."),))
    if not card_path.is_file():
        return Report(str(card_path), (Finding("error", "not-a-file", "Expected a Markdown file."),))

    text = card_path.read_text(encoding="utf-8")
    lines = text.splitlines()
    metadata, front_matter_end = _parse_front_matter(lines)

    if front_matter_end == 0:
        findings.append(Finding("error", "missing-front-matter", "Add YAML front matter at the top of the card.", 1))
    elif front_matter_end == -1:
        findings.append(Finding("error", "unclosed-front-matter", "The YAML front matter is not closed.", 1))
    else:
        if not metadata.get("license"):
            findings.append(Finding("error", "missing-license", "Declare a license in the model card metadata.", 2))
        if not metadata.get("tags"):
            findings.append(Finding("warning", "missing-tags", "Add tags to improve discovery.", 2))
        if not metadata.get("language"):
            findings.append(Finding("warning", "missing-language", "Declare the model language when applicable.", 2))
        if not metadata.get("pipeline_tag"):
            findings.append(Finding("warning", "missing-pipeline-tag", "Declare pipeline_tag for clearer task discovery.", 2))

    headings = [
        _normalise_heading(match.group(1))
        for line in lines
        if (match := re.match(r"^#{2,3}\s+(.+?)\s*$", line))
    ]

    required_groups = (
        ("model-details", ("model details", "model description")),
        ("uses", ("uses", "intended use", "use cases")),
        ("limitations", ("limitations", "risks", "bias")),
        ("evaluation", ("evaluation", "metrics", "results")),
    )
    for code, candidates in required_groups:
        if not _has_any_heading(headings, candidates):
            findings.append(
                Finding("warning", f"missing-{code}", f"Add a section covering {candidates[0]}.")
            )

    if len(text.strip()) < 500:
        findings.append(Finding("warning", "card-too-short", "The model card is very short; add operational context."))

    placeholder_pattern = re.compile(r"\b(?:todo|tbd|fill this|your model|more information needed)\b", re.IGNORECASE)
    for number, line in enumerate(lines, 1):
        if placeholder_pattern.search(line):
            findings.append(Finding("warning", "placeholder-text", "Replace placeholder text before publication.", number))

    if not re.search(r"\b(?:contact|author|maintainer|github)\b", text, re.IGNORECASE):
        findings.append(Finding("warning", "missing-contact", "Add an author, maintainer, or contact link."))

    return Report(str(card_path), tuple(findings))

