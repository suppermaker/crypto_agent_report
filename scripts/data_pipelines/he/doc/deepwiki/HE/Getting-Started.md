# Getting Started

> **Relevant source files**
> * [algorithms/lightphe/__init__.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py)
> * [algorithms/lightphe/models/Ciphertext.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py)

## Purpose and Scope

This page provides practical quick-start examples for using LightPHE to perform encryption, decryption, and homomorphic operations. It covers the basic workflow of creating a cryptosystem instance, encrypting data, performing operations on encrypted data, and decrypting results.

For detailed information about the architectural patterns and design principles, see [Core Architecture](/pfsongzw/1213/3-core-architecture). For comprehensive documentation of each cryptosystem and their specific properties, see [Cryptosystems](/pfsongzw/1213/4-cryptosystems). For advanced tensor operations with multiprocessing, see [Tensor Operations](/pfsongzw/1213/5-tensor-operations).

**Sources:** [algorithms/lightphe/__init__.py L1-L468](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L1-L468)

 [algorithms/lightphe/models/Ciphertext.py L1-L139](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L1-L139)

---

## Basic Workflow

The typical LightPHE workflow involves three main steps: instantiating a cryptosystem, encrypting data, and performing operations on ciphertexts. The diagram below shows how user code interacts with the core classes.

**User Interaction Flow with Core Classes**

```mermaid
sequenceDiagram
  participant User
  participant LightPHE
  participant Cryptosystem
  participant Ciphertext

  User->LightPHE: #quot;__init__(algorithm_name='Paillier')#quot;
  LightPHE->Cryptosystem: #quot;Instantiate & generate keys#quot;
  Cryptosystem-->LightPHE: #quot;cryptosystem instance#quot;
  User->LightPHE: #quot;encrypt(plaintext=5)#quot;
  LightPHE->Cryptosystem: #quot;encrypt(5)#quot;
  Cryptosystem-->LightPHE: #quot;raw ciphertext#quot;
  LightPHE->Ciphertext: #quot;Ciphertext(value=...)#quot;
  Ciphertext-->User: #quot;c1 object#quot;
  User->LightPHE: #quot;encrypt(plaintext=3)#quot;
  LightPHE->Ciphertext: #quot;Ciphertext(value=...)#quot;
  Ciphertext-->User: #quot;c2 object#quot;
  User->Ciphertext: #quot;c1 + c2#quot;
  Ciphertext->Cryptosystem: #quot;add(c1.value, c2.value)#quot;
  Cryptosystem-->Ciphertext: #quot;result ciphertext#quot;
  Ciphertext-->User: #quot;c3 object#quot;
  User->LightPHE: #quot;decrypt(c3)#quot;
  LightPHE->Cryptosystem: #quot;decrypt(c3.value)#quot;
  Cryptosystem-->LightPHE: #quot;plaintext=8#quot;
  LightPHE-->User: #quot;8#quot;
```

**Sources:** [algorithms/lightphe/__init__.py L44-L194](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L44-L194)

 [algorithms/lightphe/models/Ciphertext.py L21-L139](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L21-L139)

---

## Creating a Cryptosystem Instance

The `LightPHE` class serves as the entry point. Initialize it by specifying an algorithm name from the supported cryptosystems.

### Supported Algorithm Names

| Algorithm Name | Homomorphic Property | Description |
| --- | --- | --- |
| `"RSA"` | Multiplicative | Classic RSA encryption |
| `"ElGamal"` | Multiplicative | Standard ElGamal |
| `"Exponential-ElGamal"` | Additive | ElGamal with exponential variant |
| `"EllipticCurve-ElGamal"` | Additive | ElGamal on elliptic curves |
| `"Paillier"` | Additive | Paillier cryptosystem (default) |
| `"Damgard-Jurik"` | Additive | Generalization of Paillier |
| `"Okamoto-Uchiyama"` | Additive | Okamoto-Uchiyama scheme |
| `"Benaloh"` | Additive | Benaloh cryptosystem |
| `"Naccache-Stern"` | Additive | Generalization of Benaloh |
| `"Goldwasser-Micali"` | XOR | Bit-wise encryption |

### Basic Instantiation

```
from lightphe import LightPHE

# Create instance with default Paillier algorithm
phe = LightPHE(algorithm_name="Paillier")

# Create instance with custom key size (in bits)
phe = LightPHE(algorithm_name="Paillier", key_size=2048)

# Create instance with RSA
phe_rsa = LightPHE(algorithm_name="RSA", key_size=1024)
```

The `__init__` method in [algorithms/lightphe/__init__.py L47-L93](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L47-L93)

 accepts the following parameters:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `algorithm_name` | `str` | Yes | Name of the cryptosystem algorithm |
| `keys` | `dict` | No | Pre-existing key pair (if not provided, new keys are generated) |
| `key_file` | `str` | No | Path to a file containing exported keys |
| `key_size` | `int` | No | Key size in bits (defaults vary by algorithm) |
| `precision` | `int` | No | Precision for floating-point tensor operations (default: 5) |
| `form` | `str` | No | Elliptic curve form: `'weierstrass'`, `'edwards'`, `'koblitz'` (EllipticCurve-ElGamal only) |
| `curve` | `str` | No | Specific curve name, e.g., `'ed25519'`, `'secp256k1'` (EllipticCurve-ElGamal only) |

**Sources:** [algorithms/lightphe/__init__.py L47-L93](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L47-L93)

 [algorithms/lightphe/__init__.py L95-L158](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L95-L158)

---

## Encrypting and Decrypting Data

### Single Value Encryption

The `encrypt` method accepts integers or floats and returns a `Ciphertext` object.

```
from lightphe import LightPHE

phe = LightPHE(algorithm_name="Paillier")

# Encrypt an integer
plaintext = 42
ciphertext = phe.encrypt(plaintext)

# Decrypt
decrypted = phe.decrypt(ciphertext)
# decrypted == 42
```

### Float Value Handling

When encrypting floats, LightPHE internally normalizes the value using `phe_utils.normalize_input` as shown in [algorithms/lightphe/__init__.py L178-L181](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L178-L181)

```
# Encrypt a float
plaintext_float = 3.14159
ciphertext_float = phe.encrypt(plaintext_float)

decrypted_float = phe.decrypt(ciphertext_float)
# decrypted_float ≈ 3.14159 (subject to precision limits)
```

**Encryption Data Flow**

```mermaid
flowchart TD

A["User calls encrypt(plaintext)"]
B["Is plaintext a list?"]
C["phe_utils.normalize_input()"]
D["cs.encrypt()"]
E["Create Ciphertext object"]
F["Return Ciphertext to user"]
G["__encrypt_tensors()"]
H["phe_utils.fractionize()"]
I["Parallel encryption via multiprocessing"]
J["Create EncryptedTensor object"]
K["Return EncryptedTensor to user"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    B --> G
    G --> H
    H --> I
    I --> J
    J --> K
```

**Sources:** [algorithms/lightphe/__init__.py L160-L194](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L160-L194)

 [algorithms/lightphe/__init__.py L178-L181](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L178-L181)

---

## Homomorphic Operations

The `Ciphertext` class implements operator overloading to support homomorphic operations directly on encrypted data without decryption.

### Addition (Additive Cryptosystems)

Additive cryptosystems like Paillier support homomorphic addition using the `+` operator.

```
from lightphe import LightPHE

phe = LightPHE(algorithm_name="Paillier")

# Encrypt two numbers
c1 = phe.encrypt(5)
c2 = phe.encrypt(3)

# Add encrypted numbers
c3 = c1 + c2

# Decrypt the result
result = phe.decrypt(c3)
# result == 8
```

The addition operation is implemented in [algorithms/lightphe/models/Ciphertext.py L65-L79](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L65-L79)

 which delegates to `cs.add()`.

### Scalar Multiplication

Multiply an encrypted value by a plaintext constant.

```
# Multiply encrypted value by constant
c1 = phe.encrypt(7)
c2 = c1 * 3  # or: c2 = 3 * c1

result = phe.decrypt(c2)
# result == 21
```

The scalar multiplication is handled by [algorithms/lightphe/models/Ciphertext.py L81-L122](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L81-L122)

 supporting both `Ciphertext * constant` and `constant * Ciphertext` through `__mul__` and `__rmul__`.

### Multiplication (Multiplicative Cryptosystems)

Multiplicative cryptosystems like RSA support homomorphic multiplication using the `*` operator.

```
from lightphe import LightPHE

phe_rsa = LightPHE(algorithm_name="RSA")

# Encrypt two numbers
c1 = phe_rsa.encrypt(4)
c2 = phe_rsa.encrypt(5)

# Multiply encrypted numbers
c3 = c1 * c2

# Decrypt the result
result = phe_rsa.decrypt(c3)
# result == 20
```

### XOR (Goldwasser-Micali)

The Goldwasser-Micali cryptosystem supports homomorphic XOR using the `^` operator.

```
from lightphe import LightPHE

phe_gm = LightPHE(algorithm_name="Goldwasser-Micali")

# Encrypt two bits
c1 = phe_gm.encrypt(1)
c2 = phe_gm.encrypt(0)

# XOR encrypted bits
c3 = c1 ^ c2

# Decrypt the result
result = phe_gm.decrypt(c3)
# result == 1
```

The XOR operation is implemented in [algorithms/lightphe/models/Ciphertext.py L124-L138](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L124-L138)

### Homomorphic Operation Summary

**Ciphertext Class Operations**

```mermaid
flowchart TD

subgraph Cryptosystem_Delegates ["Cryptosystem Delegates"]
end

subgraph Ciphertext_Class_Operations ["Ciphertext Class Operations"]
end

CT["Ciphertext Object"]
ADD["add(other: Ciphertext)Returns: Ciphertext"]
MUL["mul(other: Ciphertext | int | float)Returns: Ciphertext"]
RMUL["rmul(constant: int | float)Returns: Ciphertext"]
XOR["xor(other: Ciphertext)Returns: Ciphertext"]
CS_ADD["cs.add(c1, c2)"]
CS_MUL["cs.multiply(c1, c2)"]
CS_CONST["cs.multiply_by_contant(c, k)"]
CS_XOR["cs.xor(c1, c2)"]

    CT --> ADD
    CT --> MUL
    CT --> RMUL
    CT --> XOR
```

**Sources:** [algorithms/lightphe/models/Ciphertext.py L65-L138](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L65-L138)

---

## Tensor (List) Encryption

LightPHE supports encrypting lists of numbers (tensors) for vector and matrix operations.

### Encrypting a Vector

```
from lightphe import LightPHE

phe = LightPHE(algorithm_name="Paillier", precision=5)

# Encrypt a list of numbers
plaintext_vector = [1.5, 2.7, 3.9, 4.2]
encrypted_vector = phe.encrypt(plaintext_vector)

# Decrypt the vector
decrypted_vector = phe.decrypt(encrypted_vector)
# decrypted_vector ≈ [1.5, 2.7, 3.9, 4.2]
```

When a list is passed to `encrypt()`, it triggers `__encrypt_tensors()` method in [algorithms/lightphe/__init__.py L218-L272](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L218-L272)

 which:

1. Converts each float to a `Fraction` object using `phe_utils.fractionize()`
2. Encrypts elements in parallel using `multiprocessing.Pool`
3. Returns an `EncryptedTensor` object

### Precision Parameter

The `precision` parameter controls how many decimal places are preserved when encrypting floats:

```
# Higher precision (more decimal places)
phe_high = LightPHE(algorithm_name="Paillier", precision=8)

# Lower precision (fewer decimal places, faster operations)
phe_low = LightPHE(algorithm_name="Paillier", precision=3)
```

The precision is used in [algorithms/lightphe/__init__.py

230](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L230-L230)

 where `divisor_encrypted = self.cs.encrypt(plaintext=10**self.precision)`.

### Tensor Operations

The `EncryptedTensor` class supports homomorphic vector operations. For detailed documentation on tensor operations including element-wise operations, dot products, and parallel processing, see [Tensor Operations](/pfsongzw/1213/5-tensor-operations).

**Sources:** [algorithms/lightphe/__init__.py L160-L176](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L160-L176)

 [algorithms/lightphe/__init__.py L218-L272](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L218-L272)

---

## Key Management

LightPHE provides methods to export and restore cryptographic keys.

### Exporting Keys

```
from lightphe import LightPHE

phe = LightPHE(algorithm_name="Paillier")

# Export both public and private keys (KEEP SECURE!)
phe.export_keys(target_file="my_keys.json", public=False)

# Export only public key (safe to share)
phe.export_keys(target_file="public_key.json", public=True)
```

The `export_keys` method in [algorithms/lightphe/__init__.py L317-L342](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L317-L342)

 writes keys to a JSON file. When `public=True`, the private key is temporarily removed before export to prevent accidental sharing.

### Restoring Keys

```
from lightphe import LightPHE

# Restore from key file during initialization
phe = LightPHE(algorithm_name="Paillier", key_file="my_keys.json")

# Or restore explicitly
keys = phe.restore_keys(target_file="my_keys.json")
phe = LightPHE(algorithm_name="Paillier", keys=keys)
```

The `restore_keys` method in [algorithms/lightphe/__init__.py L344-L367](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L344-L367)

 reads the JSON file and returns a dictionary containing the key material.

### Using Pre-existing Keys

You can initialize a cryptosystem with specific keys:

```
from lightphe import LightPHE

# First instance generates keys
phe1 = LightPHE(algorithm_name="Paillier")
c = phe1.encrypt(100)

# Extract keys
keys = phe1.cs.keys

# Second instance uses same keys
phe2 = LightPHE(algorithm_name="Paillier", keys=keys)
decrypted = phe2.decrypt(c)
# decrypted == 100
```

**Key Management Flow**

```mermaid
flowchart TD

A["LightPHE Instance 1"]
B["export_keys(target_file)"]
C["JSON File(my_keys.json)"]
D["restore_keys(target_file)"]
E["LightPHE Instance 2(with restored keys)"]
F["cs.keys dictionary"]
G["LightPHE Instance 3(direct keys parameter)"]

    A --> B
    B --> C
    C --> D
    D --> E
    A --> F
    F --> G
```

**Sources:** [algorithms/lightphe/__init__.py L317-L367](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L317-L367)

 [algorithms/lightphe/__init__.py L84-L93](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L84-L93)

---

## Re-encryption for Semantic Security

The `regenerate_ciphertext` method produces a different ciphertext for the same plaintext, providing semantic security.

```
from lightphe import LightPHE

phe = LightPHE(algorithm_name="Paillier")

c1 = phe.encrypt(42)
c2 = phe.regenerate_ciphertext(c1)

# c1 and c2 are different ciphertexts
assert c1.value != c2.value

# But they decrypt to the same value
assert phe.decrypt(c1) == phe.decrypt(c2) == 42
```

This method is implemented in [algorithms/lightphe/__init__.py L301-L315](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L301-L315)

 and delegates to `cs.reencrypt()`. For more details on re-encryption mechanisms, see [Re-encryption and Semantic Security](/pfsongzw/1213/7.3-re-encryption-and-semantic-security).

**Sources:** [algorithms/lightphe/__init__.py L301-L315](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L301-L315)

---

## Complete Example

Here's a complete example demonstrating the full workflow:

```
from lightphe import LightPHE

# 1. Initialize cryptosystem
phe = LightPHE(algorithm_name="Paillier", key_size=2048)

# 2. Encrypt data
price1 = phe.encrypt(150.50)
price2 = phe.encrypt(299.99)

# 3. Perform homomorphic operations
total_encrypted = price1 + price2
tax_rate = 0.08
total_with_tax = total_encrypted * (1 + tax_rate)

# 4. Decrypt result
final_price = phe.decrypt(total_with_tax)
# final_price ≈ 486.53

# 5. Export keys for later use
phe.export_keys(target_file="shopping_keys.json", public=False)

# 6. Later: restore and decrypt
phe_restored = LightPHE(
    algorithm_name="Paillier",
    key_file="shopping_keys.json"
)
verified_price = phe_restored.decrypt(total_with_tax)
```

**Sources:** [algorithms/lightphe/__init__.py L44-L381](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L44-L381)

 [algorithms/lightphe/models/Ciphertext.py L21-L139](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L21-L139)

---

## Next Steps

After familiarizing yourself with these basic operations, explore:

* **[Core Architecture](/pfsongzw/1213/3-core-architecture)** - Understand the facade pattern and plugin architecture
* **[Cryptosystems](/pfsongzw/1213/4-cryptosystems)** - Learn about each cryptosystem's properties and use cases
* **[Tensor Operations](/pfsongzw/1213/5-tensor-operations)** - Perform homomorphic linear algebra on encrypted matrices
* **[Implementation Details](/pfsongzw/1213/7-implementation-details)** - Deep dive into float encryption, key generation, and re-encryption strategies