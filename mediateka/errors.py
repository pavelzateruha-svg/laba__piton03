class CatalogError(Exception):
    pass

class EntityError(CatalogError):
    pass

class DuplicateError(CatalogError):
    pass

class NotExistError(CatalogError):
    pass

class VerError(CatalogError):
    pass

class BadFileError(CatalogError):
    pass