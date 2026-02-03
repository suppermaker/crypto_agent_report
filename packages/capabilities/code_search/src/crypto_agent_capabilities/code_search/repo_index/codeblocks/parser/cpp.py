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


class CppParser(CodeParser):
    def __init__(self, **kwargs):
        # 使用 'cpp' 语言包，通常也能很好地解析 C 代码
        language = get_language("cpp")
        super().__init__(language, **kwargs)
        self.queries.extend(self._build_queries("cpp.scm"))

    @property
    def language(self):
        return "cpp"

    def pre_process(self, codeblock: CodeBlock, node_match: NodeMatch):
        """
        在生成 Block 对象前的预处理。
        主要用于修正 Block 类型，例如识别构造函数。
        """
        # 1. 识别构造函数 (Constructor)
        # 如果一个函数的名称与它所属的类的名称相同，且没有返回类型（Tree-sitter 有时很难区分），则标记为构造函数
        if codeblock.type == CodeBlockType.FUNCTION and codeblock.parent:
            parent_class = codeblock.find_type_in_parents(CodeBlockType.CLASS)
            if parent_class and codeblock.identifier == parent_class.identifier:
                codeblock.type = CodeBlockType.CONSTRUCTOR

        # 2. 识别析构函数 (Destructor)
        # 已经在 .scm 文件中通过 definition.destructor 处理了一部分，
        # 但如果 identifier 以 ~ 开头，再次确认
        if codeblock.type == CodeBlockType.FUNCTION and codeblock.identifier and codeblock.identifier.startswith("~"):
            codeblock.type = CodeBlockType.DESTRUCTOR

    def post_process(self, codeblock: CodeBlock):
        """
        在生成 Block 对象后的后处理。
        用于处理依赖关系、注释代码检测和重复名称检查。
        """
        # 1. 检测被注释掉的代码 (Commented out code)
        if codeblock.type == CodeBlockType.COMMENT and self.is_outcommented_code(codeblock.content):
            codeblock.type = CodeBlockType.COMMENTED_OUT_CODE

        # 2. 清理类型引用中的 C++ 修饰符 (const, *, &, <T>)
        # 我们希望提取核心类型作为依赖，例如 'const std::vector<User>*' -> 依赖 'User' 和 'std::vector'
        for reference in codeblock.relationships:
            if reference.type == RelationshipType.TYPE:
                # 这是一个简化的清理逻辑，实际情况可能需要更复杂的正则
                clean_id = re.sub(r"[\*\&]", "", reference.identifier).strip()
                clean_id = re.sub(r"^const\s+", "", clean_id).strip()
                if clean_id != reference.identifier:
                    # 我们保留原始 identifier 用于显示，但添加清理后的路径用于图连接
                    reference.path = clean_id.split("::")

        # 3. 处理父类继承关系 (IS_A)
        # C++ 中继承关系通常在 class_specifier 的 base_class_clause 中，
        # 如果 .scm 没有完美捕获，可以在这里通过正则补充，或者依赖 .scm 的 @reference.type

        # 4. 如果一个类或函数只包含 "被注释掉的代码"，将其整体标记为无用
        if (
                codeblock.type in [CodeBlockType.CLASS, CodeBlockType.FUNCTION, CodeBlockType.CONSTRUCTOR]
                and len(codeblock.children) == 1
                and codeblock.children[0].type == CodeBlockType.COMMENTED_OUT_CODE
        ):
            codeblock.type = CodeBlockType.COMMENTED_OUT_CODE

        # 5. 重复名称检查 (Validation)
        function_names = set()
        class_names = set()
        # C++ 允许重载，所以普通函数重名是合法的，但为了索引质量，我们可能只记录警告
        # 或者对于完全相同的签名进行警告。这里简化为同名警告。
        for child in codeblock.children:
            if child.type == CodeBlockType.CLASS:
                if child.identifier in class_names:
                    child.validation_errors.append(
                        ValidationError(error=f"Duplicate class name: {child.identifier}")
                    )
                class_names.add(child.identifier)
            # 注意：不检查函数重名，因为 C++ 支持重载 (Overloading)

    def is_outcommented_code(self, comment: str) -> bool:
        """
        检测注释内容是否实际上是代码。
        """
        # 检查常见的“代码残留”标记
        if any(keyword in comment.lower() for keyword in commented_out_keywords):
            return True

        # 针对 C++ 的特殊启发式规则：
        # 如果注释行看起来像以分号结尾的语句，或者包含大括号
        clean_comment = comment.strip().lstrip("//").lstrip("/*").rstrip("*/").strip()

        # 简单的启发式：以分号结尾，且包含赋值或函数调用特征
        if clean_comment.endswith(";") and ("=" in clean_comment or "(" in clean_comment):
            return True

        return False