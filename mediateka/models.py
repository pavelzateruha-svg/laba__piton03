from dataclasses import dataclass
from mediateka.errors import EntityError

@dataclass(frozen=True)
class Mem:
    id : str
    name : str
    category : str
    year : int
    duration_sec : int
    author : str

    def __post_init__(self):
        if type(self.id) != str:
            raise EntityError("айди должно быть строкой")
        if type(self.name) != str:
            raise EntityError("название должно быть строкой")
        if type(self.category) != str:
            raise EntityError("категория должна быть строкой")
        if type(self.author) != str:
            raise EntityError("имя автора должно быть строкой")
        if type(self.year) != int:
            raise EntityError("год должен быть числом")
        if type(self.duration_sec) != int:
            raise EntityError("длительность должна быть числом")

        if self.id.strip() == "":
            raise EntityError("айди не может быть пустым")
        if self.name.strip() == "":
            raise EntityError("название не может быть пустым")
        if self.category.strip() == "":
            raise EntityError("категория не может быть пустой")
        if self.author.strip() == "":
            raise EntityError("автор не может быть пустым")
        if self.year < 0:
            raise EntityError(f"некорректный год: {self.year}")
        if self.duration_sec < 1:
            raise EntityError(f"длительность должна быть > 0: {self.duration_sec}")