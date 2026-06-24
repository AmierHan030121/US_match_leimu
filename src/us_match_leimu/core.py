import json
import re
from pathlib import Path
from typing import Any, Iterable, Union


ID_RE = re.compile(r"\b\d{5,}(?::\d{5,}){0,2}\b")
FILENAME_RE = re.compile(r"^categories_([A-Za-z]{2})仅三列_去重\.xlsx$")


def parse_station_code(path: Union[str, Path]) -> str:
    name = Path(path).name
    match = FILENAME_RE.match(name)
    if not match:
        raise ValueError(f"Cannot parse station code from filename: {name}")
    return match.group(1).upper()


def split_category_id(category_id: Any) -> tuple[str, str, str]:
    if category_id is None:
        return "", "", ""
    parts = [part.strip() for part in str(category_id).strip().split(":") if part.strip()]
    return tuple((parts + ["", "", ""])[:3])


def discover_category_files(input_dir: Union[str, Path], include_us: bool = False) -> list[Path]:
    root = Path(input_dir)
    files: list[Path] = []
    for path in root.glob("categories_*仅三列_去重.xlsx"):
        if path.name.startswith("~$"):
            continue
        station = parse_station_code(path)
        if station == "US" and not include_us:
            continue
        files.append(path)
    return sorted(files, key=lambda item: item.name)


def extract_match_id(response: Any) -> str:
    for text in _walk_text(response):
        from_json = _extract_from_json_text(text)
        if from_json:
            return from_json
        match = ID_RE.search(text)
        if match:
            return match.group(0)
    return ""


def _walk_text(value: Any) -> Iterable[str]:
    if value is None:
        return
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key in ("id", "content", "answer", "text", "output", "response"):
            if key in value:
                yield from _walk_text(value[key])
        for key, item in value.items():
            if key not in {"id", "content", "answer", "text", "output", "response"}:
                yield from _walk_text(item)
    elif isinstance(value, list):
        for item in value:
            yield from _walk_text(item)


def _extract_from_json_text(text: str) -> str:
    text = text.strip()
    if not text or text[0] not in "[{":
        return ""
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        return ""
    for item in _walk_text(parsed):
        match = ID_RE.fullmatch(item.strip()) or ID_RE.search(item)
        if match:
            return match.group(0)
    return ""
