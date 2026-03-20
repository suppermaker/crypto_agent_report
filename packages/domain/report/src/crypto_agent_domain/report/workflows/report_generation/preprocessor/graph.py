import asyncio
import json
import os
import re
from typing import Any, Dict, TypedDict, Annotated

import requests
from types import SimpleNamespace
from dotenv import load_dotenv
from langgraph.constants import END
from langgraph.graph import StateGraph, add_messages
# from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage,HumanMessage,AIMessage
from packages.domain.report.src.crypto_agent_domain.report.state import ReportState
from .prompts import ask_prompt, parse_user_info_prompt
from .RAG.embedding import embedding, query
from crypto_agent_domain.report.workflows.image.nodes.vision_node import vision_node
from .info import info_json
from langchain_core.callbacks.manager import adispatch_custom_event
from langchain_core.runnables import RunnableConfig
from .utils import generate_prompts, split_text_to_chunks
from .schemas import schema
from .tools import _extract_system_key_info_chapter2

script_dir = os.path.dirname(os.path.abspath(__file__))
load_dotenv()
# openwebui上下文注入的模式匹配
_OPENWEBUI_PATTERN = re.compile(
    r"<openwebui_files>\s*(.*?)\s*</openwebui_files>",
    re.DOTALL | re.IGNORECASE
)
model = ChatOpenAI(
        model="qwen3-max",
        base_url=os.getenv("QWEN_BASE_URL"),
        api_key=os.getenv("QWEN_API_KEY"),
        temperature=0,
        openai_api_key=None
    )

JSON_FIX_PROMPT = """
*你是信息格式化处理专家，负责将用户提供的信息格式化为标准的JSON格式。现用户提供的信息为非规范的JSON格式，请你将其修改为正确的规范的JSON格式。
*不要修改用户的JSON内部的内容，你只被允许做格式规范化，将JSON外部的无关内容删除
**强制要求：严格输出JSON格式，以'{'开头，以'}'结尾，不许输出任何额外不符合JSON格式的字符。
"""


async def _ainvoke(messages):
    return await model.ainvoke(messages, config={"callbacks": []})


async def _ainvoke_text(messages) -> str:
    return (await _ainvoke(messages)).content


def _strip_json_markdown(content: str) -> str:
    return content.replace("```json", "").replace("```", "").strip()


async def _normalize_json_response(content: str) -> Dict[str, Any]:
    cleaned_content = _strip_json_markdown(content)
    try:
        parsed = json.loads(cleaned_content)
        return parsed if isinstance(parsed, dict) else {}
    except Exception:
        fixed_content = await _ainvoke_text(
            [
                SystemMessage(content=JSON_FIX_PROMPT),
                HumanMessage(content=cleaned_content),
            ]
        )
        try:
            parsed = json.loads(_strip_json_markdown(fixed_content))
            return parsed if isinstance(parsed, dict) else {}
        except Exception:
            return {}


async def _request(method, url: str, **kwargs):
    return await asyncio.to_thread(method, url, **kwargs)
def static_get_files(message: SystemMessage) -> dict[str, any]:
    content = message.content
    if not isinstance(content, str) or not content:
        # raise ValueError("SystemMessage.content为空或不是字符串，无法解析openwebui_files。")
        return {}

    m = _OPENWEBUI_PATTERN.search(content)
    if not m:
        # raise ValueError("未找到<openwebui_files>...</openwebui_files> 块。")
        return {}
    json_text = m.group(1).strip()
    try:
        return json.loads(json_text)
    except json.JSONDecodeError as e:
        # raise ValueError(f"openwebui_files JSON解析失败: {e}") from e
        return {}
async def update_or_generate(content):
    # 解析用户意图，希望更新数据还是生成报告；生成回复
    res1 = await _ainvoke_text([SystemMessage(content = """
    你是一个意图分析路由工具，请你分析用户消息，判断用户此次对话是否是希望生成报告。
    如果用户希望直接生成报告，则返回'generate'；
    如果用户希望解析/提取信息，则返回'update'；
    注意：只有用户的语义里面只有生成报告的意图时你才可以返回'generate'，如果用户希望解析/提取信息并生成报告，你应该返回'update'；
    如果用户意图显然不是关于信息提取/解析与报告生成，请你返回other
            """), HumanMessage(content = content)])
    
    if res1 in {"generate", "update"}:
        return res1

    return await _ainvoke_text([SystemMessage(content = """
作为密测智能体，你目前只能够根据用户提供的被测系统资料生成密测报告。你的前置节点已经判断出用户输入内容不在任务规范内，请你根据用户的信息，给出你的回复，引导用户继续提供完整的被测系统资料或者引导用户生成报告。
            """), HumanMessage(content = content)])
def get_files(state: ReportState):
    print("解析文档列表中...")
    print("debug: messages:", state.get("messages", []))
    files = state.get("file_list", [])
    current_files = []
    for message in state.get("messages", []):
        if isinstance(message, SystemMessage):
            data = static_get_files(message).get("files", [])
            for f in data:
                if f not in files:
                    files.append(f)
                    current_files.append(f)
            # print(data)
    print("file_list:", files)
    print("current_files: ", current_files)
    return {"file_list": files, "current_files": current_files}


async def vector_files(state: ReportState):
    print("向量化文件中...")
    # 通过代理获取用户解析后的文档内容
    openwebui_base_api = os.getenv("OPENWEBUI_BASE_API")
    FILE_API = f"{openwebui_base_api}/api/v1/agent_file/get_file_info"
    file_content = state.get("file_content", [])
    uris = state.get("file_vector_uri", [])

    if state.get("current_files", []) != []:
        file_api_result = await _request(
            requests.get,
            FILE_API,
            headers={"X-Agent-Secret": os.getenv("CRYPTO_AGENT_SECRET")},
            params={"ids": [k.get("id") for k in state["current_files"]]},
        )

        # 确保响应有效
        if file_api_result.status_code != 200:
            print(f"API请求失败: {file_api_result.status_code}")
            return {"file_content": file_content, "file_vector_uri": uris}

        api_data = file_api_result.json()
        if not isinstance(api_data, list):
            print(f"API返回数据格式错误: {type(api_data)}")
            return {"file_content": file_content, "file_vector_uri": uris}

        for k in api_data:
            file_content.append(k)

        # 将正文内容进行向量化存储
        data_dir = os.path.join(script_dir, "data")
        os.makedirs(data_dir, exist_ok=True)

        for f in api_data:
            # 检查文件数据是否有效
            if not f or not isinstance(f, dict):
                print(f"Invalid file data received: {f}")
                continue

            # 获取文件ID
            file_id = f.get("id")
            if not file_id:
                print(f"File missing id: {f}")
                continue

            file_name = str(file_id)[:12] if file_id else "unknown_file"

            # 检查data字段
            data = f.get("data")
            if data is None or not isinstance(data, dict):
                print(f"File {file_id}: Missing or invalid data field")
                continue

            # 检查content字段
            content = data.get("content")
            if content is None:
                print(f"File {file_id}: Missing content")
                continue

            # 构建URI并向量化
            uri = os.path.join(script_dir, "data", file_name)
            if uri not in uris:
                try:
                    embedded_uri = await asyncio.to_thread(embedding, uri, content)
                    uris.append(embedded_uri)
                    print(f"Successfully embedded file: {file_id}")
                except Exception as e:
                    print(f"Error embedding file {file_id}: {e}")

    print("向量化结束...")
    return {"file_content": file_content, "file_vector_uri": uris}


def extract_text_from_content(content):
    # content 可能是 str 或 list(多模态parts) 或其他
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        texts = []
        for part in content:
            if isinstance(part, dict):
                # OpenAI / OpenWebUI 常见格式：{"type":"text","text":"..."}
                if part.get("type") == "text" and part.get("text"):
                    texts.append(str(part["text"]))
                # 有些实现可能是 {"text":"..."} 或 {"content":"..."}
                elif part.get("text"):
                    texts.append(str(part["text"]))
                elif part.get("content"):
                    texts.append(str(part["content"]))
            elif isinstance(part, str):
                texts.append(part)
        return "\n".join(t for t in texts if t)
    return str(content)
async def parse_user_info(state: ReportState, config: RunnableConfig):
    # 获取用户文档全文string
    text_message = extract_text_from_content(state["messages"][-1].content)
    file_message = state.get("file_content", [])
    allowed_ids = {f.get("id") for f in (state.get("current_files") or []) if isinstance(f, dict) and f.get("id")}
    file_text = "\n\n".join((item.get("data") or {}).get("content", "") for item in file_message  if isinstance(item, dict) and (item.get("data") or {}).get("content") and item.get("id") in allowed_ids)
    ## 根据key去检索向量化后的用户文档
    # file_text = ""
    # for uid in state.get("file_vector_uri", []):
    #     for key, value in state.get("key_info", []).items():
    #         res = query(uid, key, 1)
    #         content = res[0][0].page_content if res else ""
    #         file_text += f"{key}: "
    #         file_text += content + "\n\n"
    
    print("检索完毕：", file_text)
    # file_text = str(query("系统名称"))
    user_message = file_text + "\n" + text_message
    # 为了防止模型报错，阿里模型限制token [1, 30720]
    # user_message = user_message[:20000]
#     ret = model.invoke(
#         [
#             SystemMessage(
#                 content=f"""
# *你是密码测评信息抽取专家，作为商用密码应用安全性评估工作的前置处理，用户将提供给你被测系统的相关信息，你负责从用户提供的信息中提取是否存在规定的信息：{state["key_info"].keys()}，
# *你需要尽可能提取详细信息，与规定信息字段有关的全部内容都应被提取完整；
# *如果用户提供的信息中存在对应字段的值，则输出存在的字段的{{key, value}}的JSON(直接输出花括号，不要以Markdown格式的JSON输出)；
# *如果一条都不存在，则严格固定输出{{}}；
# *如果部分匹配，则只输出匹配到的key和value，形成json集合，没有匹配到value的key不输出到集合中；
# **注意：只有用户提供的信息确为key对应的value才可以匹配，不允许将key匹配不符合key对应value的值。
# **强制要求：严格输出JSON格式，以'{{'开头，以'}}'结尾，不许输出任何额外不符合JSON格式的字符。
#                 """),
#             HumanMessage(content=user_message)
#         ],
#         config={"callbacks": []},
#     )
    user_message_list = split_text_to_chunks(user_message, 20000)
    parse_prompt_list = generate_prompts(schema, target_depth=2, prompt_template=parse_user_info_prompt)
    merged_info = {}
    merged_info_list = []
    core_info = state.get("core_info", {})
    system_key_info_chapter2 = state.get("system_key_info_chapter2", {})
    # await adispatch_custom_event(
    #     "thinking::beginning", # 事件名称
    #     {"chunk": None}, # 数据
    #     config=config # 必须传入 config
    # )
    for user_message in user_message_list:
        chunk_info = {}
        for prom in parse_prompt_list:
            # await adispatch_custom_event(
            #     "content::custom", 
            #     {"chunk": SimpleNamespace(content=f"正在提取【{prom.get("path")}】信息\n")}, 
            #     config=config
            # )
            ret = model.invoke([SystemMessage(content = prom["prompt"]), HumanMessage(content = user_message)], config={"callbacks": []})
            cleaned_content = ret.content.replace("```json", "").replace("```", "").strip()
            print("信息抽取结果：", cleaned_content)
            try:
                ret_message = json.loads(cleaned_content)
            except:
                # print("json解析出错，使用默认值")
                # 解析出错，调用大模型对错误格式进行处理
                ret = model.invoke(
                [
                    SystemMessage(
                        content=f"""
        *你是信息格式化处理专家，负责将用户提供的信息格式化为标准的JSON格式。现用户提供的信息为非规范的JSON格式，请你将其修改为正确的规范的JSON格式。
        *不要修改用户的JSON内部的内容，你只被允许做格式规范化，将JSON外部的无关内容删除
        **强制要求：严格输出JSON格式，以'{{'开头，以'}}'结尾，不许输出任何额外不符合JSON格式的字符。
                        """),
                    HumanMessage(content=cleaned_content)
                ],
                config={"callbacks": []},
            )
                cleaned_content = ret.content.replace("```json", "").replace("```", "").strip()
                try:
                    ret_message = json.loads(cleaned_content)
                except:
                    ret_message = {}
            for key, val in ret_message.items():
                chunk_info[key] = val
        merged_info_list.append(chunk_info)
    # await adispatch_custom_event(
    #     "thinking::ending", # 事件名称
    #     {"chunk": None}, # 数据
    #     config=config # 必须传入 config
    # )
    print("切块合并列表：", merged_info_list)
    # 直接合并切块的内容
    # for item_json in merged_info_list:
    #     for key, val in item_json.items():
    #         merged_info[key] = merged_info.get(key, "") + "\n" + val
    # print("合并后的切块列表：", merged_info)
    
    # 使用LLM解决合并切块的冲突问题
    merged_info = {}
    for prom in parse_prompt_list:
        ret = model.invoke([SystemMessage(content = prom["prompt"]), HumanMessage(content = str(merged_info_list))], config={"callbacks": []})
        ret_message = json.loads(ret.content)
        for key, val in ret_message.items():
            merged_info[key] = val
    print("merged_info is :", merged_info)
    for key, val in merged_info.items():
        # if key in state["key_info"] and state["key_info"][key] is None:
        key = key.replace(",","，").replace("(", "（").replace(")", "）").replace(" ", "")
        if key in state["key_info"]: # 允许用户更新之前的系统信息
            state["key_info"][key] = val
        if "核心信息表" in key:
            core_info[key.replace("核心信息表-", "")] = val

    chapter2_patch = _extract_system_key_info_chapter2(merged_info)
    for chapter_id, payload in chapter2_patch.items():
        system_key_info_chapter2.setdefault(chapter_id, {})
        system_key_info_chapter2[chapter_id].update(payload)
        
    return {"key_info": state["key_info"], "core_info": core_info, "system_key_info_chapter2": system_key_info_chapter2}
 
def _build_key_info_chapter_map(key_info: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
    key_info_chapter: Dict[str, Dict[str, Any]] = {}
    for section, fields in info_json.items():
        section_dict: Dict[str, Any] = {}
        for field in fields:
            section_dict[field] = key_info.get(field, None)
        key_info_chapter[section] = section_dict
    return key_info_chapter


async def update_state(state: ReportState, config: RunnableConfig):
    # 检查修正数据，避免下次路由错误
    key_info = state.get("key_info")
    for k in key_info:
        if key_info.get(k) == None:
            key_info[k] = ""
    thread_id = config.get("configurable", {}).get("thread_id")
    user_id = config.get("configurable", {}).get("user_id")
    API_URL = os.getenv("ONLINE_EDIT_BASE_API")
    # 查询当前对话是否存在在线维护记录
    report_response = await _request(
        requests.get,
        f"{API_URL}/reportContent/getReportContent?chatId={thread_id}&userId={user_id}",
    )
    res = report_response.json()
    
    have_data = False
    for section, data_json in res.get("data", None).items():
        for key, v in data_json.items():
            if v :
                have_data = True

    # 无记录 -> 发送初始化数据，获取返回值，引导用户在线维护，不更新info_end
    if not have_data:
        key_info = state.get("key_info", {})
        key_info_chapter = _build_key_info_chapter_map(key_info)
        j ={ 
            "projectId": "3", 
            "fileId": "1", 
            "versionId": "1",
            "chatId" : thread_id, 
            "createBy": user_id, 
            "mapData": key_info_chapter
        }
        create_web, save_core_info = await asyncio.gather(
            _request(requests.post, f"{API_URL}/file/saveReport", json=j),
            _request(
                requests.post,
                f"{API_URL}/measured/save",
                json={
                    "projectId": "3",
                    "fileId": "1",
                    "versionId": "1",
                    "chatId": thread_id,
                    "createBy": user_id,
                    **state.get("core_info", {}),
                },
            ),
        )
        print("创建接口发送消息：", j)
        print("创建接口返回结果：", create_web.json())
        USER_JUMP = os.getenv("USER_JUMP_URL")
        url = f"{USER_JUMP}/measurement/detail/1/{user_id}/{thread_id}"
        msg = f"🔗 请[点击此处]({url})查看您的系统信息\n✅ 您可以在线检查并进行更新，如您无需修改，将立即为您生成报告。"
        print("关键信息表保存状态：", save_core_info)

        await adispatch_custom_event(
            "content::custom", # 事件名称
            {
                "chunk": SimpleNamespace(content=msg)
            },
            config=config # 必须传入 config
        )

        return {"key_info": key_info, "system_key_info_chapter2": state.get("system_key_info_chapter2", {})}
    # 有记录 -> 获取接口数据，组装数据，info_end更新为true
    else:
        # 查询关键信息表
        res_core = await _request(requests.get, f"{API_URL}/measured/detail/chat/encapsulation/{thread_id}")
        res_core_json = res_core.json()
        key_info_chapter = res.get("data")
        key_info_chapter["system_info_table"] = res_core_json.get("data", "")
        # 判断用户意图，生成报告时返回"info_end": True,解析数据时更新数据
        info_end = False
        user_want = await update_or_generate(state["messages"][-1].content)
        if user_want == "update":
            key_info = state.get("key_info", {})
            key_info_chapter = _build_key_info_chapter_map(key_info)
            j ={ 
                "projectId": "3", 
                "fileId": "1", 
                "versionId": "1",
                "chatId" : thread_id, 
                "createBy": user_id, 
                "mapData": key_info_chapter
            }
            create_web, save_core_info = await asyncio.gather(
                _request(requests.post, f"{API_URL}/file/saveReport", json=j),
                _request(
                    requests.post,
                    f"{API_URL}/measured/save",
                    json={
                        "projectId": "3",
                        "fileId": "1",
                        "versionId": "1",
                        "chatId": thread_id,
                        "createBy": user_id,
                        **state.get("core_info", {}),
                    },
                ),
            )
            print("更新接口发送消息：", j)
            print("更新接口返回结果：", create_web.json())
            print("关键信息表更新状态：", save_core_info)

            info_end = False
            await adispatch_custom_event(
                "content::custom", # 事件名称
                {
                    "chunk": SimpleNamespace(content="被测系统信息已经提取完成，已经准备好为您生成报告。")
                },
                config=config # 必须传入 config
            )
        elif user_want == "generate":
            info_end = True
        else:
            await adispatch_custom_event(
                "content::custom", # 事件名称
                {
                    "chunk": SimpleNamespace(content=user_want)
                },
                config=config # 必须传入 config
            )


        # TODO 临时这样写，需要后端优化
        key_info_chapter["front_statement"] = {k: key_info[k] for k in key_info if k in ["系统名称"]}
        key_info_chapter["front_conclusion"] = {k: key_info[k] for k in key_info if k in ["系统名称","部署环境","主要功能","网络结构","服务器部署","安全区域"]}
        key_info_chapter["front_overall_3_10"] = {k: key_info[k] for k in key_info if k in ["系统名称"]}
        print("key_info_chapter is :", key_info_chapter)
        return {"info_end": info_end, "key_info_chapter": key_info_chapter, "key_info": key_info, "system_key_info_chapter2": state.get("system_key_info_chapter2", {})}
    # return {"info_end": True, "key_info_chapter": {}, "key_info": {}}
async def ask_user(state: ReportState, config: RunnableConfig):
    print("询问用户")
    need_ask = []
    for key, val in state["key_info"].items():
        if val is None:
            need_ask.append(key)
    print("need_ask", need_ask)
    ret_ask = await _ainvoke(
        [
            SystemMessage(content=ask_prompt),
            HumanMessage(content=f"""[need_ask]:{need_ask}""")
        ]
    )
    await adispatch_custom_event(
        "content::custom",
        {
            "chunk": SimpleNamespace(content=ret_ask.content)
        },
        config=config,
    )
    return {"messages": [ret_ask] }
async def check_key_info(state: ReportState):
    for key,val in state["key_info"].items():
        if val is None:
            # 分析用户语义
            flag = await _ainvoke_text(
                [
                    SystemMessage(
                        content=f"""
*你是一个路由节点，用于收集信息后的节点选择，系统首先收集用户必要信息，但是用户可以选择不再提供直接生成。
*下面提供给你一段用户的消息，如果用户明确希望不继续提供额外信息，而是根据现有信息立即生成报告，请你输出“continue”；否则输出“stop”。 
*如果用户只说明希望生成报告，你应当判定为“stop”，只有用户明确不再提供额外信息或者明确要求基于现有信息直接生成才为“continue”。
*注意，你只能输出“continue”或者“stop”，不要输出除此之外的任何额外字符和内容。 
                        """),
                    HumanMessage(content=next((m.content for m in reversed(state.get("messages") or []) if isinstance(m, HumanMessage)), None))
                ]
            )
            if flag == "continue":
                return "update_state"
            return "ask_user"
    return "update_state"
def init_node(state: ReportState):
    default_key_info = {
        "系统名称": None,
        "部署环境": None,
        "主要功能": None,
        "网络结构": None,
        "服务器部署": None,
        "安全区域": None,
        "是否有物理环境、外部接入、数据存储": None,
		"是否有密码技术进行物理访问身份鉴别": None,
		"是否有电子门禁，电子门禁的类型和关键技术":None,
		"是否有视频监控记录，视频记录完整性": None,
		"电子门禁和视频监控系统的后台存储日志，是否通过密码技术（如摘要、签名）防止被篡改": None,
		"网络拓扑图中，哪些边界部署了VPN或加密网关": None,
		"对外部设备接入内部网络，是否有证书认证或其他密码身份鉴别手段": None,
		"防火墙或网关的访问控制策略列表是否做了完整性保护": None,
		"服务器、数据库、网络设备登录时，是否采用了双因子认证": None,
		"设备远程管理（SSH、HTTPS等）使用的协议版本及加密算法": None,
		"系统日志、安全标记、重要可执行程序（如内核文件、关键服务）是否定期生成哈希值或签名以检测完整性": None,
		"业务系统登录页面的身份鉴别机制（是否使用UKey、数字证书、国密SSL协议等）": None,
		"应用层权限表（ACL）和安全标记是否进行了防篡改保护": None,
		"数据在互联网或内网传输时，采用何种加密协议": None,
		"数据库中敏感字段（或文件系统）是否加密，存储在什么介质上": None,
		"重要数据存储和传输时，是否附带了MAC（消息鉴别码）或电子签名": None,
		"业务流程中是否涉及电子签名、电子印章或时间戳": None,
		"系统使用了哪些密码产品，是否具备《商用密码产品认证证书》": None,
		"密钥管理制度": None,
		"是否有专门的密钥管理规程文档": None,
		"全套密码安全管理制度": None,
    }
    if "key_info" not in state or not isinstance(state["key_info"], dict):
        state["key_info"] = {}
    for k, v in default_key_info.items():
        state["key_info"].setdefault(k, v)
    # state["info_end"] = False
    # print("state[key_info]--------------", state["key_info"])

    if "system_key_info_chapter2" not in state or not isinstance(state["system_key_info_chapter2"], dict):
        state["system_key_info_chapter2"] = {}

    return {"key_info": state["key_info"], "info_end": False}


async def image_process_adapter(state: ReportState, config: RunnableConfig):
    """
    调用 vision_node 来处理消息中的图片。
    它会把图片分类并存入 sessions_data/{thread_id}.json，
    并返回处理结果的消息（例如：'已归档 3 张图片...'）。
    """
    print("📸 [Image Adapter] 检查并处理图片...")

    # 调用原始的 vision_node
    # 注意：vision_node 是 async 的，需要 await
    result = await vision_node(state, config)

    # vision_node 返回的是 {'messages': [...], 'report_images': {...}}
    # 我们只需要将新生成的 AIMessage (告诉用户图片处理结果) 合并回主对话流
    # 我们忽略 'report_images' 键，因为 ReportState 可能没有定义这个字段，
    # 但图片数据已经被 vision_node 的副作用保存到本地 JSON 文件中了。

    new_messages = result.get("messages", [])

    # 如果 vision_node 返回了消息（比如“成功归档...”），我们把它返回给图以更新状态
    if new_messages:
        # 过滤掉“无新图片”这种干扰性消息，或者保留它取决于你的需求
        # 这里直接返回，让用户知道图片被处理了
        return {"messages": new_messages}

    return {}


builder = StateGraph(ReportState)
builder.add_node("init_node", init_node)
builder.add_node("get_files", get_files)
builder.add_node("parse_user_info", parse_user_info)
builder.add_node("ask_user", ask_user)
builder.add_node("update_state", update_state)
# --- 新增：注册图片处理节点 ---
builder.add_node("image_process_adapter", image_process_adapter)
builder.add_node("vector_files", vector_files)

builder.set_entry_point("init_node")


builder.add_edge("init_node", "get_files")
builder.add_edge("get_files", "vector_files")
builder.add_edge("vector_files", "image_process_adapter")
builder.add_edge("image_process_adapter", "parse_user_info")
builder.add_conditional_edges("parse_user_info", check_key_info)
builder.add_edge("ask_user", END)
builder.add_edge("update_state", END)

agent = builder.compile(name="文档处理智能体，用于解析文档；如果用户咨询密评信息是否完善或者提供密评信息进行密评任务，则必须路由到此")

capabilities = {"research"}
if __name__ == "__main__":
    # mess = input("输入内容：")
    # state = {
    #     "messages": [HumanMessage(content=mess)],
    #     # "key_info": key_info  # 初始时，所有字段为None
    # }
    # agent.invoke(state)
    # from IPython.display import Image, display
    # display(Image(agent.get_graph().draw_mermaid_png()))
    print(agent.get_graph().draw_mermaid())
