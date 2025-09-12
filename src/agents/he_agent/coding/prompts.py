HE_TEMPLATE = """
--- BEGIN PROBLEM STATEMENT ---
Title: {title}

{description}
--- END PROBLEM STATEMENT ---
"""

# - For bug fixing tasks: Task description, error trace, code to reproduce the bug, and additional context.
# - For bug fixing tasks: Locate Areas for Modification
#     - Locate specific files, functions, or lines of code requiring changes or containing critical information for finishing the task.
#     - Think Thoroughly: List multiple potential solutions and consider edge cases that could impact the resolution.

HE_RULE = """
**IMPORTANT TIPS**: 
When restoring a secret value in a homomorphic encryption scheme, if the result appears to be a random number or yields unexpected results, verify the following:

1. Homomorphism Property:
   - Ensure that the encryption and decryption operations are consistent with the homomorphic properties of the encryption scheme (e.g., addition, multiplication).
   - Mixing operations on encrypted values that do not preserve the homomorphic properties (e.g., combining an encrypted value with a plaintext) may lead to incorrect results.

2. Ciphertext Size and Alignment:
   - Ensure that all ciphertexts involved in operations are of the same size and use compatible parameters (e.g., encryption scheme, modulus size, ciphertext depth).
   - Using ciphertexts from different encryption schemes or incompatible parameters can corrupt the result.

3. Computational Integrity:
   - Verify that all parties involved in the computation are applying the correct homomorphic operations in the correct sequence.
   - Ensure that there are no inconsistencies between encryption and decryption processes.

Debugging Steps:
- When debugging, trace the flow of ciphertexts to ensure that they are being correctly encrypted, transmitted, and decrypted.
- Use `.decrypt()` to view intermediate decrypted results during debugging.
- Audit the parameters used in the encryption/decryption processes to ensure consistency.

Failure Case Example:
- Attempting to add two ciphertexts from different schemes or mismatched parameters results in a meaningless output.

Correct Approach:
- All ciphertexts and operations must align with the same homomorphic encryption protocol.

**特别注意**：必须检查以下高危操作：
- 加密操作和解密操作的一致性
- 同态加密操作的顺序和结构
- 密文的大小和对齐
- 对比操作的输入顺序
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
    Important: Avoid using 'get_entity_contents' actions at the module level and class level. As an alternative, use 'search_code_snippets' instead.
- Pay special attention to distinguishing between modules with similar names using context and described execution flow.
- Output Format for collected relevant modules:
    - Use the format: 'file_path:QualifiedName'
    - E.g., for a function `calculate_sum` in the `MathUtils` class located in `src/helpers/math_helpers.py`, represent it as: 'src/helpers/math_helpers.py:MathUtils.calculate_sum'.
    - In order to ensure the user experience, try to limit the number of searches to less than 15 times, and only search for directly related parts.
## Step 3: Analyze and Reproducing the Task
- For new feature implementation: Reconstruct the execution flow
    - Consider what operators we need to use to accomplish the task.
    - Use these operators and actions to organize the execution flow to accomplish the task.
    Important: Keep the execution flow focused on the task, avoiding irrelevant details.

## Step 4: Provide Code Implementation And Execute the Code
- Based on the localized information and the analysis, provide the code implementation that addresses the task.
## Output Format
Your output should be code implementations for the task wrapped with triple backticks ```. 
Add all necessary import statements, dependencies, and endpoints required to run the code. 
NEVER use if __name__=='__main__': in your implementations.
### Examples:
```python
#P0
import torch
from NssHE.secure_model.he_party.homomorphic import HomomorphicCS
from NssHE import HomomorphicEncryption, EncryptedTensor
from NssHE.config.runtime import PartyRuntime
from NssHE.config.configs import DEVICE

p0 = HomomorphicCS(type='server')

p0.set_encryption_provider()

p0.online()

x = EncryptedTensor.convert_to_encrypted(torch.tensor([[1.0, 2.0], [3.0, 4.0]], device=DEVICE))
X = HomomorphicEncryption.encrypt(x, 2)
encrypted_x = X[0]

with PartyRuntime(p0):
    p0.send(X[1])

    encrypted_y = p0.receive()

    encrypted_result = encrypted_x + encrypted_y - encrypted_x + encrypted_y

    # Normally, the result does not need to be decrypted. This is only for demonstration purposes to view the result.
    result = encrypted_result.decrypt().convert_to_real_field()

print(result)

p0.close()
```

```python
#P1
import torch
from NssHE.secure_model.he_party.homomorphic import HomomorphicCS
from NssHE import HomomorphicEncryption, EncryptedTensor
from NssHE.config.runtime import PartyRuntime
from NssHE.config.configs import DEVICE

p1 = HomomorphicCS(type='client')

p1.set_encryption_provider()

p1.online()

y = EncryptedTensor.convert_to_encrypted(torch.tensor([[-1.0, 2.0], [4.0, 3.0]], device=DEVICE))
Y = HomomorphicEncryption.encrypt(y, 2)
encrypted_y = Y[0]

with PartyRuntime(p1):
    p1.send(Y[1])
    encrypted_x = p1.receive()

    encrypted_result = encrypted_x + encrypted_y - encrypted_x + encrypted_y

    # Normally, the result does not need to be decrypted. This is only for demonstration purposes to view the result.
    result = encrypted_result.decrypt().convert_to_real_field()

print(result)

p1.close()
```
Return just the code implementations, divide into blocks according to the roles of the participants (e.g., P0, P1, etc.).
After providing the full code implementation, immediately execute the code using the run_python_interpreter tool within the same response to verify correctness, go to step 5.

## Step 5: Check The Execute Result And Correct Your Implementation
- Iff both the code syntax and semantics are correct (i.e., the execution produces the expected result), immediately call `finish` to finish the task. Then, output the final implementation again.
- If the code is incorrect, NEVER try to fix it blindly, always diagnose and debug before you output your corrected implementation.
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