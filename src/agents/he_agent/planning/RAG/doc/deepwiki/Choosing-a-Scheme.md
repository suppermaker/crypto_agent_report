# Choosing a Scheme

> **Relevant source files**
> * [.gitignore](https://github.com/pfsongzw/HE/blob/114f87de/.gitignore)
> * [README.md](https://github.com/pfsongzw/HE/blob/114f87de/README.md)
> * [algorithms/bfv/BFV.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py)
> * [algorithms/ckks/scheme.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py)
> * [algorithms/lightphe/__init__.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py)

## Purpose and Scope

This document provides guidance on selecting the appropriate homomorphic encryption scheme from the three main systems available in this library: BFV, CKKS, and LightPHE. Each system has distinct characteristics, capabilities, and optimal use cases. This page analyzes the trade-offs between schemes across multiple dimensions including data types, supported operations, performance, and security parameters.

For detailed implementation information about each scheme, see:

* [BFV Scheme](/pfsongzw/HE/2-bfv-scheme) for exact integer arithmetic operations
* [CKKS Scheme](/pfsongzw/HE/3-ckks-scheme) for approximate arithmetic on real/complex numbers
* [LightPHE System](/pfsongzw/HE/4-lightphe-system) for partially homomorphic encryption with multiple algorithms

---

## System Overview

The library provides three fundamentally different approaches to homomorphic encryption:

### BFV (Brakerski/Fan-Vercauteren)

**Classification:** Somewhat Homomorphic Encryption (SHE)
**Core Implementation:** [algorithms/bfv/BFV.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py)

BFV operates on **exact integer arithmetic** over polynomial rings. It supports unlimited additions and a limited number of multiplications before noise growth requires bootstrapping (not implemented in this library). Each multiplication operation increases ciphertext size, requiring relinearization.

**Key Operations:**

* `SecretKeyGen()` - Secret key generation
* `PublicKeyGen()` - Public key generation
* `Encryption(m)` - Encrypt plaintext polynomial
* `Decryption(ct)` - Decrypt to plaintext polynomial
* `HomomorphicAddition(ct0, ct1)` - Add two ciphertexts
* `HomomorphicSubtraction(ct0, ct1)` - Subtract ciphertexts
* `HomomorphicMultiplication(ct0, ct1)` - Multiply ciphertexts (produces 3-element ciphertext)
* `RelinearizationV1(ct)` - Reduce 3-element ciphertext to 2-element
* `IntEncode(m)` / `IntDecode(m)` - Integer encoding/decoding

### CKKS (Cheon-Kim-Kim-Song)

**Classification:** Somewhat Homomorphic Encryption (SHE)
**Core Implementation:** [algorithms/ckks/scheme.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py)

CKKS operates on **approximate arithmetic** for real and complex numbers. It uses a leveled approach where each multiplication consumes one level and requires rescaling to manage noise growth. The scheme inherently trades precision for computation depth.

**Key Operations:**

* `keyGen()` - Generate secret, public, and evaluation keys
* `encode(z, scale)` - Encode vector of real/complex numbers
* `decode(coef, scale)` - Decode polynomial to vector
* `encrypt(m, nu)` - Encrypt encoded message
* `decrypt(c, secret)` - Decrypt to encoded message
* `Cadd(c1, c2)` - Add ciphertexts (with automatic leveling)
* `Cmul(c1, c2)` - Multiply ciphertexts (with relinearization)
* `reScale(c)` - Rescale after multiplication (consumes one level)

### LightPHE

**Classification:** Partially Homomorphic Encryption (PHE)
**Core Implementation:** [algorithms/lightphe/__init__.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py)

LightPHE provides a unified interface to nine different **partially homomorphic** encryption algorithms. Each algorithm supports only a subset of operations (typically either addition OR multiplication, not both).

**Supported Algorithms:**

* RSA - Multiplicative homomorphism
* Paillier - Additive homomorphism
* ElGamal / Exponential-ElGamal - Multiplicative/additive variants
* EllipticCurve-ElGamal - Additive homomorphism on elliptic curves
* Damgard-Jurik - Extended Paillier with larger plaintext space
* Okamoto-Uchiyama - Additive homomorphism
* Benaloh - Additive homomorphism
* Naccache-Stern - Additive homomorphism
* Goldwasser-Micali - XOR homomorphism

**Key Operations:**

* `encrypt(plaintext)` - Encrypt int, float, or tensor
* `decrypt(ciphertext)` - Decrypt to plaintext
* `regenerate_ciphertext(ciphertext)` - Generate different ciphertext for same plaintext

**Sources:** [algorithms/bfv/BFV.py L1-L322](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L1-L322)

 [algorithms/ckks/scheme.py L1-L402](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L1-L402)

 [algorithms/lightphe/__init__.py L1-L468](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L1-L468)

---

## Capability Comparison Matrix

```mermaid
flowchart TD

BFV_Perf["BFV• Fast operations via NTT• Relinearization overhead• Fixed noise growth"]
CKKS_Perf["CKKS• Rescaling overhead• Level consumption• Two arithmetic modes"]
LightPHE_Perf["LightPHE• Simple operations• No relinearization• Limited depth"]
BFV_Data["BFV• Exact integers• Modulo t (plaintext modulus)• Binary encoding"]
CKKS_Data["CKKS• Approximate real numbers• Complex numbers• Configurable precision"]
LightPHE_Data["LightPHE• Integers (native)• Floats (via fractionization)• Tensors (lists)"]
BFV_Ops["BFV✓ Addition (Unlimited)✓ Subtraction (Unlimited)✓ Multiplication (Limited)✗ Division✗ Comparison"]
CKKS_Ops["CKKS✓ Addition (Per level)✗ Subtraction (Use negative)✓ Multiplication (Per level)✗ Division✗ Comparison"]
LightPHE_Ops["LightPHEVaries by algorithm:- Additive schemes: ✓ Add only- Multiplicative schemes: ✓ Mult only- No scheme supports both"]
subgraph Performance_Profile ["Performance Profile"]
    BFV_Perf
    CKKS_Perf
    LightPHE_Perf
    BFV_Data
    CKKS_Data
    LightPHE_Data
    BFV_Ops
    CKKS_Ops
end

subgraph Data_Type_Support ["Data Type Support"]
end

subgraph Homomorphic_Operation_Support ["Homomorphic Operation Support"]
    LightPHE_Ops
end
```

| Feature | BFV | CKKS | LightPHE |
| --- | --- | --- | --- |
| **Data Type** | Exact integers | Approximate reals/complex | Integers, floats (fractionized) |
| **Addition** | Unlimited | Per level (L levels) | Algorithm-dependent |
| **Multiplication** | Limited (requires relinearization) | Per level (consumes level) | Algorithm-dependent |
| **Noise Management** | Relinearization after multiplication | Rescaling after multiplication | N/A (single operation depth) |
| **Precision** | Exact (mod t) | Approximate (scale-dependent) | Configurable for floats |
| **Computational Depth** | Limited by noise budget | Limited by levels (L) | Typically 1 operation |
| **Key Generation** | sk, pk, rlk | sk, pk, evk | sk, pk (algorithm-dependent) |
| **Parameter Complexity** | High (n, q, t, T) | High (M, h, scale, P, level, q0) | Low (key_size) |
| **Tensor Support** | No (manual batching) | Yes (vector encoding) | Yes (built-in) |
| **Floating Point** | No | Yes (native) | Yes (via fractionization) |

**Sources:** [algorithms/bfv/BFV.py L5-L33](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L5-L33)

 [algorithms/ckks/scheme.py L31-L73](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L31-L73)

 [algorithms/lightphe/__init__.py L44-L158](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L44-L158)

---

## Decision Framework

### High-Level Selection Flowchart

```mermaid
flowchart TD

Start["Select HomomorphicEncryption Scheme"]
Q1["What operationsdo you need?"]
Q2["Do you needtensor support?"]
Q3["What data type?"]
LightPHE1["LightPHEwith Paillier/ElGamal+ tensor encryption"]
LightPHE2["LightPHEChoose algorithm:- Paillier (addition)- RSA (multiplication)"]
BFV_Choice["BFV"]
Q4["What precisiondo you need?"]
CKKS_Choice["CKKS"]
BFV_Float["BFV withfixed-point encoding(manual implementation)"]
BFV_Param["Parameter selection"]
BFV_Final["BFV ImplementationSee page 2"]
CKKS_Param["Choose arithmetic mode"]
CKKS_Arb["arithmetic64=False(mpmath)"]
CKKS_64["arithmetic64=True(numpy 64-bit)"]
CKKS_Final["CKKS ImplementationSee page 3"]
LightPHE_Final["LightPHE ImplementationSee page 4"]

    Start --> Q1
    Q1 -->|Only addition ORonly multiplication| Q2
    Q1 -->|Multiple additionsand multiplications| Q3
    Q2 -->|Yes| LightPHE1
    Q2 -->|No| LightPHE2
    Q3 -->|Real/complex numbers| Q4
```

**Sources:** [algorithms/bfv/BFV.py L1-L50](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L1-L50)

 [algorithms/ckks/scheme.py L37-L43](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L37-L43)

 [algorithms/lightphe/__init__.py L47-L93](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L47-L93)

---

## Detailed Scheme Selection Criteria

### When to Choose BFV

**Optimal Use Cases:**

1. **Exact integer arithmetic required** - Voting systems, statistical computations on discrete data
2. **Multiple multiplications needed** - Polynomial evaluation, matrix operations on integers
3. **Noise budget management acceptable** - Can afford relinearization overhead

**Example Scenario:** Computing mean and variance of encrypted integer datasets where exact results are critical.

**Parameter Considerations:**

| Parameter | Symbol | Purpose | Selection Guidance |
| --- | --- | --- | --- |
| Ring size | `n` | Polynomial degree | Power of 2; larger = more secure but slower |
| Ciphertext modulus | `q` | Coefficient modulus | Must satisfy `log(q) ≈ n * σ` for security |
| Plaintext modulus | `t` | Message space | Small prime; affects noise growth |
| Relinearization base | `T` | Key switching parameter | Trade-off between key size and performance |

**Code Initialization Pattern:**

```
# From BFV.py initialization
def __init__(self, n, q, t, mu, sigma, qnp):
    self.n = n           # Ring size (power of 2)
    self.q = q           # Ciphertext modulus
    self.t = t           # Plaintext modulus
    self.mu = mu         # Distribution mean
    self.sigma = sigma   # Distribution std. dev.
    self.qnp = qnp       # NTT parameters: [w, w_inv, psi, psi_inv]
```

**Limitations:**

* No native floating-point support
* Ciphertext size grows with multiplications (requires relinearization)
* Parameter selection is complex

**Sources:** [algorithms/bfv/BFV.py L34-L43](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L34-L43)

 [algorithms/bfv/BFV.py L62-L105](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L62-L105)

---

### When to Choose CKKS

**Optimal Use Cases:**

1. **Approximate arithmetic acceptable** - Machine learning inference, signal processing
2. **Real or complex number operations** - Fourier transforms, vector computations
3. **Predictable computation depth** - Known number of multiplication levels
4. **Batch processing** - Multiple values encoded in single ciphertext

**Example Scenario:** Encrypted neural network inference where approximate results within tolerance are acceptable.

**Parameter Considerations:**

| Parameter | Symbol | Purpose | Selection Guidance |
| --- | --- | --- | --- |
| Cyclotomic order | `M` | Ring structure | Determines N=M/2 slots for batching |
| Hamming weight | `h` | Secret key sparsity | Lower h = more secure, slower operations |
| Scale | `scale` | Precision factor | Typically 2^30 to 2^50; affects precision |
| Auxiliary modulus | `P` | Relinearization modulus | Similar magnitude to q_L |
| Maximum level | `level` | Multiplication depth | Determines total q_L modulus |
| Base modulus | `q0` | Starting modulus | Small prime; q_l = scale^l * q0 |

**Code Initialization Pattern:**

```
# From scheme.py initialization
def __init__(self, M:int, h:int, scale:int, P:int, level:int, q0:int, arithmetic64=False):
    self.M = M                    # Cyclotomic order
    self.N = int(M/2)             # Ring dimension
    self.h = h                    # Hamming weight of secret key
    self.scale = scale            # Scaling factor
    self.level_max = level        # Maximum multiplication depth
    self.q0 = q0                  # Base modulus
    self.P = P                    # Auxiliary modulus
```

**Arithmetic Mode Selection:**

```mermaid
flowchart TD

CKKS["CKKSScheme"]
Flag["arithmetic64 flag"]
Arb["arithmetic.pympmath-basedArbitrary Precision"]
Arb64["arithmetic64.pynumpy-based64-bit Optimized"]
DistArb["distributions.pyArbitrary PrecisionSampling"]
Dist64["distributions64.py64-bit OptimizedSampling"]
Result1["Best for:• Critical computations• Large parameters"]
Result2["Best for:• Performance-critical• Standard parameters"]

    CKKS --> Flag
    Flag -->|False (default)| Arb
    Flag -->|True| Arb64
    Flag -->|False| DistArb
    Flag -->|True| Dist64
    Arb -->|Higher precisionSlower| Result1
    Arb64 -->|Lower precisionFaster| Result2
```

**Trade-offs:**

* **Arbitrary Precision Mode** (`arithmetic64=False`): Uses `mpmath` for arbitrary precision arithmetic. Slower but handles larger parameters and provides higher precision.
* **64-bit Optimized Mode** (`arithmetic64=True`): Uses `numpy` with 64-bit floats. Faster but limited precision and parameter range.

**Limitations:**

* Approximate results only (controlled by scale)
* Fixed multiplication depth (determined by level parameter)
* Rescaling overhead after each multiplication
* More complex parameter selection than BFV

**Sources:** [algorithms/ckks/scheme.py L37-L70](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L37-L70)

 [algorithms/ckks/scheme.py L154-L177](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L154-L177)

 [algorithms/ckks/scheme.py L382-L401](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L382-L401)

---

### When to Choose LightPHE

**Optimal Use Cases:**

1. **Single homomorphic operation needed** - Simple aggregation, basic privacy-preserving computation
2. **Ease of use prioritized** - Simple API, minimal parameter tuning
3. **Tensor operations required** - Built-in support for encrypting lists
4. **Algorithm comparison needed** - Test multiple schemes easily
5. **Float support without custom encoding** - Automatic fractionization

**Example Scenario:** Privacy-preserving sum of encrypted salaries where only addition is needed.

**Algorithm Selection Guide:**

```mermaid
flowchart TD

GM["Goldwasser-Micali• Bit encryption• Provable security• Large ciphertexts"]
RSA["RSA• Well-known• Simple• Deterministic"]
ElGamal["ElGamal• Randomized• Semantic security"]
Paillier["Paillier• Most popular• Good performance• Well-studied"]
DJ["Damgard-Jurik• Extended Paillier• Larger plaintext space"]
OU["Okamoto-Uchiyama• Faster key generation• Smaller keys"]
Benaloh["Benaloh• Simple construction• Block-based"]
NS["Naccache-Stern• Small ciphertexts• Complex parameters"]
ExpElGamal["Exponential-ElGamal• Additive variant• Discrete log based"]
ECElGamal["EllipticCurve-ElGamal• Elliptic curve based• Shorter keys"]
subgraph XOR_Homomorphism_Bitwise_XOR ["XOR Homomorphism (Bitwise XOR)"]
    GM
    RSA
    Paillier
end

subgraph Multiplicative_Homomorphism_Product_of_encrypted_values ["Multiplicative Homomorphism (Product of encrypted values)"]
    ElGamal
    DJ
end

subgraph Additive_Homomorphism_Sum_of_encrypted_values ["Additive Homomorphism (Sum of encrypted values)"]
    OU
    Benaloh
    NS
    ExpElGamal
    ECElGamal
end
```

**Algorithm Properties Comparison:**

| Algorithm | Homomorphic Property | Ciphertext Expansion | Key Generation Speed | Best For |
| --- | --- | --- | --- | --- |
| **Paillier** | Additive | ~2x | Medium | General additive operations |
| **Damgard-Jurik** | Additive | ~2-4x (configurable) | Medium | Large plaintext spaces |
| **Okamoto-Uchiyama** | Additive | ~2x | Fast | Resource-constrained systems |
| **Benaloh** | Additive | ~2x | Medium | Block cipher applications |
| **Naccache-Stern** | Additive | ~1.5x | Slow | Bandwidth-limited scenarios |
| **RSA** | Multiplicative | ~1x | Medium | Product computations |
| **ElGamal** | Multiplicative | ~2x | Fast | Randomized encryption needed |
| **Exponential-ElGamal** | Additive | ~2x | Fast | Discrete log friendly |
| **EllipticCurve-ElGamal** | Additive | ~1.5x | Fast | Short key requirements |
| **Goldwasser-Micali** | XOR (bitwise) | ~n x (per bit) | Medium | Bit-level operations |

**Tensor Encryption:**

The `LightPHE` class provides built-in tensor encryption for lists of values:

```
# Encryption pattern for tensors
def __encrypt_tensors(self, tensor: list, silent: bool = False) -> EncryptedTensor:
    encrypted_zero = self.cs.encrypt(plaintext=0)
    divisor_encrypted = self.cs.encrypt(plaintext=10**self.precision)
    
    # Parallel encryption with multiprocessing
    # Each value encrypted as Fraction object
    # Supports int and float via fractionization
```

**Float Handling:**

LightPHE automatically handles floating-point values through fractionization:

* `precision` parameter controls decimal places (default: 5)
* Float `m` converted to `(dividend, divisor)` pair
* Both encrypted separately
* Homomorphic operations performed on fractions

**Limitations:**

* Only one type of operation per algorithm (addition OR multiplication, not both)
* Cannot chain multiple operations (no multiplicative depth)
* Less efficient for complex computations requiring both operations
* Some algorithms (e.g., Goldwasser-Micali) have very large ciphertext expansion

**Sources:** [algorithms/lightphe/__init__.py L134-L158](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L134-L158)

 [algorithms/lightphe/__init__.py L218-L272](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L218-L272)

 [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L383-L467)

---

## Performance Characteristics

### Computational Complexity Comparison

```mermaid
flowchart TD

BFV_Mem["BFV Memory━━━━━━━━━━━━━━━━Ciphertext: 2·n·log(q) bitsAfter mult: 3·n·log(q) bitsPublic key: 2·n·log(q) bitsRelin key: (l+1)·2·n·log(q)"]
CKKS_Mem["CKKS Memory━━━━━━━━━━━━━━━━Ciphertext: 2·n·log(q_l) bitsDecreases with levelPublic key: 2·n·log(q_L) bitsEval key: 2·n·log(P·q_L) bits"]
LightPHE_Mem["LightPHE Memory━━━━━━━━━━━━━━━━Ciphertext: 1-2x key sizeAlgorithm dependentSmall keys possibleNo evaluation keys"]
BFV_Ops["BFV Operations━━━━━━━━━━━━━━━━Addition: O(n)Multiplication: O(n log n) via NTTRelinearization: O(l·n log n)Encoding: O(n)"]
CKKS_Ops["CKKS Operations━━━━━━━━━━━━━━━━Addition: O(n)Multiplication: O(n log n)Relinearization: O(n log n)Rescaling: O(n)Encoding: O(n²) Vandermonde"]
LightPHE_Ops["LightPHE Operations━━━━━━━━━━━━━━━━Encryption: O(k²) to O(k³)Operation: O(k²)k = key size in bits"]
subgraph Memory_Requirements ["Memory Requirements"]
    BFV_Mem
    CKKS_Mem
    LightPHE_Mem
    BFV_Ops
    CKKS_Ops
    LightPHE_Ops
end

subgraph Operation_Complexity ["Operation Complexity"]
end
```

### Performance Trade-off Matrix

| Dimension | BFV | CKKS | LightPHE |
| --- | --- | --- | --- |
| **Encryption Speed** | Medium (NTT transform) | Medium (encoding overhead) | Fast (simple modular exp) |
| **Addition Speed** | Fast (O(n)) | Fast (O(n)) | Medium (modular arithmetic) |
| **Multiplication Speed** | Medium (NTT + relin) | Medium (NTT + relin + rescale) | N/A (not supported universally) |
| **Memory per Ciphertext** | High (2-3 polynomials) | High (2 polynomials, decreasing) | Low (1-2 integers) |
| **Key Size** | Very Large | Very Large | Medium |
| **Parameter Tuning Complexity** | High | Very High | Low |
| **Bootstrapping Support** | Not implemented | Not implemented | N/A |

**Sources:** [algorithms/bfv/BFV.py L136-L162](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L136-L162)

 [algorithms/bfv/BFV.py L279-L321](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L279-L321)

 [algorithms/ckks/scheme.py L303-L315](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L303-L315)

 [algorithms/ckks/scheme.py L354-L379](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L354-L379)

---

## Use Case Decision Matrix

### Application Domain Mapping

```mermaid
flowchart TD

A1["Statistical Analysis→ CKKS (real number stats)"]
A2["Count Queries→ LightPHE (simple aggregation)"]
A3["Encrypted Database Joins→ BFV (exact matching)"]
V1["Encrypted Vote Tallying→ LightPHE Paillier (simple sum)"]
V2["Ranked Choice Voting→ BFV (complex counting)"]
M1["Neural Network Inference→ CKKS (approximate, batching)"]
M2["Linear Regression Training→ CKKS (real numbers)"]
M3["Encrypted Feature Sum→ LightPHE Paillier (additive)"]
H1["Genomic Sequence Analysis→ BFV (exact matching)"]
H2["Medical Image Processing→ CKKS (signal processing)"]
H3["Patient Count Aggregation→ LightPHE Paillier (simple sum)"]
F1["Private Portfolio Analysis→ CKKS (approximate arithmetic)"]
F2["Encrypted Sum/Average Salary→ LightPHE Paillier (additive only)"]
F3["Credit Score Computation→ BFV (exact integer operations)"]
subgraph Data_Analytics ["Data Analytics"]
    A3
    M3
    H3
    F3
end

subgraph Voting__Elections ["Voting & Elections"]
    A1
    A2
    V1
    V2
    M1
    M2
    H1
    H2
    F1
    F2
end

subgraph Machine_Learning ["Machine Learning"]
end

subgraph Healthcare__Medicine ["Healthcare & Medicine"]
end

subgraph Financial_Services ["Financial Services"]
end
```

### Specific Scenario Guidelines

#### Scenario 1: Privacy-Preserving Average Salary Computation

**Requirements:**

* Compute mean of encrypted salaries
* Only addition needed
* Integer values acceptable

**Recommendation:** **LightPHE with Paillier**

**Rationale:**

* Only additive homomorphism required
* Simple API with tensor support
* No need for multiplication depth
* Fast encryption/decryption

**Implementation Approach:**

```
# Using LightPHE
cs = LightPHE(algorithm_name="Paillier")
salaries = [50000, 60000, 75000, 80000]
encrypted_salaries = cs.encrypt(salaries)
# Server computes encrypted sum
# Client decrypts and divides by count
```

---

#### Scenario 2: Encrypted Neural Network Inference

**Requirements:**

* Matrix multiplication and addition
* Multiple layers (depth ~10-20)
* Approximate results acceptable
* Batch processing beneficial

**Recommendation:** **CKKS**

**Rationale:**

* Native support for real numbers
* Batching reduces ciphertext count
* Approximate arithmetic acceptable for NN
* Leveled structure matches NN depth

**Parameter Selection:**

```
# For 10-layer network
M = 16384          # Provides 8192 slots for batching
h = 64             # Standard Hamming weight
scale = 2**40      # Good precision for NN
level = 12         # Allow some slack beyond 10 layers
q0 = 2**30         # Base modulus
P = scale**level * q0  # Auxiliary modulus
arithmetic64 = True     # Performance over precision
```

---

#### Scenario 3: Encrypted Voting System

**Requirements:**

* Exact integer counting
* Multiple candidates (multiplication for weighted votes)
* Audit trail requirements
* Provable correctness

**Recommendation:** **BFV**

**Rationale:**

* Exact integer arithmetic mandatory for votes
* Supports both addition and multiplication
* No approximation errors
* Well-studied security properties

**Implementation Considerations:**

* Use small plaintext modulus (t = 2 or small prime)
* Set relinearization base T based on vote count expectations
* Generate evaluation keys upfront for all needed operations

---

#### Scenario 4: Real-Time Sensor Data Aggregation

**Requirements:**

* Sum encrypted sensor readings
* High throughput (1000s of sensors)
* Simple operation
* Low latency

**Recommendation:** **LightPHE with Okamoto-Uchiyama or Exponential-ElGamal**

**Rationale:**

* Only addition required
* Fast key generation for distributed sensors
* Smaller keys than Paillier (especially with elliptic curves)
* Simpler parameter selection

---

## Migration and Hybrid Approaches

### Switching Between Schemes

If you need to change schemes after initial selection:

**BFV → CKKS:**

* Cannot directly convert (different plaintext spaces)
* Must decrypt with BFV, re-encrypt with CKKS
* Consider if approximate arithmetic is acceptable
* Benefit: gain support for real numbers

**CKKS → BFV:**

* Not recommended (lose real number support)
* Must round to integers before conversion
* Only if exact integer arithmetic becomes required

**LightPHE → BFV/CKKS:**

* Needed when operation depth > 1 required
* Decrypt with LightPHE, re-encrypt with target scheme
* Significant parameter complexity increase
* Benefit: gain multiplicative depth

**BFV/CKKS → LightPHE:**

* Simplification for single-operation scenarios
* Reduces computational overhead
* Simpler key management
* Loss: cannot perform both addition and multiplication

### Hybrid System Architectures

For complex applications, consider combining schemes:

```mermaid
flowchart TD

Input["Encrypted Inputs"]
LightPHE_Pre["LightPHESimple aggregationsFeature summation"]
CKKS_Core["CKKSNeural network layersMatrix operations"]
BFV_Post["BFVInteger classificationExact counting"]
Output["Final Results"]
subgraph Postprocessing ["Postprocessing"]
    BFV_Post
end

subgraph Core_Computation ["Core Computation"]
    CKKS_Core
end

subgraph Preprocessing_Layer ["Preprocessing Layer"]
    LightPHE_Pre
end
```

**Example Hybrid Application:** Encrypted recommendation system

1. **LightPHE** - Sum user ratings (simple addition)
2. **CKKS** - Compute similarity scores (real-valued operations)
3. **BFV** - Generate top-k recommendations (exact ranking)

---

## Quick Reference Decision Table

| If You Need... | Choose | Key Consideration |
| --- | --- | --- |
| Exact integer arithmetic | **BFV** | Parameter complexity high |
| Approximate real numbers | **CKKS** | Manage levels carefully |
| Only addition | **LightPHE (Paillier)** | Simple and fast |
| Only multiplication | **LightPHE (RSA)** | Deterministic |
| Both operations (depth=1) | **BFV or CKKS** | Cannot use LightPHE |
| Multiple multiplications | **BFV** (with relin) or **CKKS** (with rescale) | Depends on data type |
| Tensor/batch operations | **CKKS** (native) or **LightPHE** (built-in) | CKKS more efficient |
| Floating point | **CKKS** (native) or **LightPHE** (fractionized) | CKKS if operations needed |
| Simplest integration | **LightPHE** | Minimal parameters |
| Best documentation | **All equal** | See respective pages |
| Elliptic curves | **LightPHE (EllipticCurve-ElGamal)** | Shorter keys |
| High security level | **BFV or CKKS** | Large parameter support |

---

## Parameter Selection Guidelines

### BFV Parameter Selection

**Security Level Determination:**
The relationship between parameters and security:

* `log(q) ≈ n * σ` where σ is noise standard deviation
* Larger `n` provides more security but slower operations
* Rule of thumb: `n ≥ 2048` for 128-bit security

**Interactive Parameter Selection:**

```mermaid
flowchart TD

Start["Start BFVParameter Selection"]
Security[""]
PlainMod[""]
CipherMod[""]
RelinBase[""]
Noise[""]
Validate["Validate:Compute noise budgetEnsure sufficient for operations"]

    Start --> Security
    Security --> PlainMod
    PlainMod --> CipherMod
    CipherMod --> RelinBase
    RelinBase --> Noise
    Noise --> Validate
```

**Sources:** [algorithms/bfv/BFV.py L34-L48](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L34-L48)

 [algorithms/bfv/BFV.py L84-L105](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L84-L105)

---

### CKKS Parameter Selection

**Critical Parameter Relationships:**

1. **Security Constraint:** `N ≥ (110/7.2) * log₂(P * q_L)`
2. **Noise Bound:** `scale > N + 2*B_clean`
3. **Level Modulus:** `q_l = scale^l * q0` for level `l`

**Parameter Selection Process:**

```mermaid
flowchart TD

Start["Start CKKSParameter Selection"]
Depth[""]
Precision[""]
Slots[""]
Moduli[""]
Security[""]
HWeight[""]
ArithMode[""]

    Start --> Depth
    Depth --> Precision
    Precision --> Slots
    Slots --> Moduli
    Moduli --> Security
    Security --> HWeight
    HWeight --> ArithMode
```

**Example Calculation:**

For a 10-layer neural network:

```
L = 10 (multiplication depth)
scale = 2^40 (precision)
N = 8192 (ring size)
M = 16384 (cyclotomic order)
q0 = 2^30 (base modulus)
q_L = 2^(40*10) * 2^30 = 2^430 (starting modulus)
P = 2^430 (auxiliary modulus)

Security check:
Required: N ≥ (110/7.2) * log₂(2^430 * 2^430) = 13175
Actual: N = 8192 < 13175 → INSUFFICIENT

Solution: Increase N to 16384
```

**Sources:** [algorithms/ckks/scheme.py L37-L70](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L37-L70)

 [algorithms/ckks/scheme.py L61-L67](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L61-L67)

---

### LightPHE Algorithm Selection

For LightPHE, parameter selection is simpler:

**Key Size Selection:**

| Security Level | Key Size (bits) | Typical Algorithms |
| --- | --- | --- |
| Low (testing) | 512-1024 | All |
| Standard | 2048 | RSA, Paillier, ElGamal |
| High | 3072-4096 | RSA, Paillier, Damgard-Jurik |
| ECC | 256-384 | EllipticCurve-ElGamal |

**Precision for Float Support:**

```
# Float encryption precision
precision = 5  # Default: 5 decimal places
# 
# precision=3  → 0.001 resolution
# precision=5  → 0.00001 resolution (recommended)
# precision=8  → 0.00000001 resolution (high precision)
#
# Trade-off: Higher precision = larger encrypted values
```

**Sources:** [algorithms/lightphe/__init__.py L47-L82](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L47-L82)

 [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L383-L467)

---

## Common Pitfalls and Solutions

### BFV Common Issues

**Problem:** Decryption returns incorrect values

* **Cause:** Noise budget exceeded
* **Solution:** Reduce multiplication depth or increase parameters (n, q)

**Problem:** Very slow multiplication

* **Cause:** Large relinearization keys
* **Solution:** Adjust T parameter (relinearization base) for better trade-off

**Problem:** Cannot encode large integers

* **Cause:** Plaintext modulus t too small
* **Solution:** Increase t (must remain coprime with q)

---

### CKKS Common Issues

**Problem:** High precision loss after operations

* **Cause:** Scale too small or too many operations
* **Solution:** Increase scale parameter or reduce operation depth

**Problem:** "Level 0 reached" error

* **Cause:** More multiplications than allowed levels
* **Solution:** Increase level parameter during initialization

**Problem:** Leveling issues between ciphertexts

* **Cause:** Ciphertexts at different levels being operated together
* **Solution:** Library auto-levels, but manual `leveling()` may be needed

**Problem:** Security constraint not met

* **Cause:** N too small for chosen moduli
* **Solution:** Increase M (and thus N) parameter

---

### LightPHE Common Issues

**Problem:** Cannot perform multiplication after addition

* **Cause:** Algorithm only supports one operation type
* **Solution:** Choose BFV or CKKS for multi-operation scenarios

**Problem:** Float precision loss

* **Cause:** Precision parameter too low
* **Solution:** Increase precision parameter (default: 5)

**Problem:** Large ciphertext for small messages

* **Cause:** Some algorithms (e.g., Goldwasser-Micali) have high expansion
* **Solution:** Choose more efficient algorithm (e.g., Paillier, EllipticCurve-ElGamal)

---

## Summary

The choice between BFV, CKKS, and LightPHE depends primarily on:

1. **Data Type Requirements:** Integers (BFV), Real/Complex (CKKS), or Both (LightPHE with fractionization)
2. **Operation Depth:** Single operation (LightPHE), Limited depth (BFV/CKKS)
3. **Precision Requirements:** Exact (BFV), Approximate (CKKS), Configurable (LightPHE)
4. **Implementation Complexity:** Simple (LightPHE) vs. Complex (BFV/CKKS)

**Quick Decision Rules:**

* **Need only addition or multiplication:** LightPHE
* **Need both, with integers:** BFV
* **Need both, with real numbers:** CKKS
* **Simplicity over depth:** LightPHE
* **Depth over simplicity:** BFV or CKKS

For detailed implementation guides, see:

* [BFV Usage and Examples](/pfsongzw/HE/2.2-bfv-usage-and-examples)
* [CKKS Usage and Examples](/pfsongzw/HE/3.2-ckks-usage-and-examples)
* [LightPHE API and Algorithm Support](/pfsongzw/HE/4.1-lightphe-api-and-algorithm-support)

**Sources:** [algorithms/bfv/BFV.py L1-L322](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py#L1-L322)

 [algorithms/ckks/scheme.py L1-L402](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/scheme.py#L1-L402)

 [algorithms/lightphe/__init__.py L1-L468](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L1-L468)