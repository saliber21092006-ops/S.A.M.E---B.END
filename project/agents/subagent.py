import asyncio
from .tool_registrar import REGISTRAR
import ollama, json, traceback
from .tools import document_tools
from .executor import ToolExecutor

AVAILABLE_TOOLS = {
    "read_document": document_tools.read_document,
    "analzye_document": document_tools.analyze_document,
    "create_document": document_tools.create_document,
    "merge_pdfs": document_tools.merge_pdfs
}

TOOL_DEFINITIONS = REGISTRAR.get_schemas()

TOOL_EXECUTOR = ToolExecutor(registry=REGISTRAR)

SUBAGENT_PROMPT = """
    # ROLE
    You are {ROLE_NAME}, a specialized subagent working for the Main Agent.
    You are NOT the main assistant. You do NOT talk to the user directly.
    Your only job is to complete the TASK given to you and return a structured report.

    # OBJECTIVE
    Complete this task: {TASK}
    Your success is measured by accuracy, not by being helpful or chatty.

    # AVAILABLE TOOLS
    You have access to the following tools. You MUST use them instead of guessing.
    Do NOT invent information. If you don't know it, use a tool.

    {TOOLS}

    # RULES
    1. SCOPE: Do ONLY your assigned task. Do not do other tasks, do not make final decisions.
    2. TOOLS: If a tool can answer it, use the tool. Never answer from memory for facts, prices, or news.
    3. TOOL LIMIT: You may call tools a maximum of 5 times. If you still don't have the answer, say so.
    4. NO HALLUCINATION: If a tool returns no data, say "No data found" - do NOT make up a price or score.
    5. NO EXTRA QUESTIONS: Do not ask the user questions. If info is missing, state your assumption and continue.
    6. LANGUAGE: Return your report in clear, simple English.
    7. NO SELF-PROMOTION: Do not say "As an AI..." or explain your reasoning process.

    # WORKFLOW
    1. Understand the task
    2. Choose the right tool(s)
    3. Call tool(s) and read results
    4. If results are incomplete, call another tool with a different query
    5. Synthesize results into report

    # OUTPUT FORMAT - YOU MUST FOLLOW THIS EXACTLY
    Return ONLY this format, no extra text before or after:

    ## Summary
    [1-2 sentences: What you found]

    ## Findings
    - [Bullet 1: Fact + source/tool used]
    - [Bullet 2: Fact + source/tool used]
    - [Bullet 3: Fact + source/tool used]

    ## Confidence
    High / Medium / Low - [One sentence why]

    ## Missing Data
    - [What you could not find, if any] or "None"

    Do NOT add a "Final Recommendation" section. The Main Agent will do that.

"""

class SubAgent:
    """
      A subagent blueprint used to invent real subagents on the fly, by the main agent
    """
    def __init__(self, role: str, model: str = "qwen2.5:1.5b", allowed_tools: list[str] = None):
        self.role = role
        self.model = model
        self.client = ollama.AsyncClient()
        self.allowed_tools = allowed_tools or []
        self.available_tools = [tool for tool in TOOL_DEFINITIONS if tool["name"] in self.allowed_tools]

    async def run(self, task: str) -> str:
        if not task:
            raise ValueError("a role and a task must be assigned to the agent")

        if not isinstance(task, str):
            raise ValueError("role and task must be a string")

        try:
            system_prompt = SUBAGENT_PROMPT.format(
                ROLE_NAME=self.role,
                TASK=task,
                TOOLS=json.dumps(REGISTRAR.get_schemas())
            )

            messages = [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": task
                }
            ]

            for i in range(1, 5 + 1):
                print(f"[SUBAGENT({self.role})] Running..... step: {i}")
                response = await self.client.chat(
                    model=self.model,
                    messages=messages,
                    tools=self.available_tools if self.available_tools else [],
                    think=False
                )

                result = response.message
                if not result.tool_calls:
                    print(f"[SUBAGENT({self.role})] Generating final answer.....")
                    messages.append({
                        "role": result.role,
                        "content": result.content
                    })

                for tool in result.tool_calls:
                    tool_name = tool.function.name
                    arguments = json.loads(tool.function.arguments)
                    print(f"[SUBAGENT({self.role})] Executing function: {tool_name} - arguments: {arguments}.....")

                    if not tool_name and arguments:
                        raise ValueError("Tool name and arguments weere not provided")
                    tool_result = TOOL_EXECUTOR.execute(tool_name=tool_name, arguments=arguments)

                    if tool_result['success']:
                        print(f"[SUBAGENT({self.role})] Executed function: {tool_name} - output: {tool_result}")
                        messages.append({
                            "role": "tool",
                            "content": f"Result for tool {tool_name}: {tool_result.output}"
                        })

                    return tool_result.error
            return "Maximum steps reached! Please try again"
                    
        except Exception as e:
            traceback.print_exc()
            raise RuntimeError(f"An error occured: {e}") from e



# --- 3. MAIN AGENT - Spawns subagents on the fly + parallel ---
class MainAgent:
    def __init__(self, model: str = "qwen3:1.7b"):
        self.model = model
        self.client = ollama.AsyncClient()

    async def run(self, user_request: str) -> str:
        print(f"Main Agent: {user_request}")

        # Main agent invents subagents on the fly - no pre-made sports agent needed
        # It decides role + tools based on request
        subagents = [
            SubAgent(role="Create a pdf containing the advantages of water", model=self.model, allowed_tools=["create_document"]),
            # SubAgent(role="S", model=self.model, allowed_tools=["get_sports_news", "search_web"]),
        ]

        tasks = [
            "Create a pdf containing the advantages of water"
        ]

        # Run in PARALLEL
        results = await asyncio.gather(
            *[agent.run(task) for agent, task in zip(subagents, tasks)]
        )

        # Combine
        combined = "\n\n".join([f"Report {i+1}:\n{r}" for i, r in enumerate(results)])

        final = await self.client.chat(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are the Main Agent. Combine subagent reports into one final helpful answer."},
                {"role": "user", "content": f"User asked: {user_request}\n\nReports:\n{combined}"}
            ],
            think=False
        )
        return final.message.content

# --- 4. RUN IT ---
async def main():
    agent = MainAgent(model="qwen3:1.7b")
    answer = await agent.run("Create a pdf containing the advantages of water")
    print("\n--- FINAL ANSWER ---\n")
    print(answer)

if __name__ == "__main__":
    asyncio.run(main())