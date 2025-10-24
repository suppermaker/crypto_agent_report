# CKKS Scheme

> **Relevant source files**
> * [algorithms/ckks/__init__.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/__init__.py)
> * [algorithms/ckks/precision_example.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py)
> * [algorithms/ckks/scheme.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py)

## Purpose and Scope

The CKKS (Cheon-Kim-Kim-Song) Scheme is a homomorphic encryption implementation that supports **approximate arithmetic on real and complex numbers**. Unlike BFV which performs exact integer arithmetic ([see BFV Scheme](/pfsongzw/HE/2-bfv-scheme)), CKKS is designed for applications requiring floating-point computations with controlled precision, such as machine learning inference, statistical analysis, and signal processing on encrypted data.

This page provides an architectural overview of the CKKS implementation, including its core components, encoding mechanisms, and dual-precision design. For detailed information on specific aspects:

* Core implementation details (encoding/decoding, encryption/decryption, homomorphic operations) - see [CKKS Core Implementation](/pfsongzw/HE/3.1-ckks-core-implementation)
* Usage patterns and examples - see [CKKS Usage and Examples](/pfsongzw/HE/3.2-ckks-usage-and-examples)
* Arithmetic layer details - see [CKKS Arithmetic Layer](/pfsongzw/HE/3.3-ckks-arithmetic-layer)
* Distribution sampling - see [CKKS Distribution Sampling](/pfsongzw/HE/3.4-ckks-distribution-sampling)

The CKKS implementation is located in `algorithms/ckks/` and is independent from other encryption schemes in the library.

**Sources:** [algorithms/ckks/scheme.py L1-L402](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L1-L402)

 [algorithms/ckks/precision_example.py L1-L124](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L1-L124)

## System Architecture

The CKKS implementation follows a layered architecture where the core scheme delegates to specialized arithmetic and distribution modules. The system supports two execution modes: arbitrary precision using `mpmath` and optimized 64-bit arithmetic using `numpy`.

### Component Architecture

```mermaid
flowchart TD

DistHP["distributions.pyHigh precisionsampling"]
Demo["precision_example.pyDemo Script"]
Scheme["CKKSScheme Class(scheme.py)"]
Cypher["cyphertext dataclassStores encrypted data"]
Flag["arithmetic64 flag(initialization parameter)"]
ArithHP["arithmetic.pympmath-basedarbitrary precision"]
Arith64["arithmetic64.pynumpy-based64-bit optimized"]
Dist64["distributions64.pyFast sampling"]

    Demo --> Scheme
    Flag -->|False (default)| ArithHP
    Flag -->|False (default)| Arith64
    Flag -->|False (default)| DistHP
    Flag -->|False (default)| Dist64
    Scheme -->|False (default)| ArithHP
    Scheme -->|False (default)| Arith64
    Scheme -->|False (default)| DistHP
    Scheme -->|False (default)| Dist64
subgraph CKKS_System_Architecture ["CKKS System Architecture"]
    Demo
    Flag
end

subgraph Distribution_Backend_Selected_at_Runtime ["Distribution Backend (Selected at Runtime)"]
    DistHP
    Dist64
    DistHP -->|Alternative| Dist64
end

subgraph Arithmetic_Backend_Selected_at_Runtime ["Arithmetic Backend (Selected at Runtime)"]
    ArithHP
    Arith64
    ArithHP -->|Alternative| Arith64
end

subgraph Core_Layer ["Core Layer"]
    Scheme
    Cypher
    Scheme --> Cypher
end
```

**Diagram: CKKS Component Architecture and Runtime Backend Selection**

The `CKKSScheme` class instantiates one of two backend pairs at initialization time [algorithms/ckks/scheme.py L37-L46](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L37-L46)

 When `arithmetic64=False`, the system uses `arithmetic` and `distributions` modules for maximum precision. When `arithmetic64=True`, it uses `arithmetic64` and `distributions64` for performance-optimized operations.

**Sources:** [algorithms/ckks/scheme.py L31-L73](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L31-L73)

 [algorithms/ckks/scheme.py L37-L46](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L37-L46)

 [algorithms/ckks/precision_example.py L1-L6](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L1-L6)

### Core Classes and Data Structures

| Class/Module | Location | Purpose |
| --- | --- | --- |
| `CKKSScheme` | [algorithms/ckks/scheme.py L31-L402](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L31-L402) | Main CKKS implementation; provides encoding, encryption, homomorphic operations, and key generation |
| `cyphertext` | [algorithms/ckks/scheme.py L22-L28](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L22-L28) | Dataclass storing ciphertext components (`first`, `second`), level depth, noise bound (`nu`), and error bound (`B`) |
| `arithmetic` / `arithmetic64` | `algorithms/ckks/arithmetic.py` / `arithmetic64.py` | Polynomial operations, modular arithmetic, root evaluation |
| `distributions` / `distributions64` | `algorithms/ckks/distributions.py` / `distributions64.py` | Cryptographic sampling (ring sampling, discrete Gaussian, secret key generation) |

**Sources:** [algorithms/ckks/scheme.py L22-L28](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L22-L28)

 [algorithms/ckks/scheme.py L31-L73](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L31-L73)

## Key Concepts

### Encoding and Decoding

CKKS encodes **complex vectors** of length `N/2` into polynomials in the ring `R = Z[X]/(X^N + 1)`. The encoding process:

1. **Expand** the vector to length `N` by appending its complex conjugate [algorithms/ckks/scheme.py L114-L120](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L114-L120)
2. **Scale** the expanded vector by the scale parameter [algorithms/ckks/scheme.py 162](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L162-L162)
3. **Project** onto the lattice `σ(R)` using coordinate-wise random rounding [algorithms/ckks/scheme.py L135-L141](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L135-L141)
4. **Compute** polynomial coefficients via inverse Vandermonde matrix [algorithms/ckks/scheme.py L93-L98](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L93-L98)

Decoding reverses this process: evaluate the polynomial at M-th roots of unity, project to the first `N/2` elements, and divide by the scale [algorithms/ckks/scheme.py L170-L177](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L170-L177)

**Sources:** [algorithms/ckks/scheme.py L93-L178](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L93-L178)

### Level Management and Rescaling

CKKS uses a **leveled structure** where ciphertexts operate at different modulus levels. The modulus at level `l` is:

```
q_l = (scale^l) * q0
```

Where `scale` is typically `2^p` and `q0` is a small base modulus [algorithms/ckks/scheme.py L71-L73](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L71-L73)

After homomorphic multiplication, the noise and scale both grow quadratically. The **rescaling operation** [algorithms/ckks/scheme.py L382-L401](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L382-L401)

 divides the ciphertext by the scale, reducing both the noise and the level by 1. This keeps the scale factor linear throughout computation.

```mermaid
flowchart TD

L3["Level 3q_3 = scale³ × q0Fresh Ciphertext"]
L2["Level 2q_2 = scale² × q0After 1 multiplication"]
L1["Level 1q_1 = scale¹ × q0After 2 multiplications"]
L0["Level 0q_0After 3 multiplications"]

    L3 -->|Multiply + reScale| L2
    L2 -->|Multiply + reScale| L1
    L1 -->|Multiply + reScale| L0
```

**Diagram: Level Progression Through Multiplications and Rescaling**

The maximum computation depth is determined by the initial level parameter [algorithms/ckks/scheme.py

53](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L53-L53)

**Sources:** [algorithms/ckks/scheme.py L53-L73](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L53-L73)

 [algorithms/ckks/scheme.py L382-L401](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L382-L401)

 [algorithms/ckks/precision_example.py L28-L31](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L28-L31)

### Approximate Arithmetic

Unlike exact schemes, CKKS introduces controlled approximation errors at several stages:

1. **Encoding error**: Rounding to the lattice `σ(R)` [algorithms/ckks/scheme.py L135-L141](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L135-L141)
2. **Encryption noise**: Discrete Gaussian error terms [algorithms/ckks/scheme.py L231-L232](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L231-L232)
3. **Rescaling error**: Rounding during scale reduction [algorithms/ckks/scheme.py L392-L395](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L392-L395)

The `cyphertext` dataclass tracks noise bounds: `nu` (norm of the underlying plaintext polynomial) and `B` (accumulated error bound) [algorithms/ckks/scheme.py L22-L28](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L22-L28)

 These bounds are propagated through operations to estimate decryption accuracy.

**Sources:** [algorithms/ckks/scheme.py L22-L28](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L22-L28)

 [algorithms/ckks/scheme.py L66-L69](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L66-L69)

 [algorithms/ckks/scheme.py L135-L141](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L135-L141)

## Cryptographic Operations

### Key Generation Workflow

```mermaid
flowchart TD

Start["keyGen(sparce_ternary)"]
SecretKey["Generate Secret KeysampleSecret(h, N)"]
PubKey["Generate Public Key_pub_keygen(ql, s)"]
EvkKey["Generate Evaluation Key_evk_keygen(ql, s)"]
SampleA["Sample a ← U(R_ql)"]
SampleE["Sample e ← DG(σ, N)"]
ComputeB["b = -a·s + e"]
PubOut["pub = (b, a)"]
SampleAPrime["Sample a' ← U(R_(P·ql))"]
SampleEPrime["Sample e' ← DG(σ, N)"]
ComputeBPrime["b' = -a'·s + e' + P·s²"]
EvkOut["evk = (b', a')"]

    Start --> SecretKey
    SecretKey --> PubKey
    SecretKey --> EvkKey
    PubKey --> SampleA
    SampleA --> SampleE
    SampleE --> ComputeB
    ComputeB --> PubOut
    EvkKey --> SampleAPrime
    SampleAPrime --> SampleEPrime
    SampleEPrime --> ComputeBPrime
    ComputeBPrime --> EvkOut
```

**Diagram: CKKS Key Generation Process**

The secret key is sampled from a ternary distribution (coefficients in {-1, 0, 1}) with Hamming weight `h` [algorithms/ckks/scheme.py

216](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L216-L216)

 The public key enables encryption without exposing the secret, and the evaluation key (stored in `self.evk`) enables relinearization after multiplication [algorithms/ckks/scheme.py L191-L205](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L191-L205)

**Sources:** [algorithms/ckks/scheme.py L208-L224](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L208-L224)

 [algorithms/ckks/scheme.py L180-L205](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L180-L205)

### Homomorphic Operations

| Operation | Method | Level Behavior | Output Scale |
| --- | --- | --- | --- |
| Addition | `Cadd(c1, c2)` | Min of input levels (via leveling) | Same as inputs |
| Plaintext Multiplication | `Cmul_cte(c, m)` | Unchanged | Same as input |
| Ciphertext Multiplication | `Cmul(c1, c2)` | Min of input levels | Product of input scales |
| Rescaling | `reScale(c)` | Decreases by 1 | Divided by scale |

**Sources:** [algorithms/ckks/scheme.py L303-L327](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L303-L327)

 [algorithms/ckks/scheme.py L354-L401](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L354-L401)

When operating on ciphertexts at different levels, the `leveling` function [algorithms/ckks/scheme.py L291-L300](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L291-L300)

 adjusts them to the same level using either modulus reduction (`leveling_mod`) or repeated rescaling (`leveling_rescale`).

[ERROR_PROCESSING_ELEMENT: PRE]

**Diagram: Complete CKKS Encryption and Computation Workflow**

**Sources:** [algorithms/ckks/scheme.py L208-L401](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L208-L401)

 [algorithms/ckks/precision_example.py L46-L118](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L46-L118)

## Dual Precision Design

The CKKS implementation supports two precision modes selected at initialization via the `arithmetic64` parameter [algorithms/ckks/scheme.py

37](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L37-L37)

 This design allows users to choose between maximum precision and computational performance.

### Backend Selection Mechanism

```mermaid
flowchart TD

Init["CKKSScheme.init(arithmetic64=bool)"]
Check["arithmetic64parameter"]
HighPrec["import arithmeticimport distributions(mpmath-based)"]
LowPrec["import arithmetic64import distributions64(numpy-based)"]
Store["self.arithmetic = arithmeticself.dist = dist"]

    Init --> Check
    Check -->|False| HighPrec
    Check -->|True| LowPrec
    HighPrec --> Store
    LowPrec --> Store
```

**Diagram: Runtime Backend Selection Logic**

The `CKKSScheme` class stores references to the selected modules in `self.arithmetic` and `self.dist` [algorithms/ckks/scheme.py L45-L46](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L45-L46)

 and all subsequent operations use these references. This enables seamless switching between precision modes without code duplication in the core scheme logic.

**Sources:** [algorithms/ckks/scheme.py L37-L46](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L37-L46)

### Precision Mode Trade-offs

| Mode | Backend Modules | Precision | Performance | Use Case |
| --- | --- | --- | --- | --- |
| High Precision | `arithmetic`, `distributions` | Arbitrary precision (`mpmath`) | Slower | Cryptographic research, maximum accuracy required |
| 64-bit Optimized | `arithmetic64`, `distributions64` | 64-bit floating point (`numpy`) | Faster | Production workloads, acceptable approximation |

The example script defaults to high precision mode [algorithms/ckks/precision_example.py

6](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L6-L6)

 but can be toggled by modifying the `arithmetic64` variable.

**Sources:** [algorithms/ckks/precision_example.py

6](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L6-L6)

 [algorithms/ckks/scheme.py L37-L46](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L37-L46)

## Parameter Configuration

The `CKKSScheme` constructor requires several cryptographic parameters that determine security and computational depth:

```
encoder = CKKSScheme(
    M=8,          # Ring dimension: N = M/2, polynomial degree
    h=2,          # Hamming weight of secret key
    scale=512,    # Scaling parameter (typically 2^p)
    P=...,        # Auxiliary modulus for relinearization
    level=3,      # Maximum computation depth
    q0=16,        # Base modulus
    arithmetic64=False  # Precision mode
)
```

The starting modulus `q_L` is computed as `scale^level * q0` [algorithms/ckks/scheme.py L61-L62](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L61-L62)

 and printed during initialization. Security analysis checks that `N >= (110/7.2) * log2(P * q_L)` [algorithms/ckks/scheme.py L63-L65](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L63-L65)

**Sources:** [algorithms/ckks/scheme.py L37-L70](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L37-L70)

 [algorithms/ckks/precision_example.py L15-L47](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L15-L47)

## Implementation Details

### Polynomial Representation

Polynomials are represented as numpy arrays or mpmath lists (depending on backend) with coefficients in `Z_q`. The polynomial modulus is `X^N + 1` [algorithms/ckks/scheme.py

52](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L52-L52)

 Operations like `polyMul` and `polyAdd` are delegated to the arithmetic backend.

### Vandermonde Matrix and Encoding

The encoding process uses a Vandermonde matrix built from M-th roots of unity [algorithms/ckks/scheme.py L76-L90](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L76-L90)

 The matrix `A[i][j] = ξ^((2i+1)j)` where `ξ = e^(2πi/M)` [algorithms/ckks/scheme.py

47](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L47-L47)

 Solving `A·coef = b` gives the polynomial coefficients for a vector `b` [algorithms/ckks/scheme.py

96](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L96-L96)

The basis vectors for coordinate computation are stored in `self.sigma_R_basis` [algorithms/ckks/scheme.py L123-L126](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L123-L126)

 and used for lattice projection during encoding.

**Sources:** [algorithms/ckks/scheme.py L47-L52](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L47-L52)

 [algorithms/ckks/scheme.py L76-L141](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L76-L141)

### Error Bounds

The implementation tracks error bounds throughout computation:

* `B_clean`: Initial encryption noise bound [algorithms/ckks/scheme.py 66](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L66-L66)
* `B_sk`: Secret key contribution to error [algorithms/ckks/scheme.py 68](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L68-L68)
* `B_scale`: Rescaling error [algorithms/ckks/scheme.py 69](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L69-L69)
* `B_mul`: Multiplication error from relinearization [algorithms/ckks/scheme.py 376](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L376-L376)

These bounds are propagated through homomorphic operations [algorithms/ckks/scheme.py

314](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L314-L314)

 [algorithms/ckks/scheme.py L377-L378](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L377-L378)

 [algorithms/ckks/scheme.py

398](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L398-L398)

 to track accumulated error.

**Sources:** [algorithms/ckks/scheme.py L66-L70](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L66-L70)

 [algorithms/ckks/scheme.py

314](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L314-L314)

 [algorithms/ckks/scheme.py L376-L378](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L376-L378)