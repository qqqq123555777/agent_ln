class Agent:
    def __init__(self, llm, tools, max_steps=5):
        self.llm = llm
        self.tools = {tool.name: tool for tool in tools}
        self.max_steps = max_steps

    def run(self, question):
        scratchpad = []

        print("User:", question)

        for step in range(1, self.max_steps + 1):
            print(f"\n[Loop {step}] Thinking...")
            llm_output = self.llm.complete(
                question=question,
                tools=self.tools.values(),
                scratchpad=scratchpad,
            )
            print("LLM:", llm_output)

            command = self._parse_command(llm_output)

            if command["type"] == "final":
                return command["content"]

            if command["type"] == "action":
                tool_name = command["tool"]
                tool_input = command["input"]
                tool = self.tools.get(tool_name)

                if not tool:
                    observation = f"Tool not found: {tool_name}"
                else:
                    print(f"Tool call: {tool_name}({tool_input})")
                    observation = tool.run(tool_input)
                    print("Observation:", observation)

                scratchpad.append(
                    {
                        "thought": llm_output,
                        "action": tool_name,
                        "action_input": tool_input,
                        "observation": observation,
                    }
                )
                continue

            scratchpad.append(
                {
                    "thought": llm_output,
                    "observation": "Invalid response format. Use ACTION or FINAL.",
                }
            )

        return "I stopped because the agent reached max_steps before producing a final answer."

    def _parse_command(self, text):
        text = text.strip()

        if text.startswith("FINAL:"):
            return {
                "type": "final",
                "content": text.removeprefix("FINAL:").strip(),
            }

        if text.startswith("ACTION:"):
            payload = text.removeprefix("ACTION:").strip()
            if " " not in payload:
                return {"type": "invalid"}

            tool_name, tool_input = payload.split(" ", 1)
            return {
                "type": "action",
                "tool": tool_name.strip(),
                "input": tool_input.strip(),
            }

        return {"type": "invalid"}
