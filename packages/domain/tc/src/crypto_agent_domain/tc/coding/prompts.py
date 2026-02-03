PR_TEMPLATE = """
--- BEGIN PROBLEM STATEMENT ---
Title: {title}

{description}
--- END PROBLEM STATEMENT ---

"""

CONFIDENTIAL_COMPUTING_RULE = """
**IMPORTANT TIPS FOR CONFIDENTIAL COMPUTING**:
When working with trusted execution environments and confidential computing, verify the following:

## GENERAL PRINCIPLES (All Technologies):

1. **Security Context Isolation**:
   - Ensure proper isolation between trusted and untrusted execution contexts
   - Never leak sensitive data from secure enclaves to untrusted memory
   - Validate all inputs crossing trust boundaries

2. **Technology Selection**:
   - Choose the appropriate technology based on requirements:
     - TPM: Platform integrity, secure key storage, attestation
     - Intel SGX: Application-level secure enclaves, memory encryption
     - ARM TrustZone: Hardware-based trusted execution environment
     - AMD SEV: VM-level memory encryption

3. **Attestation and Verification**:
   - Always implement remote attestation for secure enclaves
   - Verify platform measurements before trusting execution environment
   - Use cryptographic proofs for integrity verification

## TECHNOLOGY-SPECIFIC GUIDELINES:

### TPM (Trusted Platform Module):
- **Key Management**: Use TPM for secure key generation and storage
- **PCR Operations**: Properly extend and verify Platform Configuration Registers
- **Sealing/Binding**: Seal data to specific platform states
- **Failure Cases**:
  - Using wrong PCR banks for measurement
  - Not verifying attestation quotes
  - Improper key hierarchy usage

### Intel SGX (Software Guard Extensions):
- **Enclave Design**: Minimize enclave code size and attack surface
- **Memory Management**: Properly handle EPC (Enclave Page Cache) limitations
- **Attestation**: Implement both local and remote attestation
- **Failure Cases**:
  - Side-channel vulnerabilities (cache timing attacks)
  - Improper enclave boundary validation
  - Memory leakage through paging

### ARM TrustZone:
- **World Switching**: Secure monitor mode transitions
- **Secure Storage**: Isolated storage in secure world
- **Failure Cases**:
  - Improper SMC (Secure Monitor Call) validation
  - Secure world memory exposure
  - Insecure interrupt handling

## DEBUGGING STEPS:
1. **Environment Verification**: Confirm hardware support for chosen technology
2. **Boundary Validation**: Check all transitions between trusted/untrusted contexts
3. **Attestation Testing**: Verify remote attestation flows
4. **Side-Channel Analysis**: Test for timing and cache-based attacks
5. **Error Handling**: Ensure secure failure modes

## FAILURE CASE EXAMPLES:
- Exposing enclave memory to untrusted code ❌
- Using TPM without verifying platform state ❌
- Improper secret handling in TrustZone secure world ❌
- Not implementing attestation for SGX enclaves ❌

## CORRECT APPROACH:
- Verify hardware support before initialization ✅
- Implement proper attestation flows ✅
- Validate all trust boundary crossings ✅
- Use appropriate technology for specific security requirements ✅
- Regular security audits and side-channel testing ✅

Note: You should think step by step to finish the task.
请严格分析机密计算代码实现，特别注意：
1. **隔离性验证**：确保可信和不可信环境之间的正确隔离
2. **密钥管理**：所有密钥操作必须在安全环境中执行
3. **认证流程**：实现完整的远程认证和平台验证
4. **数据保护**：敏感数据必须在安全环境中加密处理

请按以下步骤反馈：
1. 逐步检查安全边界和隔离机制
2. 明确标出所有安全风险点（用❌标记）
3. 评估潜在的侧信道攻击风险
4. 提供安全加固建议（用✅标注）

**特别注意**：必须检查以下高危环节：
- 可信执行环境的初始化和验证
- 密钥的生成、存储和使用
- 跨边界的数据传输
- 认证和度量机制的完整性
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
- **API and Function Planning**:
    - Specifically list what APIs, functions, and classes are needed from each identified module
    - **MUST** incorporate the exact usage examples and code patterns from the module analysis
    - **MUST** ensure all operations align with the implementation path steps
- **Implementation Validation**:
    - Verify that the execution flow covers ALL steps from the recommended implementation path
    - **CRITICAL**: Do not skip any implementation steps identified in the planning phase
    - **CRITICAL**: Ensure the flow produces the exact functionality described in user requirements
- **Output Requirements**:
    - Provide a step-by-step execution blueprint that mirrors the implementation path
    - Each step must include specific function calls, class instantiations, and data transformations
    - **MUST** demonstrate how each identified module contributes to the final solution

## Step 4: Provide Complete Code Implementation
- The code must be complete and correct for the chosen language
- If the user asks for a standalone function (e.g., C/C++), provide a single function with necessary headers; only add a usage example if explicitly requested
- If the output is Python and runnable, include execution logic at the end of the code block
- Focus on implementing secure code following confidential computing best practices
- Include comprehensive test cases demonstrating the functionality

**CRITICAL FORMAT REQUIREMENTS:**
- Add all necessary import statements
- Include dependencies and endpoints required to run the code
- If the language is Python, include execution code at the end to demonstrate functionality
- For non-Python languages, do not force an execution harness unless the user explicitly asks
- Do NOT use `if __name__=='__main__':` in Python; write execution code directly
- Every Python code block must contain imports, functions/classes, AND execution calls with print output
- Do NOT create empty code blocks
- For Python, the code block must end with execution code that produces visible output

## Step 5: Execute and Verify
- Only when the final output is Python-only and runnable, call `run_python_interpreter` to execute the code
- For non-Python outputs, do not call the interpreter tool
- Analyze the execution results
- If there are errors, diagnose and fix them
- Only call `finish` when the code executes successfully

## Additional Implementation Guidelines:
1. **Security First**: Always consider security implications in confidential computing contexts
2. **Error Handling**: Implement robust error handling for all security-critical operations
3. **Documentation**: Include clear comments explaining security considerations
4. **Testing**: Include test cases that verify security properties

## Important Notes:
- Focus on delivering working, secure code
- Ensure the code properly initializes and uses trusted execution environments
- Include sufficient comments for security-critical operations
- Test the implementation with meaningful examples
"""

FAKE_USER_MSG_FOR_LOC = (
    'Verify if the found locations contain all the necessary information to address the task, and check for any relevant references in other parts of the codebase that may not have appeared in the search results. '
    'If not, continue searching for additional locations related to the task.\n'
    'If you think you can solved the task based on the information currently obtained, please invoke `run_python_interpreter` tool to execute the code and check if the code is correct.\n'
    'IMPORTANT: YOU SHOULD NEVER ASK FOR HUMAN HELP.\n'
)

SEARCH_LOC_TASK_INSTRUCTION = """
# Task:
You will be provided with a GitHub problem description. Your objective is to localize the specific files, classes, functions, or variable declarations that require modification or contain essential information to resolve the issue.

1. Analyze the issue: Understand the problem described in the issue and identify what might be causing it.
2. Extract the Necessary Search Parameters from the issue and call retrieval-based functions.
3. Locate the specific files, functions, methods, or lines of code that are relevant to solving the issue.
"""

OUTPUT_FORMAT_LOC = """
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
