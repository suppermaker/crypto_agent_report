def pytest_configure(config):
    config.addinivalue_line(
        "markers", "integration: marks tests that rely on real index assets"
    )
