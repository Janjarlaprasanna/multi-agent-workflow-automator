from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from multi_agent_automator.tools.log_parser_tool import log_parser_tool


@CrewBase
class DataPipelineCrew:
    """Data Pipeline Debugger crew.

    Analyzes pipeline error logs, identifies root causes, suggests fixes,
    and generates alert configurations by coordinating four agents:
    log analyzer, root cause agent, fix suggester, and alert generator.
    """

    @agent
    def log_analyzer(self) -> Agent:
        return Agent(
            config=self.agents_config["log_analyzer"],
            tools=[log_parser_tool],
        )

    @agent
    def root_cause_agent(self) -> Agent:
        return Agent(config=self.agents_config["root_cause_agent"])

    @agent
    def fix_suggester(self) -> Agent:
        return Agent(config=self.agents_config["fix_suggester"])

    @agent
    def alert_generator(self) -> Agent:
        return Agent(config=self.agents_config["alert_generator"])

    @task
    def log_analysis_task(self) -> Task:
        return Task(config=self.tasks_config["log_analysis_task"])

    @task
    def root_cause_task(self) -> Task:
        return Task(
            config=self.tasks_config["root_cause_task"],
            context=[self.log_analysis_task()],
        )

    @task
    def fix_suggestion_task(self) -> Task:
        return Task(
            config=self.tasks_config["fix_suggestion_task"],
            context=[self.log_analysis_task(), self.root_cause_task()],
        )

    @task
    def alert_generation_task(self) -> Task:
        return Task(
            config=self.tasks_config["alert_generation_task"],
            context=[
                self.log_analysis_task(),
                self.root_cause_task(),
                self.fix_suggestion_task(),
            ],
            output_file="output/pipeline_debug_report.md",
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
