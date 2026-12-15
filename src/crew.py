from typing import List
from crewai import Agent, Crew, Process, Task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai.project import CrewBase, agent, crew, task
from src.tools.search_tool import get_search_tool
from src.config.llm import get_llm
from src.config.settings import get_settings

@CrewBase
class ResearchCrew:
    """Multi-Agent Research Crew"""

    agents: List[BaseAgent]
    tasks: List[Task]

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    def _agent(self, name: str, **kwargs) -> Agent:
        return Agent(
            config=self.agents_config[name],
            verbose=get_settings().verbose,
            llm=get_llm(),
            **kwargs
        )

    @agent
    def planner(self) -> Agent:
        return self._agent("planner")

    @agent
    def researcher(self) -> Agent:
        return self._agent("researcher", tools=[get_search_tool()])

    @agent
    def summarizer(self) -> Agent:
        return self._agent("summarizer")

    @agent
    def reviewer(self) -> Agent:
        return self._agent("reviewer")


    @task
    def planning_task(self) -> Task:
        return Task(
            config=self.tasks_config["planning_task"],
            agent=self.planner()
        )

    @task
    def research_task(self) -> Task:
        return Task(
            config=self.tasks_config["research_task"],
            agent=self.researcher(),
            context=[self.planning_task()]
        )

    @task
    def summary_task(self) -> Task:
        return Task(
            config=self.tasks_config["summary_task"],
            agent=self.summarizer(),
            context=[self.research_task()]
        )

    @task
    def review_task(self) -> Task:
        return Task(
            config=self.tasks_config["review_task"],
            agent=self.reviewer(),
            # The research notes let the reviewer check the report's claims against them
            context=[self.research_task(), self.summary_task()]
        )


    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.sequential,
            verbose=get_settings().verbose
        )
