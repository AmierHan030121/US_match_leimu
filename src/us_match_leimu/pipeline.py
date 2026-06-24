import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Protocol, Union

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, Side

from .core import discover_category_files, extract_match_id, parse_station_code, split_category_id


class KnowledgeClient(Protocol):
    def chat(self, query: str) -> Any:
        ...


@dataclass(frozen=True)
class MatchResult:
    processed: int
    matched: int
    failed: int


@dataclass(frozen=True)
class OutputRow:
    station: str
    source_id: str
    us_id: str


class JsonCache:
    def __init__(self, path: Union[str, Path]):
        self.path = Path(path)
        self._data: Dict[str, str] = {}
        if self.path.exists():
            self._data = json.loads(self.path.read_text(encoding="utf-8"))

    def get(self, key: str) -> Optional[str]:
        return self._data.get(key)

    def set(self, key: str, value: str) -> None:
        self._data[key] = value
        self.save()

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(self._data, ensure_ascii=False, indent=2, sort_keys=True),
            encoding="utf-8",
        )


class DryRunClient:
    def chat(self, query: str) -> Any:
        return {"answer": ""}


def run_matching(
    input_dir: Union[str, Path],
    output: Union[str, Path],
    client: KnowledgeClient,
    cache: Optional[JsonCache] = None,
    limit: Optional[int] = None,
    include_us: bool = False,
) -> MatchResult:
    rows: List[OutputRow] = []
    processed = 0
    matched = 0
    failed = 0

    for path in discover_category_files(input_dir, include_us=include_us):
        station = parse_station_code(path)
        for item in read_category_rows(path):
            if limit is not None and processed >= limit:
                write_output(output, rows)
                return MatchResult(processed=processed, matched=matched, failed=failed)

            source_id = str(item["id"]).strip()
            query = str(item["nodeLabelPathLocale"]).strip()
            cache_key = f"{station}|{source_id}|{query}"
            us_id = cache.get(cache_key) if cache else None

            if us_id is None:
                response = client.chat(query)
                us_id = extract_match_id(response)
                if cache is not None and us_id:
                    cache.set(cache_key, us_id)

            rows.append(OutputRow(station=station, source_id=source_id, us_id=us_id))
            processed += 1
            if us_id:
                matched += 1
            else:
                failed += 1

    write_output(output, rows)
    return MatchResult(processed=processed, matched=matched, failed=failed)


def read_category_rows(path: Union[str, Path]) -> List[Dict[str, str]]:
    file_path = Path(path)
    wb = load_workbook(file_path, read_only=True, data_only=True)
    ws = wb.active
    rows_iter = ws.iter_rows(values_only=True)
    try:
        headers = [str(value).strip() if value is not None else "" for value in next(rows_iter)]
    except StopIteration:
        return []
    _validate_input_columns(file_path, headers)
    indexes = {name: headers.index(name) for name in ("id", "nodeLabelPathLocale")}
    records: List[Dict[str, str]] = []
    for row in rows_iter:
        if row is None:
            continue
        source_id = _cell_to_text(row[indexes["id"]] if indexes["id"] < len(row) else "")
        query = _cell_to_text(row[indexes["nodeLabelPathLocale"]] if indexes["nodeLabelPathLocale"] < len(row) else "")
        if not source_id and not query:
            continue
        records.append({"id": source_id, "nodeLabelPathLocale": query})
    return records


def write_output(path: Union[str, Path], rows: List[OutputRow]) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "交付物2"

    ws.merge_cells("B1:D1")
    ws.merge_cells("E1:G1")
    ws["A1"] = "站点"
    ws["B1"] = "原站点"
    ws["E1"] = "美国站点"
    headers = ["", "id_level1", "id_level2", "id_level3", "id_level1", "id_level2", "id_level3"]
    for col, value in enumerate(headers, start=1):
        ws.cell(row=2, column=col, value=value)

    for index, row in enumerate(rows, start=3):
        source_levels = split_category_id(row.source_id)
        us_levels = split_category_id(row.us_id)
        values = [row.station, *source_levels, *us_levels]
        for col, value in enumerate(values, start=1):
            ws.cell(row=index, column=col, value=value)

    _format_sheet(ws)
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)


def _validate_input_columns(path: Path, headers: List[str]) -> None:
    missing = {"id", "nodeLabelPathLocale"} - set(headers)
    if missing:
        raise ValueError(f"{path} missing required columns: {', '.join(sorted(missing))}")


def _cell_to_text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _format_sheet(ws) -> None:
    thin = Side(style="thin", color="000000")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for row in ws.iter_rows():
        for cell in row:
            cell.border = border
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.font = Font(name="Arial", bold=cell.row <= 2)
    widths = {"A": 12, "B": 18, "C": 18, "D": 18, "E": 18, "F": 18, "G": 18}
    for col, width in widths.items():
        ws.column_dimensions[col].width = width
    ws.row_dimensions[1].height = 24
    ws.row_dimensions[2].height = 24
