import json
from dataclasses import asdict, replace

import pytest

from mediateka import storage
from mediateka.catalog import Catalog
from mediateka.errors import BadFileError, DuplicateError, EntityError, NotExistError, VerError
from mediateka.models import Mem


@pytest.fixture
def mem():
    return Mem("m1", "Кот в коробке", "видео", 2020, 30, "Вася")


def test_valid_entity():
    mem = Mem("m1", "Кот в коробке", "видео", 2020, 30, "Вася")
    assert asdict(mem) == {
        "id": "m1",
        "name": "Кот в коробке",
        "category": "видео",
        "year": 2020,
        "duration_sec": 30,
        "author": "Вася",
    }


@pytest.mark.parametrize(
    "field, value",
    [
        ("id", 1),
        ("id", " "),
        ("name", ""),
        ("category", None),
        ("year", -1),
        ("year", "2020"),
        ("duration_sec", 0),
        ("duration_sec", 1.5),
        ("author", ""),
    ],
)
def test_invalid_entity(mem, field, value):
    with pytest.raises(EntityError):
        replace(mem, **{field: value})


def test_add_get_remove(mem):
    catalog = Catalog()
    assert catalog.add(mem) is None
    assert catalog.get(mem.id) is mem
    assert len(catalog) == 1
    assert mem.id in catalog

    catalog.remove(mem.id)
    assert len(catalog) == 0
    assert mem.id not in catalog
    assert catalog.find_by_category("видео") == []
    with pytest.raises(NotExistError):
        catalog.get(mem.id)
    with pytest.raises(NotExistError):
        catalog.remove(mem.id)


def test_duplicate_id(mem):
    catalog = Catalog()
    catalog.add(mem)

    with pytest.raises(DuplicateError):
        catalog.add(replace(mem, name="Другое название"))

    assert list(catalog) == [mem]


def test_search_by_category_and_name(mem):
    catalog = Catalog()
    second = Mem("m2", "Танцующий пёс", "гиф", 2021, 5, "Петя")
    catalog.add(mem)
    catalog.add(second)

    by_category = catalog.find_by_category("видео")
    by_name = catalog.find_by_name("КОТ В")
    assert by_category == [mem]
    assert by_name == [mem]
    assert catalog.find_by_name("белка") == []

    by_category.clear()
    by_name.clear()
    assert catalog.find_by_category("видео") == [mem]
    assert catalog.find_by_name("кот") == [mem]
    assert list(catalog) == [mem, second]


def test_iteration_order(mem):
    catalog = Catalog()
    second = replace(mem, id="a0")
    catalog.add(mem)
    catalog.add(second)

    expected = [mem, second]
    assert list(catalog) == expected
    assert list(catalog) == expected


def test_json_round_trip(tmp_path, monkeypatch, mem):
    catalog = Catalog()
    second = Mem("m2", "Танцующий пёс", "гиф", 2021, 5, "Петя")
    catalog.add(mem)
    catalog.add(second)
    path = tmp_path / "out.json"

    def open_temp_file(_original_path, mode, encoding):
        return path.open(mode, encoding=encoding)

    # У текущего to_json путь задан внутри функции. Пишем во временный файл pytest.
    with monkeypatch.context() as patch:
        patch.setattr(storage, "open", open_temp_file, raising=False)
        storage.to_json(catalog, 1)

    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["format_version"] == 1
    assert list(storage.from_json(str(path))) == [mem, second]


def test_broken_json(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text('{"items": [}', encoding="utf-8")

    with pytest.raises(BadFileError):
        storage.from_json(str(path))


@pytest.mark.parametrize("version", [42, "1"])
def test_unsupported_version(tmp_path, version):
    path = tmp_path / "version.json"
    path.write_text(
        json.dumps({"format_version": version, "items": []}),
        encoding="utf-8",
    )

    with pytest.raises(VerError):
        storage.from_json(str(path))


def test_failed_load_keeps_original_catalog(tmp_path, mem):
    catalog = Catalog()
    catalog.add(mem)
    original = catalog

    first = asdict(replace(mem, id="new"))
    broken = dict(first, id="broken", duration_sec=0)
    path = tmp_path / "partly_broken.json"
    path.write_text(
        json.dumps({"format_version": 1, "items": [first, broken]}),
        encoding="utf-8",
    )

    with pytest.raises(BadFileError):
        catalog = storage.from_json(str(path))

    assert catalog is original
    assert list(catalog) == [mem]
    assert "new" not in catalog
