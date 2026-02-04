import argparse
import ast
import json  # [新增] 用于解析 .ipynb 文件
import os
import re
from collections import Counter, defaultdict
from typing import List

import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.lines import Line2D
from tree_sitter import Parser as TSParser
from tree_sitter_language_pack import get_language as ts_get_language

VERSION = "v2.3"  # Updated for .ipynb support
NODE_TYPE_DIRECTORY = "directory"
NODE_TYPE_FILE = "file"
NODE_TYPE_CLASS = "class"
NODE_TYPE_FUNCTION = "function"
EDGE_TYPE_CONTAINS = "contains"
EDGE_TYPE_INHERITS = "inherits"
EDGE_TYPE_INVOKES = "invokes"
EDGE_TYPE_IMPORTS = "imports"

VALID_NODE_TYPES = [
    NODE_TYPE_DIRECTORY,
    NODE_TYPE_FILE,
    NODE_TYPE_CLASS,
    NODE_TYPE_FUNCTION,
]
VALID_EDGE_TYPES = [
    EDGE_TYPE_CONTAINS,
    EDGE_TYPE_INHERITS,
    EDGE_TYPE_INVOKES,
    EDGE_TYPE_IMPORTS,
]

SKIP_DIRS = [".github", ".git", "node_modules", "dist", "build", "out", "target", "bin", "obj"]


def is_skip_dir(dirname):
    for skip_dir in SKIP_DIRS:
        if skip_dir in dirname:
            return True
    return False


def handle_edge_cases(code):
    # hard-coded edge cases
    code = code.replace("\ufeff", "")
    code = code.replace("constants.False", "_False")
    code = code.replace("constants.True", "_True")
    code = code.replace("False", "_False")
    code = code.replace("True", "_True")
    code = code.replace("DOMAIN\\username", "DOMAIN\\\\username")
    code = code.replace("Error, ", "Error as ")
    code = code.replace("Exception, ", "Exception as ")
    code = code.replace("print ", "yield ")
    pattern = r"except\s+\(([^,]+)\s+as\s+([^)]+)\):"
    # Replace 'as' with ','
    code = re.sub(pattern, r"except (\1, \2):", code)
    code = code.replace("raise AttributeError as aname", "raise AttributeError")
    return code


# -------------------- Tree-sitter Helper --------------------

def _get_parser(lang_name):
    lang = ts_get_language(lang_name)
    parser = TSParser(language=lang)
    return parser


def node_text(source_bytes, n):
    return source_bytes[n.start_byte: n.end_byte].decode('utf-8', errors='ignore')


# -------------------- Python Support (Modified for Notebooks) --------------------

def find_imports(filepath, repo_path, tree=None):
    """Find Python imports via AST (for .py files)."""
    if tree is None:
        try:
            with open(filepath, "r") as file:
                tree = ast.parse(file.read(), filename=filepath)
        except:
            raise SyntaxError
        # include all imports for file
        candidates = ast.walk(tree)
    else:
        # only include top level import for classes/functions
        candidates = ast.iter_child_nodes(tree)

    imports = []
    for node in candidates:
        if isinstance(node, ast.Import):
            # Handle 'import module' and 'import module as alias'
            for alias in node.names:
                module_name = alias.name
                asname = alias.asname
                imports.append(
                    {"type": "import", "module": module_name, "alias": asname}
                )
        elif isinstance(node, ast.ImportFrom):
            # Handle 'from ... import ...' statements
            import_entities = []
            for alias in node.names:
                if alias.name == "*":
                    import_entities = [{"name": "*", "alias": None}]
                    break
                else:
                    entity_name = alias.name
                    asname = alias.asname
                    import_entities.append({"name": entity_name, "alias": asname})

            # Calculate the module name for relative imports
            if node.level == 0:
                # Absolute import
                module_name = node.module
            else:
                # Relative import
                rel_path = os.path.relpath(filepath, repo_path)
                # rel_dir = os.path.dirname(rel_path)
                package_parts = rel_path.split(os.sep)

                # Adjust for the level of relative import
                if len(package_parts) >= node.level:
                    package_parts = package_parts[: -node.level]
                else:
                    package_parts = []

                if node.module:
                    module_name = ".".join(package_parts + [node.module])
                else:
                    module_name = ".".join(package_parts)

            imports.append(
                {"type": "from", "module": module_name, "entities": import_entities}
            )
    return imports


class CodeAnalyzer(ast.NodeVisitor):
    def __init__(self, filename, source_code=None):  # [修改] 增加 source_code 参数
        self.filename = filename
        self.nodes = []
        self.node_name_stack = []
        self.node_type_stack = []
        self.source_code = source_code  # [修改] 保存源码

    def visit_ClassDef(self, node):
        class_name = node.name
        full_class_name = ".".join(self.node_name_stack + [class_name])
        self.nodes.append(
            {
                "name": full_class_name,
                "type": NODE_TYPE_CLASS,
                "code": self._get_source_segment(node),
                "start_line": node.lineno,
                "end_line": node.end_lineno,
            }
        )

        self.node_name_stack.append(class_name)
        self.node_type_stack.append(NODE_TYPE_CLASS)
        self.generic_visit(node)
        self.node_name_stack.pop()
        self.node_type_stack.pop()

    def visit_FunctionDef(self, node):
        if (
                self.node_type_stack
                and self.node_type_stack[-1] == NODE_TYPE_CLASS
                and node.name == "__init__"
        ):
            return
        self._visit_func(node)

    def visit_AsyncFunctionDef(self, node):
        self._visit_func(node)

    def _visit_func(self, node):
        function_name = node.name
        full_function_name = ".".join(self.node_name_stack + [function_name])
        self.nodes.append(
            {
                "name": full_function_name,
                "parent_type": self.node_type_stack[-1]
                if self.node_type_stack
                else None,
                "type": NODE_TYPE_FUNCTION,
                "code": self._get_source_segment(node),
                "start_line": node.lineno,
                "end_line": node.end_lineno,
            }
        )

        self.node_name_stack.append(function_name)
        self.node_type_stack.append(NODE_TYPE_FUNCTION)
        self.generic_visit(node)
        self.node_name_stack.pop()
        self.node_type_stack.pop()

    def _get_source_segment(self, node):
        # [修改] 如果内存中有源码，优先使用内存源码（适配 Notebook）
        if self.source_code is not None:
            return ast.get_source_segment(self.source_code, node)

        with open(self.filename, "r") as file:
            source_code = file.read()
        return ast.get_source_segment(source_code, node)


def analyze_file(filepath, code_content=None):  # [修改] 增加 code_content 参数
    if code_content is not None:
        code = code_content
    else:
        with open(filepath, "r") as file:
            code = file.read()
        # code = handle_edge_cases(code)

    try:
        tree = ast.parse(code, filename=filepath)
    except:
        # Notebook 生成的代码可能包含 magic commands (%), 尝试简单清理
        try:
            clean_lines = [l if not l.strip().startswith(("%", "!")) else "# " + l for l in code.splitlines()]
            code = "\n".join(clean_lines)
            tree = ast.parse(code, filename=filepath)
        except:
            raise SyntaxError

    analyzer = CodeAnalyzer(filepath, source_code=code)  # [修改] 传入 code
    try:
        analyzer.visit(tree)
    except RecursionError:
        pass
    return analyzer.nodes


# [新增] 专门用于解析 Jupyter Notebook
def analyze_notebook_file(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            nb = json.load(f)

        code_cells = []
        for cell in nb.get("cells", []):
            if cell.get("cell_type") == "code":
                source = cell.get("source", [])
                if isinstance(source, list):
                    code_cells.append("".join(source))
                else:
                    code_cells.append(str(source))

        # 将所有代码单元符合并为一个 Python 脚本字符串
        full_code = "\n\n".join(code_cells)

        # 复用现有的 analyze_file 逻辑
        return analyze_file(filepath, code_content=full_code)
    except Exception:
        # 忽略解析错误
        return []


def resolve_module(module_name, repo_path):
    # Try to resolve as a .py file
    module_path = os.path.join(repo_path, module_name.replace(".", "/") + ".py")
    if os.path.isfile(module_path):
        return module_path

    # Try to resolve as a package (__init__.py)
    init_path = os.path.join(repo_path, module_name.replace(".", "/"), "__init__.py")
    if os.path.isfile(init_path):
        return init_path

    return None


def add_imports(root_node, imports, graph, repo_path):
    for imp in imports:
        if imp["type"] == "import":
            module_name = imp["module"]
            module_path = resolve_module(module_name, repo_path)
            if module_path:
                imp_filename = os.path.relpath(module_path, repo_path)
                if graph.has_node(imp_filename):
                    graph.add_edge(
                        root_node,
                        imp_filename,
                        type=EDGE_TYPE_IMPORTS,
                        alias=imp["alias"],
                    )
        elif imp["type"] == "from":
            module_name = imp["module"]
            entities = imp["entities"]

            if len(entities) == 1 and entities[0]["name"] == "*":
                module_path = resolve_module(module_name, repo_path)
                if module_path:
                    imp_filename = os.path.relpath(module_path, repo_path)
                    if graph.has_node(imp_filename):
                        graph.add_edge(
                            root_node, imp_filename, type=EDGE_TYPE_IMPORTS, alias=None
                        )
                continue

            for entity in entities:
                entity_name, entity_alias = entity["name"], entity["alias"]
                entity_module_name = f"{module_name}.{entity_name}"
                entity_module_path = resolve_module(entity_module_name, repo_path)
                if entity_module_path:
                    entity_filename = os.path.relpath(entity_module_path, repo_path)
                    if graph.has_node(entity_filename):
                        graph.add_edge(
                            root_node,
                            entity_filename,
                            type=EDGE_TYPE_IMPORTS,
                            alias=entity_alias,
                        )
                else:
                    module_path = resolve_module(module_name, repo_path)
                    if module_path:
                        imp_filename = os.path.relpath(module_path, repo_path)
                        node = f"{imp_filename}:{entity_name}"
                        if graph.has_node(node):
                            graph.add_edge(
                                root_node,
                                node,
                                type=EDGE_TYPE_IMPORTS,
                                alias=entity_alias,
                            )
                        elif graph.has_node(imp_filename):
                            graph.add_edge(
                                root_node,
                                imp_filename,
                                type=EDGE_TYPE_IMPORTS,
                                alias=entity_alias,
                            )


# -------------------- Solidity Support (Original) --------------------

def _get_solidity_parser():
    lang = ts_get_language("solidity")
    parser = TSParser(language=lang)
    return parser


def analyze_solidity_file(filepath):
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        source = f.read()

    parser = _get_solidity_parser()
    tree = parser.parse(bytes(source, "utf-8"))
    root = tree.root_node

    results = []
    stack = []

    class_types = {
        "contract_definition",
        "interface_definition",
        "library_definition",
    }

    def n_text(n):
        return source[n.start_byte: n.end_byte]

    def add_node(name_stack, n, ntype):
        name = ".".join(name_stack)
        results.append(
            {
                "name": name,
                "type": ntype,
                "code": n_text(n),
                "start_line": n.start_point[0] + 1,
                "end_line": n.end_point[0] + 1,
            }
        )

    def walk(n):
        if n.type in class_types:
            ident = None
            for ch in n.children:
                if ch.type == "identifier":
                    ident = n_text(ch).strip()
                    break
            if ident:
                stack.append(ident)
                add_node(stack, n, NODE_TYPE_CLASS)

                for ch in n.children:
                    if ch.type in ("function_definition", "constructor_definition"):
                        func_name = None
                        for sub in ch.children:
                            if sub.type == "function_definition_header":
                                for sub2 in sub.children:
                                    if sub2.type == "identifier":
                                        func_name = n_text(sub2).strip()
                                        break
                            if func_name: break
                            if sub.type == "identifier":
                                func_name = n_text(sub).strip()
                                break
                        if not func_name:
                            func_name = "constructor"
                        stack.append(func_name)
                        add_node(stack, ch, NODE_TYPE_FUNCTION)
                        stack.pop()

                for ch in n.children:
                    walk(ch)
                stack.pop()
                return

        for ch in n.children:
            walk(ch)

    walk(root)
    return results


def find_imports_solidity(filepath, repo_path):
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        source = f.read()
    parser = _get_solidity_parser()
    tree = parser.parse(bytes(source, "utf-8"))
    root = tree.root_node

    imports = []
    cur_dir = os.path.dirname(filepath)

    def n_text(n):
        return source[n.start_byte: n.end_byte]

    def walk(n):
        if n.type == "import_directive":
            path = None
            for ch in n.children:
                if ch.type in ("string_literal", "path", "import_path"):
                    text = n_text(ch).strip()
                    if text.startswith(('"', "'")) and text.endswith(('"', "'")):
                        text = text[1:-1]
                    path = text
                    break
            if path:
                if path.startswith("."):
                    abs_p = os.path.normpath(os.path.join(cur_dir, path))
                    if os.path.exists(abs_p):
                        rel_p = os.path.relpath(abs_p, repo_path)
                        imports.append(rel_p)
        for ch in n.children:
            walk(ch)

    walk(root)
    return imports


# -------------------- C++ Support (New) --------------------

def analyze_cpp_file(filepath):
    with open(filepath, "rb") as f:
        source_bytes = f.read()

    parser = _get_parser("cpp")
    tree = parser.parse(source_bytes)
    root = tree.root_node

    nodes = []

    def get_identifier(node):
        child_by_field = node.child_by_field_name("name")
        if child_by_field: return node_text(source_bytes, child_by_field)
        for child in node.children:
            if child.type in ("type_identifier", "identifier", "field_identifier"):
                return node_text(source_bytes, child)
            if child.type == "function_declarator":
                return get_identifier(child)
            if child.type == "qualified_identifier":
                return node_text(source_bytes, child)
        return None

    def add_node(name, ntype, node):
        nodes.append({
            "name": name,
            "type": ntype,
            "code": node_text(source_bytes, node),
            "start_line": node.start_point[0] + 1,
            "end_line": node.end_point[0] + 1,
        })

    def walk(node, prefix):
        current_prefix = prefix
        if node.type == "namespace_definition":
            ident = get_identifier(node)
            if ident:
                current_prefix = f"{prefix}::{ident}" if prefix else ident

        elif node.type in ("class_specifier", "struct_specifier"):
            ident = get_identifier(node)
            if ident:
                full_name = f"{prefix}::{ident}" if prefix else ident
                add_node(full_name, NODE_TYPE_CLASS, node)
                current_prefix = full_name

        elif node.type == "function_definition":
            ident = get_identifier(node)
            if ident:
                ident = ident.split("<")[0].split("(")[0]
                full_name = f"{prefix}::{ident}" if prefix else ident
                add_node(full_name, NODE_TYPE_FUNCTION, node)
                return

        for child in node.children:
            walk(child, current_prefix)

    walk(root, "")
    return nodes


def find_imports_cpp(filepath, repo_path):
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
    imports = []
    matches = re.findall(r'#include\s+"([^"]+)"', content)
    cur_dir = os.path.dirname(filepath)
    for match in matches:
        abs_path = os.path.normpath(os.path.join(cur_dir, match))
        if os.path.exists(abs_path):
            imports.append(os.path.relpath(abs_path, repo_path))
        else:
            abs_path_root = os.path.normpath(os.path.join(repo_path, match))
            if os.path.exists(abs_path_root):
                imports.append(os.path.relpath(abs_path_root, repo_path))
    return imports


def analyze_cpp_invokes_inherits(node_code):
    parser = _get_parser("cpp")
    tree = parser.parse(bytes(node_code, "utf-8"))
    invocations = []
    inheritances = []
    source_bytes = bytes(node_code, "utf-8")

    def walk(n):
        if n.type == "base_class_clause":
            for child in n.children:
                if child.type == "type_identifier":
                    inheritances.append(node_text(source_bytes, child))
        if n.type == "call_expression":
            func_node = n.child_by_field_name("function")
            if func_node:
                if func_node.type == "identifier":
                    invocations.append(node_text(source_bytes, func_node))
                elif func_node.type == "field_expression":
                    field = func_node.child_by_field_name("field")
                    if field: invocations.append(node_text(source_bytes, field))
                elif func_node.type == "qualified_identifier":
                    name = func_node.child_by_field_name("name")
                    if name: invocations.append(node_text(source_bytes, name))
        for child in n.children:
            walk(child)

    walk(tree.root_node)
    return invocations, inheritances


# -------------------- Rust Support (New) --------------------

def analyze_rust_file(filepath):
    with open(filepath, "rb") as f:
        source_bytes = f.read()
    parser = _get_parser("rust")
    tree = parser.parse(source_bytes)
    nodes = []

    def get_ident(n):
        for child in n.children:
            if child.type in ("identifier", "type_identifier"):
                return node_text(source_bytes, child)
        return None

    def add_node(name, ntype, node):
        nodes.append({
            "name": name,
            "type": ntype,
            "code": node_text(source_bytes, node),
            "start_line": node.start_point[0] + 1,
            "end_line": node.end_point[0] + 1,
        })

    def walk(node, prefix):
        current_prefix = prefix
        if node.type == "mod_item":
            ident = get_ident(node)
            if ident:
                current_prefix = f"{prefix}::{ident}" if prefix else ident
        elif node.type in ("struct_item", "enum_item", "trait_item"):
            ident = get_ident(node)
            if ident:
                full_name = f"{prefix}::{ident}" if prefix else ident
                add_node(full_name, NODE_TYPE_CLASS, node)
                current_prefix = full_name
        elif node.type == "impl_item":
            type_node = node.child_by_field_name("type")
            type_name = None
            if type_node:
                type_name = node_text(source_bytes, type_node)
            if type_name:
                type_name = type_name.split("<")[0].strip()
                current_prefix = f"{prefix}::{type_name}" if prefix else type_name
        elif node.type == "function_item":
            ident = get_ident(node)
            if ident:
                full_name = f"{prefix}::{ident}" if prefix else ident
                add_node(full_name, NODE_TYPE_FUNCTION, node)
                return

        for child in node.children:
            walk(child, current_prefix)

    walk(tree.root_node, "")
    return nodes


def find_imports_rust(filepath, repo_path):
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
    imports = []
    mod_matches = re.findall(r'mod\s+([a-zA-Z0-9_]+);', content)
    cur_dir = os.path.dirname(filepath)
    for mod in mod_matches:
        p1 = os.path.join(cur_dir, f"{mod}.rs")
        p2 = os.path.join(cur_dir, mod, "mod.rs")
        if os.path.exists(p1):
            imports.append(os.path.relpath(p1, repo_path))
        elif os.path.exists(p2):
            imports.append(os.path.relpath(p2, repo_path))
    return imports


def analyze_rust_invokes_inherits(node_code):
    parser = _get_parser("rust")
    tree = parser.parse(bytes(node_code, "utf-8"))
    invocations = []
    inheritances = []
    source_bytes = bytes(node_code, "utf-8")

    def walk(n):
        if n.type == "call_expression":
            func = n.child_by_field_name("function")
            if func:
                if func.type == "identifier":
                    invocations.append(node_text(source_bytes, func))
                elif func.type == "scoped_identifier":
                    name = func.child_by_field_name("name")
                    if name: invocations.append(node_text(source_bytes, name))
                elif func.type == "field_expression":
                    field = func.child_by_field_name("field")
                    if field: invocations.append(node_text(source_bytes, field))
        elif n.type == "macro_invocation":
            macro = n.child_by_field_name("macro")
            if macro: invocations.append(node_text(source_bytes, macro))
        for child in n.children:
            walk(child)

    walk(tree.root_node)
    return invocations, inheritances


# -------------------- General Helpers --------------------

def resolve_symlink(file_path):
    if os.path.islink(file_path):
        relative_target = os.readlink(file_path)
        symlink_dir = os.path.dirname(os.path.dirname(file_path))
        absolute_target = os.path.abspath(os.path.join(symlink_dir, relative_target))
        if not os.path.exists(absolute_target):
            print(f"The target file does not exist: {absolute_target}")
            return None
        return absolute_target
    else:
        print(f"{file_path} is not a symbolic link.")
        return None


def get_inner_nodes(query_node, src_node, graph):
    inner_nodes = []
    for _, dst_node, attr in graph.edges(src_node, data=True):
        if attr["type"] == EDGE_TYPE_CONTAINS and dst_node != query_node:
            inner_nodes.append(dst_node)
            if (
                    graph.nodes[dst_node]["type"] == NODE_TYPE_CLASS
            ):  # only include class's inner nodes
                inner_nodes.extend(get_inner_nodes(query_node, dst_node, graph))
    return inner_nodes


def find_all_possible_callee(node, graph):
    callee_nodes, callee_alias = [], {}
    cur_node = node
    pre_node = node

    def find_parent(_cur_node):
        for predecessor in graph.predecessors(_cur_node):
            for key, attr in graph.get_edge_data(predecessor, _cur_node).items():
                if attr["type"] == EDGE_TYPE_CONTAINS:
                    return predecessor

    while True:
        callee_nodes.extend(get_inner_nodes(pre_node, cur_node, graph))

        if graph.nodes[cur_node]["type"] == NODE_TYPE_FILE:
            # check recursive imported files
            file_list = []
            file_stack = [cur_node]
            while len(file_stack) > 0:
                for _, dst_node, attr in graph.edges(file_stack.pop(), data=True):
                    if attr[
                        "type"
                    ] == EDGE_TYPE_IMPORTS and dst_node not in file_list + [cur_node]:
                        if graph.nodes[dst_node][
                            "type"
                        ] == NODE_TYPE_FILE and dst_node.endswith("__init__.py"):
                            file_list.append(dst_node)
                            file_stack.append(dst_node)

            for file in file_list:
                callee_nodes.extend(get_inner_nodes(cur_node, file, graph))
                for _, dst_node, attr in graph.edges(file, data=True):
                    if attr["type"] == EDGE_TYPE_IMPORTS:
                        if attr["alias"] is not None:
                            callee_alias[attr["alias"]] = dst_node
                        if graph.nodes[dst_node]["type"] in [
                            NODE_TYPE_FILE,
                            NODE_TYPE_CLASS,
                        ]:
                            callee_nodes.extend(get_inner_nodes(file, dst_node, graph))
                        if graph.nodes[dst_node]["type"] in [
                            NODE_TYPE_FUNCTION,
                            NODE_TYPE_CLASS,
                        ]:
                            callee_nodes.append(dst_node)

            # check imported functions and classes
            for _, dst_node, attr in graph.edges(cur_node, data=True):
                if attr["type"] == EDGE_TYPE_IMPORTS:
                    if attr["alias"] is not None:
                        callee_alias[attr["alias"]] = dst_node
                    if graph.nodes[dst_node]["type"] in [
                        NODE_TYPE_FILE,
                        NODE_TYPE_CLASS,
                    ]:
                        callee_nodes.extend(get_inner_nodes(cur_node, dst_node, graph))
                    if graph.nodes[dst_node]["type"] in [
                        NODE_TYPE_FUNCTION,
                        NODE_TYPE_CLASS,
                    ]:
                        callee_nodes.append(dst_node)

            break

        pre_node = cur_node
        cur_node = find_parent(cur_node)
        if not cur_node: break  # Safety break

    return callee_nodes, callee_alias


def analyze_init(node, code_tree, graph, repo_path):
    caller_name = node.split(":")[-1].split(".")[-1]
    file_path = os.path.join(repo_path, node.split(":")[0])

    invocations = []
    inheritances = []

    def add_invoke(func_name):
        invocations.append(func_name)

    def add_inheritance(class_name):
        inheritances.append(class_name)

    def process_decorator_node(_decorator_node):
        if isinstance(_decorator_node, ast.Name):
            add_invoke(_decorator_node.id)
        else:
            for _sub_node in ast.walk(_decorator_node):
                if isinstance(_sub_node, ast.Call) and isinstance(
                        _sub_node.func, ast.Name
                ):
                    add_invoke(_sub_node.func.id)
                elif isinstance(_sub_node, ast.Attribute):
                    add_invoke(_sub_node.attr)

    def process_inheritance_node(_inheritance_node):
        if isinstance(_inheritance_node, ast.Attribute):
            add_inheritance(_inheritance_node.attr)
        if isinstance(_inheritance_node, ast.Name):
            add_inheritance(_inheritance_node.id)

    for ast_node in ast.walk(code_tree):
        if isinstance(ast_node, ast.ClassDef) and ast_node.name == caller_name:
            # add imports
            imports = find_imports(file_path, repo_path, tree=ast_node)
            add_imports(node, imports, graph, repo_path)

            for inheritance_node in ast_node.bases:
                process_inheritance_node(inheritance_node)

            for decorator_node in ast_node.decorator_list:
                process_decorator_node(decorator_node)

            for body_item in ast_node.body:
                if (
                        isinstance(body_item, ast.FunctionDef)
                        and body_item.name == "__init__"
                ):
                    # add imports
                    imports = find_imports(file_path, repo_path, tree=body_item)
                    add_imports(node, imports, graph, repo_path)

                    for decorator_node in body_item.decorator_list:
                        process_decorator_node(decorator_node)

                    for sub_node in ast.walk(body_item):
                        if isinstance(sub_node, ast.Call):
                            if isinstance(sub_node.func, ast.Name):  # function or class
                                add_invoke(sub_node.func.id)
                            if isinstance(
                                    sub_node.func, ast.Attribute
                            ):  # member function
                                add_invoke(sub_node.func.attr)
                    break
            break

    return invocations, inheritances


def analyze_invokes(node, code_tree, graph, repo_path):
    caller_name = node.split(":")[-1].split(".")[-1]
    file_path = os.path.join(repo_path, node.split(":")[0])
    invocations = []

    def add_invoke(func_name):
        invocations.append(func_name)

    def process_decorator_node(_decorator_node):
        if isinstance(_decorator_node, ast.Name):
            add_invoke(_decorator_node.id)
        else:
            for _sub_node in ast.walk(_decorator_node):
                if isinstance(_sub_node, ast.Call) and isinstance(
                        _sub_node.func, ast.Name
                ):
                    add_invoke(_sub_node.func.id)
                elif isinstance(_sub_node, ast.Attribute):
                    add_invoke(_sub_node.attr)

    def traverse_call(_node):
        for child in ast.iter_child_nodes(_node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            elif isinstance(child, ast.Call):
                if isinstance(child.func, ast.Name):
                    add_invoke(child.func.id)
                elif isinstance(child.func, ast.Attribute):
                    add_invoke(child.func.attr)
            traverse_call(child)

    for ast_node in ast.walk(code_tree):
        if (
                isinstance(ast_node, (ast.FunctionDef, ast.AsyncFunctionDef))
                and ast_node.name == caller_name
        ):
            imports = find_imports(file_path, repo_path, tree=ast_node)
            add_imports(node, imports, graph, repo_path)

            for decorator_node in ast_node.decorator_list:
                process_decorator_node(decorator_node)
            traverse_call(ast_node)
            break

    return invocations


# -------------------- Build Graph --------------------

def build_graph(repo_path, fuzzy_search=True, global_import=False):
    graph = nx.MultiDiGraph()
    file_nodes = {}

    ## add nodes
    graph.add_node("/", type=NODE_TYPE_DIRECTORY)
    dir_stack: List[str] = []
    dir_include_stack: List[bool] = []

    for root, _, files in os.walk(repo_path):
        dirname = os.path.relpath(root, repo_path)
        if dirname == ".":
            dirname = "/"
        elif is_skip_dir(dirname):
            continue
        else:
            graph.add_node(dirname, type=NODE_TYPE_DIRECTORY)
            parent_dirname = os.path.dirname(dirname)
            if parent_dirname == "":
                parent_dirname = "/"
            graph.add_edge(parent_dirname, dirname, type=EDGE_TYPE_CONTAINS)

        # in reverse step, remove directories that do not contain code file
        while len(dir_stack) > 0 and not dirname.startswith(dir_stack[-1]):
            if not dir_include_stack[-1]:
                graph.remove_node(dir_stack[-1])
            dir_stack.pop()
            dir_include_stack.pop()
        if dirname != "/":
            dir_stack.append(dirname)
            dir_include_stack.append(False)

        dir_has_code = False
        for file in files:
            file_path = os.path.join(root, file)
            if os.path.islink(file_path):
                continue

            filename = os.path.relpath(file_path, repo_path)
            nodes = []
            file_lang = None
            file_content = ""

            # Dispatch analysis
            try:
                if file.endswith(".py"):
                    dir_has_code = True
                    file_lang = "python"
                    with open(file_path, "r") as f:
                        file_content = f.read()
                    nodes = analyze_file(file_path)  # Original Python analysis

                # [新增] Notebook (.ipynb) 支持
                elif file.endswith(".ipynb"):
                    dir_has_code = True
                    file_lang = "python"
                    # 这里必须提取转换后的 Python 代码，并存入图节点的 code 属性
                    # 否则后续 analyze_invokes 中的 ast.parse 会因为读取到原始 JSON 而报错
                    with open(file_path, "r", encoding="utf-8") as f:
                        nb = json.load(f)
                        srcs = []
                        for cell in nb.get("cells", []):
                            if cell.get("cell_type") == "code":
                                source = cell.get("source", [])
                                if isinstance(source, list):
                                    srcs.append("".join(source))
                                else:
                                    srcs.append(str(source))
                        file_content = "\n\n".join(srcs)

                    # 复用 analyze_notebook_file 逻辑 (或者这里其实已经提取了，直接调 analyze_file 也可以，但调用封装好的函数更清晰)
                    # 为了效率，既然我们已经提取了 code，可以直接调 analyze_file
                    nodes = analyze_file(file_path, code_content=file_content)

                elif file.endswith(".sol"):
                    dir_has_code = True
                    file_lang = "solidity"
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        file_content = f.read()
                    nodes = analyze_solidity_file(file_path)
                elif file.endswith((".cpp", ".cc", ".cxx", ".h", ".hpp", ".c")):
                    dir_has_code = True
                    file_lang = "cpp"
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        file_content = f.read()
                    nodes = analyze_cpp_file(file_path)
                elif file.endswith(".rs"):
                    dir_has_code = True
                    file_lang = "rust"
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        file_content = f.read()
                    nodes = analyze_rust_file(file_path)
                else:
                    continue
            except Exception:
                continue

            graph.add_node(filename, type=NODE_TYPE_FILE, code=file_content, language=file_lang)
            file_nodes[filename] = file_path

            # add edges with type=contains
            graph.add_edge(dirname, filename, type=EDGE_TYPE_CONTAINS)
            for node in nodes:
                full_name = f"{filename}:{node['name']}"
                graph.add_node(
                    full_name,
                    type=node["type"],
                    code=node["code"],
                    start_line=node["start_line"],
                    end_line=node["end_line"],
                    language=file_lang
                )

                # Determine parent (namespace/class nesting)
                if file_lang == "cpp":
                    # C++ uses :: separator
                    name_parts = node["name"].split("::")
                    joiner = "::"
                else:
                    # Python/Solidity/Rust use . separator
                    name_parts = node["name"].split(".")
                    joiner = "."

                if len(name_parts) == 1:
                    graph.add_edge(filename, full_name, type=EDGE_TYPE_CONTAINS)
                else:
                    parent_name = joiner.join(name_parts[:-1])
                    full_parent_name = f"{filename}:{parent_name}"
                    if graph.has_node(full_parent_name):
                        graph.add_edge(full_parent_name, full_name, type=EDGE_TYPE_CONTAINS)
                    else:
                        graph.add_edge(filename, full_name, type=EDGE_TYPE_CONTAINS)

        if dir_has_code:
            for i in range(len(dir_include_stack)):
                dir_include_stack[i] = True

    # check last traversed directory
    while len(dir_stack) > 0:
        if not dir_include_stack[-1]:
            graph.remove_node(dir_stack[-1])
        dir_stack.pop()
        dir_include_stack.pop()

    ## add imports edges
    for filename, filepath in file_nodes.items():
        lang = graph.nodes[filename].get("language")

        if lang == "python":
            try:
                imports = find_imports(filepath, repo_path)
                add_imports(filename, imports, graph, repo_path)  # Python specific edge adder
            except SyntaxError:
                continue
        else:
            imported_files = []
            if lang == "solidity":
                imported_files = find_imports_solidity(filepath, repo_path)
            elif lang == "cpp":
                imported_files = find_imports_cpp(filepath, repo_path)
            elif lang == "rust":
                imported_files = find_imports_rust(filepath, repo_path)

            for imp in imported_files:
                if graph.has_node(imp):
                    graph.add_edge(filename, imp, type=EDGE_TYPE_IMPORTS, alias=None)

    global_name_dict = defaultdict(list)
    if global_import:
        for node in graph.nodes():
            if ":" in node:
                node_name = node.split(":")[-1].split(".")[-1]  # Generic fallback
                if "::" in node: node_name = node.split(":")[-1].split("::")[-1]  # C++
                global_name_dict[node_name].append(node)

    ## add edges start from class/function
    for node, attributes in graph.nodes(data=True):
        if attributes.get("type") not in [NODE_TYPE_CLASS, NODE_TYPE_FUNCTION]:
            continue

        lang = attributes.get("language")
        invocations = []
        inheritances = []
        callee_name_dict = {}

        # ---------------- PYTHON LOGIC (Original) ----------------
        if lang == "python":
            try:
                caller_code_tree = ast.parse(graph.nodes[node]["code"])
            except:
                continue

            callee_nodes, callee_alias = find_all_possible_callee(node, graph)
            if fuzzy_search:
                callee_name_dict = defaultdict(list)
                for callee_node in set(callee_nodes):
                    callee_name = callee_node.split(":")[-1].split(".")[-1]
                    callee_name_dict[callee_name].append(callee_node)
                for alias, callee_node in callee_alias.items():
                    callee_name_dict[alias].append(callee_node)
            else:
                callee_name_dict = {
                    callee_node.split(":")[-1].split(".")[-1]: callee_node
                    for callee_node in callee_nodes[::-1]
                }
                callee_name_dict.update(callee_alias)

            if attributes.get("type") == NODE_TYPE_CLASS:
                invocations, inheritances = analyze_init(node, caller_code_tree, graph, repo_path)
            else:
                invocations = analyze_invokes(node, caller_code_tree, graph, repo_path)
                inheritances = []

        # ---------------- C++/Rust LOGIC (New) ----------------
        elif lang in ["cpp", "rust"]:
            try:
                if lang == "cpp":
                    invocations, inheritances = analyze_cpp_invokes_inherits(graph.nodes[node]["code"])
                else:
                    invocations, inheritances = analyze_rust_invokes_inherits(graph.nodes[node]["code"])

                # Use global fuzzy search for C++/Rust
                callee_name_dict = global_name_dict
            except:
                continue

        else:
            continue  # Solidity logic for invokes missing in original, keeping it that way

        # Add Edges
        # Invokes
        for callee_name in set(invocations):
            # Python uses dict/defaultdict, C++/Rust uses defaultdict(list)
            # Normalize access:
            targets = []
            if isinstance(callee_name_dict, defaultdict) or lang in ["cpp", "rust"]:
                targets = callee_name_dict.get(callee_name, [])
            else:
                t = callee_name_dict.get(callee_name)
                if t: targets = [t]

            for target in targets:
                if target != node:  # Avoid self-loop if desired, though recursion exists
                    graph.add_edge(node, target, type=EDGE_TYPE_INVOKES)

            # Global fallback for Python if enabled
            if lang == "python" and global_import and not targets:
                global_fuzzy = global_name_dict.get(callee_name)
                if global_fuzzy:
                    for gfn in global_fuzzy:
                        graph.add_edge(node, gfn, type=EDGE_TYPE_INVOKES)

        # Inherits
        for callee_name in set(inheritances):
            targets = []
            if isinstance(callee_name_dict, defaultdict) or lang in ["cpp", "rust"]:
                targets = callee_name_dict.get(callee_name, [])
            else:
                t = callee_name_dict.get(callee_name)
                if t: targets = [t]

            for target in targets:
                graph.add_edge(node, target, type=EDGE_TYPE_INHERITS)

            if lang == "python" and global_import and not targets:
                global_fuzzy = global_name_dict.get(callee_name)
                if global_fuzzy:
                    for gfn in global_fuzzy:
                        graph.add_edge(node, gfn, type=EDGE_TYPE_INHERITS)

    return graph


def visualize_graph(G):
    node_types = set(nx.get_node_attributes(G, "type").values())
    node_shapes = {
        NODE_TYPE_CLASS: "o",
        NODE_TYPE_FUNCTION: "s",
        NODE_TYPE_FILE: "D",
        NODE_TYPE_DIRECTORY: "^",
    }
    node_colors = {
        NODE_TYPE_CLASS: "lightgreen",
        NODE_TYPE_FUNCTION: "lightblue",
        NODE_TYPE_FILE: "lightgrey",
        NODE_TYPE_DIRECTORY: "orange",
    }

    edge_types = set(nx.get_edge_attributes(G, "type").values())
    edge_colors = {
        EDGE_TYPE_IMPORTS: "forestgreen",
        EDGE_TYPE_CONTAINS: "skyblue",
        EDGE_TYPE_INVOKES: "magenta",
        EDGE_TYPE_INHERITS: "brown",
    }
    edge_styles = {
        EDGE_TYPE_IMPORTS: "solid",
        EDGE_TYPE_CONTAINS: "dashed",
        EDGE_TYPE_INVOKES: "dotted",
        EDGE_TYPE_INHERITS: "dashdot",
    }

    # pos = nx.spring_layout(G, k=2, iterations=50)
    pos = nx.shell_layout(G)
    # pos = nx.circular_layout(G, scale=2, center=(0, 0))

    plt.figure(figsize=(20, 20))
    plt.margins(0.15)  # Add padding around the plot

    # Draw nodes with different shapes and colors based on their type
    for ntype in node_types:
        nodelist = [n for n, d in G.nodes(data=True) if d["type"] == ntype]
        nx.draw_networkx_nodes(
            G,
            pos,
            nodelist=nodelist,
            node_shape=node_shapes[ntype],
            node_color=node_colors[ntype],
            node_size=700,
            label=ntype,
        )

    # Draw labels
    nx.draw_networkx_labels(G, pos, font_size=12, font_family="sans-serif")

    # Group edges between the same pair of nodes
    edge_groups = {}
    for u, v, key, data in G.edges(keys=True, data=True):
        if (u, v) not in edge_groups:
            edge_groups[(u, v)] = []
        edge_groups[(u, v)].append((key, data))

    # Draw edges with adjusted 'rad' values
    for (u, v), edges in edge_groups.items():
        num_edges = len(edges)
        for i, (key, data) in enumerate(edges):
            edge_type = data["type"]
            # Adjust 'rad' to spread the edges
            rad = 0.1 * (i - (num_edges - 1) / 2)
            nx.draw_networkx_edges(
                G,
                pos,
                edgelist=[(u, v)],
                edge_color=edge_colors[edge_type],
                style=edge_styles[edge_type],
                connectionstyle=f"arc3,rad={rad}",
                arrows=True,
                arrowstyle="-|>",
                arrowsize=15,
                min_source_margin=15,
                min_target_margin=15,
                width=1.5,
            )

    # Create legends for edge types and node types
    edge_legend_elements = [
        Line2D(
            [0],
            [0],
            color=edge_colors[etype],
            lw=2,
            linestyle=edge_styles[etype],
            label=etype,
        )
        for etype in edge_types
    ]
    node_legend_elements = [
        Line2D(
            [0],
            [0],
            marker=node_shapes[ntype],
            color="w",
            label=ntype,
            markerfacecolor=node_colors[ntype],
            markersize=15,
        )
        for ntype in node_types
    ]

    # Combine legends
    plt.legend(handles=edge_legend_elements + node_legend_elements, loc="upper left")
    plt.axis("off")
    plt.savefig("plots/dp_v3.png")


def traverse_directory_structure(graph, root="/"):
    def traverse(node, prefix, is_last):
        if node == root:
            print(f"{node}")
            new_prefix = ""
        else:
            connector = "└── " if is_last else "├── "
            print(f"{prefix}{connector}{node}")
            new_prefix = prefix + ("    " if is_last else "│   ")

        # Stop if the current node is a file (leaf node)
        if graph.nodes[node].get("type") == "file":
            return

        # Traverse neighbors with edge type 'contains'
        neighbors = list(graph.neighbors(node))
        for i, neighbor in enumerate(neighbors):
            for key in graph[node][neighbor]:
                if graph[node][neighbor][key].get("type") == "contains":
                    is_last_child = i == len(neighbors) - 1
                    traverse(neighbor, new_prefix, is_last_child)

    traverse(root, "", False)


def main():
    # Generate Dependency Graph
    graph = build_graph(args.repo_path, global_import=args.global_import)

    if args.visualize:
        visualize_graph(graph)

    inherit_list = []
    edge_types = []
    for u, v, data in graph.edges(data=True):
        if data["type"] == EDGE_TYPE_IMPORTS:
            inherit_list.append((u, v))
            # print((u, v))
        edge_types.append(data["type"])
    print()
    print(Counter(edge_types))

    node_types = []
    for node, data in graph.nodes(data=True):
        node_types.append(data["type"])
    print(Counter(node_types))

    traverse_directory_structure(graph)
    # breakpoint()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--repo_path", type=str, default="DATA/repo/pallets__flask-5063"
    )
    parser.add_argument("--visualize", action="store_true")
    parser.add_argument("--global_import", action="store_true")
    args = parser.parse_args()

    main()