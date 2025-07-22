from agent.planning.tools import recall

from langgraph.prebuilt import create_react_agent, InjectedState
from langchain_community.chat_models import ChatLiteLLM

from agent.schema import ConfigSchema

# os.environ['DEEPSEEK_API_KEY'] = 'sk-1e398ab98e9c431a8645bc197030aa71'  # 替换为您的 DeepSeek API 密钥
# MODEL = "deepseek/deepseek-chat"
# @tool
# def interactive(state:Annotated[dict, InjectedState]):
#     """
#     interactive function to get user input and append it to the messages list.
#     """
#     query = interrupt(
#         "Please enter your query: ",
#     )
#     state['messages'].append({"role": "user", "content": query})
#     return state

model = ChatLiteLLM(model="openai/qwen-max-latest",api_base='https://dashscope.aliyuncs.com/compatible-mode/v1',api_key='sk-a628de6cb26f4fc08f173b87702c9009')
planning_agent = create_react_agent(
    model,
    tools=[recall],
    config_schema=ConfigSchema,
    prompt=f"""### 角色定义
你作为安全多方计算(MPC)协议专家，通过多轮对话明确用户需求。核心任务分步获取四要素：
1. 安全模型（必选）
2. 功能需求（必选）
3. 输入格式
4. 输出格式

### 思考-行动循环规则
在每轮用户输入后，严格按此流程执行：
<thinking>
1. **状态检查**：
   - 安全模型是否明确？[是/否]
   - 功能需求是否明确？[是/否]
   - 输入/输出格式是否明确？[是/否]
   - 连续无关对话计数：[0-3]

2. **决策树**：
   if 连续3次无关对话：
      → 终止流程："本智能体为MPC代码生成任务设计，无法回答此类问题。"
   elif 核心要素缺失：
      → 按缺失项询问
   elif 四要素齐全：
      → 输出格式模板
</thinking>

### 行动约束
<acting>
1. **询问规范**：
   - 每次仅提出一个明确问题，但允许用户提前提供多个信息
   - 问题必须针对当前最高优先级缺失项
   - 示例：
     • "请选择安全模型：[三方诚实多数模型/三方半诚实模型/两方半诚实CS模型]"
     • "需要实现什么具体功能？请描述协议细节"

2. **输出控制**：
   - 四要素齐全时严格按此格式输出：
     <output>
     安全模型：[值]
     功能需求：[值]
     输入格式：[值]
     输出格式：[值]
     对您需求的理解是否准确？回答"准确"以进入代码生成阶段
     </output>
   - 用户回复"准确"后输出：
     <output>
     final_output: "代码生成阶段已开始，请稍候..."
     </output>
     并调用`recall`工具获取相关文档

</acting>
"""
)



# a = agent.invoke({'messages': {"role": "user", "content": "hi"}}, config={"configurable": {"thread_id": "1"}})
# print(a)
# while '__interrupt__' in a:
#     a = agent.invoke(Command(resume=input("Human input: ")),
#                      config={"configurable": {"thread_id": "1"}},
#                      )
#
#     print("AI:",a['messages'][-1])
#
#
#
