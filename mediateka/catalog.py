from mediateka.errors import DuplicateError, NotExistError, EntityError
from mediateka.models import Mem

class Catalog:
    def __init__(self):
        self._slovar = {}
    def __len__(self):
        return len(self._slovar)
    def __contains__(self, item_id):
        return (item_id in self._slovar)
    def __iter__(self):
        """Перебирает объекты Mem в порядке их добавления в каталог."""
        list_ = iter(self._slovar.values())
        return list_
    def add(self, m : Mem):
        if (type(m) != Mem):
            raise EntityError(f"некоректный тип входящего объекта: {type(m)}; корректны: Mem")
        if (m.id in self._slovar):
            raise DuplicateError(f"объект c айди {m.id} уже существует")
        self._slovar[m.id] = m
    def get(self, id_ : str):
        if (not(id_ in self._slovar)):
            raise NotExistError(f"объекта с айди {id_} не существует")
        return self._slovar[id_]
    def remove(self, id_ : str):
        if (not(id_ in self._slovar)):
            raise NotExistError(f"объекта с айди {id_} не существует")
        del self._slovar[id_]
    def find_by_category(self, category_ : str):
        category_ = category_.lower()
        out = [i for i in self._slovar.values() if category_ == i.category.lower()]
        return out
    def find_by_name(self, name_ : str):
        name_ = name_.lower()
        out = [i for i in self._slovar.values() if name_ in i.name.lower()]
        return out