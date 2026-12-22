from libs.application.dtos.catalog__dto import CatalogQdto
from libs.application.mappers.catalog__mapper import CatalogMapper
from libs.infrastructure.readers.catalog__reader import CatalogReader


class CatalogQuery:
    def __init__(self, reader: CatalogReader, mapper: CatalogMapper):
        self.reader = reader
        self.mapper = mapper

    def status(self) -> CatalogQdto:
        return self.mapper.to_qdto(self.mapper.to_entity(self.reader.load()))
