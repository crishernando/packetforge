"""Skill registry + binding."""

from __future__ import annotations

from pathlib import Path

from packetforge.skills import (
    Skill,
    SkillRegistry,
    apply_skill,
    resolve_skill,
)

ROOT = Path(__file__).resolve().parents[2]


def test_registry_loads_yaml_directory():
    reg = SkillRegistry.from_directory(ROOT / "examples" / "skills")
    assert "explain-diff" in reg
    assert "propose-patch" in reg
    assert "summarize-spec" in reg


def test_resolve_header_takes_precedence():
    reg = SkillRegistry.from_dicts(
        [
            {"name": "a", "system_prompt": "A"},
            {"name": "b", "system_prompt": "B"},
        ]
    )
    bound = resolve_skill(header_value="a", body={"skill": "b"}, registry=reg)
    assert bound is not None and bound.skill.name == "a" and bound.source == "header"


def test_resolve_body_used_if_no_header():
    reg = SkillRegistry.from_dicts([{"name": "b", "system_prompt": "B"}])
    bound = resolve_skill(header_value=None, body={"skill": "b"}, registry=reg)
    assert bound is not None and bound.source == "body"


def test_resolve_unknown_returns_none():
    reg = SkillRegistry.from_dicts([{"name": "a", "system_prompt": "A"}])
    assert resolve_skill(header_value="missing", body={}, registry=reg) is None


def test_apply_skill_prepends_system_and_strips_skill_field():
    skill = Skill(name="x", system_prompt="be terse", temperature=0.1)
    body = {"messages": [{"role": "user", "content": "hi"}], "skill": "x"}
    apply_skill(body, skill)
    assert body["messages"][0]["role"] == "system"
    assert body["messages"][0]["content"] == "be terse"
    assert body["temperature"] == 0.1
    assert "skill" not in body


def test_apply_skill_filters_tools_by_allowed():
    skill = Skill(name="x", allowed_tools=["a"])
    tools = [{"function": {"name": "a"}}, {"function": {"name": "b"}}]
    body = {"messages": [], "tools": tools}
    apply_skill(body, skill)
    assert [t["function"]["name"] for t in body["tools"]] == ["a"]
