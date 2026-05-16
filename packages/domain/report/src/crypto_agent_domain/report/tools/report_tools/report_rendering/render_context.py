import base64
import io
from docxtpl import InlineImage, RichText
from docx.shared import Mm
import re
import os
from pathlib import Path
from PIL import Image  
import copy
from ...sessions import report_image_session_path

def merge_up_one_layer(data):
    """
    将 JSON/字典数据向上合并一层（去掉最外层 Key，保留第二层 Key）。
    同时执行深拷贝。
    """
    # 1. 创建一个新的空字典作为新的根
    new_root = {}

    # 2. 遍历原数据的最外层
    for key, inner_content in data.items():
        if isinstance(inner_content, dict):
            new_root.update(copy.deepcopy(inner_content))
    
    return new_root

def process_images_in_context(doc, context: dict) -> dict:
    """
    1. 递归遍历 context。
    2. 找到键名以 '_images' 结尾的项。
    3. 假设该项是一个列表，遍历列表中的每个字典。
    4. 将字典中 key 为 'img' 的 Base64 字符串转换为 InlineImage 对象。
    """
    for key, value in context.items():
        if (key == "var_B_4_1_images"):
            for item in value:
                if isinstance(item, dict):
                    for img_key in ["img1", "img2", "img3"]:
                        if img_key not in item:
                            item[img_key] = ""
                        else:
                            # 如果是字典类型，尝试获取其中的"img"字段
                            if isinstance(item[img_key], dict) and "img" in item[img_key]:
                                item[img_key] = item[img_key]["img"]
        # 1. 判断 Key 是否以 "_images" 结尾，且值是列表 (符合你的 xxx_images 结构)
        if (key == 'images' or key.endswith('_images')) and isinstance(value, list):
            for item in value:
                # 确保 item 是字典，且包含 'img' 键
                if isinstance(item, dict):
                    # 【核心修改】：不再只查 'img'，而是遍历该字典所有的 key
                    # 使用 list(item.keys()) 创建副本进行遍历，以防在修改字典时报错（虽此处只修改值不增删键，但这是好习惯）
                    for sub_key in list(item.keys()):
                        # 判断子键是否以 img 开头 (覆盖了 img, img1, img2, img3 ...)
                        if sub_key.startswith('img'):
                            _convert_base64_to_image(doc, item, sub_key)
        elif isinstance(value, dict):
            process_images_in_context(doc, value)
    return context

def _convert_base64_to_image(doc, item_dict, key_name):
    """辅助函数：执行具体的 Base64 转 InlineImage 逻辑"""
    base64_val = item_dict.get(key_name)
    
    WIDTH_MM = 150   # A4纸除去页边距后的最大宽度 (约 160mm)
    HEIGHT_MM = 110  # 限制最大高度，防止竖图占满一页 (约半页高)

    # 校验是否为有效的非空字符串
    if isinstance(base64_val, str) and base64_val.strip():
        try:
            if "图片" in base64_val:
                print("⚠️ 图片数据为占位符，跳过转换")
                return
            # 处理前缀 data:image/png;base64,
            if "base64," in base64_val:
                base64_val = base64_val.split("base64,")[1]
            else:
                return 
            # 解码
            image_data = base64.b64decode(base64_val)
            image_stream = io.BytesIO(image_data)
            #图像
            img_pil = Image.open(image_stream)
            orig_w, orig_h = img_pil.size
            aspect_ratio = orig_w / orig_h # 计算宽高比
            print(f"DEBUG: 图片原始尺寸: {orig_w}x{orig_h}, 宽高比: {aspect_ratio:.2f}")
            final_width = None
            final_height = None

            image_stream.seek(0)
            if aspect_ratio > 1:
                final_width = Mm(WIDTH_MM)
                img_obj = InlineImage(doc, image_stream, width=final_width)
            else:
                final_height = Mm(HEIGHT_MM)
                img_obj = InlineImage(doc, image_stream, height=final_height)
            
            # 【原地修改】将字符串替换为对象
            item_dict[key_name] = img_obj
            # print(f"DEBUG: 已转换图片")
            
        except Exception as e:
            print(f"⚠️ 图片转换失败: {e}")


def get_mock_context():
    # 一个 1x1 像素红色点的 PNG Base64 字符串 (非常短，适合测试)
    RED_DOT_B64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="

    # 一个 1x1 像素蓝色点的 PNG Base64 字符串
    BLUE_DOT_B64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    return {
        "var_0_context_1": {
            "v1": "",
            "v2": "",
            "v3": "",
            "v4": "",
        },
        "var_0_context_2": {
            "v1": "",
        },
        "var_0_table_1": {
            "firm": {
                "name": "",
                "address": "",
                "code": "",
                "department": "",
                "linkman": {
                    "name": "",
                    "post": "",
                    "department": "",
                    "number": "",
                    "phone": "",
                    "email": "",
                },
            },
            "system": {
                "name": "",
                "key": {
                    "is_assertion_yes": False,
                    "is_assertion_no": False,
                    "department": "",
                },
                "class": {
                    "is_assertion_yes": False,
                    "is_assertion_no": False,
                    "class_num": "",
                    "class_key": "",
                    "number": "",
                    "is_consistent_yes": False,
                    "is_consistent_no": False,
                    "explain": "",
                    "now_class_num": "",
                },
                "network": {
                    "is_assertion_done": {
                        "is_assertion": False,
                        "date": "",
                        "conclusion": "",
                    },
                    "is_assertion_doing": {
                        "is_assertion": False,
                        "name": "",
                    },
                    "is_assertion_dont": {
                        "is_assertion": False
                    }
                },
            },
        },
        "var_0_table_2": {
            "system_name": "",
            "brief_introduction": "",
            "review_situation": "",
            "conclusion": "",
            "score": "",
            "no_applicable": "",
            "high_risk": "",
        },
        "var_0_context_3_1": {
            "v1": "",
            "v2": "",
            "v3": "",
            "v4": "",
            "v5": "",
        },
        "var_0_context_3_2": {
            "v1": "",
            "v2": "",
            "v3": "",
            "v4": "",
            "v5": "",
        },
        "var_0_context_3_3": {
            "v1": "",
            "v2": "",
            "v3": "",
            "v4": "",
            "v5": "",
        },
        "var_0_context_3_4": {
            "v1": "",
            "v2": "",
            "v3": "",
            "v4": "",
            "v5": "",
        },
        "var_0_context_3_5": {
            "v1": "",
            "v2": "",
            "v3": "",
            "v4": "",
            "v5": "",
        },
        "var_0_context_3_6": {
            "v1": "",
            "v2": "",
            "v3": "",
            "v4": "",
            "v5": "",
        },
        "var_0_context_3_7": {
            "v1": "",
            "v2": "",
            "v3": "",
            "v4": "",
            "v5": "",
        },
        "var_0_context_3_8": {
            "v1": "",
            "v2": "",
            "v3": "",
            "v4": "",
            "v5": "",
        },
        "var_0_context_3_9": {
            "v1": "",
            "v2": "",
            "v3": "",
            "v4": "",
            "v5": "",
        },
        "var_0_context_3_10": {
            "v1": "",
            "v2": "",
            "v3": "",
        },
        "var_0_context_4_1":{
            "v1": "",
            "v2": "",
        },
        "var_0_context_4_2":{
            "v1": "",
            "v2": "",
        },
        "var_0_context_4_3":{
            "v1": "",
            "v2": "",
        },
        "var_0_context_4_4":{
            "v1": "",
            "v2": "",
        },"var_0_context_4_5":{
            "v1": "",
            "v2": "",
        },
        "var_0_context_4_6":{
            "v1": "",
            "v2": "",
        },
        "var_0_context_4_7":{
            "v1": "",
            "v2": "",
        },
        "var_0_context_4_8":{
            "v1": "",
            "v2": "",
        },
        "var_1_1_context_1": {
            "v1": "",
            "v2": "",
            "v3": "",
            "v4": "",
            "v5": "",
        },
        "var_1_3_1_table_1": {
            "member": {
                "rooms": [
                {"idx": 1, "name": "", "v1": "", "v2": ""},
                ],
            },
            "leader": {
                "name": "",
                "task": "",
                "pass": "",
            }
        },
        "var_1_3_2_context_1": "",
        "var_1_3_3_context_1": "",
        "var_1_3_4_context_1": "",
        "var_1_3_5_context_1": "",
        "var_2_1_context_1": "",
        "var_2_2_images": [
            {
                "img": "暂无图片",
                "display_title": "无",
                "txt": ""
            }
        ],
        "var_2_2_context_1": "",
        "var_2_3_1_context_1": "",
        "var_2_3_2_context_1": "",
        "var_2_3_3_context_1": "",
        "var_2_3_4_context_1": "",
        "var_2_4_1_table_1": {
            "rooms": [
                {"idx": 1, "name": "", "v1": "", "v2": ""},
            ],
        },
       "var_2_4_2_table_1": {
            "rooms": [
                {"idx": 1, "name": "", "v1": "", "v2": "", "v3": ""}
            ],
        },
        "var_2_4_3_table_1": {
            "rooms": [
                {"idx": 1, "name": "", "v1": "", "v2": "", "v3": "", "v4": "", "v5": ""}
            ],
        },
        "var_2_4_4_table_1": {
            "rooms": [
                {"idx": 1, "name": "", "v1": "", "v2": "", "v3": "", "v4": "", "v5": "", "v6": "", "v7": ""}
            ],
        },
        "var_2_4_5_table_1": {
            "rooms": [
                {"idx": 1, "name": "", "v1": "", "v2": "", "v3": "", "v4": "", "v5": ""}
            ],
        },
        "var_2_4_6_table_1": {
            "rooms": [
                {"idx": 1, "name": "", "v1": "", "v2": "", "v3": "", "v4": ""}
            ],
        },
        "var_2_4_7_table_1": {
            "rooms": [
                {"idx": 1, "name": "", "v1": "", "v2": "", "v3": ""}
            ],
        },
        "var_2_4_8_table_1": {
            "rooms": [
                {"idx": 1, "name": "", "v1": "", "v2": "", "v3": "", "v4": ""}
            ],
        },
        "var_2_4_9_table_1": {
            "rooms": [
                {"idx": 1, "name": "", "v1": ""}
            ],
        },
        "var_2_4_10_table_1": {
            "rooms": [
                {"idx": 1, "name": "", "v1": "", "v2": "", "v3": ""}
            ],
        },
        "var_2_5_table_1": {
            "rooms": [
                {"idx": 1, "name": "", "v1": ""},
            ],
        },
        "var_2_7_context_1": "",
        "var_3_1_2_context_1": "",
        "var_3_1_3_table_1": {
            "rooms": [
                {"idx": 1, "name": "", "v1": "", "v2": "", "v3": ""},
            ],
            "total_v1": "",
        },
        "var_3_2_2_table_1": {
            "rooms": [
                {"idx": 1, "name": "", "v1": "", "v2": "", "v3": ""},
            ],
        },
        "var_3_2_3_images": [
            {
                "img": "暂无图片",
                "display_title": "无",
                "txt": ""
            }
        ],
        "var_3_2_3_context_1": "",
        "var_3_3_2_1_table_1": {
            "rooms": [
                {"idx": 1, "name": "", "v1": {"interview": False, "doc": False, "site": False, "config": False, "tool": False}, "v2": ""}
            ],
        },
        "var_3_3_2_1_table_2": {
            "rooms": [
                {"idx": 1, "name": "", "v1": {"interview": False, "doc": False, "site": False, "config": False, "tool": False}, "v2": ""}
            ],
        },
        "var_3_3_2_1_table_3": {
            "rooms": [
                {"idx": 1, "name": "", "v1": {"interview": False, "doc": False, "site": False, "config": False, "tool": False}, "v2": ""}
            ],
        },
        "var_3_3_2_1_table_4": {
            "rooms": [
                {"idx": 1, "name": "", "v1": {"interview": False, "doc": False, "site": False, "config": False, "tool": False}, "v2": ""}
            ],
        },
        "var_5_1_table_1": {
            "data_confidentiality": {
                "rooms": [{"idx": 1, "name": "", "v1": "", "v2": "", "v3": ""}]
            },
            "data_integrity": {
                "rooms": [{"idx": 1, "name": "", "v1": "", "v2": "", "v3": ""}]
            },
        },
        # 场景 1: 直接位于根目录下的 images
        "var_A_1_images": [
            {
                # 测试带前缀的情况
                "img": f"暂无图片", 
                "display_title": "无",
                "txt": ""
            },
            {
                # 测试不带前缀的情况
                "img": "暂无图片", 
                "display_title": "无",
                "txt": ""
            }
        ],
        'var_A_1_table_1': 
        {
        'identity':
            {
                'rooms': [{'idx': 1, 'name': '西电', 'v1': '0', 'v2': '1', 'v3': '-1', 'v4': '0', 'score': '1'}, {'idx': 1, 'name': '西电', 'v1': '0', 'v2': '1', 'v3': '-1', 'v4': '0', 'score': '1'}], 
                'score': '0.5'
            },
        'access_integrity': {
                'rooms': [{'idx': 1, 'name': '西电', 'v1': '0', 'v2': '1', 'v3': '-1', 'v4': '0', 'score': '1'}, {'idx': 1, 'name': '西电', 'v1': '0', 'v2': '1', 'v3': '-1', 'v4': '0', 'score': '1'}], 
                'score': '0.5'
            },
        'surveillance_integrity': {
                'rooms': [{'idx': 1, 'name': '西电', 'v1': '0', 'v2': '1', 'v3': '-1', 'v4': '0', 'score': '1'}, {'idx': 1, 'name': '西电', 'v1': '0', 'v2': '1', 'v3': '-1', 'v4': '0', 'score': '1'}], 
                'score': '0.5'
            }},
        "var_A_2_images": [
            {
                # 测试带前缀的情况
                "img": "暂无图片", 
                "display_title": "无",
                "txt": ""
            },
        ],
        "var_A_3_images": [
            {
                # 测试带前缀的情况
                "img": "暂无图片", 
                "display_title": "无",
                "txt": ""
            }
        ],
        "var_A_4_images": [
            {
                # 测试带前缀的情况
                "img": "暂无图片", 
                "display_title": "无",
                "txt": ""
            },
        ],
        "var_A_5_images": [
            {
                "img": "暂无图片", 
                "display_title": "无",
                "txt": ""
            }
        ],
        "var_A_6_images": [
            {
                "img": "暂无图片", 
                "display_title": "无",
                "txt": ""
            }
        ],
        "var_A_7_images": [
            {
                # 测试带前缀的情况
                "img": "暂无图片", 
                "display_title": "无",
                "txt": ""
            }
        ],
        "var_A_8_images": [
            {
                # 测试带前缀的情况
                "img": "暂无图片", 
                "display_title": "无",
                "txt": ""
            }
        ],
        "var_B_1_table_1": {
            "text": {
                "type": "",
                "date": "",
                "firm": "",
                "money": "",
                "unit_price": "",  
            },
            "images": [
                {
                    "img": "暂无图片", 
                    "txt": ""
                }
            ]
        },
        "var_B_2_table_1": {
            "date_in": "未提供",
            "date_out": "未提供",
            "firm": "未提供",
            "personnel": "未提供",
        },
        "var_B_2_1_images": [
            {
                "img": "测评地点在本地，无需提供图片。", 
                "txt": ""
            }
        ],
        "var_B_2_table_2": {
            "text": {
                "date_in": "未提供",
                "date_out": "未提供",
                "firm": "未提供",
                "site": "未提供",
                "personnel": "未提供",
            },
            "images": [
                {
                    "img": "暂无图片",
                    "txt": ""
                }
            ]
        },
        "var_B_3_table_1": {
            "images": [
                {
                    "img": "暂无图片",
                    "txt": ""
                }
            ]
        },
        "var_B_3_table_2": {
            "images": [
                {
                    "img": "暂无图片",
                    "txt": ""
                }
            ]
        },
        "var_B_3_table_3": {
            "text": {
                "name": "未提供",
                "date": "未提供",
            },
            "images": [
                {
                    "img": "暂无图片",
                    "txt": ""
                }
            ]
        },
        "var_B_3_table_4": {
            "text": {
                "date": "未提供",
            },
            "images": [
                {
                    "img": "暂无图片",
                    "txt": ""
                }
            ]
        },
        "var_B_4_table_1": {
            "rooms": [{
                "idx": 1,
                "v1": "未提供",
                "v2": "未提供",
                "v3": "未提供",
            }],
        },
        "var_B_4_1_images": [
            {
                "img1": "暂无图片",
                "img2": "暂无图片",
                "img3": "暂无图片"
            },
        ],
        "var_B_5_table_1": {
            "text": {
                "name": "未提供",
                "date": "未提供",
            },
            "images": [
                {   
                    "img": "暂无图片", 
                    "txt": ""   
                }
            ],
        },

    }


def _bool_to_checkbox(obj):
    """将 dict/list 中的 bool 值转换为 '☑'/'□' 便于模板渲染。"""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, bool):
                obj[k] = "☑" if v else "□"
            else:
                _bool_to_checkbox(v)
    elif isinstance(obj, list):
        for item in obj:
            _bool_to_checkbox(item)

def fill_empty_values(data):
    """
    递归处理字典和列表，将所有空字符串 "" 替换为 "未提供"
    """
    # 情况 1: 如果是字典，遍历键值对
    if isinstance(data, dict):
        return {k: fill_empty_values(v) for k, v in data.items()}
    
    # 情况 2: 如果是列表，遍历其中的每个元素
    elif isinstance(data, list):
        return [fill_empty_values(item) for item in data]
    
    # 情况 3: 如果值恰好是空字符串，返回 "未提供"
    elif data == "未提供" or data == "未生成":
        return RichText("*未提供*", color='FF0000', highlight='yellow')
    
    # 情况 4: 其他情况（数字、布尔值、非空字符串等），保持原样
    return data


def _is_unchecked(value):
    return value is False or value in {"□", "☐", "", None}


def _clear_unselected_other_fields(context: dict) -> None:
    table = context.get("var_0_table_1")
    if not isinstance(table, dict):
        return
    service = table.get("system", {}).get("service", {})
    rules = [
        (("scope",), "v6", "v6_number"),
        (("people",), "v4", "other_name"),
        (("object",), "v4", "other_name"),
        (("network",), "v3", "other_name"),
        (("link",), "v4", "other_name"),
    ]
    for container_path, checkbox_key, text_key in rules:
        container = service if container_path[0] != "link" else table.get("system", {})
        for key in container_path:
            container = container.get(key, {}) if isinstance(container, dict) else {}
        if isinstance(container, dict) and _is_unchecked(container.get(checkbox_key)):
            container[text_key] = ""


def pre_process_data(context: dict) -> dict:

    _clear_unselected_other_fields(context)
    context = fill_empty_values(context)
    """
    通用预处理函数：
    1. 扫描 context 中所有 key
    2. 如果 key 以 "table_" 后跟数字结尾 (模拟 table_x)
    3. 并且内容包含 rooms 列表
    4. 并且 rooms 里包含 v1 字典
    -> 则自动生成 c_开头 的符号字段
    """
    pattern = re.compile(r'table_\d+$')
    # 遍历最外层的每一个变量 (例如: var_4_xxx_table_1, var_5_xxx_table_2)
    for key, value in context.items():
        if not pattern.search(key):
            continue  #如果不匹配，直接跳过
        if 'rooms' not in value or not isinstance(value['rooms'], list):
            continue
        if re.search(r'table_\d+$', key):
            # 遍历 rooms 列表中的每一行数据
            for room in value['rooms']:
                # --- 条件3：room 中必须有 v1，且 v1 必须是字典 ---
                if 'v1' in room and isinstance(room['v1'], dict):
                    # 动态遍历 v1 里的所有字段 (interview, doc, tool...)
                    for sub_key, sub_val in room['v1'].items():

                        room['v1'][sub_key] = "☑" if sub_val else "□"
    # 处理基本信息表中的布尔勾选项
    if "var_0_table_1" in context and isinstance(context["var_0_table_1"], dict):
        _bool_to_checkbox(context["var_0_table_1"])
    return context

def get_session_img_path(thread_id: str) -> str:
    """根据统一 ToolSessionStore 协议生成图片 session 文件路径。"""
    return str(report_image_session_path(thread_id))
