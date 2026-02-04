; ============================================================
; 模块与顶层结构 (Modules & Top-level)
; ============================================================

(source_file . (_) @child.first) @root @definition.module

(mod_item
  name: (identifier) @identifier
  body: (declaration_list
    ("{") @child.first
  )
) @root @definition.module

; ============================================================
; 类型定义 (Structs, Enums, Unions, Traits)
; ============================================================

(struct_item
  name: (type_identifier) @identifier
  body: (field_declaration_list
    ("{") @child.first
  )
) @root @definition.class

; Tuple struct: struct Color(i32, i32, i32);
(struct_item
  name: (type_identifier) @identifier
  body: (ordered_field_declaration_list) @child.first
) @root @definition.class

(enum_item
  name: (type_identifier) @identifier
  body: (enum_variant_list
    ("{") @child.first
  )
) @root @definition.class

(union_item
  name: (type_identifier) @identifier
  body: (field_declaration_list
    ("{") @child.first
  )
) @root @definition.class

(trait_item
  name: (type_identifier) @identifier
  body: (declaration_list
    ("{") @child.first
  )
) @root @definition.class

; ============================================================
; 实现块 (Impl) - Rust 的核心结构
; ============================================================

; 普通实现: impl MyStruct { ... }
(impl_item
  type: (type_identifier) @identifier
  body: (declaration_list
    ("{") @child.first
  )
) @root @definition.class

; Trait 实现: impl MyTrait for MyStruct { ... }
; 我们将 identifier 标记为 Struct 名，并记录 Trait 为依赖
(impl_item
  trait: (type_identifier) @reference.type
  type: (type_identifier) @identifier
  body: (declaration_list
    ("{") @child.first
  )
) @root @definition.class

; ============================================================
; 函数 (Functions)
; ============================================================

(function_item
  name: (identifier) @identifier
  parameters: (parameters
    (parameter
      pattern: (identifier) @parameter.identifier
      type: (_) @parameter.type
    )*
    ; 捕获 self 参数
    (self_parameter)? @parameter.identifier
  )
  body: (block
    ("{") @child.first
  )
) @root @definition.function

; 捕获返回类型中的依赖
(function_item
  return_type: (type_identifier) @reference.type
) @parse_child

; ============================================================
; 变量绑定与常量 (Bindings & Constants)
; ============================================================

; let x: Type = ...;
(let_declaration
  pattern: (identifier) @identifier
  type: (type_identifier) @reference.type
  value: (_) @reference.dependency
) @root @definition.assignment

; let mut x = ...; (类型推断)
(let_declaration
  pattern: (identifier) @identifier
  value: (_) @reference.dependency
) @root @definition.assignment

(const_item
  name: (identifier) @identifier
  type: (_) @reference.type
  value: (_) @reference.dependency
) @root @definition.assignment

(static_item
  name: (identifier) @identifier
  type: (_) @reference.type
  value: (_) @reference.dependency
) @root @definition.assignment

; ============================================================
; 引用与调用 (References & Calls)
; ============================================================

; use std::collections::HashMap;
(use_declaration
  argument: (scoped_identifier) @reference.identifier @identifier
) @root @definition.import

(use_declaration
  argument: (identifier) @reference.identifier @identifier
) @root @definition.import

; use std::io::{self, Read};
(use_declaration
  argument: (use_list
    (_) @reference.identifier @identifier
  )
) @root @definition.import

; 函数调用
(call_expression
  function: [
    (identifier) @reference.identifier
    (scoped_identifier) @reference.identifier
    (field_expression field: (field_identifier) @reference.identifier)
  ]
  arguments: (arguments
    (_) @reference.dependency
  )
) @root @definition.call

; 宏调用 (println!, vec!)
(macro_invocation
  macro: [
    (identifier) @reference.identifier
    (scoped_identifier) @reference.identifier
  ]
) @root @definition.call

; 结构体初始化 (MyStruct { x: 1 })
(struct_expression
  name: (type_identifier) @reference.type
) @root @definition.call

; ============================================================
; 控制流 (Control Flow)
; ============================================================

(if_expression
  consequence: (block ("{") @child.first)
  alternative: (block ("{") @child.first)?
) @root @definition.compound

(for_expression
  body: (block ("{") @child.first)
) @root @definition.compound

(while_expression
  body: (block ("{") @child.first)
) @root @definition.compound

(loop_expression
  body: (block ("{") @child.first)
) @root @definition.compound

(match_expression
  body: (match_block ("{") @child.first)
) @root @definition.compound

(match_arm
  value: (block ("{") @child.first)
) @root @definition.dependent_clause

; async 块
(async_block
  ("{") @child.first
) @root @definition.compound

; unsafe 块
(unsafe_block
  ("{") @child.first
) @root @definition.compound

; ============================================================
; 其他
; ============================================================

(line_comment) @root @definition.comment
(block_comment) @root @definition.comment