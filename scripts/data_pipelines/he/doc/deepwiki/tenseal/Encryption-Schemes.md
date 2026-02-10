# Encryption Schemes

> **Relevant source files**
> * [Tutorial 0 - Getting Started.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb)
> * [Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb)
> * [Tutorial 3 - Benchmarks.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb)

## Purpose and Scope

This page provides an overview of the two homomorphic encryption schemes supported by TenSEAL: **BFV** (Brakerski-Fan-Vercauteren) and **CKKS** (Cheon-Kim-Kim-Song). It compares their fundamental characteristics, data type support, operations, and selection criteria to help users choose the appropriate scheme for their application.

For detailed implementation information about each scheme, see:

* [BFV Scheme](/pfsongzw/TenSEAL/3.3.1-bfv-scheme) - Exact integer arithmetic operations
* [CKKS Scheme](/pfsongzw/TenSEAL/3.3.2-ckks-scheme) - Approximate real/complex number arithmetic

For information about configuring encryption scheme parameters, see [Understanding HE Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters).

---

## Scheme Overview

TenSEAL provides access to two fundamentally different homomorphic encryption schemes, each optimized for different computational requirements:

```mermaid
flowchart TD

subgraph CKKS_Scheme ["CKKS Scheme"]
end

subgraph BFV_Scheme ["BFV Scheme"]
end

BFV_INPUT["Integer DataExact Values"]
BFV_ENCODE["Encode to PolynomialExact Representation"]
BFV_ENCRYPT["Encrypt with BFV"]
BFV_OPS["Element-wise Operations+, -, *"]
BFV_DECRYPT["Decrypt"]
BFV_OUTPUT["Exact Integer Results"]
CKKS_INPUT["Real/Complex DataApproximate Values"]
CKKS_ENCODE["Encode with ScalingFixed-point Representation"]
CKKS_ENCRYPT["Encrypt with CKKS"]
CKKS_OPS["Rich Operations+, -, *, polyval, matmul, conv2d"]
CKKS_RESCALE["Auto RescaleNoise Management"]
CKKS_DECRYPT["Decrypt"]
CKKS_OUTPUT["Approximate Real Results"]
DECISION["ApplicationRequirements"]
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

25-51](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L25-L51)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

24-56](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L24-L56)

---

## Fundamental Differences

### BFV (Brakerski-Fan-Vercauteren)

BFV is designed for **exact integer arithmetic** over encrypted data. It maintains exact values throughout computation with no approximation error.

**Key Characteristics:**

* **Data Type:** Integers only
* **Precision:** Exact (no approximation error)
* **Modulus:** Uses `plain_modulus` to define the integer range
* **Use Cases:** Database queries, exact counting, voting systems
* **Depth Limitation:** Limited multiplicative depth before noise overwhelms ciphertext

**Sources:** [Tutorial 0 - Getting Started.ipynb

48-51](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L48-L51)

 [Tutorial 3 - Benchmarks.ipynb

510-538](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L510-L538)

### CKKS (Cheon-Kim-Kim-Song)

CKKS is designed for **approximate arithmetic** over real and complex numbers. It uses a fixed-point representation with controlled approximation error.

**Key Characteristics:**

* **Data Type:** Real and complex numbers
* **Precision:** Approximate (controlled by `global_scale`)
* **Scaling Factor:** Uses power-of-2 scaling for fixed-point representation
* **Use Cases:** Machine learning, signal processing, statistical analysis
* **Depth Support:** Better support for deeper computations via rescaling
* **SIMD Batching:** Can encrypt multiple values in a single ciphertext

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

46-56](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L46-L56)

 [Tutorial 3 - Benchmarks.ipynb

36-66](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L36-L66)

---

## Comparison Table

| Feature | BFV | CKKS |
| --- | --- | --- |
| **Scheme Type Constant** | `ts.SCHEME_TYPE.BFV` | `ts.SCHEME_TYPE.CKKS` |
| **Data Types** | Integers | Real, Complex Numbers |
| **Precision** | Exact | Approximate (configurable) |
| **Vector Types** | `BFVVector` | `CKKSVector`, `CKKSTensor` |
| **Key Parameter** | `plain_modulus` | `global_scale` |
| **Basic Operations** | `+`, `-`, `*` | `+`, `-`, `*`, `**` |
| **Advanced Operations** | Element-wise only | `polyval`, `matmul`, `mm`, `conv2d_im2col` |
| **Multiplicative Depth** | Limited | Better (with rescaling) |
| **SIMD Batching** | Limited | Yes (N/2 slots for poly_mod N) |
| **Auto Rescaling** | Not applicable | Supported (`auto_rescale`) |
| **Typical Applications** | Exact computations, databases | ML inference, neural networks |

**Sources:** [Tutorial 0 - Getting Started.ipynb

170-174](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L170-L174)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

275-332](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L275-L332)

---

## Code Entity Mapping

```mermaid
flowchart TD

subgraph CKKS_Implementation ["CKKS Implementation"]
end

subgraph BFV_Implementation ["BFV Implementation"]
end

subgraph TenSEAL_API_Layer ["TenSEAL API Layer"]
end

TS_CONTEXT["ts.context()"]
TS_SCHEME_BFV["ts.SCHEME_TYPE.BFV"]
TS_SCHEME_CKKS["ts.SCHEME_TYPE.CKKS"]
BFV_VECTOR["ts.bfv_vector()"]
BFV_CONTEXT["BFVContext"]
BFV_PARAMS["plain_moduluscoeff_mod_bit_sizes"]
BFV_DATA["BFVVector"]
CKKS_VECTOR["ts.ckks_vector()"]
CKKS_TENSOR["ts.ckks_tensor()"]
CKKS_CONTEXT["CKKSContext"]
CKKS_PARAMS["global_scalecoeff_mod_bit_sizes"]
CKKS_VEC_DATA["CKKSVector"]
CKKS_TEN_DATA["CKKSTensor"]
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

78-83](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L78-L83)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

198-207](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L198-L207)

---

## Creating Contexts

### BFV Context Creation

To create a BFV context, specify `ts.SCHEME_TYPE.BFV` and provide a `plain_modulus`:

```
context = ts.context(
    ts.SCHEME_TYPE.BFV, 
    poly_modulus_degree=4096, 
    plain_modulus=1032193
)
```

**Required Parameters:**

* `poly_modulus_degree`: Power of 2 (e.g., 2048, 4096, 8192)
* `plain_modulus`: Prime number defining integer range
* `coeff_mod_bit_sizes`: List of bit sizes for coefficient modulus primes (optional)

**Sources:** [Tutorial 0 - Getting Started.ipynb

78-83](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L78-L83)

 [Tutorial 3 - Benchmarks.ipynb

510-516](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L510-L516)

### CKKS Context Creation

To create a CKKS context, specify `ts.SCHEME_TYPE.CKKS` and configure the `global_scale`:

```
context = ts.context(
    ts.SCHEME_TYPE.CKKS,
    poly_modulus_degree=8192,
    coeff_mod_bit_sizes=[60, 40, 40, 60]
)
context.global_scale = 2 ** 40
```

**Required Parameters:**

* `poly_modulus_degree`: Power of 2 (e.g., 4096, 8192, 16384)
* `coeff_mod_bit_sizes`: List of bit sizes for coefficient modulus primes
* `global_scale`: Scaling factor (typically power of 2, e.g., 2^20, 2^40)

**Optional Operations:**

* `context.generate_galois_keys()`: Required for rotations and convolutions
* `context.generate_relin_keys()`: Automatically generated; required for multiplication

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

198-207](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L198-L207)

 [Tutorial 3 - Benchmarks.ipynb

468-476](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L468-L476)

---

## Encryption Type Configuration

Both schemes support two encryption modes:

```mermaid
flowchart TD

subgraph Asymmetric_Encryption ["Asymmetric Encryption"]
end

subgraph Symmetric_Encryption ["Symmetric Encryption"]
end

CONTEXT["TenSEALContext"]
SYM["ts.ENCRYPTION_TYPE.SYMMETRIC"]
SYM_SIZE["Smaller ContextSecret Key Only"]
SYM_USE["Single-party Use"]
ASYM["ts.ENCRYPTION_TYPE.ASYMMETRIC"]
ASYM_SIZE["Larger ContextPublic + Secret Keys"]
ASYM_USE["Client-Server Use"]

    CONTEXT --> SYM
    CONTEXT --> ASYM
    SYM --> SYM
    ASYM --> ASYM
```

**Symmetric Encryption:**

* Smaller context serialization size
* Only secret key holder can encrypt
* Suitable for single-party computation

**Asymmetric Encryption:**

* Larger context serialization size (includes public key)
* Anyone with public key can encrypt
* Required for client-server architectures

**Sources:** [Tutorial 3 - Benchmarks.ipynb

451-476](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L451-L476)

---

## Serialization Size Comparison

The choice of scheme and parameters significantly impacts serialization size:

| Configuration | Scheme | Context Size (no keys) | Context Size (all keys) | Ciphertext Size (1000 values) |
| --- | --- | --- | --- | --- |
| Minimal | CKKS, poly=2048, coeff=[16,16] | 79 B | 417 KB | 8.86 KB |
| Standard | CKKS, poly=4096, coeff=[40,20,40] | 92 B | 5.48 MB | 78.97 KB |
| Deep ML | CKKS, poly=8192, coeff=[40,21x6,40] | 112 B | 86.87 MB | 427.15 KB |
| BFV Standard | BFV, poly=4096, coeff=[40,20,40] | 91 B | 5.48 MB | 79.04 KB |

**Key Observations:**

* Context size dominated by Galois keys when included
* Larger `poly_modulus_degree` increases all sizes
* More coefficient modulus primes increase context and ciphertext size
* BFV and CKKS have similar serialization overhead for equivalent parameters

**Sources:** [Tutorial 3 - Benchmarks.ipynb

141-542](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L141-L542)

 [Tutorial 3 - Benchmarks.ipynb

574-703](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L574-L703)

---

## Selection Criteria

### Choose BFV When:

1. **Exact results are required** (voting, counting, database operations)
2. **Working with integer data** (no real numbers needed)
3. **Simple arithmetic operations** (addition, subtraction, multiplication)
4. **Low multiplicative depth** (few consecutive multiplications)

```
# Example: Exact integer computation
context = ts.context(ts.SCHEME_TYPE.BFV, poly_modulus_degree=4096, plain_modulus=1032193)
encrypted_vector = ts.bfv_vector(context, [60, 66, 73, 81, 90])
result = encrypted_vector * [1, 2, 3, 4, 5]  # Exact multiplication
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

170-236](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L170-L236)

### Choose CKKS When:

1. **Machine learning applications** (neural networks, logistic regression)
2. **Real or complex numbers** (floating-point data)
3. **Approximate results acceptable** (with controlled precision)
4. **Advanced operations needed** (polynomial evaluation, matrix multiplication, convolution)
5. **Higher multiplicative depth** (multiple layers, complex functions)
6. **SIMD batching beneficial** (parallel computation on vectors)

```
# Example: Machine learning inference
context = ts.context(ts.SCHEME_TYPE.CKKS, poly_modulus_degree=8192, 
                     coeff_mod_bit_sizes=[60, 40, 40, 60])
context.global_scale = 2 ** 40
context.generate_galois_keys()  # For advanced operations

encrypted_input = ts.ckks_vector(context, [0.5, 0.197, 0, -0.004])
result = encrypted_input.polyval([0.5, 0.197, 0, -0.004])  # Polynomial evaluation
```

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

486-497](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L486-L497)

---

## Parameter Configuration Impact

Both schemes share common parameters that affect security, performance, and capability:

```mermaid
flowchart TD

subgraph Precision_Impact_CKKS ["Precision Impact (CKKS)"]
end

subgraph Performance_Impact ["Performance Impact"]
end

subgraph Computation_Impact ["Computation Impact"]
end

subgraph Security_Impact ["Security Impact"]
end

subgraph Parameter_Configuration ["Parameter Configuration"]
end

POLY["poly_modulus_degree"]
COEFF["coeff_mod_bit_sizes"]
SPECIAL_BFV["plain_modulus(BFV only)"]
SPECIAL_CKKS["global_scale(CKKS only)"]
SEC_POS["↑ poly_modulus_degree↓ total coeff bits"]
SEC_RES["Better Security"]
COMP_POS["↑ number of primes↑ prime sizes"]
COMP_RES["↑ Multiplicative Depth"]
PERF_POS["↑ poly_modulus_degree↑ number of primes"]
PERF_RES["↑ Computation Time↑ Memory Usage↑ Serialization Size"]
PREC_POS["↑ global_scale↑ prime sizes"]
PREC_RES["Better Approximation"]
```

**Common Trade-offs:**

* **Security vs Performance:** Larger `poly_modulus_degree` improves security but slows computation
* **Depth vs Size:** More coefficient modulus primes enable deeper computation but increase serialization size
* **Precision vs Performance (CKKS):** Higher `global_scale` improves accuracy but may require larger parameters

**Sources:** [Tutorial 3 - Benchmarks.ipynb

35-66](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L35-L66)

---

## Next Steps

For detailed information about each scheme:

* **BFV Implementation:** See [BFV Scheme](/pfsongzw/TenSEAL/3.3.1-bfv-scheme) for parameters, operations, and limitations
* **CKKS Implementation:** See [CKKS Scheme](/pfsongzw/TenSEAL/3.3.2-ckks-scheme) for encoding, SIMD batching, and rescaling
* **Parameter Selection:** See [Understanding HE Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters) for guidance on choosing values
* **Performance Analysis:** See [Benchmarking and Analysis](/pfsongzw/TenSEAL/5.2-benchmarking-and-analysis) for systematic parameter testing

**Sources:** Table of contents provided in task description