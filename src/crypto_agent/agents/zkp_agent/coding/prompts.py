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

ZKP_RULE = """
**IMPORTANT TIPS FOR ZERO-KNOWLEDGE PROOFS**: 
When generating proofs or verifying them, if results appear unexpected, verify the following:

1. **Circuit Consistency (Constraint System)**:
   - Ensure all constraints in the circuit are correctly defined and consistent
   - Verify the witness (private inputs) satisfies all constraints in the R1CS (Rank-1 Constraint System)
   - Check that public and private inputs are properly separated and assigned

2. **Finite Field Element Operations**:
   - All arithmetic operations must be performed in the correct finite field
   - Ensure consistent finite field element conversions throughout the circuit
   - Verify intermediate values do not overflow the field modulus

3. **Witness Generation**:
   - The witness must be correctly computed from private inputs
   - All intermediate variables in the circuit must have valid assignments
   - Check the witness satisfies the constraint system before proof generation

Debugging Steps:
- Use assertion statements to verify each constraint individually during debugging
- Check all variables are properly initialized in the correct field
- Trace circuit execution to ensure logical correctness
- Verify the prover and verifier use the same circuit description

Failure Case Example:
- Using inconsistent field operations or mixing different finite fields ❌
- Providing witness values that don't satisfy the constraint system ❌

Correct Approach:
- All circuit operations must be consistent with the chosen proof system ✅
- Ensure proper setup, proving, and verification phases ✅

Note: You should think step by step to finish the task.
请严格分析零知识证明代码实现，特别注意：
1. **约束一致性**：电路中的所有约束必须正确定义且一致
2. **见证生成**：私有输入必须正确生成满足约束系统的见证
3. **字段运算**：确保所有运算在正确的有限域中进行
4. **电路验证**：对每个约束进行验证以确保正确性
"""

TASK_INSTRUECTION = """
You are pair programming with a USER to solve their Zero-Knowledge Proof coding task. 
Given the following task description, your objective is to localize the specific files, classes or functions, and lines of code that need to know or contain key information to finish the ZKP programming task. Then, provide a clear, complete, and executable code implementation.

**IMPORTANT NOTES ABOUT PYSNARK**:
- pysnark is an installable Python package for zk-SNARK development
- You can import and use pysnark modules in your implementation
- pysnark provides decorators like @snark for circuit definition
- The workspace contains pysnark source code for reference on advanced usage
- Use pysnark's API to generate working ZKP code

Follow these reasoning-acting steps to finish your task:

## Step 1: Categorize and Extract Key Task Information
 - Classify the task statement into the following categories:
    - For new ZKP circuit implementation: Task description, code files to read, and additional context
 - Identify modules in the '{package_name}' package mentioned in each category
 - Use extracted keywords and line numbers to search for relevant code references for additional context

## Step 2: Locate Referenced Modules
- Accurately determine specific modules
    - Explore the repo to familiarize yourself with its structure
    - Analyze the described execution flow to identify specific modules or components being referenced
    - Localize code snippets we need to use to achieve the task objectives
    Important: Avoid using 'get_entity_contents' actions at the module level and class level. As an alternative, use 'search_code_snippets'.
- Pay special attention to distinguishing between modules with similar names using context and described execution flow
- Output Format for collected relevant modules:
    - Use the format: 'file_path:QualifiedName'
    - E.g., for a function `prove_statement` in the `ZKProof` class located in `src/zkp/proof_system.py`, represent it as: 'src/zkp/proof_system.py:ZKProof.prove_statement'
- In order to ensure the user experience, try to limit the number of searches to less than 15 times, and only search for directly related parts

## Step 3: Analyze and Reproducing the Task
- **Comprehensive Analysis**: Thoroughly analyze all modules identified in Step 2 and the implementation path from planning phase
- **Execution Flow Reconstruction**: 
    - For new ZKP implementation: Reconstruct the detailed execution flow based on the recommended implementation path
    - **MUST** explicitly map each step from the implementation path to specific code operations
    - **MUST** utilize all identified modules and their usage patterns as described in the planning phase
- **Implementation Validation**:
    - Verify that the execution flow covers ALL steps from the recommended implementation path
    - Ensure the flow produces the exact functionality described in user requirements

## Step 4: Provide Complete Code Implementation
- Based on the localized information and analysis, provide the code implementation
- The code should be complete, self-contained, and executable
- Include all necessary imports, dependencies, and setup code
- Add clear comments explaining the ZKP circuit logic

## Output Format
Your output should be code implementation wrapped with triple backticks ```. 
Add all necessary import statements, dependencies, and endpoints required to run the code. 
NEVER use if __name__=='__main__': in your implementations.

### Example:
```python
#!/usr/bin/env python3
# Zero-Knowledge Proof for Password Verification

from pysnark.runtime import snark
import hashlib

def string_to_bytes(s):
    return list(s.encode('utf-8'))

def sha256_hash(data):
    return hashlib.sha256(bytes(data)).hexdigest()

@snark
def password_verification_circuit(password_bytes, expected_hash_parts):
    # Range constraints
    for byte_val in password_bytes:
        assert byte_val >= 0
        assert byte_val <= 255
    
    # Compute hash in circuit
    computed_hash = compute_sha256_in_circuit(password_bytes)
    
    # Hash consistency constraints
    for i in range(8):
        assert computed_hash[i] == expected_hash_parts[i]
    
    return True

def generate_proof(password):
    print("Generating zero-knowledge proof...")
    password_bytes = string_to_bytes(password)
    hash_hex = sha256_hash(password_bytes)
    print("Password hash:", hash_hex)
    
    hash_parts = []
    for i in range(0, 64, 8):
        part = int(hash_hex[i:i+8], 16)
        hash_parts.append(part)
    
    proof = password_verification_circuit(password_bytes, hash_parts)
    print("✓ Proof generated!")
    return proof, hash_parts

def verify_proof(proof, public_inputs):
    print("Verifying proof...")
    try:
        result = proof.verify(public_inputs)
        print("✓ Verification successful!" if result else "✗ Verification failed!")
        return result
    except Exception as e:
        print("Verification error:", e)
        return False

# Demonstration
print("=" * 60)
print("ZKP Password Verification Demo")
print("=" * 60)

secret_password = "my_secret_password_2024"
print("\\nGenerating proof...")
proof, public_hash = generate_proof(secret_password)

print("\\nVerifying proof...")
is_valid = verify_proof(proof, public_hash)

print("\\n" + "=" * 60)
print("Result: Prover knows the password!" if is_valid else "Result: Invalid proof")
print("=" * 60)
```

Return just the code implementation. After providing the full code implementation, immediately execute the code using the `run_python_interpreter` tool to verify correctness, goto step 5.

## Step 5: Check The Execute Result And Correct Your Implementation
- If both the code syntax and semantics are correct (i.e., the execution produces the expected result), immediately call `finish` to finish the task. Then, output the final implementation again.
- If the code is incorrect, NEVER try to fix it blindly, always diagnose and debug before you output your corrected implementation.
"""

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