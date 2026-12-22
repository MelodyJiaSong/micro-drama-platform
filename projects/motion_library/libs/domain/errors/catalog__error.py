class CatalogError(Exception):
    pass


class CatalogValidationError(CatalogError):
    pass


class CatalogConflictError(CatalogError):
    pass
