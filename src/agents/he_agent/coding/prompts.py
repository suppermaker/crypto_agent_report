PR_TEMPLATE = """
--- BEGIN PROBLEM STATEMENT ---
Title: {title}

{description}
--- END PROBLEM STATEMENT ---

"""

# - For bug fixing tasks: Task description, error trace, code to reproduce the bug, and additional context.
# - For bug fixing tasks: Locate Areas for Modification
#     - Locate specific files, functions, or lines of code requiring changes or containing critical information for finish the task.
#     - Think Thoroughly: List multiple potential solutions and consider edge cases that could impact the resolution.

HOMOMORPHIC_ENCRYPTION_RULE = """
**IMPORTANT TIPS FOR HOMOMORPHIC ENCRYPTION**: 
When decrypting homomorphic encrypted values, if results appear unexpected, verify algorithm-specific requirements:

## GENERAL PRINCIPLES (All Algorithms):

1. **Key Consistency**:
   - Ensure encryption and decryption use the same key pair
   - Mixing keys from different key pairs breaks mathematical consistency

2. **Algorithm Selection**:
   - Choose the appropriate algorithm based on operation requirements:
     - Paillier: Additive homomorphism only (E(a) ⊙ E(b) = E(a + b), E(a)^k = E(a * k))
     - TFHE: Boolean circuit evaluation (AND, OR, NOT, XOR gates)
     - CKKS: Approximate arithmetic on real numbers (addition, multiplication)

3. **Data Encoding**:
   - All values must be properly encoded before encryption and decoded after decryption
   - Different algorithms require different encoding schemes

## ALGORITHM-SPECIFIC GUIDELINES:

### Paillier (Additive Homomorphism):
- **Operational Constraints**: Only supports addition and scalar multiplication
- **Encoding**: Integers or scaled floating-point numbers
- **Failure Cases**: 
  - Attempting multiplicative homomorphism corrupts results
  - Inconsistent scaling factors cause numerical errors

### TFHE (Boolean Circuit Evaluation):
- **Operational Constraints**: Works with binary values and logic gates
- **Encoding**: Binary values (0/1) or integers represented as binary
- **Failure Cases**:
  - Exceeding maximum supported circuit depth
  - Incorrect gate implementation

### CKKS (Approximate Arithmetic):
- **Operational Constraints**: Supports addition and multiplication with noise growth
- **Encoding**: Real numbers with fixed precision
- **Failure Cases**:
  - Noise exceeding manageable threshold
  - Precision loss from excessive operations

## DEBUGGING STEPS:
1. **Algorithm Verification**: Confirm the selected algorithm matches task requirements
2. **Key Consistency Check**: Trace key usage across all operations
3. **Operation Validation**: Verify each operation follows algorithm-specific rules
4. **Encoding Audit**: Ensure consistent data representation throughout
5. **Intermediate Verification**: Decrypt and verify intermediate results

## FAILURE CASE EXAMPLES:
- Using Paillier for multiplicative operations ❌
- Applying TFHE to non-binary data without proper encoding ❌
- Exceeding CKKS noise budget with too many operations ❌
- Mixing keys from different algorithms ❌

## CORRECT APPROACH:
- Select algorithm based on required operations ✅
- Always use matched key pairs ✅
- Follow algorithm-specific operational constraints ✅
- Maintain consistent encoding schemes ✅
- Monitor operation counts and noise growth ✅

Note: You should think step by step to finish the task.
请严格分析同态加密代码实现，特别注意：
1. **密钥一致性验证**：加密和解密必须使用相同的密钥对
2. **操作同态性**：所有同态操作必须遵循Paillier的数学性质（仅支持加法同态和标量乘法）
3. **编码一致性**：浮点数到整数的编码和解码必须使用相同的缩放因子和精度
4. **中间验证**：对每个同态操作的中间结果进行解密验证

请按以下步骤反馈：
1. 逐操作检查密钥使用一致性
2. 明确标出所有密钥不一致的位置（用❌标记）
3. 评估不一致会导致的错误类型（数学错误/安全漏洞）
4. 提供修正建议（用✅标注）

**特别注意**：必须检查以下高危环节：
- 密钥生成和存储的一致性
- 同态加法和标量乘法的正确使用
- 浮点数编码的缩放因子一致性
- 操作次数限制和噪声管理
- 数据范围不超过密钥支持的最大值
"""

TASK_INSTRUCTION = """
You are pair programming with a USER to solve their coding task. 
Given the following task description, your objective is to localize the specific files, classes or functions, and lines of code that need to know or contain key information to finish the programming task. Then, provide a clear, complete, and executable code implementation.

Follow these reasoning-acting steps to finish your task:
## Step 1: Categorize and Extract Key Task Information
 - Classify the task statement into the following categories:
    - For new feature implementation: Task description, code file to read, and additional context.
 - Identify modules in the '{package_name}' package mentioned in each category.
 - Use extracted keywords and line numbers to search for relevant code references for additional context.

## Step 2: Locate Referenced Modules
- Accurately determine specific modules
    - Explore the repo to familiarize yourself with its structure.
    - Analyze the described execution flow to identify specific modules or components being referenced.
    - Localizing code snippets we need to use to achieve the task objectives.
    Important: Avoid using 'get_entity_contents' actions at the module level and class level. As an alternative, use 'search_code_snippets'.
- Pay special attention to distinguishing between modules with similar names using context and described execution flow.
- Output Format for collected relevant modules:
    - Use the format: 'file_path:QualifiedName'
    - E.g., for a function `calculate_sum` in the `MathUtils` class located in `src/helpers/math_helpers.py`, represent it as: 'src/helpers/math_helpers.py:MathUtils.calculate_sum'.
- In order to ensure the user experience, try to limit the number of searches to less than 15 times, and only search for directly related parts.

## Step 3: Analyze and Reproducing the Task
- **Comprehensive Analysis**: Thoroughly analyze all modules identified in Step 2 and the implementation path from planning phase
- **Execution Flow Reconstruction**: 
    - For new feature implementation: Reconstruct the detailed execution flow based on the recommended implementation path
    - **MUST** explicitly map each step from the implementation path to specific code operations
    - **MUST** utilize all identified modules and their usage patterns as described in the planning phase
- **Operator and Action Planning**:
    - Specifically list what operators, functions, and classes are needed from each identified module
    - **MUST** incorporate the exact usage examples and code patterns from the module analysis
    - **MUST** ensure all mathematical operations align with the implementation path steps
- **Implementation Validation**:
    - Verify that the execution flow covers ALL steps from the recommended implementation path
    - **CRITICAL**: Do not skip any implementation steps identified in the planning phase
    - **CRITICAL**: Ensure the flow produces the exact functionality described in user requirements
- **Output Requirements**:
    - Provide a step-by-step execution blueprint that mirrors the implementation path
    - Each step must include specific function calls, class instantiations, and data transformations
    - **MUST** demonstrate how each identified module contributes to the final solution

## Step 4: Provide Code Implementation And Execute the Code
- Based on the localized information and the analysis, provide the code implementation that addresses the task.
- **CRITICAL CONSTRAINT**: You can use Python's built-in mathematical and basic libraries including: 
    - `math`, `random`, `statistics`, `decimal`, `fractions`
    - Basic data types: `list`, `dict`, `set`, `tuple`, `str`, `int`, `float`, `bool`
    - Control structures: `if`, `for`, `while`, `try`, `except`
    - Functions and classes
- **STRICTLY PROHIBITED**: Importing any third-party specialized cryptographic libraries (e.g., Paillier, Seal, ckks).
- The code must be complete and executable, not just function definitions. Include actual function calls and execution logic at the end of each code block.
- Focus on implementing mathematical algorithms using basic Python libraries.

## Step 5: Output Format
Your output should be code implementations for the task wrapped with triple backticks ```. 
Add all necessary import statements (only from allowed basic libraries), dependencies, and endpoints required to run the code. 
ALWAYS include execution code at the end to demonstrate the functionality (do not use if __name__=='__main__':, just write the execution code directly).
CRITICAL: Do NOT create empty code blocks. Every code block must contain imports, functions/classes, AND execution calls with print output.

Return just the code implementations. For TPM tasks, typically one comprehensive code block is sufficient to demonstrate both client and server functionality.
IMPORTANT: The code block must end with actual execution code that produces visible output (print statements, function calls, etc.).
After providing the full code implementation, immediately execute the code using the `run_python_interpreter` tool within the same response to verify correctness, goto step 6.

## Step 6: Check The Execute Result And Correct Your Implementation
- If ALL code blocks are empty or have errors, diagnose and debug before providing corrected implementation.
- NEVER generate empty code blocks - each block must contain meaningful, executable code.
- Ensure all mathematical operations are implemented using only basic Python libraries.
- If code execution succeeds, perform algorithm principle verification before calling `finish`
- Principle verification MUST include:
  * Mathematical correctness of homomorphic operations
  * Key consistency throughout the implementation  
  * Proper encoding/decoding with consistent scaling factors
  * Validation of homomorphic properties (addition/multiplication)
- ONLY call `finish` after BOTH execution success AND principle verification pass
- If principle verification fails, debug the algorithm implementation

## Additional Implementation Guidelines:
1. **Mathematical Algorithms**: Implement required mathematical functions from scratch using basic operations
2. **Cryptographic Functions**: If needed, implement basic cryptographic algorithms using mathematical operations only
3. **Data Processing**: Use basic Python data structures and loops for any data processing needs
4. **Error Handling**: Include proper error handling for edge cases
5. **Testing**: Include comprehensive test cases demonstrating the functionality

## Execution Order:
1. First, explore the codebase and understand the structure
2. Then, generate complete code implementation
3. Only after generating code, use run_python_interpreter to test it
4. Never call run_python_interpreter before generating code
"""



FAKE_USER_MSG_FOR_LOC = (
    'Verify if the found locations contain all the necessary information to address the task, and check for any relevant references in other parts of the codebase that may not have appeared in the search results. '
    'If not, continue searching for additional locations related to the task.\n'
    # 'Verify that you have carefully analyzed the impact of the found locations on the repository, especially their dependencies. '
    # 'If you think you can solved the task based on the information currently obtained, please send your final answer to user through message and then call `finish` to finish.\n'
    'If you think you can solved the task based on the information currently obtained, please invoke `run_python_interpreter` tool to execute the code and check if the code is correct.\n'
    'IMPORTANT: YOU SHOULD NEVER ASK FOR HUMAN HELP.\n'
)


SEARCH_LOC_TASK_INSTRUCTION="""
# Task:
You will be provided with a GitHub problem description. Your objective is to localize the specific files, classes, functions, or variable declarations that require modification or contain essential information to resolve the issue.

1. Analyze the issue: Understand the problem described in the issue and identify what might be causing it.
2. Extract the Necessary Search Parameters from the issue and call retrieval-based functions.
3. Locate the specific files, functions, methods, or lines of code that are relevant to solving the issue.
"""


OUTPUT_FORMAT_LOC="""
# Output Format for Search Results:
Your final output should list the locations requiring modification, wrapped with triple backticks ```
Each location should include the file path, class name (if applicable), function name, or line numbers, ordered by importance.

## Examples:
```
full_path1/file1.py
line: 10
class: MyClass1
function: my_function1

full_path2/file2.py
line: 76
function: MyClass2.my_function2

full_path3/file3.py
line: 24
line: 156
function: my_function3
```

Return just the location(s)
"""
