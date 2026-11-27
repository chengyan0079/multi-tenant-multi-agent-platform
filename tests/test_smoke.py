"""冒烟测试：验证骨架模块可导入、核心抽象可实例化（不依赖外部存储）。"""
from __future__ import annotations

from backend.orchestration.agent_registry import AgentRegistry
from backend.orchestration.orchestrator import Orchestrator
from backend.tools.registry import PluginRegistry


def test_registries_instantiate() -> None:
    reg = AgentRegistry()
    orch = Orchestrator(reg)
    plugins = PluginRegistry()
    assert reg.specs() == []
    assert plugins.plugin_count == 0
    assert orch._registry is reg  # 构造时确实注入了传入的注册表
