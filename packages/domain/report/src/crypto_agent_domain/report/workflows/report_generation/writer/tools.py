import json
import os
import datetime
import random
from typing import Any, Dict, List, Optional, Union

from ..renderer.tools import get_session_img_path
from .scoring import apply_fixed_scoring_rules

def generate_unique_data_path(thread_id: str,force_clear: bool = False) -> str:
    """生成唯一路径并预创建文件"""

    # 1. 获取当前脚本所在目录 (writer 目录)
    current_dir = os.path.dirname(os.path.abspath(__file__))
    base_dir = os.path.join(current_dir, "output")

    # 2. 确保目录存在
    os.makedirs(base_dir, exist_ok=True)

    # 4. 构造文件名
    filename = f"data_{thread_id}.json"
    path = os.path.join(base_dir, filename)
    
    # 5. 如果文件不存在，初始化为空 JSON
    if not os.path.exists(path) or force_clear:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump({}, f)
            
    return path

def format_dependency_context(generated_data: Dict, dependency_ids: List[str]) -> str:
    """
    直接注入原始 JSON 数据，让 LLM 直接阅读结构化数据
    """
    context_str = ""
    
    for dep_id in dependency_ids:
        # 1. 获取该章节数据
        chapter_data = generated_data.get(dep_id, {})
        if not chapter_data:
            print(f"    [Warn] 依赖数据为空: {dep_id}")
            continue
            
        # 2. 直接序列化为 JSON 字符串
        # ensure_ascii=False 保证中文可读
        # indent=2 保证结构清晰
        json_str = json.dumps(chapter_data, ensure_ascii=False, indent=2)
        
        # 3. 拼接到 Context
        context_str += f"\n【参考数据：{dep_id}】\n"
        context_str += f"```json\n{json_str}\n```\n"
        
    return context_str

def parse_llm_json(content: str):
    """JSON 提取器"""
    import re
    content = content.strip()
    match = re.search(r"```json\s*(.*?)\s*```", content, re.DOTALL)
    if match:
        content = match.group(1)
    
    start = content.find('{')
    end = content.rfind('}')
    if start != -1 and end != -1:
        content = content[start : end+1]

    try:
        return json.loads(content)
    except Exception:
        return {}


def build_pictures_context(thread_id: str, picture_vars: List[str]) -> str:
    """
    从 image/nodes/sessions_data/{thread_id}.json 中读取指定图片变量的 txt 字段，
    以文本形式注入到 Writer 的上下文中。
    """
    if not picture_vars:
        return ""

    session_path = get_session_img_path(thread_id)
    if not os.path.exists(session_path):
        print(f"    [Warn] 未找到会话图片数据文件: {session_path}")
        return ""

    try:
        with open(session_path, "r", encoding="utf-8") as f:
            session_data = json.load(f)
    except Exception as e:
        print(f"    [Warn] 读取会话图片数据失败: {e}")
        return ""

    lines: List[str] = []
    for var in picture_vars:
        images = session_data.get(var)
        if not isinstance(images, list) or not images:
            continue

        collected_display_titles: List[str] = []
        for item in images:
            if isinstance(item, dict):
                display_title = item.get("display_title")
                if isinstance(display_title, str) and display_title.strip():
                    collected_display_titles.append(display_title)
        if not collected_display_titles:
            continue

        # 每个变量单独一段，方便模型理解
        lines.append(f"【图片说明】")
        for display_title in collected_display_titles:
            lines.append(f"图片序号：{display_title}")
        lines.append("\n")  # 空行分隔

    if not lines:
        return ""

    return "\n".join(lines)

