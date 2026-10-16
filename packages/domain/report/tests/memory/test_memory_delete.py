import asyncio

from crypto_agent_domain.report.domain.report_memory import MemoryNamespace, ReportMemoryService
from crypto_agent_domain.report.tools.sessions import FileSessionStore


def test_delete_namespace_tombstones_authority_and_invalidates_index(tmp_path):
    async def run():
        service = ReportMemoryService(FileSessionStore(tmp_path))
        namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="user", thread_id="thread")
        await service.write(
            namespace, memory_id="m1", memory_type="fact", subject="s", predicate="p",
            value="v", content="value", evidence_ids=["e1"],
        )
        await service.set_vector_uri(namespace, str(tmp_path / "vector.db"))
        assert await service.delete_namespace(namespace) == 1
        state = await service.load_state(namespace)
        assert state.records["m1"].status.value == "deleted"
        assert state.active_memory_ids == []
        assert state.vector_uri is None
        assert await service.delete_namespace(namespace) == 0

    asyncio.run(run())
