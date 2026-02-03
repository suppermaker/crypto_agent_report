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