def get_task_instruction(instance: dict, task: str = 'auto_search', include_pr=False, include_hint=False):
    """Identical implementation to original"""
    output_format = None
    instruction = ""

    if task.strip() == 'auto_search':
        task_description = TASK_INSTRUECTION.format(
            package_name=instance['instance_id'].split('_')[0]
        )
    elif task.strip() == 'simple_localize':
        task_description = SEARCH_LOC_TASK_INSTRUCTION
        output_format = OUTPUT_FORMAT_LOC
    else:
        return None

    instruction += task_description

    if include_pr:
        problem_statement = instance['problem_statement']
        instruction += PR_TEMPLATE.format(
            title=problem_statement.strip().split('\n')[0],
            description='\n'.join(problem_statement.strip().split('\n')[1:]).strip()
        )

    if output_format:
        instruction += output_format

    if include_hint:
        instruction += (
            'IMPORTANT: You should ONLY interact with the environment provided to you AND NEVER ASK FOR HUMAN HELP.\n'
            'Don\'t include any lambda functions!\n'
            'You should NOT modify any files!\n'
        )

    return instruction

TASK_INSTRUECTION = """
You are pair programming with a USER to solve their coding task. 
Given the following task description, your objective is to localize the specific files, classes or functions, and lines of code that need to know or contain key information to finish the programing task. Then, provide a clear, complete, and executable code implementation.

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
- In order to ensure the user experience, try to limit the number of searches to less than 15 times, and only search for directly related partsIn order to ensure the user experience, try to limit the number of searches to less than 15 times, and only search for directly related parts.
## Step 3: Analyze and Reproducing the Task
- For new feature implementation: Reconstruct the execution flow
    - Consider what operators we need to use to accomplish the task.
    - Use these operators and actions to organize the execution flow to accomplish the task.
    Important: Keep the execution flow focused on the task, avoiding irrelevant details.

## Step 4: Provide Code Implementation And Execute the Code
- Based on the localized information and the analyze, provide the code implementation that addresses the task.
## Output Format
Your output should be code implementations for the task wrapped with triple backticks ```. 
Add all necessary import statements, dependencies, and endpoints required to run the code. 
NEVER use if __name__=='__main__': in your implementations.
### Examples:
```python
# Key encapsulation Python example

import logging
from pprint import pformat
from sys import stdout

import oqs

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.addHandler(logging.StreamHandler(stdout))

logger.info("liboqs version: %s", oqs.oqs_version())
logger.info("liboqs-python version: %s", oqs.oqs_python_version())
logger.info(
    "Enabled KEM mechanisms:\n%s",
    pformat(oqs.get_enabled_kem_mechanisms(), compact=True),
)

# Create client and server with sample KEM mechanisms
kemalg = "ML-KEM-512"
with oqs.KeyEncapsulation(kemalg) as client:
    with oqs.KeyEncapsulation(kemalg) as server:
        logger.info("Key encapsulation details:\n%s", pformat(client.details))

        # Client generates its keypair
        public_key_client = client.generate_keypair()
        # Optionally, the secret key can be obtained by calling export_secret_key()
        # and the client can later be re-instantiated with the key pair:
        # secret_key_client = client.export_secret_key()

        # Store key pair, wait... (session resumption):
        # client = oqs.KeyEncapsulation(kemalg, secret_key_client)

        # The server encapsulates its secret using the client's public key
        ciphertext, shared_secret_server = server.encap_secret(public_key_client)

        # The client decapsulates the server's ciphertext to obtain the shared secret
        shared_secret_client = client.decap_secret(ciphertext)

    logger.info(
        "Shared secretes coincide: %s",
        shared_secret_client == shared_secret_server,
    )

# Example for using a seed to generate a keypair.
kemalg = "ML-KEM-512"
seed = b"This is a 64-byte seed for key generation" + b"\x00" * 23
with oqs.KeyEncapsulation(kemalg) as client:
    with oqs.KeyEncapsulation(kemalg) as server:
        logger.info("Key encapsulation details:\n%s", pformat(client.details))

        # Client generates its keypair
        public_key_client = client.generate_keypair_seed(seed)
        # Optionally, the secret key can be obtained by calling export_secret_key()
        # and the client can later be re-instantiated with the key pair:
        # secret_key_client = client.export_secret_key()

        # Store key pair, wait... (session resumption):
        # client = oqs.KeyEncapsulation(kemalg, secret_key_client)

        # The server encapsulates its secret using the client's public key
        ciphertext, shared_secret_server = server.encap_secret(public_key_client)

        # The client decapsulates the server's ciphertext to obtain the shared secret
        shared_secret_client = client.decap_secret(ciphertext)

    logger.info(
        "Shared secretes coincide: %s",
        shared_secret_client == shared_secret_server,
    )
```

```python
# Various RNGs Python example

import logging
import platform  # to learn the OS we're on
from sys import stdout

import oqs.rand as oqsrand  # must be explicitly imported
from oqs import oqs_python_version, oqs_version

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.addHandler(logging.StreamHandler(stdout))

logger.info("liboqs version: %s", oqs_version())
logger.info("liboqs-python version: %s", oqs_python_version())

oqsrand.randombytes_switch_algorithm("system")
logger.info(
    "System (default): %s",
    " ".join(f"{{x:02X}}" for x in oqsrand.randombytes(32)),
)

# We do not yet support OpenSSL under Windows
if platform.system() != "Windows":
    oqsrand.randombytes_switch_algorithm("OpenSSL")
    logger.info(
        "OpenSSL: %s",
        " ".join(f"{{x:02X}}" for x in oqsrand.randombytes(32)),
    )
```

```python
# Signature Python example

import logging
from pprint import pformat
from sys import stdout

import oqs

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.addHandler(logging.StreamHandler(stdout))

logger.info("liboqs version: %s", oqs.oqs_version())
logger.info("liboqs-python version: %s", oqs.oqs_python_version())
logger.info(
    "Enabled signature mechanisms:\n%s",
    pformat(oqs.get_enabled_sig_mechanisms(), compact=True),
)

message = b"This is the message to sign"

# Create signer and verifier with sample signature mechanisms
sigalg = "ML-DSA-44"
with oqs.Signature(sigalg) as signer, oqs.Signature(sigalg) as verifier:
    logger.info("Signature details:\n%s", pformat(signer.details))

    # Signer generates its keypair
    signer_public_key = signer.generate_keypair()
    # Optionally, the secret key can be obtained by calling export_secret_key()
    # and the signer can later be re-instantiated with the key pair:
    # secret_key = signer.export_secret_key()

    # Store key pair, wait... (session resumption):
    # signer = oqs.Signature(sigalg, secret_key)

    # Signer signs the message
    signature = signer.sign(message)

    # Verifier verifies the signature
    is_valid = verifier.verify(message, signature, signer_public_key)

    logger.info("Valid signature? %s", is_valid)
```

```
# Stateful signature examples

import logging
from pprint import pformat
from sys import stdout

import oqs
from oqs import StatefulSignature

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.addHandler(logging.StreamHandler(stdout))

logger.info("liboqs version: %s", oqs.oqs_version())
logger.info("liboqs-python version: %s", oqs.oqs_python_version())
logger.info(
    "Enabled stateful signature mechanisms:\n%s",
    pformat(oqs.get_enabled_stateful_sig_mechanisms(), compact=True),
)

message = b"This is the message to sign"

# Create signer and verifier with sample signature mechanisms
stfl_sigalg = "XMSS-SHA2_10_256"
with StatefulSignature(stfl_sigalg) as signer, StatefulSignature(stfl_sigalg) as verifier:
    logger.info("Signature details:\n%s", pformat(signer.details))

    # Signer generates its keypair
    signer_public_key = signer.generate_keypair()
    logger.info("Generated public key:\n%s", signer_public_key.hex())
    # Optionally, the secret key can be obtained by calling export_secret_key()
    # and the signer can later be re-instantiated with the key pair:
    # secret_key = signer.export_secret_key()

    # Store key pair, wait... (session resumption):
    # signer = oqs.Signature(sigalg, secret_key)

    # Signer signs the message
    signature = signer.sign(message)

    # Verifier verifies the signature
    is_valid = verifier.verify(message, signature, signer_public_key)

    logger.info("Valid signature? %s", is_valid)
```

Return just the code implementations, divide into blocks according to the roles of the participants (e.g., P0, P1, etc.).
After providing the full code implementation, immediately execute the code using the `run_python_interpreter` tool within the same response to verify correctness, goto step 5.

## Step 5: Check The Execute Result And Correct Your Implementation
- Iff both the code syntax and semantics are correct (i.e., the execution produces the expected result), immediately call `finish` to finish the task. Then, output the final implementation again.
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

PR_TEMPLATE = """
--- BEGIN PROBLEM STATEMENT ---
Title: {title}

{description}
--- END PROBLEM STATEMENT ---

"""