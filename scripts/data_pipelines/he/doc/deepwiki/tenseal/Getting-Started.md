# Getting Started

> **Relevant source files**
> * [Tutorial 0 - Getting Started.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb)

**Purpose**: This page provides the essential first steps for working with TenSEAL: creating a TenSEALContext, encrypting vectors, performing basic operations, and understanding the difference between ciphertext-to-plaintext (c2p) and ciphertext-to-ciphertext (c2c) evaluation.

**Scope**: This guide covers the foundational BFV scheme for integer operations and basic context management. For detailed information on homomorphic encryption concepts, see [Homomorphic Encryption Fundamentals](/pfsongzw/TenSEAL/3.1-homomorphic-encryption-fundamentals). For CKKS scheme and real number operations, see [CKKS Scheme](/pfsongzw/TenSEAL/3.3.2-ckks-scheme). For parameter selection guidance, see [Understanding HE Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters).

---

## Prerequisites

TenSEAL requires:

* Python 3.6+
* Installation via pip: `pip install tenseal`

TenSEAL is built on Microsoft SEAL, a C++ library implementing BFV and CKKS homomorphic encryption schemes. TenSEAL provides a Python API while implementing core operations in C++ for efficiency.

**Sources**: [Tutorial 0 - Getting Started.ipynb

11-12](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L11-L12)

---

## What is Homomorphic Encryption?

Homomorphic Encryption (HE) allows computations on encrypted data without decryption. When you add two encrypted numbers, the decrypted result equals the sum of the original plaintexts.

```
x = 7
y = 3

x_encrypted = HE.encrypt(x)
y_encrypted = HE.encrypt(y)

z_encrypted = x_encrypted + y_encrypted

# z equals x + y = 10
z = HE.decrypt(z_encrypted)
```

TenSEAL supports addition, subtraction, and multiplication of encrypted vectors using two schemes:

* **BFV**: Exact integer arithmetic
* **CKKS**: Approximate arithmetic for real numbers

**Sources**: [Tutorial 0 - Getting Started.ipynb

25-48](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L25-L48)

---

## Creating a TenSEALContext

The `TenSEALContext` object manages encryption keys and parameters. You create a single context before performing encrypted computations.

### Basic Context Creation

```
import tenseal as ts

context = ts.context(
    ts.SCHEME_TYPE.BFV,
    poly_modulus_degree=4096,
    plain_modulus=1032193
)
```

### Context Creation Flow

```mermaid
flowchart TD

User["User Code"]
ContextFunc["ts.context()"]
SchemeType["ts.SCHEME_TYPE.BFVorts.SCHEME_TYPE.CKKS"]
PolyMod["poly_modulus_degree(e.g., 4096, 8192)"]
PlainMod["plain_modulus(BFV only)"]
CoeffMod["coeff_mod_bit_sizes(CKKS only)"]
ContextObj["TenSEALContext object"]
SecretKey["secret_key()"]
PublicKey["public_key()"]
AutoFeatures["auto_relinauto_rescaleauto_mod_switch"]

    User --> ContextFunc
    ContextFunc --> SchemeType
    ContextFunc --> PolyMod
    ContextFunc --> PlainMod
    ContextFunc --> CoeffMod
    SchemeType --> ContextObj
    PolyMod --> ContextObj
    PlainMod --> ContextObj
    CoeffMod --> ContextObj
    ContextObj --> SecretKey
    ContextObj --> PublicKey
    ContextObj --> AutoFeatures
```

### Required Parameters

| Parameter | Purpose | Example Values |
| --- | --- | --- |
| `scheme` | Encryption scheme selection | `ts.SCHEME_TYPE.BFV`, `ts.SCHEME_TYPE.CKKS` |
| `poly_modulus_degree` | Determines polynomial ring size | 4096, 8192, 16384 |
| `plain_modulus` | Plaintext modulus (BFV only) | 1032193, 786433 |
| `coeff_mod_bit_sizes` | Coefficient modulus chain (CKKS) | `[60, 40, 40, 60]` |

**Notes**:

* The context is created with both public and secret keys by default
* By default, automatic optimization features are enabled (see [Automatic Optimization Features](/pfsongzw/TenSEAL/4.4-automatic-optimization-features))
* Parameter selection affects security, performance, and computational depth (see [Understanding HE Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters))

**Sources**: [Tutorial 0 - Getting Started.ipynb

57-92](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L57-L92)

---

## Encrypting Data

Once you have a context, you can encrypt data into vectors.

### Creating a BFVVector

```
plain_vector = [60, 66, 73, 81, 90]
encrypted_vector = ts.bfv_vector(context, plain_vector)

print(encrypted_vector.size())  # Output: 5
```

### Encryption Process

```mermaid
flowchart TD

PlainData["plain_vector[60, 66, 73, 81, 90]"]
EncryptFunc["ts.bfv_vector(context, plain_vector)"]
ContextRef["context(TenSEALContext)"]
EncVec["encrypted_vector(BFVVector object)"]
SizeMethod[".size()"]
DecryptMethod[".decrypt()"]
AddOp[""]
SubOp[""]
MulOp[""]

    PlainData --> EncryptFunc
    ContextRef --> EncryptFunc
    EncryptFunc --> EncVec
    EncVec --> SizeMethod
    EncVec --> DecryptMethod
    EncVec --> AddOp
    EncVec --> SubOp
    EncVec --> MulOp
```

### Vector Types

| Function | Scheme | Data Type | Object Type | Use Case |
| --- | --- | --- | --- | --- |
| `ts.bfv_vector()` | BFV | Integers | `BFVVector` | Exact integer arithmetic |
| `ts.ckks_vector()` | CKKS | Floats | `CKKSVector` | Approximate real numbers, ML |
| `ts.ckks_tensor()` | CKKS | Multi-dimensional floats | `CKKSTensor` | Neural network operations |

**Note**: This tutorial focuses on `BFVVector`. For CKKS vectors and tensors, see [CKKSVector and CKKSTensor](/pfsongzw/TenSEAL/4.1-encrypted-vectors-and-tensors).

**Sources**: [Tutorial 0 - Getting Started.ipynb

136-182](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L136-L182)

---

## Basic Operations

Encrypted vectors support element-wise arithmetic operations with both encrypted and plain vectors.

### Addition

```
# Ciphertext-to-plaintext addition
add_result = encrypted_vector + [1, 2, 3, 4, 5]
print(add_result.decrypt())  # [61, 68, 76, 85, 95]

# Ciphertext-to-ciphertext addition
encrypted_add = add_result + sub_result
print(encrypted_add.decrypt())  # [120, 132, 146, 162, 180]
```

### Subtraction

```
sub_result = encrypted_vector - [1, 2, 3, 4, 5]
print(sub_result.decrypt())  # [59, 64, 70, 77, 85]
```

### Multiplication

```
mul_result = encrypted_vector * [1, 2, 3, 4, 5]
print(mul_result.decrypt())  # [60, 132, 219, 324, 450]
```

### Supported Operations

| Operation | c2p (ciphertext-plaintext) | c2c (ciphertext-ciphertext) | BFVVector | CKKSVector |
| --- | --- | --- | --- | --- |
| Addition `+` | ✓ | ✓ | ✓ | ✓ |
| Subtraction `-` | ✓ | ✓ | ✓ | ✓ |
| Multiplication `*` | ✓ | ✓ | ✓ | ✓ |
| Negation | ✓ | N/A | ✓ | ✓ |
| Power `**` | ✗ | ✗ | ✗ | ✓ (CKKS only) |

**Sources**: [Tutorial 0 - Getting Started.ipynb

184-291](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L184-L291)

---

## C2P vs C2C Evaluation

TenSEAL performs two types of operations:

* **c2p (ciphertext-to-plaintext)**: Operations between encrypted and plain data
* **c2c (ciphertext-to-ciphertext)**: Operations between two encrypted values

### Performance Comparison

**Important**: Always use c2p operations when the plaintext doesn't need privacy. Encrypting plaintext unnecessarily degrades performance.

```
# c2c multiplication (slower)
result_c2c = encrypted_add * encrypted_mul

# c2p multiplication (faster)
result_c2p = encrypted_add * [1, 2, 3, 4, 5]
```

### Benchmark Results

| Operation Type | Typical Time | Relative Performance |
| --- | --- | --- |
| c2c multiply | ~18.7 ms | 1x (baseline) |
| c2p multiply | ~1.5 ms | **12x faster** |

### When to Use Each

| Use c2p when... | Use c2c when... |
| --- | --- |
| Operating with public constants | Both operands must remain private |
| Working with model weights (server-side) | Aggregating multiple encrypted inputs |
| Non-sensitive transformations | Client data interaction |

**Sources**: [Tutorial 0 - Getting Started.ipynb

293-325](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L293-L325)

---

## Advanced Context Features

The `TenSEALContext` provides automatic optimization features enabled by default.

### Automatic Features

```
print(context.auto_relin)       # True
print(context.auto_rescale)     # True (CKKS only)
print(context.auto_mod_switch)  # True
```

| Feature | Purpose | Applies to |
| --- | --- | --- |
| `auto_relin` | Reduces ciphertext size after multiplication | BFV, CKKS |
| `auto_rescale` | Manages scaling factors after multiplication | CKKS only |
| `auto_mod_switch` | Switches to smaller modulus for efficiency | BFV, CKKS |

### Global Scale (CKKS Only)

The `global_scale` sets a default scale value for CKKS operations:

```
context.global_scale = 2 ** 20  # Common choice: 1048576
print(context.global_scale)      # 1048576.0
```

**Note**: If not set, attempting to access `global_scale` raises a `ValueError`.

**Sources**: [Tutorial 0 - Getting Started.ipynb

328-391](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L328-L391)

---

## Context State Management

The `TenSEALContext` can exist in two states: **private** (with secret key) or **public** (without secret key).

### Context Lifecycle

```
#mermaid-t52f1lgzok{font-family:ui-sans-serif,-apple-system,system-ui,Segoe UI,Helvetica;font-size:16px;fill:#333;}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#mermaid-t52f1lgzok .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#mermaid-t52f1lgzok .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#mermaid-t52f1lgzok .error-icon{fill:#dddddd;}#mermaid-t52f1lgzok .error-text{fill:#222222;stroke:#222222;}#mermaid-t52f1lgzok .edge-thickness-normal{stroke-width:1px;}#mermaid-t52f1lgzok .edge-thickness-thick{stroke-width:3.5px;}#mermaid-t52f1lgzok .edge-pattern-solid{stroke-dasharray:0;}#mermaid-t52f1lgzok .edge-thickness-invisible{stroke-width:0;fill:none;}#mermaid-t52f1lgzok .edge-pattern-dashed{stroke-dasharray:3;}#mermaid-t52f1lgzok .edge-pattern-dotted{stroke-dasharray:2;}#mermaid-t52f1lgzok .marker{fill:#999;stroke:#999;}#mermaid-t52f1lgzok .marker.cross{stroke:#999;}#mermaid-t52f1lgzok svg{font-family:ui-sans-serif,-apple-system,system-ui,Segoe UI,Helvetica;font-size:16px;}#mermaid-t52f1lgzok p{margin:0;}#mermaid-t52f1lgzok defs #statediagram-barbEnd{fill:#999;stroke:#999;}#mermaid-t52f1lgzok g.stateGroup text{fill:#dddddd;stroke:none;font-size:10px;}#mermaid-t52f1lgzok g.stateGroup text{fill:#333;stroke:none;font-size:10px;}#mermaid-t52f1lgzok g.stateGroup .state-title{font-weight:bolder;fill:#333;}#mermaid-t52f1lgzok g.stateGroup rect{fill:#ffffff;stroke:#dddddd;}#mermaid-t52f1lgzok g.stateGroup line{stroke:#999;stroke-width:1;}#mermaid-t52f1lgzok .transition{stroke:#999;stroke-width:1;fill:none;}#mermaid-t52f1lgzok .stateGroup .composit{fill:#f4f4f4;border-bottom:1px;}#mermaid-t52f1lgzok .stateGroup .alt-composit{fill:#e0e0e0;border-bottom:1px;}#mermaid-t52f1lgzok .state-note{stroke:#e6d280;fill:#fff5ad;}#mermaid-t52f1lgzok .state-note text{fill:#333;stroke:none;font-size:10px;}#mermaid-t52f1lgzok .stateLabel .box{stroke:none;stroke-width:0;fill:#ffffff;opacity:0.5;}#mermaid-t52f1lgzok .edgeLabel .label rect{fill:#ffffff;opacity:0.5;}#mermaid-t52f1lgzok .edgeLabel{background-color:#ffffff;text-align:center;}#mermaid-t52f1lgzok .edgeLabel p{background-color:#ffffff;}#mermaid-t52f1lgzok .edgeLabel rect{opacity:0.5;background-color:#ffffff;fill:#ffffff;}#mermaid-t52f1lgzok .edgeLabel .label text{fill:#333;}#mermaid-t52f1lgzok .label div .edgeLabel{color:#333;}#mermaid-t52f1lgzok .stateLabel text{fill:#333;font-size:10px;font-weight:bold;}#mermaid-t52f1lgzok .node circle.state-start{fill:#999;stroke:#999;}#mermaid-t52f1lgzok .node .fork-join{fill:#999;stroke:#999;}#mermaid-t52f1lgzok .node circle.state-end{fill:#dddddd;stroke:#f4f4f4;stroke-width:1.5;}#mermaid-t52f1lgzok .end-state-inner{fill:#f4f4f4;stroke-width:1.5;}#mermaid-t52f1lgzok .node rect{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-t52f1lgzok .node polygon{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-t52f1lgzok #statediagram-barbEnd{fill:#999;}#mermaid-t52f1lgzok .statediagram-cluster rect{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-t52f1lgzok .cluster-label,#mermaid-t52f1lgzok .nodeLabel{color:#333;}#mermaid-t52f1lgzok .statediagram-cluster rect.outer{rx:5px;ry:5px;}#mermaid-t52f1lgzok .statediagram-state .divider{stroke:#dddddd;}#mermaid-t52f1lgzok .statediagram-state .title-state{rx:5px;ry:5px;}#mermaid-t52f1lgzok .statediagram-cluster.statediagram-cluster .inner{fill:#f4f4f4;}#mermaid-t52f1lgzok .statediagram-cluster.statediagram-cluster-alt .inner{fill:#f8f8f8;}#mermaid-t52f1lgzok .statediagram-cluster .inner{rx:0;ry:0;}#mermaid-t52f1lgzok .statediagram-state rect.basic{rx:5px;ry:5px;}#mermaid-t52f1lgzok .statediagram-state rect.divider{stroke-dasharray:10,10;fill:#f8f8f8;}#mermaid-t52f1lgzok .note-edge{stroke-dasharray:5;}#mermaid-t52f1lgzok .statediagram-note rect{fill:#fff5ad;stroke:#e6d280;stroke-width:1px;rx:0;ry:0;}#mermaid-t52f1lgzok .statediagram-note rect{fill:#fff5ad;stroke:#e6d280;stroke-width:1px;rx:0;ry:0;}#mermaid-t52f1lgzok .statediagram-note text{fill:#333;}#mermaid-t52f1lgzok .statediagram-note .nodeLabel{color:#333;}#mermaid-t52f1lgzok .statediagram .edgeLabel{color:red;}#mermaid-t52f1lgzok #dependencyStart,#mermaid-t52f1lgzok #dependencyEnd{fill:#999;stroke:#999;stroke-width:1;}#mermaid-t52f1lgzok .statediagramTitleText{text-anchor:middle;font-size:18px;fill:#333;}#mermaid-t52f1lgzok :root{--mermaid-font-family:"trebuchet ms",verdana,arial,sans-serif;}ts.context() creates contextsk = context.secret_key()context.make_context_public()Private Contexthas secret_key()can decryptis_private() = Trueis_public() = FalsePublic Contextno secret keycannot decryptis_private() = Falseis_public() = TrueGetKeyUsed for client-serverscenarios where servershould not decrypt
```

### Making Context Public

```
# Create context (private by default)
public_context = ts.context(ts.SCHEME_TYPE.BFV, poly_modulus_degree=4096, plain_modulus=1032193)
print(public_context.is_private())  # True
print(public_context.is_public())   # False

# Extract secret key before dropping it
sk = public_context.secret_key()

# Drop the secret key
public_context.make_context_public()
print(public_context.is_private())  # False
print(public_context.is_public())   # True
```

### Use Cases

| Context State | Use Case | Can Encrypt | Can Decrypt | Can Evaluate |
| --- | --- | --- | --- | --- |
| Private | Local computation, testing | ✓ | ✓ | ✓ |
| Public | Server-side inference | ✓ | ✗ | ✓ |

**Important**: After calling `make_context_public()`, attempting to access the secret key raises an error. The client must retain the secret key separately to decrypt results.

For client-server deployment patterns, see [Client-Server Deployment](/pfsongzw/TenSEAL/6.2.3-client-server-deployment).

**Sources**: [Tutorial 0 - Getting Started.ipynb

93-130](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L93-L130)

---

## Summary

This guide covered:

1. **Context Creation**: Use `ts.context()` with scheme type and parameters
2. **Encryption**: Create encrypted vectors with `ts.bfv_vector(context, data)`
3. **Operations**: Perform `+`, `-`, `*` on encrypted data
4. **Performance**: Prefer c2p over c2c operations (12x faster)
5. **Automatic Features**: `auto_relin`, `auto_rescale`, `auto_mod_switch` enabled by default
6. **Context States**: Private (with secret key) vs Public (without secret key)

### Next Steps

* **For CKKS and real numbers**: See [CKKS Scheme](/pfsongzw/TenSEAL/3.3.2-ckks-scheme)
* **For parameter selection**: See [Understanding HE Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters)
* **For machine learning applications**: See [Machine Learning Applications](/pfsongzw/TenSEAL/6-machine-learning-applications)
* **For advanced operations**: See [Advanced Operations](/pfsongzw/TenSEAL/4.3-advanced-operations)

**Sources**: [Tutorial 0 - Getting Started.ipynb

1-440](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L1-L440)