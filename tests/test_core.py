import json
from pathlib import Path

from us_match_leimu.core import (
    discover_category_files,
    extract_match_id,
    parse_station_code,
    split_category_id,
)


def test_parse_station_code_from_category_filename():
    assert parse_station_code("categories_UK仅三列_去重.xlsx") == "UK"
    assert parse_station_code(Path("交付物2/三级类目/categories_CA仅三列_去重.xlsx")) == "CA"


def test_split_category_id_pads_to_three_levels():
    assert split_category_id("248877031:15594959031:15594961031") == (
        "248877031",
        "15594959031",
        "15594961031",
    )
    assert split_category_id("2619525011:2242350011") == ("2619525011", "2242350011", "")
    assert split_category_id("") == ("", "", "")


def test_discover_category_files_skips_us_and_excel_lock_files(tmp_path):
    names = [
        "categories_CA仅三列_去重.xlsx",
        "categories_US仅三列_去重.xlsx",
        "~$categories_UK仅三列_去重.xlsx",
        "notes.txt",
    ]
    for name in names:
        (tmp_path / name).write_text("", encoding="utf-8")

    files = discover_category_files(tmp_path)

    assert [path.name for path in files] == ["categories_CA仅三列_去重.xlsx"]


def test_extract_match_id_from_structured_response():
    response = {
        "data": {
            "choices": [
                {
                    "message": {
                        "content": json.dumps(
                            {
                                "id": "248877031:15594959031:15594961031",
                                "nodeLabelPathLocale": "汽车:农业车辆零部件及设备:刹车及配件",
                            },
                            ensure_ascii=False,
                        )
                    }
                }
            ]
        }
    }

    assert extract_match_id(response) == "248877031:15594959031:15594961031"


def test_extract_match_id_from_plain_text_response():
    response = {
        "answer": "最匹配的数据为 id: 2619525011:3741271:3741281，类目为 家电:洗碗机:嵌入式洗碗机"
    }

    assert extract_match_id(response) == "2619525011:3741271:3741281"


def test_extract_match_id_ignores_small_count_numbers_before_id():
    response = {
        "answer": "返回 1 个最匹配数据，rank 1, id: 2619525011:3741271:3741281"
    }

    assert extract_match_id(response) == "2619525011:3741271:3741281"
