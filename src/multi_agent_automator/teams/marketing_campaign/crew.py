from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from multi_agent_automator.tools.search_tool import web_search_tool


@CrewBase
class MarketingCrew:
    """Marketing Campaign Creator crew.

    Generates a complete marketing campaign brief by coordinating four agents:
    researcher, copywriter, art director, and campaign manager.
    """

    @agent
    def researcher(self) -> Agent:
        return Agent(
            config=self.agents_config["researcher"],
            tools=[web_search_tool],
        )

    @agent
    def copywriter(self) -> Agent:
        return Agent(config=self.agents_config["copywriter"])

    @agent
    def art_director(self) -> Agent:
        return Agent(config=self.agents_config["art_director"])

    @agent
    def campaign_manager(self) -> Agent:
        return Agent(config=self.agents_config["campaign_manager"])

    @task
    def research_task(self) -> Task:
        return Task(config=self.tasks_config["research_task"])

    @task
    def copywriting_task(self) -> Task:
        return Task(
            config=self.tasks_config["copywriting_task"],
            context=[self.research_task()],
        )

    @task
    def design_task(self) -> Task:
        return Task(
            config=self.tasks_config["design_task"],
            context=[self.research_task(), self.copywriting_task()],
        )

    @task
    def campaign_brief_task(self) -> Task:
        return Task(
            config=self.tasks_config["campaign_brief_task"],
            context=[
                self.research_task(),
                self.copywriting_task(),
                self.design_task(),
            ],
            output_file="output/campaign_brief.md",
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=True,
        )
