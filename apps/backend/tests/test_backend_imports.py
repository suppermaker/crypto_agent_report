from click.testing import CliRunner


def test_imports():
    import crypto_agent_backend  # noqa: F401
    import crypto_agent_backend.cli  # noqa: F401
    import crypto_agent_backend.server  # noqa: F401
    import crypto_agent_backend.api.endpoints  # noqa: F401


def test_cli_uses_core_agent_entry_point_group(monkeypatch):
    from crypto_agent_backend import cli as cli_module
    from crypto_agent_core.runtime.registry.registry import DOMAIN_AGENT_ENTRY_POINT_GROUP

    selected_groups = []

    def fake_entry_points(*, group):
        selected_groups.append(group)
        return []

    monkeypatch.setattr(cli_module, "entry_points", fake_entry_points)

    result = CliRunner().invoke(cli_module.cli, ["list-agents"])

    assert result.exit_code == 0
    assert selected_groups == [DOMAIN_AGENT_ENTRY_POINT_GROUP]
