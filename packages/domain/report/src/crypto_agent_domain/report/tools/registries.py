from __future__ import annotations

from .agent_tools import ImageAgentTool
from .core import ToolRegistry
from .file_tools import FileReadTool
from crypto_agent_domain.report.capabilities import (
    AttachmentInfoTool,
    ArtifactReadTool,
    ChapterEvidenceRetrievalTool,
    CoreInfoChapterMapTool,
    DependencyContextTool,
    DocumentEmbeddingTool,
    ImageSessionReadTool,
    MemoryReadTool,
    MemorySearchTool,
    MemoryWriteTool,
    ScoreSummaryTool,
    StructuredInfoExtractTool,
    WriterArtifactStoreTool,
)


def build_default_tool_registry() -> ToolRegistry:
    """Build the compatibility registry containing every report-domain tool."""
    registry = ToolRegistry()
    registry.register(FileReadTool)
    registry.register(ImageAgentTool)
    registry.register(AttachmentInfoTool)
    registry.register(CoreInfoChapterMapTool)
    registry.register(DocumentEmbeddingTool)
    registry.register(StructuredInfoExtractTool)
    registry.register(DependencyContextTool)
    registry.register(WriterArtifactStoreTool)
    registry.register(ImageSessionReadTool)
    registry.register(ScoreSummaryTool)
    registry.register(MemoryReadTool)
    registry.register(MemorySearchTool)
    registry.register(MemoryWriteTool)
    return registry


def build_material_tool_registry() -> ToolRegistry:
    """Build the minimal registry for material ingestion and structured extraction."""
    registry = ToolRegistry()
    registry.register(AttachmentInfoTool)
    registry.register(CoreInfoChapterMapTool)
    registry.register(DocumentEmbeddingTool)
    registry.register(StructuredInfoExtractTool)
    return registry


def build_writer_tool_registry() -> ToolRegistry:
    """Build the minimal registry for report chapter writing."""
    registry = ToolRegistry()
    registry.register(ChapterEvidenceRetrievalTool)
    registry.register(DependencyContextTool)
    registry.register(WriterArtifactStoreTool)
    registry.register(ImageSessionReadTool)
    registry.register(ScoreSummaryTool)
    return registry




def build_memory_tool_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(MemoryReadTool)
    registry.register(MemorySearchTool)
    registry.register(MemoryWriteTool)
    registry.register(ArtifactReadTool)
    return registry


def build_orchestrator_public_tool_registry() -> ToolRegistry:
    """Build the public tool registry exposed to the general orchestrator agent."""
    registry = ToolRegistry()
    registry.register(FileReadTool)
    registry.register(ImageAgentTool)
    return registry
