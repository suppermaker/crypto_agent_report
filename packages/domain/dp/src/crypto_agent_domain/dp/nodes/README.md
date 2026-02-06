# Router 路由节点

## 功能说明

`router.py` 实现了一个智能路由功能，用于分析用户的差分隐私相关请求，并将请求路由到合适的工作流进行处理。

## 架构设计

### 路由逻辑

路由器通过调用大模型API（qwen3_max）分析用户请求，根据请求的性质进行智能路由：

1. **code_generate 工作流** - 处理编程相关任务
   - 差分隐私算法/协议的代码实现
   - 代码示例、代码生成、代码修改
   - 编程任务、代码调试、代码优化
   - 关键词：实现、编程、代码、写代码、如何写、示例代码等

2. **common_chat 工作流** - 处理知识问答
   - 差分隐私的概念、原理、理论知识
   - DP算法的工作机制、数学原理
   - 领域知识解释和概念澄清
   - 关键词：是什么、为什么、怎么理解、解释、原理、概念等

### 实现方式

路由器使用 `create_agent` 创建，配置了两个路由工具：

- `route_to_code_generate()`: 跳转到代码生成工作流
- `route_to_common_chat()`: 跳转到通用问答工作流

这两个工具返回 `Command(goto=...)`，由 LangGraph 在父级图中完成节点跳转。

## 使用示例

### 1. 代码实现请求（路由到 code_generate）

```
用户：请帮我实现一个拉普拉斯机制的Python代码
路由决策：🔀 跳转到 code_generate 工作流
```

### 2. 知识问答请求（路由到 common_chat）

```
用户：什么是差分隐私？
路由决策：🔀 跳转到 common_chat 工作流
```

### 3. 混合场景

```
用户：请解释一下拉普拉斯机制的原理，并给出实现代码
分析：这个请求包含两部分
- 原理解释 -> common_chat
- 代码实现 -> code_generate
路由决策：根据主要意图选择合适的工作流
```

## 集成方式

在 `agent.py` 中，路由器作为图的入口节点使用：

```python
from crypto_agent_domain.dp.nodes.router import build_router_agent

def build_graph(self, checkpointer: BaseCheckpointSaver = None, backend = None):
    router_agent = build_router_agent(backend=backend)
    builder = StateGraph(AgentState)
    builder.add_node("router", router_agent)
    builder.add_node("code_generate_workflow", build_code_generate_graph(backend))
    builder.add_node("common_chat_workflow", build_common_chat_graph(backend))
    builder.set_entry_point("router")
    return builder.compile(checkpointer=checkpointer)
```

## 提示词设计

路由器的系统提示词 `ROUTER_SYSTEM_PROMPT` 明确定义了：
- 路由器的角色和职责
- 两个工作流的适用场景
- 判断标准和关键词
- 决策指导原则

通过精心设计的提示词，路由器能够准确理解用户意图并做出正确的路由决策。

## 扩展性

如果需要添加新的工作流，只需：
1. 在 `router.py` 中添加新的路由工具函数
2. 更新 `ROUTER_SYSTEM_PROMPT` 包含新工作流的描述
3. 在 `agent.py` 中注册新的工作流节点

## 技术栈

- **LangChain**: Agent框架
- **LangGraph**: 工作流编排（内部工作流）
- **Command 路由**: 通过 `Command(goto=...)` 跳转到子工作流
- **qwen3_max**: 大模型API（用于路由决策）
