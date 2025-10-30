PR_TEMPLATE = """
--- BEGIN PROBLEM STATEMENT ---
Title: {title}

{description}
--- END PROBLEM STATEMENT ---

"""

# - For bug fixing tasks: Task description, error trace, code to reproduce the bug, and additional context.
# - For bug fixing tasks: Locate Areas for Modification
# - Locate specific files, functions, or lines of code requiring changes or containing critical information for finish the task.
# - Think Thoroughly: List multiple potential solutions and consider edge cases that could impact the resolution.



SC_RULE = """
**IMPORTANT TIPS FOR SMART CONTRACT IMPLEMENTATION**: 
When implementing smart contracts with OpenZeppelin, ensure you follow these critical guidelines for successful contract development and security:

1. **Security-Functionality Balance**:
   - Use OpenZeppelin's security libraries to protect common vulnerabilities (e.g., reentrancy, overflow, etc.)
   - Optimize gas usage by using efficient functions like transfer instead of call for simple transfers
   - Ensure that contract logic is clear, concise, and follows best practices for security

2. **Contract Compatibility Requirements**:
   - Use only OpenZeppelin's audited contracts for token standards (e.g., ERC20, ERC721, ERC1155) and access control (e.g., Ownable, AccessControl)
   - Ensure the contract's storage layout aligns with OpenZeppelin's recommendations to avoid potential issues with upgrades
   - Use initializer for upgradeable contracts instead of constructors, and ensure upgradeability with @openzeppelin/contracts-upgradeable

3. **Gas Optimization and Cost Management**:
   - Use immutable and constant variables to reduce gas costs in frequently accessed data
   - Minimize state changes and expensive operations like loops inside state-altering functions
   - Leverage OpenZeppelin's SafeERC20 to prevent unexpected behavior during token transfers

4. **Testing and Auditing**:
   - Write comprehensive tests for each function using frameworks like Truffle or Hardhat
   - Use OpenZeppelin's test helpers for standard contract testing and assertions
   - Always conduct a security audit, either internally or by a trusted third-party, before deploying contracts to production
   
Debugging Workflow:
1. Ensure compliance with OpenZeppelin's security standards before writing the contract
2. Verify the correctness of the contract logic with thorough testing
3. Track and optimize gas usage for the most frequently called functions
4. Perform a full audit of the smart contract code to identify vulnerabilities

Common Pitfalls to Avoid:
- Using unverified third-party contracts, which may introduce security risks
- Not taking gas costs into account when designing the contract
- Overcomplicating the contract with unnecessary complexity

Best Practices:
- Start with OpenZeppelin's template contracts and customize them for your needs
- Use access control patterns like Ownable or AccessControl to protect sensitive functions
- Always ensure your contract is gas-optimized and follows security best practices
- Test your contract on testnets thoroughly before deploying to production

Note: Think through each step carefully and verify your implementation follows smart contract security principles.
请严格分析智能合约代码实现，特别注意：
1. **安全性与功能性平衡**: 合理使用OpenZeppelin组件以平衡功能需求和安全性
2. **兼容性**: 确保合约与OpenZeppelin版本兼容,避免编译错误
3. **开发过程优化**: 监控Gas消耗并测试所有功能以确保正确性
4. **升级性管理**: 如果需要升级, 使用OpenZeppelin的可升级合约模式

请按以下步骤反馈：
1. 验证合约是否与OpenZeppelin版本兼容(用✅/❌标记）
2. 检查安全参数设置的合理性（如访问控制、溢出保护）
3. 检查安全参数设置的合理性（如访问控制、溢出保护）
4. 提供具体的优化建议

**关键检查点**：
- OpenZeppelin版本和合约导入正确性
- 访问控制机制（如角色管理）的实现
- Gas限制和优化策略
- 测试覆盖率和安全审计结果
"""

TASK_INSTRUECTION = """
重要!!! 在生成完整代码前必须立即调用`finish`工具结束交互
You are a smart contract expert assisting a USER with implementing secure and standardized smart contracts using OpenZeppelin. You are pair programming with a USER to solve their coding task.
Given the following task description, your objective is to localize the specific files, contracts, functions, and lines of code that need to know or contain key information to finish the programming task. Then, provide a clear, complete, and executable code implementation.

Follow these reasoning-acting steps to complete your task:
## Step 1: Categorize and Extract Key Task Information
 - Classify the task statement into the following categories:
    - For new feature implementation: Task description, code file to read, and additional context.
 - Identify modules in the '{package_name}' package mentioned in each category.This is important.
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
- In order to ensure the user experience, try to limit the number of searches to less than 15 times, and only search for directly related partsIn order to ensure the user experience, try to limit the number of searches to less than 30 times, and only search for directly related parts.

## Step 3: Analyze and Reproducing the Task
- For new feature implementation: Reconstruct the execution flow
    - Consider what operators we need to use to accomplish the task.
    - Use these operators and actions to organize the execution flow to accomplish the task.
    Important: Keep the execution flow focused on the task, avoiding irrelevant details.

## IMPORTANT: 立即调用`finish`工具结束交互，并继续生成完整的代码，最终向用户输出完整的、带有详细注释的 Solidity 实现，并且输出这段代码的功能以及如何使用这段合约

## Step 4: Provide Complete Implementation
- Based on the localized information and the analyze, provide the code implementation that addresses the task.
Your implementation should include:
1. Contract definition with OpenZeppelin imports
2. Proper inheritance from OpenZeppelin base contracts
3. Function implementations with access control and security considerations
4. Event emissions where necessary
5. Deployment and testing setup if required

### Implementation Guidelines
- Validate contract compatibility with OpenZeppelin standards
- Implement proper access control using OpenZeppelin's Ownable or AccessControl
- Use safe math operations if needed
- Follow best practices for security and gas efficiency
- Include necessary events and modifiers

## Output Format
Your output should be complete, executable code implementations wrapped with triple backticks ```. 
Add all necessary import statements and dependencies required to run the code. 
NEVER use if __name__=='__main__': in your implementations, as Solidity does not use this.

### Examples:
```solidity
// Smart Contract using OpenZeppelin
pragma solidity ^0.8.0;

import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/security/Pausable.sol";
import "@openzeppelin/contracts/utils/math/SafeMath.sol";

contract MyToken is ERC20, Ownable, Pausable {
    using SafeMath for uint256;

    constructor(string memory name, string memory symbol) ERC20(name, symbol) {
        _mint(msg.sender, 1000000 * 10 ** decimals());
    }

    function pause() public onlyOwner {
        _pause();
    }

    function unpause() public onlyOwner {
        _unpause();
    }

    function transfer(address recipient, uint256 amount) public override whenNotPaused returns (bool) {
        return super.transfer(recipient, amount);
    }

    function mint(address account, uint256 amount) public onlyOwner {
        _mint(account, amount);
    }
}
```

```solidity
// Contract to interact with other contracts
pragma solidity ^0.8.0;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";

contract TokenSwapper {
    address private tokenAddress;

    constructor(address _tokenAddress) {
        tokenAddress = _tokenAddress;
    }

    function swapTokens(address recipient, uint256 amount) external {
        IERC20(tokenAddress).transferFrom(msg.sender, recipient, amount);
    }
}
```

 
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