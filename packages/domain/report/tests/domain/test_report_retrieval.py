from crypto_agent_domain.report.domain.report_retrieval import (
    EvidenceRequirement,
    build_material_corpus_id,
    build_requirement_query,
    chapter_evidence_requirements,
)


def test_material_corpus_id_is_stable_across_file_order() -> None:
    files = [
        {"id": "a", "filename": "a.txt", "data": {"content": "甲"}},
        {"id": "b", "filename": "b.txt", "data": {"content": "乙"}},
    ]

    identity = {"owner_user_id": "user-a", "thread_id": "thread-a", "index_version": "index-v1"}
    assert build_material_corpus_id(files=files, **identity) == build_material_corpus_id(
        files=list(reversed(files)), **identity
    )
    assert build_material_corpus_id(files=files, **identity) != build_material_corpus_id(
        files=[{"id": "a", "filename": "a.txt", "data": {"content": "已修改"}}], **identity
    )
    assert build_material_corpus_id(files=files, **identity) != build_material_corpus_id(
        files=files, owner_user_id="user-b", thread_id="thread-a", index_version="index-v1"
    )


def test_material_corpus_id_hashes_supported_top_level_content() -> None:
    identity = {"owner_user_id": "user-a", "thread_id": "thread-a", "index_version": "index-v1"}

    first = build_material_corpus_id(files=[{"id": "a", "filename": "a.txt", "content": "甲"}], **identity)
    second = build_material_corpus_id(files=[{"id": "a", "filename": "a.txt", "content": "乙"}], **identity)

    assert first != second


def test_requirement_query_is_schema_driven_and_stable() -> None:
    requirement = EvidenceRequirement(requirement_id="network", description="网络边界与加密网关")

    query = build_requirement_query(
        chapter_id="section_2_2",
        chapter_title="网络拓扑图及描述",
        requirement=requirement,
        chapter_info={"安全区域": "办公区", "空字段": ""},
    )

    assert query == (
        "章节：网络拓扑图及描述（section_2_2）\n"
        "证据需求：网络边界与加密网关\n"
        '章节事实：{"安全区域":"办公区"}'
    )
    assert chapter_evidence_requirements("section_2_2")[0].requirement_id == "network"
    assert chapter_evidence_requirements("section_5_2") == []
