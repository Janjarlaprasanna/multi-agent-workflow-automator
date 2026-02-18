"""Orchestrator Flow — coordinates both Marketing and Data Pipeline teams.

Uses CrewAI Flows to run one or both teams, passing inputs and collecting results.
"""

from crewai.flow.flow import Flow, listen, start

from multi_agent_automator.teams.data_pipeline.crew import DataPipelineCrew
from multi_agent_automator.teams.marketing_campaign.crew import MarketingCrew


class OrchestratorFlow(Flow):
    """Flow that orchestrates Marketing Campaign and Data Pipeline teams."""

    @start()
    def begin(self):
        """Initialize the flow with provided inputs."""
        self.state["status"] = "started"
        return self.state.get("team", "both")

    @listen(begin)
    def run_teams(self, team: str):
        """Route to the appropriate team(s) based on input."""
        results = {}

        if team in ("marketing", "both"):
            topic = self.state.get("topic", "AI-Powered Product")
            print(f"\n{'='*60}")
            print(f"  Running Marketing Campaign Team for: {topic}")
            print(f"{'='*60}\n")
            marketing_result = MarketingCrew().crew().kickoff(
                inputs={"topic": topic}
            )
            results["marketing"] = marketing_result.raw

        if team in ("pipeline", "both"):
            log_content = self.state.get("log_content", "No logs provided.")
            print(f"\n{'='*60}")
            print(f"  Running Data Pipeline Debugger Team")
            print(f"{'='*60}\n")
            pipeline_result = DataPipelineCrew().crew().kickoff(
                inputs={"log_content": log_content}
            )
            results["pipeline"] = pipeline_result.raw

        self.state["results"] = results
        self.state["status"] = "completed"
        return results
