import logging
import tree_sitter_javascript
from tree_sitter import Language
from crypto_agent_capabilities.code_search.repo_index.codeblocks.parser.parser import CodeParser

logger = logging.getLogger(__name__)


class JavascriptParser(CodeParser):
    def __init__(self, **kwargs):
        # 适配 tree-sitter v0.22+: 使用 tree_sitter_javascript 获取语言
        language = Language(tree_sitter_javascript.language())
        super().__init__(language, **kwargs)
        # 加载查询文件
        self.queries.extend(self._build_queries('javascript.scm'))

    @property
    def language(self):
        return 'javascript'