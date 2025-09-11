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

ABE_RULE = """
**IMPORTANT TIPS**: 
When encrypting and decrypting data in an Attribute-Based Encryption (ABE) scheme, carefully ensure the following:

1. Attribute & Policy Alignment (Access Control):
   - The encryption policy must correctly define which attributes are required for decryption.
   - Users must possess a valid secret key generated with attributes satisfying the policy.
   - Example: If policy = "role:admin AND department:finance", only users having both attributes can decrypt.
   - ❌ Wrong: Encrypting under "role:admin" but providing only "department:finance" key → Decryption fails.

2. Key & Policy Consistency:
   - Always verify that the public key, master key, and generated user keys come from the same authority.
   - Using mismatched keys or mixing policies across different authorities breaks decryption.
   - ✅ Correct: Generate all keys under one ABE setup using the same master key.

3. Operational Symmetry (Encrypt & Decrypt Consistency):
   - All encryption and decryption operations must use the same access policy, same attributes, and same cryptographic context.
   - ❌ Wrong: Encrypting with policy="role:admin" and decrypting with "role:finance" → Failure.
   - ✅ Correct: Always align encryption policy and decryption attributes.

4. Debugging Steps:
   - When debugging ABE operations, verify each step:
       - Confirm the access policy used for encryption.
       - Check the user's attributes against the required policy.
       - Validate the generated keys.
   - If decryption fails, print out:
       - Encryption policy
       - User attributes
       - Public key hash

Failure Case Example:
- Encrypting data with attributes=["role:admin"] but attempting decryption using a user key derived from ["role:finance"] → Results in failure.

Correct Approach:
- All ABE operations must follow a single consistent attribute authority, matching access policies and user attributes.

Note: Always reason step by step and validate the cryptographic context at each stage.
"""

TASK_INSTRUECTION = """
You are collaborating with the USER to solve their coding task. 
Given the following task description, your objective is to localize the specific files, classes, or functions that require modification, and provide a clear, complete, and executable code implementation.

Follow these reasoning-acting steps to finish your task:

## Step 1: Categorize and Extract Key Task Information
 - Classify the task statement into the following categories:
    - For new feature implementation: Task description, code file to read, and additional context.
 - Identify modules in the '{package_name}' package mentioned in each category.
 - Use extracted keywords and line numbers to search for relevant code references for additional context.

## Step 2: Locate Referenced Modules
- Accurately determine specific modules.
    - Explore the repo to understand the structure.
    - Analyze the described execution flow to identify relevant components.
    - Localize code snippets that are essential to the task.
    Important: Avoid using 'get_entity_contents' at the module level and class level. Use 'search_code_snippets' instead.
- Output format for collected relevant modules:
    - Use the format: 'file_path:QualifiedName'
    - E.g., `src/helpers/math_helpers.py:MathUtils.calculate_sum`

## Step 3: Apply ABE Context
- Always follow **ABE_RULE**:
    - Validate attribute-policy alignment.
    - Use consistent keys and policies.
    - Ensure encryption and decryption flow matches the ABE model.

## Step 4: Provide Code Implementation
- Based on the localized information and the analyze, provide the code implementation that addresses the task.
## Output Format
Your output should be code implementations for the task wrapped with triple backticks ```. 
Add all necessary import statements, dependencies, and endpoints required to run the code. 
NEVER use if __name__=='__main__': in your implementations.

After providing the full code implementation, immediately execute the code using the `run_python_interpreter` tool within the same response to verify correctness, goto step 5.

## Step 5: Check The Execute Result And Correct Your Implementation
- If both the code syntax and semantics are correct (i.e., the execution produces the expected result), immediately call `finish` to finish the task. Then, output the final implementation again.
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