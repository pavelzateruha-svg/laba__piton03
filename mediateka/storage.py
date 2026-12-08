import json
from dataclasses import asdict

from mediateka.catalog import Catalog
from mediateka.errors import EntityError, BadFileError, NotExistError, VerError
from mediateka.models import Mem
from pathlib import Path


# {
#   "format_version": 1,
#   "items": [
#     {
#       "id": "m1",
#       "name": "Кот в коробке",
#       "category": "видео",
#       "year": 2020,
#       "duration_sec": 30,
#       "author": "Вася"
#     },
#     {
#       "id": "m2",
#       "name": "Танцующий пёс",
#       "category": "гиф",
#       "year": 2021,
#       "duration_sec": 5,
#       "author": "Петя"
#     }
#   ]
# }
def to_json(catalog, format):
    if (type(catalog) != Catalog): raise EntityError("в строке каталог должен быть формат Catalog")
    if (type(format) != int): raise EntityError("версия формата задаётся числом")
    if (format == 1):
        data = {"format_version": format, "items": [asdict(mem) for mem in catalog]}
    else: raise EntityError("Неверный формат")
    with open("out.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def from_json(root):
    if (type(root) != str): raise EntityError("путь должен быть строкой")
    if (not(Path(root).is_file())): raise NotExistError("файла немуществует либо у него неподходящий формат")
    with open(root, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeErro:
            raise BadFileError("В файле повреждён JSON")

        av_fromats = [1]
        try:
            version = data['format_version']
        except:
            raise BadFileError("в файле должна быть указана версия формата")

        if (type(version) != int): raise VerError("версия задаётся целым типом")
        if (not(version in av_fromats)):
            raise VerError("Файл должен соответствовать существующей форме")
        try:
            curr_file = data['items']
        except:
            raise BadFileError("в файле должен исметься массив 'items'")
        new_catalog = Catalog()
        h=0
        if (type(data['items']) != list): raise BadFileError("Файл должен соответствовать форме")
        for curr_mem in curr_file:
            h+=1
            try:
                mem = Mem(**curr_mem)
                new_catalog.add(mem)
            except EntityError:
                raise BadFileError(f"файл повреждён на элементе с айди {curr_mem['id']}")
            except TypeError:
                raise BadFileError(f"файл повреждён на элементе номер {h}")
    return new_catalog