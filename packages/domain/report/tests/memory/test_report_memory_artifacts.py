from dataclasses import replace
from contextlib import contextmanager
from io import BytesIO

import pytest

from crypto_agent_domain.report.domain.report_memory import MemoryNamespace, ReportMemoryArtifactStore


class FakeObjectStore:
    def __init__(self):
        self.default_bucket = "bucket"
        self.calls = []

    def put_object(self, object_name, data, content_type="application/octet-stream"):
        self.calls.append((object_name, data, content_type))
        return f"s3://bucket/{object_name}"

    def get_object_data(self, object_name):
        for stored_name, data, _ in self.calls:
            if stored_name == object_name:
                return data
        raise FileNotFoundError(object_name)

    @contextmanager
    def get_object_stream(self, object_name):
        yield BytesIO(self.get_object_data(object_name))


def test_artifacts_are_content_addressed_and_namespaced():
    fake = FakeObjectStore()
    store = ReportMemoryArtifactStore(fake)
    namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="user", thread_id="thread")
    first = store.put_json(namespace, "events", {"b": 2, "a": 1})
    second = store.put_json(namespace, "events", {"a": 1, "b": 2})
    assert first == second
    assert len(fake.calls) == 2
    assert namespace.namespace_id in fake.calls[0][0]
    assert first.sha256 in fake.calls[0][0]
    assert store.get_json(namespace, first) == {"a": 1, "b": 2}


def test_artifact_stream_is_bounded_and_exact_size_is_verified():
    fake = FakeObjectStore()
    store = ReportMemoryArtifactStore(fake)
    namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="user", thread_id="thread")
    reference = store.put_json(namespace, "events", {"a": 1})

    fake.calls[0] = (fake.calls[0][0], fake.calls[0][1][:-1], fake.calls[0][2])
    with pytest.raises(ValueError, match="size does not match"):
        store.get_json(namespace, reference)

    fake.calls[0] = (fake.calls[0][0], b'{"a":1}x', fake.calls[0][2])
    with pytest.raises(ValueError, match="stream exceeds declared size"):
        store.get_json(namespace, reference)


def test_artifact_manifest_rejects_tampered_category_and_identity():
    fake = FakeObjectStore()
    store = ReportMemoryArtifactStore(fake)
    namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="user", thread_id="thread")
    reference = store.put_json(namespace, "events", {"a": 1})
    manifest = store.build_manifest(namespace, "events", reference)

    with pytest.raises(ValueError, match="category does not match"):
        store.get_json_from_manifest(namespace, replace(manifest, category="other"))
    with pytest.raises(ValueError, match="id does not match"):
        store.get_json_from_manifest(namespace, replace(manifest, artifact_id="art_" + "0" * 64))


def test_artifact_write_rejects_unexpected_object_store_uri():
    class RedirectingStore(FakeObjectStore):
        def put_object(self, object_name, data, content_type="application/octet-stream"):
            super().put_object(object_name, data, content_type)
            return "s3://bucket/reports/" + "0" * 64 + "/events/" + "0" * 64 + ".json"

    namespace = MemoryNamespace(tenant_id="tenant", owner_user_id="user", thread_id="thread")
    with pytest.raises((PermissionError, ValueError)):
        ReportMemoryArtifactStore(RedirectingStore()).put_json(namespace, "events", {"a": 1})
