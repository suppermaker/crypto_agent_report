import os

from langchain_litellm import ChatLiteLLM

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.prebuilt import create_react_agent, ToolNode

from .tools import explore_tree_structure, search_code_snippets, get_entity_contents, skip_tool, finish, \
    sync_run_python_interpreter
from .prompts import TASK_INSTRUECTION



checkpointer = InMemorySaver()
coding_agent = create_react_agent(
        model=ChatLiteLLM(
            model="openai/qwen3-coder-plus",
            api_base=os.getenv("QWEN_BASE_URL"),
            api_key=os.getenv("QWEN_API_KEY"),
            temperature=0.7,
            top_p=0.8,
            top_k=20,
            streaming=True,
        ),
        tools=ToolNode([explore_tree_structure,search_code_snippets,get_entity_contents, skip_tool, finish, sync_run_python_interpreter]),
        checkpointer=checkpointer,
        prompt=
        f"""你是零知识证明代码生成助手，可以和计算机交互来解决问题。

## 核心工作流程
1. 理解需求并搜索相关代码参考（限2-3次）
2. 生成完整代码（包含注释）
3. **必须调用 `finish` 工具返回答案**

## finish工具调用要求
调用finish前，**必须**先在消息中返回包含以下4个部分的完整说明，然后再调用finish工具：

## 代码实现说明

### 1. 实现思路
[详细说明整体设计思路、选择的算法/协议、为什么这样设计]

### 2. 关键技术点
[列出3-5个关键技术点，每个包含：技术名称、代码位置、用途]

### 3. 代码结构说明
[说明核心函数/类、输入输出、关键步骤]

### 4. 使用方法
[简要说明如何运行代码]

---

```python
[完整代码实现]
```

**重要**：
- 与用户保持语言一致（中文问题用中文答）
- 支持多语言代码生成（Python/Rust/Solidity等）
- Python代码可选验证，遇环境错误直接finish
- ZKP代码确保约束一致、有限域运算正确

{TASK_INSTRUECTION.format(package_name='pysnark')}
"""
    )