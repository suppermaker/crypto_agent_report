import re
def generate_prompts(schema, target_depth, prompt_template):
    """
    根据指定深度生成Prompt列表
    :param schema: 定义的JSON Schema字典
    :param target_depth: 注入批次/深度 (1为第一层key, 2为第二层key...)
    :param prompt_template: Prompt模板字符串 (必须兼容 .format 格式，即花括号已转义)
    :return: 生成的Prompt列表
    """
    generated_results = []
    def flatten_leaves(node, current_path):
        lines = []
        if isinstance(node, dict):
            for k, v in node.items():
                new_path = f"{current_path}-{k}" if current_path else k
                lines.extend(flatten_leaves(v, new_path))
        else:
            note = str(node).replace('\n', ' ')
            if note == "":
                note = "如用户提供信息中未解析到此字段，不允许将此字段加入到你的输出JSON中，直接忽略输出该字段"
            line = f'字段："{current_path}"；备注：{note}。'
            lines.append(line)
        return lines
    def traverse_to_depth(node, current_level, current_path_prefix):
        if current_level == target_depth or not isinstance(node, dict):
            # 1. 获取扁平化信息
            info_lines = flatten_leaves(node, current_path_prefix)
            info_list_text = "\n".join(info_lines)

            # 2. 注入模板
            final_prompt = prompt_template.format(
                path=current_path_prefix,
                info_list_text=info_list_text
            )

            generated_results.append({
                "path": current_path_prefix,
                "prompt": final_prompt
            })
            return

        for k, v in node.items():
            new_prefix = f"{current_path_prefix}-{k}" if current_path_prefix else k
            traverse_to_depth(v, current_level + 1, new_prefix)

    traverse_to_depth(schema, 1, "")
    return generated_results
def split_text_to_chunks(text, chunk_size=20000, window_size=1000):
    """
    将文本按接近指定长度分割，优先按最近的换行符分割，其次按最近的句末标点分割。
    
    参数:
        text: 待分割的文本变量
        chunk_size: 目标切分长度，默认 20000
        window_size: 搜索换行符/句号的范围（目标长度的前后 window_size 个字符内），默认 1000
        
    返回:
        分割后的列表，每个元素是语义完整的文本片段
    """
    if not isinstance(text, str):
        raise ValueError("输入必须是字符串类型")
    if not text:
        return []

    chunks = []
    terminator_pattern = r'[。！？.!?]'
    
    while len(text) > chunk_size:
        search_start = max(0, chunk_size - window_size)
        search_end = min(len(text), chunk_size + window_size)
        search_window = text[search_start:search_end]
        
        target_in_window = chunk_size - search_start
        
        newline_indices = [i for i, char in enumerate(search_window) if char == '\n']
        
        best_split_idx = -1
        
        if newline_indices:
            best_idx_in_window = min(newline_indices, key=lambda x: abs(x - target_in_window))
            best_split_idx = search_start + best_idx_in_window + 1
        else:
            term_matches = list(re.finditer(terminator_pattern, search_window))
            
            if term_matches:
                best_match = min(term_matches, key=lambda m: abs(m.start() - target_in_window))
                best_split_idx = search_start + best_match.end()
            else:
                best_split_idx = chunk_size
                
        chunks.append(text[:best_split_idx])
        text = text[best_split_idx:]
    if text:
        chunks.append(text)
        
    return chunks