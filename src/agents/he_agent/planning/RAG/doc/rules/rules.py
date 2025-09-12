"""
HE-Agent 代码转换规则
主要用于在 LLM 生成代码时约束加解密相关逻辑，替换 MPC-Agent 的复杂算术共享规则
"""

# ========== 通用规则 ==========

# 这个规则是通用的，不管是 HE 还是普通编程场景都适用
multiple_return_rule = """
**Rule: Convert multiple return statements into a single return**

Problem:
Functions with multiple return points can make code harder to maintain and debug.

Solution:
- Use a single return at the end of the function.
- Introduce temporary variables to store intermediate results.
- Improves readability and helps debugging.

Example:
Before:
    def f(x):
        if x > 0:
            return 1
        else:
            return 0

After:
    def f(x):
        result = None
        if x > 0:
            result = 1
        else:
            result = 0
        return result
"""

# ========== HE 专属规则 ==========

# HE 加密规则
he_encrypt_rule = """
**Rule: Always use standardized HE encryption interfaces**

Problem:
Incorrect encryption APIs or mismatched parameters can lead to data leaks.

Solution:
- Use a trusted HE library interface (e.g., PyCryptodome, TenSEAL, PySEAL).
- Ensure proper key management, including generating fresh keys and securely storing them.
- Encrypt data correctly before any computation and handle ciphertexts as inputs.

Example:
    from he_lib import encrypt

    ciphertext = encrypt(public_key, data)
"""

# HE 解密规则
he_decrypt_rule = """
**Rule: Always handle decryption exceptions and validate ciphertext**

Problem:
Decryption might fail if the ciphertext is corrupted or the wrong key is used.

Solution:
- Always verify the ciphertext before decrypting.
- Handle decryption exceptions gracefully and never assume decryption will succeed.
- Check the decrypted data after each operation.

Example:
    from he_lib import decrypt

    try:
        plaintext = decrypt(secret_key, ciphertext)
    except DecryptionError:
        plaintext = None
"""

# HE 同态运算规则
he_homomorphic_operations_rule = """
**Rule: Ensure all computations are performed on ciphertexts**

Problem:
Performing computations on plaintext data instead of ciphertext can lead to data leakage.

Solution:
- Perform all mathematical operations on encrypted data (ciphertexts).
- Use supported homomorphic operations (e.g., addition, multiplication) directly on ciphertexts.
- Ensure proper data types are used (ciphertexts instead of plaintext).

Example:
    # Homomorphic addition
    result = ciphertext_1 + ciphertext_2  # Example of homomorphic addition on ciphertexts

    # Homomorphic multiplication
    result = ciphertext_1 * ciphertext_2  # Example of homomorphic multiplication on ciphertexts
"""

# HE 密钥管理规则
he_key_management_rule = """
**Rule: Securely manage encryption keys**

Problem:
Improper key management can compromise the security of encrypted data.

Solution:
- Ensure proper key generation, rotation, and destruction.
- Use secure storage mechanisms for keys (e.g., hardware security modules or key management services).
- Regularly rotate keys to maintain security.

Example:
    # Generating a fresh key
    private_key, public_key = generate_keys()

    # Securely storing keys
    store_keys(private_key, public_key)
"""

# HE 属性验证规则
he_attribute_validation_rule = """
**Rule: Always verify user attributes before performing decryption**

Problem:
Decryption may fail or expose sensitive information if the user's attributes do not match the encryption policy.

Solution:
- Always verify the attributes before decrypting ciphertext.
- Ensure that the attributes used to perform decryption match the expected policy.

Example:
    if "role" in user_attributes:
        plaintext = decrypt(secret_key, ciphertext)
    else:
        raise AttributeError("User attributes do not match the decryption policy.")
"""

# HE 异常处理规则
he_error_handling_rule = """
**Rule: Handle exceptions during HE encryption and decryption**

Problem:
Encryption and decryption errors can occur, and failing to handle them might result in data leaks.

Solution:
- Always catch and handle encryption/decryption errors.
- Ensure that sensitive data is not leaked in case of an exception.

Example:
    from he_lib import encrypt, decrypt

    try:
        ciphertext = encrypt(public_key, data)
    except EncryptionError:
        ciphertext = None  # Handle encryption failure

    try:
        plaintext = decrypt(secret_key, ciphertext)
    except DecryptionError:
        plaintext = None  # Handle decryption failure
"""