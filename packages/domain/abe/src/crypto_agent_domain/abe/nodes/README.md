# Router 路由节点

## 功能说明

`router.py` 实现了一个智能路由功能，用于分析用户的属性基加密（ABE）相关请求，并将请求路由到合适的工作流进行处理。

## 架构设计

### 路由逻辑

路由器通过调用大模型API（qwen3_max）分析用户请求，根据请求的性质进行智能路由：

1. **code_generate 工作流** - 处理编程相关任务
   - ABE/访问控制加密相关代码实现
   - CP-ABE / KP-ABE / MA-ABE 核心流程实现
   - Setup / KeyGen / Encrypt / Decrypt 等接口实现
   - 访问策略/LSSS矩阵/访问树等策略构造与求解
   - 关键词：实现、编程、代码、写代码、示例代码、接口、函数、库、调试、性能、加解密、配对、访问策略、LSSS、矩阵、访问树、阈值、属性、密钥生成等

2. **common_chat 工作流** - 处理知识问答
   - ABE 的概念、原理、理论知识
   - CP-ABE / KP-ABE 范式差异与适用场景
   - 访问结构、单调性、LSSS表示、访问树等理论问题
   - 关键词：是什么、为什么、怎么理解、解释、原理、概念、区别、安全模型、证明、访问结构、LSSS、访问树、双线性配对等

### 实现方式

路由器使用 `create_agent` 创建，配置了两个路由工具：

- `route_to_code_generate()`: 跳转到代码生成工作流
- `route_to_common_chat()`: 跳转到通用问答工作流

这两个工具都返回 `Command` 对象，使用 `Command.PARENT` 在父级图中进行节点跳转。

## 使用示例

### 1. 代码实现请求（路由到 code_generate）

```
用户：请帮我实现一个 CP-ABE 的 KeyGen 和 Encrypt 代码
路由决策：🔀 跳转到 code_generate 工作流
```

### 2. 知识问答请求（路由到 common_chat）

```
用户：什么是属性基加密（ABE）？
路由决策：🔀 跳转到 common_chat 工作流
```

### 3. 混合场景

```
用户：请解释一下 CP-ABE 的访问策略原理，并给出实现代码
分析：这个请求包含两部分
- 原理解释 -> common_chat
- 代码实现 -> code_generate
路由决策：根据主要意图选择合适的工作流
```

## 集成方式

在 `agent.py` 中，路由器被集成到主工作流图中：

```python
from crypto_agent_domain.abe.nodes.router import router_agent

def build_graph(self, checkpointer: BaseCheckpointSaver = None, backend = None):
    builder = StateGraph(AgentState)
    
    # 添加路由节点作为入口点
    builder.add_node("router", router_agent)
    # 添加两个工作流节点
    builder.add_node("code_generate_workflow", code_generate_graph)
    builder.add_node("common_chat_workflow", common_chat_graph)
    
    # 设置路由节点为入口点
    builder.set_entry_point("router")
    
    agent = builder.compile(checkpointer=checkpointer)
    return agent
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
- **LangGraph**: 工作流编排
- **Command**: 节点跳转机制
- **qwen3_max**: 大模型API（用于路由决策）
