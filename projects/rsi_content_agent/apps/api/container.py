from dependency_injector import containers, providers
from pathlib import Path
from projects.rsi_content_agent.libs.common.config import ROOT, STATE, SOURCE_PATHS
from projects.rsi_content_agent.libs.infrastructure.clients.database__client import DatabaseClient
from projects.rsi_content_agent.libs.infrastructure.clients.brain__client import BrainClient
from projects.rsi_content_agent.libs.infrastructure.clients.lease__client import LeaseClient
from projects.rsi_content_agent.libs.infrastructure.readers.source__reader import SourceReader
from projects.rsi_content_agent.libs.infrastructure.readers.state__reader import StateReader
from projects.rsi_content_agent.libs.infrastructure.writers.state__writer import StateWriter
from projects.rsi_content_agent.libs.infrastructure.writers.source__writer import SourceWriter
from projects.rsi_content_agent.libs.application.commands.workspace__command import WorkspaceCommand
from projects.rsi_content_agent.libs.application.commands.worker__command import WorkerCommand
from projects.rsi_content_agent.libs.application.queries.workspace__query import WorkspaceQuery
from projects.rsi_content_agent.libs.infrastructure.readers.conversation__reader import ConversationReader
from projects.rsi_content_agent.libs.infrastructure.readers.memory__reader import MemoryReader
from projects.rsi_content_agent.libs.application.commands.memory__command import MemoryCommand

class Container(containers.DeclarativeContainer):
    database = providers.Singleton(DatabaseClient, directory=STATE)
    reader = providers.Singleton(StateReader, database=database)
    writer = providers.Singleton(StateWriter, database=database)
    sources = providers.Singleton(SourceReader, root=ROOT, paths=SOURCE_PATHS, directory=STATE)
    source_writer = providers.Singleton(SourceWriter, root=ROOT, directory=STATE)
    brain = providers.Singleton(BrainClient, directory=STATE, root=ROOT)
    conversations = providers.Singleton(ConversationReader, root=ROOT, codex=Path.home() / '.codex', kimi=Path.home() / '.kimi-code', cache_seconds=60)
    memory_reader = providers.Singleton(MemoryReader, database=database)
    memory = providers.Singleton(MemoryCommand, reader=reader, writer=writer, conversations=conversations, memory_reader=memory_reader)
    workspace = providers.Singleton(WorkspaceCommand, reader=reader, writer=writer, sources=sources, brain=brain, source_writer=source_writer, memory=memory)
    query = providers.Factory(WorkspaceQuery, reader=reader, sources=sources, brain=brain)
    lease = providers.Singleton(LeaseClient, directory=STATE)
    worker = providers.Singleton(WorkerCommand, workspace=workspace, lease=lease)

