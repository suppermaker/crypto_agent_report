; 提取类定义
(class_declaration
  name: (identifier) @identifier
  body: (class_body) @parse_child) @block

; 提取函数定义
(function_declaration
  name: (identifier) @identifier
  body: (statement_block) @parse_child) @block

; 提取方法定义
(method_definition
  name: (property_identifier) @identifier
  body: (statement_block) @parse_child) @block

; 提取箭头函数 (赋值给变量)
(variable_declarator
  name: (identifier) @identifier
  value: (arrow_function
    body: (statement_block) @parse_child)) @block

; 提取一般的箭头函数
(arrow_function
  body: (statement_block) @parse_child) @block

; 提取注释
(comment) @block

; 提取函数调用 (作为引用)
(call_expression
  function: (identifier) @reference.calls)

; 提取成员访问调用 (e.g. obj.method())
(call_expression
  function: (member_expression
    property: (property_identifier) @reference.calls))

; 提取 new 表达式 (实例化类)
(new_expression
  constructor: (identifier) @reference.type)