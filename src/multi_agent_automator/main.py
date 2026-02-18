"""Multi-Agent Workflow Automator — CLI Entry Point.

Run marketing campaign creation, data pipeline debugging, or both teams
from the command line.

Usage:
    python -m multi_agent_automator.main --team marketing --topic "AI Fitness App"
    python -m multi_agent_automator.main --team pipeline --logs examples/sample_pipeline_logs.txt
    python -m multi_agent_automator.main --team both --topic "AI Fitness App" --logs examples/sample_pipeline_logs.txt
"""

import argparse
import sys
from pathlib import Path

from dotenv import load_dotenv


def main():
    load_dotenv()

    parser = argparse.ArgumentParser(
        description="Multi-Agent Workflow Automator — Run AI agent teams for marketing campaigns or pipeline debugging.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --team marketing --topic "AI-Powered Fitness App"
  %(prog)s --team pipeline --logs examples/sample_pipeline_logs.txt
  %(prog)s --team both --topic "AI Fitness App" --logs examples/sample_pipeline_logs.txt
        """,
    )
    parser.add_argument(
        "--team",
        choices=["marketing", "pipeline", "both"],
        required=True,
        help="Which agent team to run",
    )
    parser.add_argument(
        "--topic",
        type=str,
        default="AI-Powered Product",
        help="Marketing campaign topic (used with --team marketing or both)",
    )
    parser.add_argument(
        "--logs",
        type=str,
        help="Path to pipeline log file (used with --team pipeline or both)",
    )

    args = parser.parse_args()

    # Validate inputs
    if args.team in ("pipeline", "both") and not args.logs:
        parser.error("--logs is required when --team is 'pipeline' or 'both'")

    # Load log content if needed
    log_content = ""
    if args.logs:
        log_path = Path(args.logs)
        if not log_path.exists():
            print(f"Error: Log file not found: {args.logs}", file=sys.stderr)
            sys.exit(1)
        log_content = log_path.read_text(encoding="utf-8")

    # Import here to avoid loading heavy dependencies during arg parsing
    from multi_agent_automator.flows.orchestrator_flow import OrchestratorFlow

    flow = OrchestratorFlow()
    flow.state["team"] = args.team
    flow.state["topic"] = args.topic
    flow.state["log_content"] = log_content

    print(f"\nMulti-Agent Workflow Automator")
    print(f"{'='*40}")
    print(f"Team: {args.team}")
    if args.team in ("marketing", "both"):
        print(f"Topic: {args.topic}")
    if args.team in ("pipeline", "both"):
        print(f"Logs: {args.logs}")
    print(f"{'='*40}\n")

    result = flow.kickoff()

    print(f"\n{'='*60}")
    print("  All teams completed successfully!")
    print(f"{'='*60}")

    if isinstance(result, dict):
        for team_name, output in result.items():
            print(f"\n--- {team_name.upper()} Team Output ---")
            print(output[:500] + "..." if len(output) > 500 else output)
    else:
        print(result)


if __name__ == "__main__":
    main()
