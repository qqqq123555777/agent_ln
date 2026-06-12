import json
import re
import urllib.error
import urllib.request


class MockLLM:
    """A fake brain that follows the same interface as a real LLM."""

    def complete(self, question, tools, scratchpad):
        if scratchpad:
            last_observation = scratchpad[-1]["observation"]
            return f"FINAL: 计算结果是 {last_observation}。"

        expression = self._extract_math_expression(question)
        if expression:
            return f"ACTION: calculator {expression}"

        tool_names = ", ".join(tool.name for tool in tools)
        return f"FINAL: 我目前只会纯文本回答和调用这些工具：{tool_names}。这个问题不需要计算器。"

    def _extract_math_expression(self, text):
        normalized = (
            text.replace("×", "*")
            .replace("x", "*")
            .replace("X", "*")
            .replace("÷", "/")
            .replace("等于多少", "")
            .replace("是多少", "")
            .replace("计算", "")
        )

        matches = re.findall(r"[-+*/().%\d\s]+", normalized)
        candidates = [match.strip() for match in matches if re.search(r"\d", match)]

        for candidate in candidates:
            if any(operator in candidate for operator in ["+", "-", "*", "/", "%"]):
                return candidate

        return None


class DeepSeekLLM:
    """Minimal DeepSeek adapter using OpenAI-compatible chat completions."""

    def __init__(self, api_key, model="deepseek-chat", base_url="https://api.deepseek.com/chat/completions"):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url

    def complete(self, question, tools, scratchpad):
        messages = [
            {
                "role": "system",
                "content": self._system_prompt(tools),
            },
            {
                "role": "user",
                "content": self._build_user_prompt(question, scratchpad),
            },
        ]
        payload = json.dumps(
            {
                "model": self.model,
                "messages": messages,
                "temperature": 0,
            }
        ).encode("utf-8")

        request = urllib.request.Request(
            self.base_url,
            data=payload,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                body = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            error_body = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"DeepSeek HTTP error {exc.code}: {error_body}") from exc

        return body["choices"][0]["message"]["content"].strip()

    def _system_prompt(self, tools):
        tool_lines = "\n".join(f"- {tool.name}: {tool.description}" for tool in tools)
        return f"""
You are a tiny CLI agent.

You must respond with exactly one of these formats:
ACTION: tool_name tool_input
FINAL: your final answer

Available tools:
{tool_lines}

Use ACTION when a tool is useful. Use FINAL when you can answer.
Do not use markdown fences.
""".strip()

    def _build_user_prompt(self, question, scratchpad):
        if not scratchpad:
            return f"Question: {question}"

        history = []
        for item in scratchpad:
            history.append(f"Thought: {item['thought']}")
            if "action" in item:
                history.append(f"Action: {item['action']} {item['action_input']}")
            history.append(f"Observation: {item['observation']}")

        return f"""
Question: {question}

Previous steps:
{chr(10).join(history)}

Decide the next ACTION or FINAL.
""".strip()
