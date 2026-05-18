from dotenv import load_dotenv
from langchain_classic.agents import AgentExecutor
from langchain_classic.agents.react.agent import create_react_agent
from langchain_core.output_parsers.pydantic import PydanticOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_ollama import ChatOllama
from langchain_openai import ChatOpenAI
from langchain_tavily import TavilySearch
from langsmith import Client

from prompt import REACT_PROMPT_WITH_FORMAT_INSTRUCTIONS
from schemas import AgentResponse

load_dotenv(verbose=True)
client = Client()

tools = [TavilySearch()]
llm = ChatOllama(
    model="gemma3:27b-it-q4_K_M",
    # model="qwen3-coder:30b",
    base_url="http://srv.larnerweb.ru:11434",
    temperature=0,
)
# llm = ChatOpenAI(
#     model="gemma-4-31b-it",
#     base_url="https://api.aitunnel.ru/v1",
#     temperature=0,
# )
# react_prompt = client.pull_prompt(
#     "hwchase17/react", dangerously_pull_public_prompt=True
# )
output_parser = PydanticOutputParser(pydantic_object=AgentResponse)

react_prompt_with_format_instructions = PromptTemplate(
    template=REACT_PROMPT_WITH_FORMAT_INSTRUCTIONS,
    input_variables=["input", "tools", "tool_names", "agent_scratchpad"],
).partial(format_instructions=output_parser.get_format_instructions())

agent = create_react_agent(llm, tools, react_prompt_with_format_instructions)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
chain = agent_executor


def main():
    result = chain.invoke(
        input={
            "input": "Какие постановки сейчас есть в московском театре оперетты? добавь ссылки на источники",
        }
    )
    # print(result)


if __name__ == "__main__":
    main()
