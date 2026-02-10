# Encrypted Vectors and Tensors

> **Relevant source files**
> * [Tutorial 0 - Getting Started.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb)
> * [Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb)

## Purpose and Scope

This page documents the core encrypted data structures in TenSEAL: `BFVVector`, `CKKSVector`, `CKKSTensor`, and `PlainTensor`. It covers their creation, properties, serialization capabilities, and selection criteria. For information about the encryption schemes themselves (BFV and CKKS), see [BFV Scheme](/pfsongzw/TenSEAL/3.3.1-bfv-scheme) and [CKKS Scheme](/pfsongzw/TenSEAL/3.3.2-ckks-scheme). For details on operations performed on these structures, see [Basic Operations](/pfsongzw/TenSEAL/4.2-basic-operations) and [Advanced Operations](/pfsongzw/TenSEAL/4.3-advanced-operations).

**Sources**: [Tutorial 0 - Getting Started.ipynb

1-50](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L1-L50)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

1-42](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L1-L42)

---

## Data Structure Hierarchy

TenSEAL provides four primary data structures for working with encrypted and plain data. The hierarchy reflects both the underlying encryption scheme and the dimensionality requirements of the application.

```mermaid
flowchart TD

subgraph CKKS_Scheme__Approximate_Real_Encryption ["CKKS Scheme - Approximate Real Encryption"]
end

subgraph BFV_Scheme__Integer_Encryption ["BFV Scheme - Integer Encryption"]
end

subgraph Plain_Data_Layer ["Plain Data Layer"]
end

PT["PlainTensorIntermediate representation"]
BFV["BFVVector1D integer arrays"]
CV["CKKSVector1D float arraysSmaller memory footprint"]
CT["CKKSTensorN-dimensional float arraysSupports reshaping, broadcasting"]

    PT --> BFV
    PT --> CV
    PT --> CT
    BFV --> PT
    CV --> PT
    CT --> PT
```

**Diagram: TenSEAL Data Structure Hierarchy**

**Sources**: [Tutorial 2 - Working with Approximate Numbers.ipynb

214-282](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L214-L282)

---

## PlainTensor

`PlainTensor` is a translation layer that bridges common tensor representations (Python lists, NumPy arrays) to TenSEAL's encrypted forms. It is the intermediate representation used internally during encryption and returned after decryption.

### Creation

The `ts.plain_tensor()` function accepts data as a flat list with an explicit shape or as a NumPy array:

```
# From flat list with explicit shape
plain1 = ts.plain_tensor([1,2,3,4], [2,2])

# From NumPy array (shape inferred)
plain2 = ts.plain_tensor(np.array([5,6,7,8]).reshape(2,2))
```

**Sources**: [Tutorial 2 - Working with Approximate Numbers.ipynb

225-237](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L225-L237)

### Properties and Methods

| Property/Method | Description | Return Type |
| --- | --- | --- |
| `.shape` | Dimensions of the tensor | tuple |
| `.tolist()` | Convert to nested Python list | list |

**Sources**: [Tutorial 2 - Working with Approximate Numbers.ipynb

228-233](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L228-L233)

### Usage Pattern

`PlainTensor` is typically used implicitly—the encrypted tensor constructors accept raw data and handle the conversion automatically. Explicit `PlainTensor` creation is optional:

```
# Explicit PlainTensor (optional)
plain = ts.plain_tensor([1,2,3,4], [2,2])
encrypted = ts.ckks_tensor(context, plain)

# Direct encryption (PlainTensor created internally)
encrypted = ts.ckks_tensor(context, [1,2,3,4])
```

**Sources**: [Tutorial 2 - Working with Approximate Numbers.ipynb

214-237](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L214-L237)

---

## BFVVector

`BFVVector` provides encrypted integer vectors using the BFV homomorphic encryption scheme. It supports exact integer arithmetic with limited multiplicative depth.

### Creation

The `ts.bfv_vector()` function requires a `TenSEALContext` configured with `ts.SCHEME_TYPE.BFV` and a plaintext vector:

```
context = ts.context(ts.SCHEME_TYPE.BFV, poly_modulus_degree=4096, plain_modulus=1032193)
plain_vector = [60, 66, 73, 81, 90]
encrypted_vector = ts.bfv_vector(context, plain_vector)
```

**Sources**: [Tutorial 0 - Getting Started.ipynb

78-174](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L78-L174)

### Properties and Methods

| Property/Method | Description | Return Type |
| --- | --- | --- |
| `.size()` | Number of elements in the vector | int |
| `.decrypt()` | Decrypt to plaintext list (requires secret key in context) | list |
| `.serialize()` | Serialize to bytes for transmission | bytes |

**Sources**: [Tutorial 0 - Getting Started.ipynb

169-199](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L169-L199)

### Supported Operations

`BFVVector` supports element-wise addition, subtraction, and multiplication with both encrypted vectors (c2c) and plaintext vectors (c2p):

```
add_result = encrypted_vector + [1, 2, 3, 4, 5]  # c2p addition
sub_result = encrypted_vector - [1, 2, 3, 4, 5]  # c2p subtraction
mul_result = encrypted_vector * [1, 2, 3, 4, 5]  # c2p multiplication
encrypted_mul = add_result * sub_result           # c2c multiplication
```

**Sources**: [Tutorial 0 - Getting Started.ipynb

185-290](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L185-L290)

### Performance Considerations

Ciphertext-to-plaintext (c2p) operations are significantly faster than ciphertext-to-ciphertext (c2c) operations. The tutorial demonstrates c2c multiplication taking approximately 18.7ms versus c2p multiplication taking 1.5ms—over 12x faster.

**Sources**: [Tutorial 0 - Getting Started.ipynb

296-325](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L296-L325)

---

## CKKSVector

`CKKSVector` provides encrypted 1D float arrays using the CKKS scheme. It has a smaller memory footprint than `CKKSTensor` but is less flexible for tensor operations.

### Creation

The `ts.ckks_vector()` function requires a `TenSEALContext` configured with `ts.SCHEME_TYPE.CKKS`:

```
context = ts.context(ts.SCHEME_TYPE.CKKS, 8192, coeff_mod_bit_sizes=[60, 40, 40, 60])
context.global_scale = pow(2, 40)
data = [1.0, 2.0, 3.0, 4.0]
encrypted_vector = ts.ckks_vector(context, data)
```

**Sources**: [Tutorial 2 - Working with Approximate Numbers.ipynb

196-210](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L196-L210)

### Properties and Methods

| Property/Method | Description | Return Type |
| --- | --- | --- |
| `.size()` | Number of elements | int |
| `.decrypt()` | Decrypt to `PlainTensor` | PlainTensor |
| `.serialize()` | Serialize to bytes | bytes |
| `.square_()` | In-place squaring | None |
| `.mm_()` | In-place matrix multiplication | None |

**Sources**: [Tutorial 2 - Working with Approximate Numbers.ipynb

593-609](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L593-L609)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

683-695](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L683-L695)

### Special Operations

`CKKSVector` includes specialized operations not available in `CKKSTensor`:

* **`conv2d_im2col(kernel, windows_nb)`**: Performs 2D convolution using the im2col technique
* **`CKKSVector.pack_vectors(channels)`**: Packs multiple vectors into a single vector for efficient processing

**Sources**: [Tutorial 2 - Working with Approximate Numbers.ipynb

593-609](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L593-L609)

### Usage Context

`CKKSVector` is primarily used for neural network inference where memory efficiency and specific operations like `conv2d_im2col` are critical. The CNN inference example uses `CKKSVector` exclusively:

```
# Convolution layer
for kernel, bias in zip(self.conv1_weight, self.conv1_bias):
    y = enc_x.conv2d_im2col(kernel, self.windows_nb) + bias
    channels.append(y)
out = ts.CKKSVector.pack_vectors(channels)
```

**Sources**: [Tutorial 2 - Working with Approximate Numbers.ipynb

593-609](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L593-L609)

---

## CKKSTensor

`CKKSTensor` provides encrypted N-dimensional float arrays using the CKKS scheme. It supports full tensorial operations including reshaping, broadcasting, and matrix operations.

### Creation

The `ts.ckks_tensor()` function accepts `PlainTensor`, NumPy arrays, or nested lists:

```
context = ts.context(ts.SCHEME_TYPE.CKKS, 8192, coeff_mod_bit_sizes=[60, 40, 40, 60])
context.global_scale = pow(2, 40)

# From PlainTensor
plain = ts.plain_tensor([1,2,3,4], [2,2])
encrypted = ts.ckks_tensor(context, plain)

# From NumPy array
encrypted = ts.ckks_tensor(context, np.array([5,6,7,8]).reshape([2,2]))

# From nested list
encrypted = ts.ckks_tensor(context, [[1,2],[3,4]])
```

**Sources**: [Tutorial 2 - Working with Approximate Numbers.ipynb

286-300](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L286-L300)

### Properties and Methods

| Property/Method | Description | Return Type |
| --- | --- | --- |
| `.shape` | Dimensions of the tensor | tuple |
| `.decrypt()` | Decrypt to `PlainTensor` | PlainTensor |
| `.serialize()` | Serialize to bytes | bytes |
| `.polyval(coefficients)` | Evaluate polynomial | CKKSTensor |

**Sources**: [Tutorial 2 - Working with Approximate Numbers.ipynb

289-297](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L289-L297)

### Supported Operations

`CKKSTensor` supports a rich set of operations:

| Operation | Description | Example |
| --- | --- | --- |
| Negation | Element-wise negation | `-tensor` |
| Addition | Element-wise addition (c2c or c2p) | `tensor1 + tensor2` |
| Subtraction | Element-wise subtraction (c2c or c2p) | `tensor1 - tensor2` |
| Multiplication | Element-wise multiplication (c2c or c2p) | `tensor1 * tensor2` |
| Power | Element-wise exponentiation | `tensor ** 3` |
| Polynomial | Polynomial evaluation | `tensor.polyval([1,0,1,1])` |
| Square | Element-wise squaring | `tensor.square()` |

**Sources**: [Tutorial 2 - Working with Approximate Numbers.ipynb

305-497](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L305-L497)

### Example: Polynomial Evaluation

The following example demonstrates polynomial evaluation for sigmoid approximation:

```
# Sigmoid approximation: σ(x) = 0.5 + 0.197x - 0.004x³
result = encrypted_tensor.polyval([0.5, 0.197, 0, -0.004])
```

**Sources**: [Tutorial 2 - Working with Approximate Numbers.ipynb

476-497](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L476-L497)

---

## Comparison and Selection Guide

The following table summarizes the characteristics of each encrypted data structure to guide selection:

| Feature | BFVVector | CKKSVector | CKKSTensor |
| --- | --- | --- | --- |
| **Scheme** | BFV | CKKS | CKKS |
| **Data Type** | Exact integers | Approximate floats | Approximate floats |
| **Dimensionality** | 1D only | 1D only | N-dimensional |
| **Memory Footprint** | Moderate | Small | Large |
| **Reshaping** | Not supported | Not supported | Supported |
| **Broadcasting** | Not supported | Not supported | Supported |
| **conv2d_im2col** | No | Yes | No |
| **pack_vectors** | No | Yes | No |
| **Primary Use Case** | Integer computations | CNN inference | General ML operations |

**Sources**: [Tutorial 0 - Getting Started.ipynb

169-174](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L169-L174)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

268-333](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L268-L333)

### Selection Guidelines

```mermaid
flowchart TD

Start["Data Type?"]
BFV["Use BFVVector"]
Dim["Dimensionality?"]
UseCase["Primary Use Case?"]
CT["Use CKKSTensor"]
CV["Use CKKSVector"]
Either["Either CKKSVectoror CKKSTensor(CKKSVector formemory efficiency)"]

    Start --> BFV
    Start --> Dim
    Dim --> UseCase
    Dim --> CT
    UseCase --> CV
    UseCase --> Either
```

**Diagram: Encrypted Data Structure Selection Decision Tree**

**Sources**: [Tutorial 0 - Getting Started.ipynb

169-174](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L169-L174)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

268-282](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L268-L282)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

593-609](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L593-L609)

---

## Serialization and Deserialization

All encrypted data structures support serialization for transmission between client and server in privacy-preserving architectures.

### Serialization Workflow

```mermaid
sequenceDiagram
  participant Client
  participant EncVector
  participant Network
  participant Server

  Note over Client,EncVector: Client Side - Encryption
  Client->EncVector: Create context
  EncVector->Network: Create encrypted data
  Network->Server: serialize()
  Server->Network: bytes object
  Note over Network,Server: Network Transmission
  Network->Client: Serialized bytes
  Note over Server: Server Side - Processing
  Note over Client: Client Side - Decryption
```

**Diagram: Serialization Workflow for Client-Server Architecture**

**Sources**: [Tutorial 2 - Working with Approximate Numbers.ipynb

689-726](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L689-L726)

### Serialization Methods

| Class | Serialization Method | Deserialization Function |
| --- | --- | --- |
| `BFVVector` | `.serialize()` → bytes | `ts.bfv_vector_from(context, bytes)` |
| `CKKSVector` | `.serialize()` → bytes | `ts.ckks_vector_from(context, bytes)` |
| `CKKSTensor` | `.serialize()` → bytes | `ts.ckks_tensor_from(context, bytes)` |

**Sources**: [Tutorial 2 - Working with Approximate Numbers.ipynb

612-623](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L612-L623)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

694-695](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L694-L695)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

746](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L746-L746)

### Example: Client-Server Pattern

The CNN inference demo demonstrates the complete serialization pattern:

```
# Client: Encrypt and serialize
encrypted_image = prepare_input(context, image)
server_context = context.copy()
server_context.make_context_public()
client_query = {
    "data": encrypted_image.serialize(),
    "context": server_context.serialize(),
}

# Server: Deserialize and process
encrypted_query = ts.ckks_vector_from(
    ts.context_from(client_query["context"]), 
    client_query["data"]
)
encrypted_result = model(encrypted_query).serialize()

# Client: Deserialize and decrypt
result = ts.ckks_vector_from(context, encrypted_result).decrypt()
```

**Sources**: [Tutorial 2 - Working with Approximate Numbers.ipynb

673-753](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L673-L753)

---

## Creation Patterns

The following diagram maps the Python API calls to the internal C++ types:

```mermaid
flowchart TD

subgraph Context_Requirement ["Context Requirement"]
end

subgraph C_Backend__tenseal_cpp ["C++ Backend (_tenseal_cpp)"]
end

subgraph Python_API_Layer ["Python API Layer"]
end

P1["ts.bfv_vector(ctx, data)"]
P2["ts.ckks_vector(ctx, data)"]
P3["ts.ckks_tensor(ctx, data)"]
P4["ts.plain_tensor(data, shape)"]
C1["_tenseal_cpp.BFVVector"]
C2["_tenseal_cpp.CKKSVector"]
C3["_tenseal_cpp.CKKSTensor"]
C4["_tenseal_cpp.PlainTensor"]
CTX["_tenseal_cpp.TenSEALContextwith appropriate SCHEME_TYPE"]

    P1 --> C1
    P2 --> C2
    P3 --> C3
    P4 --> C4
    CTX --> C1
    CTX --> C2
    CTX --> C3
```

**Diagram: Python API to C++ Backend Mapping**

**Sources**: [Tutorial 0 - Getting Started.ipynb

64-83](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L64-L83)

 [Tutorial 0 - Getting Started.ipynb

148-174](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L148-L174)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

225-300](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L225-L300)

---

## Memory and Size Characteristics

Understanding the memory characteristics helps with parameter selection and deployment planning:

| Aspect | BFVVector | CKKSVector | CKKSTensor |
| --- | --- | --- | --- |
| **Per-element overhead** | Moderate | Low | High (stores shape metadata) |
| **Serialized size** | ~476KB (MNIST image) | ~476KB (MNIST image) | Higher (includes shape info) |
| **Best for** | Small integer datasets | Large 1D float arrays | Multi-dimensional operations |

The CNN inference example demonstrates typical sizes:

* Context serialization: 78B to 87MB (depending on galois keys)
* Encrypted input image: ~476KB
* Encrypted output: ~70KB

**Sources**: [Tutorial 2 - Working with Approximate Numbers.ipynb

673-753](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L673-L753)

---

## Key Takeaways

1. **PlainTensor** is the intermediate representation—usually handled implicitly by constructors
2. **BFVVector** for exact integer arithmetic with limited depth
3. **CKKSVector** for memory-efficient 1D float operations, especially CNN inference with `conv2d_im2col`
4. **CKKSTensor** for general N-dimensional float operations with full tensor flexibility
5. All structures support serialization for client-server architectures
6. Choose based on data type (integer vs float), dimensionality needs, and memory constraints
7. C2P operations are significantly faster than C2C operations—avoid unnecessary encryption

**Sources**: [Tutorial 0 - Getting Started.ipynb

1-441](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L1-L441)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

1-814](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L1-L814)