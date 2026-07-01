"""CrewAI multi-agent system for cold email generation and replies."""

from crewai import Agent, Crew, Process, Task
from langchain_openai import ChatOpenAI


class ColdEmailCrew:
    """Orchestrates agents that analyze context and write professional emails."""

    def __init__(self, model: str = "gpt-4o-mini", temperature: float = 0.7):
        self.llm = ChatOpenAI(model=model, temperature=temperature)

    def _strategist(self) -> Agent:
        return Agent(
            role="Email Strategy Analyst",
            goal=(
                "Analyze the sender's offering, target company profile, and email "
                "context to define the best angle, tone, and key talking points."
            ),
            backstory=(
                "You are a B2B sales strategist with 15 years of experience crafting "
                "high-converting cold outreach. You understand buyer psychology, "
                "value propositions, and how to personalize at scale without sounding "
                "generic or pushy."
            ),
            llm=self.llm,
            verbose=True,
            allow_delegation=False,
        )

    def _writer(self) -> Agent:
        return Agent(
            role="Professional Email Writer",
            goal=(
                "Write concise, compelling cold emails and replies that feel human, "
                "personal, and drive a clear next step."
            ),
            backstory=(
                "You are an expert copywriter specializing in B2B cold email. "
                "Your emails are short (under 150 words), specific, and never use "
                "clichés like 'I hope this email finds you well'. You always include "
                "a clear, low-friction call to action."
            ),
            llm=self.llm,
            verbose=True,
            allow_delegation=False,
        )

    def generate_cold_email(self, inputs: dict) -> str:
        """Generate an initial cold outreach email."""
        strategist = self._strategist()
        writer = self._writer()

        strategy_task = Task(
            description=(
                "Analyze this outreach scenario and produce a brief strategy brief:\n\n"
                "YOUR COMPANY:\n"
                "- Name: {your_company}\n"
                "- Your Name/Role: {your_name} ({your_role})\n"
                "- Product/Service: {your_product}\n"
                "- Value Proposition: {your_value_prop}\n\n"
                "TARGET COMPANY:\n"
                "- Company: {target_company}\n"
                "- Contact: {target_contact}\n"
                "- Industry: {target_industry}\n"
                "- Notes: {target_notes}\n\n"
                "EMAIL GOAL: {email_goal}\n\n"
                "Provide: (1) hook angle, (2) 2-3 personalization points, "
                "(3) recommended tone, (4) suggested CTA."
            ),
            expected_output=(
                "A concise strategy brief with hook angle, personalization points, "
                "tone recommendation, and call-to-action."
            ),
            agent=strategist,
        )

        write_task = Task(
            description=(
                "Using the strategy brief, write a cold outreach email.\n\n"
                "Requirements:\n"
                "- Subject line on the first line prefixed with 'Subject: '\n"
                "- Greeting using contact name if provided\n"
                "- Under 150 words in the body\n"
                "- One clear CTA\n"
                "- Sign off with sender name and company\n"
                "- No placeholder brackets — use real details from context\n\n"
                "Context recap:\n"
                "From: {your_name} at {your_company}\n"
                "To: {target_contact} at {target_company}\n"
                "Goal: {email_goal}"
            ),
            expected_output=(
                "A complete cold email with subject line and body, ready to send."
            ),
            agent=writer,
            context=[strategy_task],
        )

        crew = Crew(
            agents=[strategist, writer],
            tasks=[strategy_task, write_task],
            process=Process.sequential,
            verbose=True,
        )

        result = crew.kickoff(inputs=inputs)
        return self._extract_result(result)

    def generate_reply(self, inputs: dict) -> str:
        """Generate a reply to an incoming email."""
        strategist = self._strategist()
        writer = self._writer()

        analyze_task = Task(
            description=(
                "Analyze this incoming email and plan a reply strategy:\n\n"
                "INCOMING EMAIL:\n{incoming_email}\n\n"
                "YOUR CONTEXT:\n"
                "- Company: {your_company}\n"
                "- Your Name/Role: {your_name} ({your_role})\n"
                "- Product/Service: {your_product}\n"
                "- Value Proposition: {your_value_prop}\n\n"
                "TARGET: {target_contact} at {target_company} ({target_industry})\n\n"
                "Identify: (1) sender intent, (2) objections or questions raised, "
                "(3) best response angle, (4) recommended next step."
            ),
            expected_output=(
                "A reply strategy covering sender intent, key points to address, "
                "and recommended next step."
            ),
            agent=strategist,
        )

        reply_task = Task(
            description=(
                "Write a professional reply email based on the strategy.\n\n"
                "Requirements:\n"
                "- Subject line prefixed with 'Subject: ' (use Re: if replying)\n"
                "- Address all questions or objections from the incoming email\n"
                "- Keep body under 200 words\n"
                "- Maintain a helpful, consultative tone\n"
                "- Include one clear next step\n"
                "- Sign off with {your_name} from {your_company}\n\n"
                "Original email for reference:\n{incoming_email}"
            ),
            expected_output=(
                "A complete reply email with subject line and body, ready to send."
            ),
            agent=writer,
            context=[analyze_task],
        )

        crew = Crew(
            agents=[strategist, writer],
            tasks=[analyze_task, reply_task],
            process=Process.sequential,
            verbose=True,
        )

        result = crew.kickoff(inputs=inputs)
        return self._extract_result(result)

    @staticmethod
    def _extract_result(result) -> str:
        if hasattr(result, "raw") and isinstance(result.raw, str):
            return result.raw
        if isinstance(result, str):
            return result
        return str(result)
