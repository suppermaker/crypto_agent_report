PR_TEMPLATE = """
--- BEGIN PROBLEM STATEMENT ---
{description}
--- END PROBLEM STATEMENT ---

"""

MPC_RULE = """
**IMPORTANT TIPS**: 
When restoring a secret value in an arithmetic secret sharing scheme, if the result appears to be a random number or yields unexpected results, verify the following:

1. Share Homogeneity (Same Origin):
   - Ensure all shares [x]_1, [x]_2, ..., [x]_n are generated from the same original value x under the same sharing protocol (e.g., Shamir's or additive sharing).
   - Mixing shares from different values (e.g., [x]_i and [y]_j) breaks mathematical consistency and yields garbage.
     - Cross-protocol operations or inconsistent modifications (e.g., scaling only a subset of shares) corrupt the reconstruction.

2. Operational Symmetry (Computational Consistency):
   - In MPC protocols, all parties must perform identical sequences of operations on their shares, including not just the function types (e.g., sum, eq) but also all parameters (e.g., dim, axis).
   - Example violation: Party A uses sum(dim=0) while Party B uses sum(dim=1) will corrupt the restored value.

Debugging Steps:
- When debugging, identify the exact point of failure. After computing each secret-shared intermediate value, use .restore().convert_to_real_field() to print and verify the results.
- Trace the provenance of all shares to confirm they stem from the same secret.
- Audit computational steps to guarantee uniform operations across all shares.

Failure Case Example:
- Aggregating shares from independently generated secrets x and y (e.g., [x]_i + [y]_i) produces a meaningless output.

Correct Approach:
- All shares and computations must align with a single secret sharing context.

Note: Your should think step by step to finish the task.
请严格分析MPC代码实现，特别注意：
1. **对称性验证**：双方的所有计算步骤（包括函数参数如dim/axis/op等）必须完全一致
2. **维度一致性**：张量操作（sum/reshape/transpose等）的维度参数必须双方匹配
3. **协议对齐**：确保双方遵循相同的协议步骤（例如同为P0视角或P1视角）
4. **中间验证**：对每个秘密共享的中间结果标注预期形状和恢复值

请按以下步骤反馈：
1. 逐行对比双方代码的对称性
2. 明确标出所有参数不一致的位置（用❌标记）
3. 评估不一致会导致的错误类型（数学错误/隐私泄露）
4. 提供修正建议（用✅标注）

**特别注意**：必须检查以下高危参数：
- 张量操作的dim/axis参数
- 广播操作的unsqueeze位置
- 聚合函数（sum/max等）的维度
- 比较操作的输入顺序
"""

TASK_INSTRUECTION = """
You are pair programming with a USER to solve their coding task. 
Given the following task description, your objective is to localize the specific files, classes or functions, and lines of code that need to know or contain key information to finish the programing task. Then, provide a clear, complete, and executable code implementation.

Follow these reasoning-acting steps to finish your task:
## Step 1: Categorize and Extract Key Task Information
 - Classify the task statement into the following categories:
    - Task description
    - Code file to read
    - Additional context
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
- In order to ensure the user experience, try to limit the number of searches to less than 10 times, and only search for directly related partsIn order to ensure the user experience.
- call `skip_tool` tool if you think you have located all the necessary modules.
Important: Keep the execution flow focused on the task, avoiding irrelevant details.

## Step 3: Provide Code Implementation And Execute the Code
- Based on the localized information and the analyze, provide the code implementation that addresses the task.
- Your output should be code implementations for the task wrapped with triple backticks ```. (And optional tool calls)
- NEVER use if __name__=='__main__': in your implementations.
- Return the code implementations, divide into blocks according to the roles of the participants (e.g., P0, P1, etc.).
- NEVER write any codes without the participant role specified.
- After providing the full code implementation, call `run_python_interpreter` tool within the same response.

## Step 4: Check The Execute Result And Correct Your Implementation
Observe the execution result carefully. Follow these rules to determine whether your implementation is correct:
- Iff both the code syntax and semantics are correct (i.e., the execution produces the expected result), immediately call `finish` to finish the task. Then, output the final implementation again.
- If the code contains errors, always thoroughly analyze the relationship between the execution errors and the code, and clearly state your observations before providing your corrected version.
### Examples:
#### Example 1:
```python
#P0
import NssMPC
from NssMPC import Party2PC, PartyRuntime, SEMI_HONEST
from NssMPC.config.configs import *
from NssMPC.primitives.secret_sharing import AdditiveSecretSharing

def secure_function(arg: AdditiveSecretSharing) -> AdditiveSecretSharing:
    pass

server = Party2PC(0, SEMI_HONEST)  # Party ID 0
server.online()  # Establish connection

with PartyRuntime(server):
    # Local tensor initialization
    x = torch.rand([10, 10]).to(DEVICE)

    # Convert to secret-shared tensors
    share_x = NssMPC.SecretTensor(tensor=x)

    shared_result = secure_function(share_x)
    restored_result = shared_result.restore().convert_to_real_field()
    print(restored_result)
```

```python
#P1
import NssMPC
from NssMPC import Party2PC, PartyRuntime, SEMI_HONEST
from NssMPC.config.configs import *
from NssMPC.primitives.secret_sharing import AdditiveSecretSharing

# Same as P0's function
def secure_function(arg: AdditiveSecretSharing) -> AdditiveSecretSharing:
    pass

# Client must run in a separate file/process
client = Party2PC(1, SEMI_HONEST)  # Party ID 1
client.online()  # Establish connection

with PartyRuntime(client):
    # Receive secret shares from server
    share_x = NssMPC.SecretTensor(src_id=0)  # Shares from party 0

    shared_result = secure_function(share_x)
    restored_result = shared_result.restore().convert_to_real_field()
    print(restored_result)
```
<tool_call>
**call run_python_interpreter tool**
</tool_call>

#### Example 2:
```python
#P0
import torch

import NssMPC.application.neural_network as nn
from NssMPC.config import NN_path   # Path for NN model weights and datasets
from NssMPC import PartyRuntime, SEMI_HONEST
from data.AlexNet.Alexnet import AlexNet

def server_predict_alexnet_cifar10(server: nn.party.PartyNeuralNetwork2PC, model_path: str):
    \"\"\"
    Server-side privacy-preserving AlexNet image classification inference function.

    Under the secure multi-party computation framework, the server holds AlexNet model weights
    and collaborates with the client to perform forward inference. The server is responsible for
    executing model computations, protecting model weights from being leaked, while not obtaining
    the client's original input data.

    Args:
        server: Server-side neural network computing party of type PartyNeuralNetwork2PC.
        model_path: Path to the AlexNet model weights.

    Returns:
        No return value, inference results will be sent to the client.
    \"\"\"
    pass

server = nn.party.PartyNeuralNetwork2PC(0, SEMI_HONEST)
server.online()

with PartyRuntime(server):
    server_predict_alexnet_cifar10(server, NN_path / 'AlexNet_CIFAR10.pkl')

server.close()
```

```python
#P1
import torch.utils.data
from torch.utils.data import Subset
import torchvision
import torchvision.transforms as transforms

import NssMPC.application.neural_network as nn
from NssMPC import PartyRuntime, SEMI_HONEST
from NssMPC.config import DEVICE, NN_path
from NssMPC.infra.utils.debug_utils import get_time
from data.AlexNet.Alexnet import AlexNet

def client_predict_alexnet_cifar10(client: nn.party.PartyNeuralNetwork2PC, data_path: str) -> torch.Tensor:
    \"\"\"
    Client-side privacy-preserving AlexNet image classification inference function.

    Under the secure multi-party computation framework, the client holds a single image from the
    CIFAR10 dataset (shape: 32*32*3), collaborates with the server to perform forward inference,
    and obtains classification results without leaking the original image data.

    Args:
        client: Client-side neural network computing party of type PartyNeuralNetwork2PC.
        data_path: Path to the CIFAR10 dataset.

    Returns:
        Classification results.
    \"\"\"
    pass

client = nn.party.PartyNeuralNetwork2PC(1, SEMI_HONEST)
client.online()

with PartyRuntime(client):
    result = client_predict_alexnet_cifar10(client, NN_path)
    print(result)

client.close()

```
<tool_call>
**call run_python_interpreter tool**
</tool_call>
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