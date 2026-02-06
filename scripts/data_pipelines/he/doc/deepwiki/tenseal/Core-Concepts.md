# Core Concepts

> **Relevant source files**
> * [Tutorial 0 - Getting Started.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb)
> * [Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb)

## Purpose and Scope

This page provides an overview of the fundamental concepts underlying TenSEAL's homomorphic encryption capabilities. It introduces the library's architecture, core components, and the basic workflow for performing computations on encrypted data.

For detailed information about specific topics, see:

* Homomorphic encryption theory and principles: [Homomorphic Encryption Fundamentals](/pfsongzw/TenSEAL/3.1-homomorphic-encryption-fundamentals)
* Configuration and key management: [TenSEAL Context](/pfsongzw/TenSEAL/3.2-tenseal-context)
* Comparison of encryption schemes: [Encryption Schemes](/pfsongzw/TenSEAL/3.3-encryption-schemes)
* Working with encrypted data structures: [Encrypted Vectors and Tensors](/pfsongzw/TenSEAL/4.1-encrypted-vectors-and-tensors)
* Practical parameter selection: [Understanding HE Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters)

---

## TenSEAL Architecture

TenSEAL is a Python library built on top of Microsoft SEAL, a C++ implementation of the BFV and CKKS homomorphic encryption schemes. The architecture consists of three main layers:

```mermaid
flowchart TD

subgraph Microsoft_SEAL_Backend ["Microsoft SEAL Backend"]
end

subgraph Core_C_Layer ["Core C++ Layer"]
end

subgraph Python_API_Layer ["Python API Layer"]
end

API["tenseal modulets.context()ts.bfv_vector()ts.ckks_vector()ts.ckks_tensor()"]
CTX["TenSEALContextParameter managementKey storage"]
VEC["Encrypted VectorsBFVVectorCKKSVector"]
TEN["Encrypted TensorsCKKSTensorPlainTensor"]
OPS["Operationsadd/sub/mulconv2d_im2colmm/matmul"]
SEAL["SEAL LibraryBFV ImplementationCKKS Implementation"]

    API --> CTX
    API --> VEC
    API --> TEN
    CTX --> SEAL
    VEC --> OPS
    TEN --> OPS
    OPS --> SEAL
```

**TenSEAL Architecture Layers**

The Python API layer provides user-facing functions for creating contexts and encrypted data structures. The core C++ layer implements efficient operations on encrypted data while maintaining Python bindings. The Microsoft SEAL backend provides the underlying cryptographic implementations of BFV and CKKS schemes.

**Sources:** [Tutorial 0 - Getting Started.ipynb

11](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L11-L11)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

29](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L29-L29)

---

## Core Components

TenSEAL's functionality is organized around three core components that work together to enable homomorphic encryption operations:

### TenSEALContext

The `TenSEALContext` is the central configuration object that holds encryption parameters, keys, and global settings. Created via `ts.context()`, it manages:

* **Encryption scheme selection** (`ts.SCHEME_TYPE.BFV` or `ts.SCHEME_TYPE.CKKS`)
* **Security parameters** (`poly_modulus_degree`, `plain_modulus`, `coeff_mod_bit_sizes`)
* **Cryptographic keys** (secret key, public key, relinearization keys, Galois keys)
* **Automatic optimization flags** (`auto_relin`, `auto_rescale`, `auto_mod_switch`)
* **Global scale factor** (`global_scale` for CKKS)

A context can be in a **private state** (holding the secret key for encryption and decryption) or a **public state** (without the secret key, suitable for server-side operations).

**Sources:** [Tutorial 0 - Getting Started.ipynb

57-92](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L57-L92)

 [Tutorial 0 - Getting Started.ipynb

332-391](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L332-L391)

### Encryption Schemes

TenSEAL supports two homomorphic encryption schemes:

| Scheme | Data Type | Precision | Use Cases |
| --- | --- | --- | --- |
| **BFV** | Integers | Exact | Database queries, integer computations |
| **CKKS** | Real/Complex numbers | Approximate | Machine learning, signal processing |

**BFV** operates on exact integer arithmetic with limited multiplicative depth. **CKKS** supports approximate arithmetic with SIMD batching capabilities, making it ideal for machine learning applications where approximation errors are acceptable.

**Sources:** [Tutorial 0 - Getting Started.ipynb

25-51](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L25-L51)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

44-56](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L44-L56)

### Encrypted Data Structures

TenSEAL provides three main encrypted data structures:

* **`BFVVector`**: 1D vectors of encrypted integers using the BFV scheme
* **`CKKSVector`**: 1D vectors of encrypted real numbers using CKKS, with specialized operations like `conv2d_im2col`
* **`CKKSTensor`**: N-dimensional tensors of encrypted real numbers with shape manipulation and broadcasting support

All structures support element-wise arithmetic operations (+, -, *, **) and can operate with both encrypted and plaintext operands.

**Sources:** [Tutorial 0 - Getting Started.ipynb

136-174](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L136-L174)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

265-301](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L265-L301)

---

## Homomorphic Encryption Workflow

The following diagram illustrates the complete workflow from plaintext data to encrypted computation and back:

```mermaid
flowchart TD

subgraph Computation_Side ["Computation Side"]
end

subgraph Client_Side ["Client Side"]
end

PLAIN["Plaintext Data[1, 2, 3, 4]"]
CTX_CREATE["ts.context()TenSEALContext"]
ENCODE["Encoding(automatic)"]
ENCRYPT["ts.bfv_vector()ts.ckks_vector()"]
ENCRYPTED["BFVVector orCKKSVector"]
DECRYPT["vector.decrypt()"]
RESULT["Plaintext Result"]
OPS["Encrypted Operationsadd/sub/mulconv2d_im2colmm/polyval"]
ENC_RESULT["Encrypted Result"]

    PLAIN --> ENCODE
    ENCODE --> ENCRYPT
    ENCRYPT --> ENCRYPTED
    ENCRYPTED --> OPS
    DECRYPT --> RESULT
```

**Homomorphic Encryption Data Flow**

1. **Context Creation**: Initialize `TenSEALContext` with scheme and parameters
2. **Encoding + Encryption**: Plaintext data is automatically encoded into polynomial form and encrypted
3. **Encrypted Computation**: Operations are performed on ciphertexts without decryption
4. **Decryption + Decoding**: Results are decrypted using the secret key and decoded back to plaintext

**Sources:** [Tutorial 0 - Getting Started.ipynb

25-51](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L25-L51)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

240-264](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L240-L264)

---

## Code Entity Mapping

The following diagram maps TenSEAL's conceptual components to specific code entities:

```mermaid
flowchart TD

subgraph Serialization ["Serialization"]
end

subgraph Automatic_Features ["Automatic Features"]
end

subgraph Advanced_Operations ["Advanced Operations"]
end

subgraph Arithmetic_Operations ["Arithmetic Operations"]
end

subgraph Encryption_Operations ["Encryption Operations"]
end

subgraph Context_Management ["Context Management"]
end

CONCEPT_SER["Persistence & Communication"]
CODE_SER["context.serialize()context.copy()vector.serialize()ts.context_from(bytes)ts.ckks_vector_from(ctx, bytes)"]
CONCEPT_AUTO["Optimization Features"]
CODE_AUTO["context.auto_relincontext.auto_rescalecontext.auto_mod_switchcontext.global_scale"]
CONCEPT_ADV["Tensor Operations"]
CODE_ADV["vector.conv2d_im2col(kernel, windows_nb)ts.im2col_encoding(ctx, data, h, w, stride)tensor.mm(matrix) or mm_tensor.matmul(matrix)CKKSVector.pack_vectors(vectors)"]
CONCEPT_OPS["Homomorphic Operations"]
CODE_OPS["vector.add(other) or +vector.sub(other) or -vector.mul(other) or *vector.square()vector.power(exp) or **vector.polyval(coeffs)vector.decrypt()"]
CONCEPT_ENC["Encryption Concept"]
CODE_ENC["ts.bfv_vector(context, plaintext)ts.ckks_vector(context, plaintext)ts.ckks_tensor(context, plaintext)ts.plain_tensor(data, shape)"]
CONCEPT_CTX["TenSEALContext Concept"]
CODE_CTX["ts.context(scheme, poly_modulus_degree, ...)context.is_private()context.is_public()context.make_context_public()context.secret_key()context.generate_galois_keys()"]
```

**Conceptual to Code Entity Mapping**

This diagram shows how TenSEAL's high-level concepts map to specific Python API functions and methods. Each box in the "Code" sections contains actual function names and method calls that can be searched in the codebase.

**Sources:** [Tutorial 0 - Getting Started.ipynb

78-83](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L78-L83)

 [Tutorial 0 - Getting Started.ipynb

170-173](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L170-L173)

 [Tutorial 0 - Getting Started.ipynb

352-356](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L352-L356)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

200-209](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L200-L209)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

555-558](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L555-L558)

---

## Parameter Configuration

TenSEAL requires configuration of several parameters that control security, performance, and computational capabilities:

```mermaid
flowchart TD

subgraph Optional_Keys ["Optional Keys"]
end

subgraph CKKS_Parameters ["CKKS Parameters"]
end

subgraph BFV_Parameters ["BFV Parameters"]
end

BFV_SCHEME["ts.SCHEME_TYPE.BFV"]
BFV_POLY["poly_modulus_degreee.g., 4096"]
BFV_PLAIN["plain_moduluse.g., 1032193"]
BFV_COEFF["coeff_mod_bit_sizes(optional)"]
CKKS_SCHEME["ts.SCHEME_TYPE.CKKS"]
CKKS_POLY["poly_modulus_degreee.g., 8192"]
CKKS_COEFF["coeff_mod_bit_sizese.g., [60, 40, 40, 60]"]
CKKS_SCALE["global_scalee.g., 220 or 240"]
RELIN["Relinearization Keys(auto-generated)"]
GALOIS["Galois Keysgenerate_galois_keys()"]
```

**Parameter Configuration by Scheme**

The choice of parameters directly impacts:

* **Security level**: Higher `poly_modulus_degree` and lower total coefficient modulus bits increase security
* **Multiplicative depth**: More primes in `coeff_mod_bit_sizes` support deeper computations
* **Precision**: Larger `global_scale` improves approximation accuracy in CKKS
* **Performance**: Larger parameters increase computation time and memory usage

**Sources:** [Tutorial 0 - Getting Started.ipynb

81](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L81-L81)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

61-93](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L61-L93)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

200-204](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L200-L204)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

536-541](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L536-L541)

---

## Ciphertext-to-Ciphertext vs Ciphertext-to-Plaintext Operations

TenSEAL supports two modes of operation that have different performance characteristics:

| Operation Type | Description | Performance | Use Case |
| --- | --- | --- | --- |
| **Ciphertext-to-Ciphertext (c2c)** | Both operands are encrypted | Slower (10-15x) | When both values must remain private |
| **Ciphertext-to-Plaintext (c2p)** | One operand is plaintext | Faster | When one value is public (e.g., model weights) |

```
# Example from Tutorial 0
encrypted_vector = ts.bfv_vector(context, [60, 66, 73, 81, 90])

# c2c operation (slower)
result_c2c = encrypted_vector * other_encrypted_vector

# c2p operation (faster)
result_c2p = encrypted_vector * [1, 2, 3, 4, 5]
```

**Important**: Never encrypt plaintext values unnecessarily. Use c2p operations whenever one operand does not require privacy protection (e.g., model parameters, public constants).

**Sources:** [Tutorial 0 - Getting Started.ipynb

293-325](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L293-L325)

---

## Automatic Optimization Features

TenSEAL includes three automatic optimization features enabled by default:

### Auto-Relinearization (auto_relin)

Automatically reduces ciphertext size back to 2 after multiplication operations. This prevents size growth that would slow down subsequent operations and increase noise.

### Auto-Rescaling (auto_rescale)

Automatically applies rescaling after CKKS multiplications to control approximation error growth. Without rescaling, errors would grow exponentially with each multiplication.

### Auto-Modulus-Switching (auto_mod_switch)

Automatically switches to an appropriate modulus level to maintain correct operation with ciphertexts at different levels.

These features can be disabled for advanced users who prefer manual control:

```
context.auto_relin = False
context.auto_rescale = False
context.auto_mod_switch = False
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

332-365](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L332-L365)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

122-142](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L122-L142)

---

## Context State Transitions

A `TenSEALContext` can exist in two states, enabling flexible deployment patterns:

```
#mermaid-s3u1ow5ssxg{font-family:ui-sans-serif,-apple-system,system-ui,Segoe UI,Helvetica;font-size:16px;fill:#333;}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#mermaid-s3u1ow5ssxg .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#mermaid-s3u1ow5ssxg .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#mermaid-s3u1ow5ssxg .error-icon{fill:#dddddd;}#mermaid-s3u1ow5ssxg .error-text{fill:#222222;stroke:#222222;}#mermaid-s3u1ow5ssxg .edge-thickness-normal{stroke-width:1px;}#mermaid-s3u1ow5ssxg .edge-thickness-thick{stroke-width:3.5px;}#mermaid-s3u1ow5ssxg .edge-pattern-solid{stroke-dasharray:0;}#mermaid-s3u1ow5ssxg .edge-thickness-invisible{stroke-width:0;fill:none;}#mermaid-s3u1ow5ssxg .edge-pattern-dashed{stroke-dasharray:3;}#mermaid-s3u1ow5ssxg .edge-pattern-dotted{stroke-dasharray:2;}#mermaid-s3u1ow5ssxg .marker{fill:#999;stroke:#999;}#mermaid-s3u1ow5ssxg .marker.cross{stroke:#999;}#mermaid-s3u1ow5ssxg svg{font-family:ui-sans-serif,-apple-system,system-ui,Segoe UI,Helvetica;font-size:16px;}#mermaid-s3u1ow5ssxg p{margin:0;}#mermaid-s3u1ow5ssxg defs #statediagram-barbEnd{fill:#999;stroke:#999;}#mermaid-s3u1ow5ssxg g.stateGroup text{fill:#dddddd;stroke:none;font-size:10px;}#mermaid-s3u1ow5ssxg g.stateGroup text{fill:#333;stroke:none;font-size:10px;}#mermaid-s3u1ow5ssxg g.stateGroup .state-title{font-weight:bolder;fill:#333;}#mermaid-s3u1ow5ssxg g.stateGroup rect{fill:#ffffff;stroke:#dddddd;}#mermaid-s3u1ow5ssxg g.stateGroup line{stroke:#999;stroke-width:1;}#mermaid-s3u1ow5ssxg .transition{stroke:#999;stroke-width:1;fill:none;}#mermaid-s3u1ow5ssxg .stateGroup .composit{fill:#f4f4f4;border-bottom:1px;}#mermaid-s3u1ow5ssxg .stateGroup .alt-composit{fill:#e0e0e0;border-bottom:1px;}#mermaid-s3u1ow5ssxg .state-note{stroke:#e6d280;fill:#fff5ad;}#mermaid-s3u1ow5ssxg .state-note text{fill:#333;stroke:none;font-size:10px;}#mermaid-s3u1ow5ssxg .stateLabel .box{stroke:none;stroke-width:0;fill:#ffffff;opacity:0.5;}#mermaid-s3u1ow5ssxg .edgeLabel .label rect{fill:#ffffff;opacity:0.5;}#mermaid-s3u1ow5ssxg .edgeLabel{background-color:#ffffff;text-align:center;}#mermaid-s3u1ow5ssxg .edgeLabel p{background-color:#ffffff;}#mermaid-s3u1ow5ssxg .edgeLabel rect{opacity:0.5;background-color:#ffffff;fill:#ffffff;}#mermaid-s3u1ow5ssxg .edgeLabel .label text{fill:#333;}#mermaid-s3u1ow5ssxg .label div .edgeLabel{color:#333;}#mermaid-s3u1ow5ssxg .stateLabel text{fill:#333;font-size:10px;font-weight:bold;}#mermaid-s3u1ow5ssxg .node circle.state-start{fill:#999;stroke:#999;}#mermaid-s3u1ow5ssxg .node .fork-join{fill:#999;stroke:#999;}#mermaid-s3u1ow5ssxg .node circle.state-end{fill:#dddddd;stroke:#f4f4f4;stroke-width:1.5;}#mermaid-s3u1ow5ssxg .end-state-inner{fill:#f4f4f4;stroke-width:1.5;}#mermaid-s3u1ow5ssxg .node rect{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-s3u1ow5ssxg .node polygon{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-s3u1ow5ssxg #statediagram-barbEnd{fill:#999;}#mermaid-s3u1ow5ssxg .statediagram-cluster rect{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-s3u1ow5ssxg .cluster-label,#mermaid-s3u1ow5ssxg .nodeLabel{color:#333;}#mermaid-s3u1ow5ssxg .statediagram-cluster rect.outer{rx:5px;ry:5px;}#mermaid-s3u1ow5ssxg .statediagram-state .divider{stroke:#dddddd;}#mermaid-s3u1ow5ssxg .statediagram-state .title-state{rx:5px;ry:5px;}#mermaid-s3u1ow5ssxg .statediagram-cluster.statediagram-cluster .inner{fill:#f4f4f4;}#mermaid-s3u1ow5ssxg .statediagram-cluster.statediagram-cluster-alt .inner{fill:#f8f8f8;}#mermaid-s3u1ow5ssxg .statediagram-cluster .inner{rx:0;ry:0;}#mermaid-s3u1ow5ssxg .statediagram-state rect.basic{rx:5px;ry:5px;}#mermaid-s3u1ow5ssxg .statediagram-state rect.divider{stroke-dasharray:10,10;fill:#f8f8f8;}#mermaid-s3u1ow5ssxg .note-edge{stroke-dasharray:5;}#mermaid-s3u1ow5ssxg .statediagram-note rect{fill:#fff5ad;stroke:#e6d280;stroke-width:1px;rx:0;ry:0;}#mermaid-s3u1ow5ssxg .statediagram-note rect{fill:#fff5ad;stroke:#e6d280;stroke-width:1px;rx:0;ry:0;}#mermaid-s3u1ow5ssxg .statediagram-note text{fill:#333;}#mermaid-s3u1ow5ssxg .statediagram-note .nodeLabel{color:#333;}#mermaid-s3u1ow5ssxg .statediagram .edgeLabel{color:red;}#mermaid-s3u1ow5ssxg #dependencyStart,#mermaid-s3u1ow5ssxg #dependencyEnd{fill:#999;stroke:#999;stroke-width:1;}#mermaid-s3u1ow5ssxg .statediagramTitleText{text-anchor:middle;font-size:18px;fill:#333;}#mermaid-s3u1ow5ssxg :root{--mermaid-font-family:"trebuchet ms",verdana,arial,sans-serif;}PrivatePublicencryption alloweddecryption allowedcomputation allowedencryption not alloweddecryption not allowedcomputation allowedts.context()make_context_public()HasSecretKeyCanEncryptCanDecryptCanComputeNoSecretKeyCannotEncryptCannotDecrypt
```

**Context State Diagram**

* **Private Context**: Created by default with `ts.context()`. Holds secret key and can perform encryption, decryption, and computation.
* **Public Context**: Created by calling `make_context_public()` or `context.copy()` followed by `make_context_public()`. Can only perform computation, suitable for server-side deployment.

The secret key can be extracted with `context.secret_key()` before making the context public, allowing the client to retain decryption capability while sharing a public context with a server.

**Sources:** [Tutorial 0 - Getting Started.ipynb

95-129](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L95-L129)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

689-694](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L689-L694)

---

## Summary

TenSEAL's core concepts revolve around:

1. **TenSEALContext** - Central configuration object managing parameters and keys
2. **Two Encryption Schemes** - BFV for exact integers, CKKS for approximate reals
3. **Encrypted Data Structures** - BFVVector, CKKSVector, CKKSTensor for different use cases
4. **Automatic Optimizations** - Built-in relinearization, rescaling, and modulus switching
5. **Flexible Deployment** - Support for client-server architectures via public contexts

These concepts combine to enable privacy-preserving computation on encrypted data with minimal cryptographic expertise required from the user.

For deeper exploration of these topics, see the child pages: [Homomorphic Encryption Fundamentals](/pfsongzw/TenSEAL/3.1-homomorphic-encryption-fundamentals), [TenSEAL Context](/pfsongzw/TenSEAL/3.2-tenseal-context), and [Encryption Schemes](/pfsongzw/TenSEAL/3.3-encryption-schemes).

**Sources:** [Tutorial 0 - Getting Started.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb)

 [Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb)