import json

from openpyxl import Workbook, load_workbook

from us_match_leimu.pipeline import JsonCache, MatchResult, run_matching


class FakeClient:
    def __init__(self):
        self.queries = []

    def chat(self, query):
        self.queries.append(query)
        return {"answer": "id: 248877031:15594959031:15594961031"}


def write_input_workbook(path, rows):
    wb = Workbook()
    ws = wb.active
    ws.append(["id", "nodeLabel", "nodeLabelPathLocale"])
    for row in rows:
        ws.append([row["id"], row["nodeLabel"], row["nodeLabelPathLocale"]])
    wb.save(path)


def test_run_matching_writes_required_excel_shape(tmp_path):
    input_dir = tmp_path / "三级类目"
    input_dir.mkdir()
    source = input_dir / "categories_UK仅三列_去重.xlsx"
    write_input_workbook(
        source,
        [
            {
                "id": "111:222:333",
                "nodeLabel": "Automotive:Agricultural Vehicle Parts & Equipment:Brakes & Accessories",
                "nodeLabelPathLocale": "汽车:农业车辆零部件及设备:刹车及配件",
            }
        ],
    )

    output = tmp_path / "matched.xlsx"
    cache = JsonCache(tmp_path / "cache.json")
    client = FakeClient()

    result = run_matching(input_dir, output, client, cache=cache)

    assert result == MatchResult(processed=1, matched=1, failed=0)
    assert client.queries == ["汽车:农业车辆零部件及设备:刹车及配件"]

    wb = load_workbook(output)
    ws = wb.active
    assert ws["A1"].value == "站点"
    assert ws["B1"].value == "原站点"
    assert ws["E1"].value == "美国站点"
    assert [ws.cell(2, col).value for col in range(1, 8)] == [
        None,
        "id_level1",
        "id_level2",
        "id_level3",
        "id_level1",
        "id_level2",
        "id_level3",
    ]
    assert [ws.cell(3, col).value for col in range(1, 8)] == [
        "UK",
        "111",
        "222",
        "333",
        "248877031",
        "15594959031",
        "15594961031",
    ]


def test_run_matching_uses_cache_before_calling_client(tmp_path):
    input_dir = tmp_path / "三级类目"
    input_dir.mkdir()
    write_input_workbook(
        input_dir / "categories_CA仅三列_去重.xlsx",
        [
            {
                "id": "111:222",
                "nodeLabel": "Appliances:Dishwashers",
                "nodeLabelPathLocale": "家电:洗碗机",
            }
        ],
    )
    cache_path = tmp_path / "cache.json"
    cache_path.write_text(
        json.dumps({"CA|111:222|家电:洗碗机": "2619525011:3741271:3741281"}),
        encoding="utf-8",
    )

    client = FakeClient()
    result = run_matching(input_dir, tmp_path / "matched.xlsx", client, cache=JsonCache(cache_path))

    assert result == MatchResult(processed=1, matched=1, failed=0)
    assert client.queries == []


def test_run_matching_does_not_cache_empty_matches(tmp_path):
    input_dir = tmp_path / "三级类目"
    input_dir.mkdir()
    write_input_workbook(
        input_dir / "categories_CA仅三列_去重.xlsx",
        [
            {
                "id": "111:222",
                "nodeLabel": "Appliances:Dishwashers",
                "nodeLabelPathLocale": "家电:洗碗机",
            }
        ],
    )
    cache_path = tmp_path / "cache.json"

    class EmptyClient:
        def chat(self, query):
            return {"answer": "没有匹配结果"}

    result = run_matching(input_dir, tmp_path / "matched.xlsx", EmptyClient(), cache=JsonCache(cache_path))

    assert result == MatchResult(processed=1, matched=0, failed=1)
    assert not cache_path.exists()
