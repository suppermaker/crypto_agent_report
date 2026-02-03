; ============================================================
; 模块与顶层结构 (Module & Top-level)
; ============================================================

(translation_unit . (_) @child.first) @root @definition.module

; 命名空间作为模块处理
(namespace_definition
  (identifier) @identifier
  (declaration_list
    ("{") @child.first
  )
) @root @definition.module

; ============================================================
; 预处理指令 (Preprocessor) - 相当于 Python 的 import
; ============================================================

(preproc_include
  path: [
    (string_literal) @reference.identifier
    (system_lib_string) @reference.identifier
  ]
) @root @definition.import

(preproc_def
  (identifier) @identifier
  (_) @child.first
) @root @definition.assignment

; ============================================================
; 模板处理 (Templates) - 这是一个 Wrapper，需要穿透处理
; ============================================================

(template_declaration
  [
    (class_specifier) @check_child
    (struct_specifier) @check_child
    (function_definition) @check_child
    (alias_declaration) @check_child
    (variable_declaration) @check_child
  ]
) @root

; ============================================================
; 类、结构体、联合、枚举 (Classes & Types)
; ============================================================

(class_specifier
  name: (type_identifier) @identifier
  body: (field_declaration_list
    ("{") @child.first
  )
) @root @definition.class

(struct_specifier
  name: (type_identifier) @identifier
  body: (field_declaration_list
    ("{") @child.first
  )
) @root @definition.class

(union_specifier
  name: (type_identifier) @identifier
  body: (field_declaration_list
    ("{") @child.first
  )
) @root @definition.class

(enum_specifier
  name: (type_identifier) @identifier
  body: (enumerator_list
    ("{") @child.first
  )
) @root @definition.class

; using A = B; (Type Alias)
(alias_declaration
  name: (type_identifier) @identifier
  type: (type_descriptor) @reference.type
) @root @definition.class

; ============================================================
; 函数与方法 (Functions & Methods)
; ============================================================

; 普通函数定义
(function_definition
  declarator: (function_declarator
    declarator: (identifier) @identifier
  )
  body: (compound_statement
    ("{") @child.first
  )
) @root @definition.function

; 带作用域限定的函数 (MyClass::myFunc)
(function_definition
  declarator: (function_declarator
    declarator: (qualified_identifier
      scope: (namespace_identifier) @reference.identifier
      name: (identifier) @identifier
    )
  )
  body: (compound_statement
    ("{") @child.first
  )
) @root @definition.function

; 析构函数 (~MyClass)
(function_definition
  declarator: (function_declarator
    declarator: (destructor_name
      (identifier) @identifier
    )
  )
  body: (compound_statement
    ("{") @child.first
  )
) @root @definition.destructor

; 运算符重载 (operator+)
(function_definition
  declarator: (function_declarator
    declarator: (operator_name) @identifier
  )
  body: (compound_statement
    ("{") @child.first
  )
) @root @definition.function

; Lambda 表达式 (作为匿名函数处理)
(lambda_expression
  body: (compound_statement
    ("{") @child.first
  )
) @root @definition.function

; 函数参数提取
(function_declarator
  parameters: (parameter_list
    (parameter_declaration
      type: (_) @parameter.type
      declarator: [
        (identifier) @parameter.identifier
        (reference_declarator (identifier) @parameter.identifier)
        (pointer_declarator (identifier) @parameter.identifier)
      ]
    )
  )
) @parse_child

; ============================================================
; 变量声明与赋值 (Variables & Assignments) - 依赖追踪关键
; ============================================================

; int a = 10;
(declaration
  type: (_) @reference.type
  declarator: (init_declarator
    declarator: (identifier) @identifier
    value: (_) @reference.dependency
  )
) @root @definition.assignment

; a = b;
(expression_statement
  (assignment_expression
    left: (identifier) @identifier
    right: (_) @reference.dependency
  )
) @root @definition.assignment

; 捕获函数调用中的依赖关系
(call_expression
  function: [
    (identifier) @reference.identifier
    (field_expression field: (field_identifier) @reference.identifier)
    (qualified_identifier name: (identifier) @reference.identifier)
  ]
  arguments: (argument_list
    (_) @reference.dependency
  )
) @root @definition.call

; ============================================================
; 控制流 (Control Flow)
; ============================================================

(if_statement
  condition: (_)
  consequence: (compound_statement ("{") @child.first)
) @root @definition.compound

(for_statement
  body: (compound_statement ("{") @child.first)
) @root @definition.compound

(for_range_loop
  body: (compound_statement ("{") @child.first)
) @root @definition.compound

(while_statement
  body: (compound_statement ("{") @child.first)
) @root @definition.compound

(do_statement
  body: (compound_statement ("{") @child.first)
) @root @definition.compound

(switch_statement
  body: (compound_statement ("{") @child.first)
) @root @definition.compound

(case_statement
  (_) @child.first
) @root @definition.dependent_clause

(try_statement
  body: (compound_statement ("{") @child.first)
) @root @definition.compound

(catch_clause
  body: (compound_statement ("{") @child.first)
) @root @definition.dependent_clause

; ============================================================
; 其他 (Others)
; ============================================================

(comment) @root @definition.comment

; 捕获 using namespace std; 作为依赖
(using_declaration
  (qualified_identifier) @reference.identifier
) @root @definition.import