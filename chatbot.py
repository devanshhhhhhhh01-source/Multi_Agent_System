"""
Chatbot — A conversational AI that uses the multi-agent pipeline to answer questions.
"""

import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_react_agent
from langchain.tools import Tool
from langchain.prompts import PromptTemplate
from main import run_pipeline

load_dotenv()

# Define the tool for the pipeline
def research_tool(query: str) -> str:
    """Use the multi-agent pipeline to research and answer the query."""
    result = run_pipeline(query)
    report = result.get("report", "No report generated.")
    return report

tools = [
    Tool(
        name="ResearchPipeline",
        description="A multi-agent system that searches the web, scrapes content, and analyzes it to provide comprehensive answers to research queries.",
        func=research_tool,
    )
]

# Prompt for the agent
template = """You are a helpful AI assistant that can answer questions by researching the web using a specialized multi-agent system.

You have access to the following tools:

{tools}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {input}
Thought:{agent_scratchpad}"""

prompt = PromptTemplate.from_template(template)

# LLM
llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0.7)

# Agent
agent = create_react_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)

def chat():
    print("Chatbot: Hello! Ask me anything, and I'll research it for you. Type 'exit' to quit.")
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() == 'exit':
            print("Chatbot: Goodbye!")
            break
        try:
            response = agent_executor.invoke({"input": user_input})
            print(f"Chatbot: {response['output']}")
        except Exception as e:
            print(f"Chatbot: Sorry, an error occurred: {str(e)}")

if __name__ == "__main__":
    chat()