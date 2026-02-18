"""Tests for the Marketing Campaign crew configuration."""

import yaml
from pathlib import Path


MARKETING_DIR = Path(__file__).parent.parent / "src" / "multi_agent_automator" / "teams" / "marketing_campaign"


def test_agents_config_loads():
    config_path = MARKETING_DIR / "config" / "agents.yaml"
    assert config_path.exists(), f"agents.yaml not found at {config_path}"
    with open(config_path) as f:
        config = yaml.safe_load(f)
    assert "researcher" in config
    assert "copywriter" in config
    assert "art_director" in config
    assert "campaign_manager" in config


def test_tasks_config_loads():
    config_path = MARKETING_DIR / "config" / "tasks.yaml"
    assert config_path.exists(), f"tasks.yaml not found at {config_path}"
    with open(config_path) as f:
        config = yaml.safe_load(f)
    assert "research_task" in config
    assert "copywriting_task" in config
    assert "design_task" in config
    assert "campaign_brief_task" in config


def test_agents_have_required_fields():
    config_path = MARKETING_DIR / "config" / "agents.yaml"
    with open(config_path) as f:
        config = yaml.safe_load(f)
    for agent_name, agent_config in config.items():
        assert "role" in agent_config, f"{agent_name} missing 'role'"
        assert "goal" in agent_config, f"{agent_name} missing 'goal'"
        assert "backstory" in agent_config, f"{agent_name} missing 'backstory'"


def test_tasks_have_required_fields():
    config_path = MARKETING_DIR / "config" / "tasks.yaml"
    with open(config_path) as f:
        config = yaml.safe_load(f)
    for task_name, task_config in config.items():
        assert "description" in task_config, f"{task_name} missing 'description'"
        assert "expected_output" in task_config, f"{task_name} missing 'expected_output'"
        assert "agent" in task_config, f"{task_name} missing 'agent'"


def test_task_agents_reference_valid_agents():
    agents_path = MARKETING_DIR / "config" / "agents.yaml"
    tasks_path = MARKETING_DIR / "config" / "tasks.yaml"
    with open(agents_path) as f:
        agents = yaml.safe_load(f)
    with open(tasks_path) as f:
        tasks = yaml.safe_load(f)
    for task_name, task_config in tasks.items():
        agent_ref = task_config["agent"]
        assert agent_ref in agents, f"Task '{task_name}' references unknown agent '{agent_ref}'"
