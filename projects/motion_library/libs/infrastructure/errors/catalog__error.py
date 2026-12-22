class CatalogInfrastructureError(Exception):
    pass


class CatalogPathError(CatalogInfrastructureError):
    pass


class CatalogWriteValidationError(CatalogInfrastructureError):
    pass
