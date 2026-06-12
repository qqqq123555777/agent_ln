import argparse
import os

from agent import Agent
from llm import DeepSeekLLM, MockLLM
from tools import CalculatorTool


def build_llm():
    provider = os.getenv("AGENT_LLM", "mock").strip().lower()

    if provider == "deepseek":
        api_key = os.getenv("DEEPSEEK_API_KEY")
        if not api_key:
            raise RuntimeError("AGENT_LLM=deepseek requires DEEPSEEK_API_KEY.")
        return DeepSeekLLM(api_key=api_key)

    return MockLLM()


def main():
    parser = argparse.ArgumentParser(description="A tiny CLI agent with tool calling.")
    parser.add_argument("question", nargs="*", help="Question for the agent.")
    parser.add_argument("--max-steps", type=int, default=5, help="Maximum agent loop steps.")
    args = parser.parse_args()

    question = " ".join(args.question).strip()
    if not question:
        question = input("Ask the agent: ").strip()

    agent = Agent(
        llm=build_llm(),
        tools=[CalculatorTool()],
        max_steps=args.max_steps,
    )

    answer = agent.run(question)
    print("\nAnswer:")
    print(answer)


if __name__ == "__main__":
    main()
