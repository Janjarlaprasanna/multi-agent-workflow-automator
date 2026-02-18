"""Tests for the Data Pipeline Debugger crew configuration."""

import yaml
from pathlib import Path


PIPELINE_DIR = Path(__file__).parent.parent / "src" / "multi_agent_automator" / "teams" / "data_pipeline"


def test_agents_config_loads():
    config_path = PIPELINE_DIR / "config" / "agents.yaml"
    assert config_path.exists(), f"agents.yaml not found at {config_path}"
    with open(config_path) as f:
        config = yaml.safe_load(f)
    assert "log_analyzer" in config
    assert "root_cause_agent" in config
    assert "fix_suggester" in config
    assert "alert_generator" in config


def test_tasks_config_loads():
    config_path = PIPELINE_DIR / "config" / "tasks.yaml"
    assert config_path.exists(), f"tasks.yaml not found at {config_path}"
    with open(config_path) as f:
        config = yaml.safe_load(f)
    assert "log_analysis_task" in config
    assert "root_cause_task" in config
    assert "fix_suggestion_task" in config
    assert "alert_generation_task" in config


def test_agents_have_required_fields():
    config_path = PIPELINE_DIR / "config" / "agents.yaml"
    with open(config_path) as f:
        config = yaml.safe_load(f)
    for agent_name, agent_config in config.items():
        assert "role" in agent_config, f"{agent_name} missing 'role'"
        assert "goal" in agent_config, f"{agent_name} missing 'goal'"
        assert "backstory" in agent_config, f"{agent_name} missing 'backstory'"


def test_tasks_have_required_fields():
    config_path = PIPELINE_DIR / "config" / "tasks.yaml"
    with open(config_path) as f:
        config = yaml.safe_load(f)
    for task_name, task_config in config.items():
        assert "description" in task_config, f"{task_name} missing 'description'"
        assert "expected_output" in task_config, f"{task_name} missing 'expected_output'"
        assert "agent" in task_config, f"{task_name} missing 'agent'"


def test_task_agents_reference_valid_agents():
    agents_path = PIPELINE_DIR / "config" / "agents.yaml"
    tasks_path = PIPELINE_DIR / "config" / "tasks.yaml"
    with open(agents_path) as f:
        agents = yaml.safe_load(f)
    with open(tasks_path) as f:
        tasks = yaml.safe_load(f)
    for task_name, task_config in tasks.items():
        agent_ref = task_config["agent"]
        assert agent_ref in agents, f"Task '{task_name}' references unknown agent '{agent_ref}'"


def test_sample_logs_exist():
    logs_path = Path(__file__).parent.parent / "examples" / "sample_pipeline_logs.txt"
    assert logs_path.exists(), "sample_pipeline_logs.txt not found"
    content = logs_path.read_text()
    assert len(content) > 100, "Sample logs file seems too short"
    assert "ERROR" in content, "Sample logs should contain ERROR lines"


def test_log_parser_tool():
    from multi_agent_automator.tools.log_parser_tool import log_parser_tool

    sample = """2025-12-15T08:17:45.678Z ERROR [kinesis-consumer] ReadProvisionedThroughputExceededException: Rate exceeded
2025-12-15T08:18:15.123Z ERROR [flink-task-manager] java.lang.OutOfMemoryError: GC overhead limit exceeded
2025-12-15T08:18:30.567Z ERROR [s3-sink-writer] SlowDown: Please reduce your request rate."""

    result = log_parser_tool.run(log_text=sample)
    assert "Log Analysis Summary" in result
    assert "Error" in result or "error" in result
