(source_file . (_) @child.first @definition.module) @root

(contract_declaration
  (identifier) @identifier
  (contract_body
    ("{") @child.first
  )
) @root @definition.class

(interface_declaration
  (identifier) @identifier
  (contract_body
    ("{") @child.first
  )
) @root @definition.class

(library_declaration
  (identifier) @identifier
  (contract_body
    ("{") @child.first
  )
) @root @definition.class

(function_definition
  (identifier) @identifier
  (function_body
    ("{") @child.first
  )
) @root @definition.function

(constructor_definition
  (function_body
    ("{") @child.first
  )
) @root @definition.constructor

; Basic statements and blocks
(block_statement
  ("{") @child.first
) @root @definition.statement

(expression_statement) @root @definition.statement
(return_statement
  (_) @child.first @definition.statement
) @root

(variable_declaration_statement) @root @definition.assignment

; Imports and comments
(import_directive
  (string) @reference.module
) @root @definition.import

(comment) @root @definition.comment
