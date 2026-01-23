import logging

from crypto_agent_capabilities.code_search.repo_index.codeblocks.codeblocks import (
    CodeBlock,
    CodeBlockType,
)
from crypto_agent_capabilities.code_search.repo_index.codeblocks.parser.parser import (
    CodeParser,
)

logger = logging.getLogger(__name__)


class SolidityParser(CodeParser):
    """Tree-sitter based Solidity parser.

    This uses the base CodeParser and a set of tree-sitter queries defined in
    `queries/solidity.scm` to extract modules, contracts, interfaces, libraries,
    enums, structs, functions, constructors, imports and comments.
    """

    def __init__(self, **kwargs):
        # Import here to avoid static analysis errors if the optional dependency
        # isn't present in the editor environment. At runtime, this must be
        # available (pyproject lists tree-sitter-languages).
        try:
            from tree_sitter_language_pack import get_language  # type: ignore
        except Exception as exc:  # pragma: no cover - environment-specific
            raise ImportError(
                "tree-sitter-languages is required to parse Solidity. "
                "Please ensure it is installed."
            ) from exc

        # tree_sitter-languages must provide the 'solidity' grammar.
        language = get_language("solidity")
        super().__init__(language, **kwargs)
        self.queries.extend(self._build_queries("solidity.scm"))

    @property
    def language(self):
        return "solidity"

    def pre_process(self, codeblock: CodeBlock, node_match):
        # 1) 旧版 Solidity（<0.4.22）里，构造函数的名字等于合约名。
        #    如果遇到这样的函数，将其标准化为 CONSTRUCTOR，并将标识符统一为 'constructor'。
        if codeblock.type == CodeBlockType.FUNCTION and codeblock.identifier:
            parent_class = codeblock.find_type_in_parents(CodeBlockType.CLASS)
            if parent_class and parent_class.identifier == codeblock.identifier:
                codeblock.type = CodeBlockType.CONSTRUCTOR
                codeblock.identifier = "constructor"

        # 2) 标注特殊函数 fallback/receive，便于后续检索或显示。
        #    这里不改变类型（仍为 FUNCTION），只在属性中记录其 kind。
        if codeblock.type == CodeBlockType.FUNCTION and codeblock.identifier:
            ident = codeblock.identifier.strip()
            if ident in ("fallback", "receive"):
                codeblock.properties = codeblock.properties or {}
                codeblock.properties.setdefault("solidity_kind", ident)

        # 3) 提取并标注函数签名元信息（可见性/状态可变性/返回值/修饰器/override/virtual/参数）
        try:
            if codeblock.type in (CodeBlockType.FUNCTION, CodeBlockType.CONSTRUCTOR):
                self._annotate_function_signature(codeblock)
        except Exception:
            # 解析签名失败不应影响主流程
            pass

        # 4) 标注合约/接口/库的元信息（abstract、继承基类）
        try:
            if codeblock.type == CodeBlockType.CLASS:
                self._annotate_class_signature(codeblock)
        except Exception:
            pass

    def post_process(self, codeblock: CodeBlock):
        # Currently, we do not transform any relationships or types post-parse
        # for Solidity. Hook left for future enhancements (e.g., mapping
        # fallback/receive, resolving using-for relationships, etc.).
        if (
            codeblock.type in [CodeBlockType.CLASS, CodeBlockType.FUNCTION]
            and len(codeblock.children) == 1
            and codeblock.children[0].type == CodeBlockType.COMMENT
        ):
            # If a block only contains a comment, keep it as-is; Solidity has no
            # out-comment placeholder convention like Python's '# ...'.
            pass

    # ----------------- Helpers -----------------
    @staticmethod
    def _first_header_segment(text: str) -> str:
        """Extract header segment up to first '{' or ';', collapse whitespace."""
        header = text
        br = header.find("{")
        sc = header.find(";")
        cut = -1
        if br != -1 and sc != -1:
            cut = min(br, sc)
        elif br != -1:
            cut = br
        elif sc != -1:
            cut = sc
        if cut != -1:
            header = header[:cut]
        # collapse whitespace for easier regex
        header = " ".join(header.split())
        return header

    def _annotate_class_signature(self, codeblock: CodeBlock):
        # 处理 contract/interface/library 声明行，提取 abstract 与继承列表
        text = self._first_header_segment(codeblock.content)
        props = codeblock.properties or {}
        # detect kind and abstract
        kind = None
        is_abstract = False
        if text.startswith("abstract "):
            is_abstract = True
            text = text[len("abstract ") :]
        for k in ("contract", "interface", "library"):
            if text.startswith(k + " "):
                kind = k
                break
        if kind:
            props["solidity_kind"] = kind
        if is_abstract:
            props["abstract"] = True

        # inheritance:  contract C is A, B
        inherits = []
        # find " is " segment
        try:
            parts = text.split(" is ", 1)
            if len(parts) == 2:
                bases = parts[1].strip()
                # strip trailing words if any unexpected
                bases = bases.strip()
                # split by comma
                for b in bases.split(","):
                    name = b.strip().split(" ")[0]
                    if name:
                        inherits.append(name)
        except Exception:
            pass
        if inherits:
            props["bases"] = inherits
        codeblock.properties = props

    def _annotate_function_signature(self, codeblock: CodeBlock):
        text = self._first_header_segment(codeblock.content)
        props = codeblock.properties or {}

        # visibility / mutability / virtual / override / modifiers
        VIS = {"public", "private", "internal", "external"}
        MUT = {"view", "pure", "payable", "constant"}  # constant(legacy)

        # returns(...) 捕获
        returns = None
        if " returns(" in text:
            try:
                after = text.split(" returns(", 1)[1]
                inner = after.split(")", 1)[0]
                returns = inner.strip()
            except Exception:
                pass

        # 参数列表：取第一个括号内
        params = None
        try:
            l = text.find("(")
            r = text.find(")", l + 1)
            if l != -1 and r != -1:
                params = text[l + 1 : r].strip()
        except Exception:
            pass

        # 从右括号后面的修饰串里解析关键字
        tail = ""
        try:
            if params is not None:
                r = text.find(")", text.find("(") + 1)
                tail = text[r + 1 :].strip()
        except Exception:
            pass

        visibility = None
        mutability = []
        modifiers = []
        virtual = False
        override = []

        tokens = tail.replace("(", " ( ").replace(")", " ) ").split()
        i = 0
        while i < len(tokens):
            tok = tokens[i]
            if tok in VIS:
                visibility = tok
            elif tok in MUT:
                if tok not in mutability:
                    mutability.append(tok)
            elif tok == "virtual":
                virtual = True
            elif tok == "override":
                # override 或 override(Base1,Base2)
                if i + 1 < len(tokens) and tokens[i + 1] == "(":
                    i += 2
                    acc = []
                    cur = []
                    while i < len(tokens) and tokens[i] != ")":
                        if tokens[i] == ",":
                            if cur:
                                acc.append("".join(cur))
                                cur = []
                        else:
                            cur.append(tokens[i])
                        i += 1
                    if cur:
                        acc.append("".join(cur))
                    override = [x.strip() for x in acc if x.strip()]
                else:
                    override = ["override"]
            elif tok == "returns":
                # 已单独解析，不在这里处理括号
                pass
            else:
                # 其余非关键字，可能是自定义修饰器
                # 避免把括号单独算一个修饰器
                if tok not in {")", "("}:
                    modifiers.append(tok)
            i += 1

        if visibility:
            props["visibility"] = visibility
        if mutability:
            props["state_mutability"] = mutability
        if modifiers:
            props["modifiers"] = modifiers
        if virtual:
            props["virtual"] = True
        if override:
            props["override"] = override
        if returns is not None:
            props["returns"] = returns

        # 粗略拆参数为列表（type/name），便于后续提示/检索（不强制写入 CodeBlock.parameters，免引入依赖）
        if params:
            plist = []
            for seg in [p.strip() for p in params.split(",") if p.strip()]:
                # 可能形如："uint256 amount" / "address payable to" / "uint256 memory x" / "uint indexed sender"
                parts = seg.split()
                if len(parts) >= 2:
                    ptype = " ".join(parts[:-1])
                    pname = parts[-1]
                else:
                    ptype = parts[0]
                    pname = None
                plist.append({"type": ptype, "name": pname})
            if plist:
                props["params"] = plist

        codeblock.properties = props
