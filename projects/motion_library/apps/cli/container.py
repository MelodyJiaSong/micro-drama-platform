from pathlib import Path

from dependency_injector import containers, providers

from libs.application.commands.catalog__command import CatalogCommand
from libs.application.commands.clip__command import ClipCommand
from libs.application.commands.motion__command import MotionCommand
from libs.application.commands.source__command import SourceCommand
from libs.application.mappers.catalog__mapper import CatalogMapper
from libs.application.queries.catalog__query import CatalogQuery
from libs.infrastructure.clients.commons__client import CommonsClient
from libs.infrastructure.clients.media__client import MediaClient
from libs.infrastructure.readers.catalog__reader import CatalogReader
from libs.infrastructure.writers.catalog__writer import CatalogWriter


class Container(containers.DeclarativeContainer):
    config = providers.Configuration()
    reader = providers.Singleton(CatalogReader, root=config.data_root)
    writer = providers.Singleton(CatalogWriter, root=config.data_root)
    mapper = providers.Singleton(CatalogMapper)
    command = providers.Factory(CatalogCommand, data_root=config.data_root, reader=reader, writer=writer, mapper=mapper)
    query = providers.Factory(CatalogQuery, reader=reader, mapper=mapper)
    commons = providers.Singleton(CommonsClient)
    media = providers.Singleton(MediaClient)
    sources = providers.Factory(SourceCommand, reader=reader, writer=writer, mapper=mapper, commons=commons, media=media)
    clips = providers.Factory(ClipCommand, reader=reader, writer=writer, mapper=mapper, media=media)
    motions = providers.Factory(MotionCommand, reader=reader, writer=writer, mapper=mapper)


def build_container(data_root: str) -> Container:
    container = Container()
    container.config.data_root.from_value(Path(data_root))
    return container
