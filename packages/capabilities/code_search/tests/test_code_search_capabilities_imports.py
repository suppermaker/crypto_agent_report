import importlib
import pkgutil

import pytest

import crypto_agent_capabilities.code_search


def test_imports():
    package = crypto_agent_capabilities.code_search
    prefix = package.__name__ + "."

    # 遍历包下的所有模块
    for _, name, _ in pkgutil.walk_packages(package.__path__, prefix):
        try:
            importlib.import_module(name)
        except Exception as e:
            pytest.fail(f"模块 {name} 引用失败，错误信息: {e}")
