import logging
import re
from typing import Optional

from tree_sitter_language_pack import get_language

from crypto_agent_capabilities.code_search.repo_index.codeblocks.codeblocks import (
    CodeBlock,
    CodeBlockType,
    ReferenceScope,
    RelationshipType,
    ValidationError,
)
from crypto_agent_capabilities.code_search.repo_index.codeblocks.parser.parser import (
    CodeParser,
    NodeMatch,
    commented_out_keywords,
)

logger = logging.getLogger(__name__)


class RustParser(CodeParser):
    def __init__(self, **kwargs):
        language = get_language("rust")
        super().__init__(language, **kwargs)
        self.queries.extend(self._build_queries("rust.scm"))

    @property
    def language(self):
        return "rust"

    def pre_process(self, codeblock: CodeBlock, node_match: NodeMatch):
        """
        预处理：主要处理 identifier 的规范化。
        """
        # Rust 的 impl 块通常没有直接的 identifier，或者 identifier 是 "MyType"
        # 我们可能需要记录它实现了什么 Trait
        if codeblock.type == CodeBlockType.CLASS:
            # 如果这是一个 impl 块，node_match.identifier_node 通常指向 Struct 名
            # 如果是 'impl Trait for Struct'，我们需要特殊的命名处理，防止重名覆盖
            # 这里我们简单地保持 Struct 名，以便将其下的方法归类到 Struct 下
            pass

    def post_process(self, codeblock: CodeBlock):
        """
        后处理：清理类型、处理 impl 块关系、检测注释代码。
        """
        # 1. 标记注释掉的代码
        if codeblock.type == CodeBlockType.COMMENT and self.is_outcommented_code(codeblock.content):
            codeblock.type = CodeBlockType.COMMENTED_OUT_CODE

        # 2. 清理类型引用 (Type Cleanup)
        # Rust 类型经常包含泛型、引用符号等，如 &mut self, Option<String>, Result<T, E>
        # 我们需要提取出 "String", "Result", "T", "E" 作为依赖
        for reference in codeblock.relationships:
            if reference.type == RelationshipType.TYPE or reference.type == RelationshipType.IS_A:
                # 移除 &, &mut, *, mut
                clean_id = re.sub(r"(&mut|&|\*|mut)\s*", "", reference.identifier).strip()

                # 简单的泛型处理：提取 Foo<Bar> 中的 Foo 和 Bar
                # 这里我们主要保留最外层类型作为主要依赖，或者保留完整字符串用于显示
                # 但为了图谱连接，我们可能需要更精细的拆分。
                # 暂时策略：去除生命周期标记 'a
                clean_id = re.sub(r"'\w+\s*", "", clean_id)

                if clean_id != reference.identifier:
                    # 更新 identifier 用于更干净的图展示
                    # 注意：不更改 reference.identifier 本身，以免破坏原始代码片段的引用
                    # 但可以更新 path 属性用于连接
                    reference.path = clean_id.split("::")

        # 3. 处理 impl 块 (Implementation Blocks)
        # 逻辑：impl 块本身在图中应该表现为一个“类定义”或该类的扩展。
        # 如果代码中有 'struct Foo' 和 'impl Foo'，它们可能会产生两个同名的节点。
        # 在索引构建阶段，通常希望将它们视为相关的。

        # 特殊处理：如果是 `impl Trait for Struct`，我们希望记录这种继承/实现关系
        # 在 .scm 中我们已经用 @reference.type 捕获了 Trait

        # 4. 检测空的或只包含注释代码的块
        if (
                codeblock.type in [CodeBlockType.CLASS, CodeBlockType.FUNCTION]
                and len(codeblock.children) == 1
                and codeblock.children[0].type == CodeBlockType.COMMENTED_OUT_CODE
        ):
            codeblock.type = CodeBlockType.COMMENTED_OUT_CODE

        # 5. 重名检测
        # Rust 不允许在同一模块内重名，但 impl 块允许多个
        type_names = set()
        for child in codeblock.children:
            # 只检查非 impl 的类定义，因为 impl 块可以有多个同名的（针对同一个 struct 的多个 impl）
            if child.type == CodeBlockType.CLASS and not child.content.strip().startswith("impl"):
                if child.identifier in type_names:
                    child.validation_errors.append(
                        ValidationError(error=f"Duplicate type name: {child.identifier}")
                    )
                type_names.add(child.identifier)

    def is_outcommented_code(self, comment: str) -> bool:
        """
        检测 Rust 注释是否包含代码。
        """
        if any(keyword in comment.lower() for keyword in commented_out_keywords):
            return True

        clean_comment = comment.strip().lstrip("//").lstrip("/*").rstrip("*/").strip()

        # 启发式：以分号结尾，包含 let, fn, pub, struct 等关键字
        keywords = ["fn ", "let ", "pub ", "struct ", "impl ", "use ", "mod "]
        if clean_comment.endswith(";") or clean_comment.endswith("}"):
            if any(k in clean_comment for k in keywords):
                return True

        return False