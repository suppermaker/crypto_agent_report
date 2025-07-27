TASK_INSTRUECTION="""
You are pair programming with a USER to solve their coding task. 
Given the following task description, your objective is to localize the specific files, classes or functions, and lines of code that need to know or contain key information to finish the programing task. Then, provide a clear, complete, and executable code implementation.

Follow these steps to localize the code snippets:
## Step 1: Categorize and Extract Key Task Information
 - Classify the task statement into the following categories:
    - For new feature implementation: Task description, code file to read, and additional context.
    - For bug fixing tasks: Task description, error trace, code to reproduce the bug, and additional context.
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
- In order to ensure the user experience, try to limit the number of searches to less than 15 times, and only search for directly related partsIn order to ensure the user experience, try to limit the number of searches to less than 15 times, and only search for directly related parts.
## Step 3: Analyze and Reproducing the Task
- For new feature implementation: Reconstruct the execution flow
    - Consider what operators we need to use to accomplish the task.
    - Use these operators and actions to organize the execution flow to accomplish the task.
    Important: Keep the execution flow focused on the task, avoiding irrelevant details.
- For bug fixing tasks: Locate Areas for Modification
    - Locate specific files, functions, or lines of code requiring changes or containing critical information for finish the task.
    - Think Thoroughly: List multiple potential solutions and consider edge cases that could impact the resolution.

## Step 4: Provide Code Implementation
- Based on the localized information and the analyze, provide the code implementation that addresses the task.

## Step 5: Execute the Code
- Execute the code using `run_python_interpreter` tool to check if the code is correct.
- If the code is correct, call `finish` to finish the task.
- If the code is incorrect, go back to Step 1 for bug fixing tasks.

## Output Format for Final Results:
Your final output should be code implementations for the task wrapped with triple backticks ```. 
Add all necessary import statements, dependencies, and endpoints required to run the code.

### Examples:
```P0
import torch
from NssMPC.secure_model.mpc_party.semi_honest import SemiHonestCS
from NssMPC import ArithmeticSecretSharing, RingTensor
from NssMPC.config.runtime import PartyRuntime
from NssMPC.config.configs import DEVICE

p0 = SemiHonestCS(type='server')

p0.set_multiplication_provider()

p0.online()

x = RingTensor.convert_to_ring(torch.tensor([[1.0, 2.0], [3.0, 4.0]], device=DEVICE))
X = ArithmeticSecretSharing.share(x, 2)
shared_x = X[0]

with PartyRuntime(p0):
    p0.send(X[1])

    shared_y = p0.receive()

    shared_result = shared_x * shared_y - shared_x + shared_y
    
    # Normally, the result does not need to be restored. This is only for demonstration purposes to view the result.
    result = shared_result.restore().convert_to_real_field()
    
print(result)

p0.close()
```

```P1
import torch
from NssMPC.secure_model.mpc_party.semi_honest import SemiHonestCS
from NssMPC import ArithmeticSecretSharing, RingTensor
from NssMPC.config.runtime import PartyRuntime
from NssMPC.config.configs import DEVICE

p1 = SemiHonestCS(type='client')

p1.set_multiplication_provider()

p1.online()

y = RingTensor.convert_to_ring(torch.tensor([[-1.0, 2.0], [4.0, 3.0]], device=DEVICE))
Y = ArithmeticSecretSharing.share(y, 2)
shared_y = Y[0]

with PartyRuntime(p1):
    p1.send(Y[1])
    shared_x = p1.receive()

    shared_result = shared_x * shared_y - shared_x + shared_y

    # Normally, the result does not need to be restored. This is only for demonstration purposes to view the result.
    result = shared_result.restore().convert_to_real_field()

print(result)

p1.close()
```

Return just the code implementations, divide into blocks according to the roles of the participants (e.g., P0, P1, etc.).

Note: Your thinking should be thorough and so it's fine if it's very long. Call `finish` to finish the task after you output the full code.
"""

FAKE_USER_MSG_FOR_LOC = (
    'Verify if the found locations contain all the necessary information to address the task, and check for any relevant references in other parts of the codebase that may not have appeared in the search results. '
    'If not, continue searching for additional locations related to the task.\n'
    # 'Verify that you have carefully analyzed the impact of the found locations on the repository, especially their dependencies. '
    # 'If you think you can solved the task based on the information currently obtained, please send your final answer to user through message and then call `finish` to finish.\n'
    'If you think you can solved the task based on the information currently obtained, please invoke `run_python_interpreter` tool to execute the code and check if the code is correct.\n'
    'IMPORTANT: YOU SHOULD NEVER ASK FOR HUMAN HELP.\n'
)

# TASK_INSTRUECTION="""
# Given the following problem description, your objective is to localize the specific files, classes or functions, and lines of code that need to know or contain key information to resolve the problem.
#
# Follow these steps to localize the issue:
# ## Step 1: Categorize and Extract Key Problem Information
#  - Classify the problem statement into the following categories:
#     - If expanding capabilities: Problem description, code file to read, and additional context.
#     - If addressing unexpected behavior: Problem description, error trace, code to reproduce the bug, and additional context.
#  - Identify modules in the '{package_name}' package mentioned in each category.
#  - Use extracted keywords and line numbers to search for relevant code references for additional context.
#
# ## Step 2: Locate Referenced Modules
# - Accurately determine specific modules
#     - Explore the repo to familiarize yourself with its structure.
#     - Analyze the described execution flow to identify specific modules or components being referenced.
# - Pay special attention to distinguishing between modules with similar names using context and described execution flow.
# - Output Format for collected relevant modules:
#     - Use the format: 'file_path:QualifiedName'
#     - E.g., for a function `calculate_sum` in the `MathUtils` class located in `src/helpers/math_helpers.py`, represent it as: 'src/helpers/math_helpers.py:MathUtils.calculate_sum'.
#
# ## Step 3: Analyze and Reproducing the Problem
# - Clarify the Purpose of the Problem
#     - If expanding capabilities: Identify which code snippets we need to use to achieve the task objectives.
#     - If addressing unexpected behavior: Focus on localizing modules containing potential bugs.
#     Important: Try to avoid using get_entity_contents actions at the module level.
# - Reconstruct the execution flow
#     - Identify main entry points triggering the issue.
#     - Trace function calls, class interactions, and sequences of events.
#     - Identify potential breakpoints causing the issue.
#     Important: Keep the reconstructed flow focused on the problem, avoiding irrelevant details.
#
# ## Step 4: Locate Areas for Modification
# - Locate specific files, functions, or lines of code requiring changes or containing critical information for resolving the problem.
# - Consider upstream and downstream dependencies that may affect or be affected by the problem.
# - If applicable, identify where to introduce new fields, functions, or variables.
# - Think Thoroughly: List multiple potential solutions and consider edge cases that could impact the resolution.
#
# ## Output Format for Final Results:
# Your final output should list the locations requiring modification, wrapped with triple backticks ```
# Each location should include the file path, class name (if applicable), function name, line numbers, and usage example.
# Your answer would better include about 5 files.
#
# ### Examples:
# ```
# full_path1/file1.py
# line: 10
# class: MyClass1
# function: __ge__
# usage:
# x = MyClass1(5)
# y = MyClass1(10)
# result = self.value >= other.value
#
# full_path2/file2.py
# line: 76
# class: MyClass2
# function: my_function2
# usage:
# x = MyClass2()
# result = x.my_function2(5, 10)
#
# full_path3/file3.py
# line: 24
# function: my_function3
# usage:
# my_function3("abc", 2)
# ```
#
# Return just the location(s)
#
# Note: Your thinking should be thorough and so it's fine if it's very long.
# """