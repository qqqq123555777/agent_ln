# Tiny Agent MVP

一个最小 Python CLI agent，用来学习两个核心概念：

- Agent Loop：模型思考，决定下一步，观察工具结果，再继续。
- Tool Calling：模型输出工具调用指令，程序执行工具，再把结果交回模型。

## 运行 Mock LLM

```powershell
python main.py "1234 * 5678 等于多少"
```

你会看到类似流程：

```text
[Loop 1] Thinking...
LLM: ACTION: calculator 1234 * 5678
Tool call: calculator(1234 * 5678)
Observation: 7006652

[Loop 2] Thinking...
LLM: FINAL: 计算结果是 7006652。
```

## 切换到 DeepSeek

设置环境变量后同一套 agent loop 会直接换成真实模型：

```powershell
$env:AGENT_LLM="deepseek"
$env:DEEPSEEK_API_KEY="你的 key"
python main.py "1234 * 5678 等于多少"
```

## 文件结构

```text
main.py    CLI 入口
agent.py   Agent Loop
llm.py     Mock LLM 和 DeepSeek LLM
tools.py   CalculatorTool
```

## 约定协议

LLM 必须输出其中一种格式：

```text
ACTION: calculator 1234 * 5678
FINAL: 最终回答
```

程序只负责解析这两类输出。这个设计很朴素，但足够看清 agent 的身体怎么动。

z修改测试