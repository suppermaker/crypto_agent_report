# BFV Mathematical Foundation

> **Relevant source files**
> * [algorithms/bfv/generate_prime.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py)
> * [algorithms/bfv/helper.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py)
> * [algorithms/bfv/ntt.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py)
> * [algorithms/bfv/poly.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py)

## Purpose and Scope

This document provides an overview of the mathematical primitives and utilities that form the foundation of the BFV homomorphic encryption scheme implementation. The BFV core operations (covered in [BFV Core Implementation](/pfsongzw/HE/2.1-bfv-core-implementation)) rely on these mathematical components for polynomial arithmetic, efficient computation via Number Theoretic Transform (NTT), parameter generation, and cryptographic prime number generation.

The mathematical foundation consists of four main components:

* **Polynomial arithmetic** ([Poly Class](/pfsongzw/HE/2.3.1-polynomial-arithmetic-(poly-class))) for operations on polynomials in coefficient and NTT domains
* **Number Theoretic Transform** ([NTT](/pfsongzw/HE/2.3.2-number-theoretic-transform-(ntt))) for O(n log n) polynomial multiplication
* **Helper utilities** ([Helper Utilities](/pfsongzw/HE/2.3.3-helper-utilities)) for parameter generation and modular arithmetic
* **Prime number generation** ([Prime Number Generation](/pfsongzw/HE/2.3.4-prime-number-generation)) for cryptographic parameter setup

## Mathematical Components Architecture

The following diagram illustrates the structure of the mathematical foundation layer and how its components relate to each other:

```mermaid
flowchart TD

Poly["Poly Class(poly.py)"]
NTT_Func["NTT Functions(ntt.py)"]
Helper["Helper Module(helper.py)"]
Prime["Prime Generation(generate_prime.py)"]
PolyOps["Polynomial Operations:add, sub, mul, mod"]
Transform["Domain Transformation:toNTT(), toPOL()"]
NTT_Core["NTT/INTT:Fast Transform"]
BitRev["Bit Reversal:indexReverse()"]
ModArith["Modular Arithmetic:modinv(), gcd()"]
ParamGen["Parameter Generation:ParamGen(), GetProperPrime()"]
RootFind["Root Finding:FindPrimitiveRoot()"]
PrimalityTest["Primality Testing:miller_rabin(), is_prime()"]
PrimeGen["Prime Generation:generate_large_prime()"]

    Poly -->|uses| PolyOps
    Poly -->|uses| Transform
    Helper -->|uses| ModArith
    Helper -->|uses| ParamGen
    Helper -->|uses| RootFind
    Helper --> BitRev
    Prime --> PrimalityTest
    Prime --> PrimeGen
subgraph Core_Capabilities ["Core Capabilities"]
    PolyOps
    Transform
    NTT_Core
    BitRev
    ModArith
    ParamGen
    RootFind
    PrimalityTest
    PrimeGen
    ParamGen -->|uses| PrimeGen
    ParamGen -->|uses| RootFind
    RootFind -->|uses| ModArith
end

subgraph Mathematical_Foundation_Layer ["Mathematical Foundation Layer"]
    Poly
    NTT_Func
    Helper
    Prime
end
```

**Sources:** [algorithms/bfv/poly.py L1-L145](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L1-L145)

 [algorithms/bfv/ntt.py L1-L68](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L1-L68)

 [algorithms/bfv/helper.py L1-L122](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L1-L122)

 [algorithms/bfv/generate_prime.py L1-L85](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L1-L85)

## Polynomial Representation and the Poly Class

The `Poly` class [algorithms/bfv/poly.py L6-L144](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L6-L144)

 encapsulates polynomial operations in the ring R_q = Z_q[x]/(x^n + 1), where n is a power of 2 and q is a prime modulus. This ring structure is fundamental to lattice-based cryptography schemes like BFV.

### Poly Class Structure

| Attribute | Type | Description |
| --- | --- | --- |
| `n` | int | Polynomial degree (must be power of 2) |
| `q` | int | Modulus for coefficients |
| `np` | list | NTT parameters [w, w_inv, psi, psi_inv] as tables |
| `F` | list | Coefficient array (length n) |
| `inNTT` | bool | Domain indicator (False=coefficient, True=NTT) |

### Key Operations

The `Poly` class implements operator overloading for intuitive polynomial arithmetic:

| Operation | Method | Domain Requirements | Complexity |
| --- | --- | --- | --- |
| Addition | `__add__` | Same domain, same modulus | O(n) |
| Subtraction | `__sub__` | Same domain, same modulus | O(n) |
| Multiplication | `__mul__` | Same domain, same modulus | O(n) in NTT, O(n log n) in coefficient |
| Modular reduction | `__mod__` | Any | O(n) |
| Negation | `__neg__` | Any | O(n) |

**Sources:** [algorithms/bfv/poly.py L35-L94](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L35-L94)

### Polynomial Multiplication Strategy

The multiplication operation [algorithms/bfv/poly.py L57-L94](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L57-L94)

 uses different strategies based on the domain:

```mermaid
flowchart TD

S1["Multiply by psi_table"]
Input["Input: poly_a, poly_b"]
Check["inNTT?"]
CoeffMul["Coefficient-wisemultiplicationO(n)"]
FullMul["Full polynomialmultiplicationvia NTT"]
Output["Output: poly_c"]
S2["Apply NTT(w_table)"]
S3["Coefficient-wise multiply"]
S4["Apply INTT(wv_table)"]
S5["Multiply by psiv_table"]

    FullMul -->|No| S1
    S5 --> Output
subgraph Polynomial_Multiplication_Flow ["Polynomial Multiplication Flow"]
    Input
    Check
    CoeffMul
    FullMul
    Output
    Input -->|No| Check
    Check -->|No| CoeffMul
    Check -->|No| FullMul
    CoeffMul --> Output
    FullMul -->|No| Output
end

subgraph NTT_Multiplication_Steps ["NTT Multiplication Steps"]
    S1
    S2
    S3
    S4
    S5
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
end
```

**NTT Domain Multiplication** [algorithms/bfv/poly.py L69-L71](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L69-L71)

: When both operands are in NTT domain, multiplication is element-wise: `c[i] = (a[i] * b[i]) % q`.

**Coefficient Domain Multiplication** [algorithms/bfv/poly.py L72-L93](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L72-L93)

: When operands are in coefficient domain, the implementation:

1. Multiplies each polynomial by `psi_table` element-wise
2. Transforms to NTT domain using `NTT()`
3. Performs element-wise multiplication in NTT domain
4. Transforms back using `INTT()`
5. Multiplies result by `psiv_table` to complete the operation

This achieves O(n log n) complexity instead of O(n²) for naive polynomial multiplication.

**Sources:** [algorithms/bfv/poly.py L57-L94](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L57-L94)

 [algorithms/bfv/ntt.py L13-L66](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L13-L66)

## Number Theoretic Transform (NTT)

The NTT module [algorithms/bfv/ntt.py L1-L68](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L1-L68)

 implements fast polynomial multiplication using the Number Theoretic Transform, which is the discrete Fourier transform over finite fields. This is analogous to using FFT for integer multiplication but works in modular arithmetic.

### NTT Algorithm

The `NTT()` function [algorithms/bfv/ntt.py L13-L37](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L13-L37)

 implements the iterative Cooley-Tukey algorithm with the following structure:

```mermaid
flowchart TD

OuterLoop["for i in range(v)(log n iterations)"]
Input["Input: A (coefficient array)W_table (root of unity powers)q (modulus)"]
Init["Copy input: B = ACalculate v = log₂(n)"]
MiddleLoop["for j in range(2^i)(butterfly groups)"]
InnerLoop["for k in range(2^(v-i-1))(butterflies per group)"]
Butterfly["Butterfly Operation:s = j*2^(v-i) + kt = s + 2^(v-i-1)w = W_table[(2^i)*k]B[s] = (B[s] + B[t]) mod qB[t] = ((B[s] - B[t]) * w) mod q"]
BitRev["Bit-Reverse Permutation:indexReverse(B, v)"]
Output["Output: B (NTT domain)"]

    Init --> OuterLoop
    Butterfly --> BitRev
subgraph NTT_Transform_Process ["NTT Transform Process"]
    Input
    Init
    BitRev
    Output
    Input --> Init
    BitRev --> Output
end

subgraph Triple_Nested_Loop ["Triple Nested Loop"]
    OuterLoop
    MiddleLoop
    InnerLoop
    Butterfly
    OuterLoop --> MiddleLoop
    MiddleLoop --> InnerLoop
    InnerLoop --> Butterfly
end
```

**Sources:** [algorithms/bfv/ntt.py L13-L37](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L13-L37)

### INTT Algorithm

The `INTT()` function [algorithms/bfv/ntt.py L39-L66](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L39-L66)

 performs the inverse transform with an additional scaling step:

1. Applies the same butterfly operations as NTT [algorithms/bfv/ntt.py L45-L59](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L45-L59)
2. Performs bit-reversal permutation [algorithms/bfv/ntt.py 60](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L60-L60)
3. Multiplies each coefficient by n^(-1) mod q [algorithms/bfv/ntt.py L62-L64](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L62-L64)

The inverse scaling ensures that `INTT(NTT(A)) = A`.

**Sources:** [algorithms/bfv/ntt.py L39-L66](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L39-L66)

### Bit-Reversal Permutation

The `indexReverse()` function [algorithms/bfv/helper.py L34-L40](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L34-L40)

 reorganizes array elements based on bit-reversed indices, which is required for the iterative NTT algorithm. For example, with n=8 (v=3 bits):

| Original Index | Binary | Bit-Reversed | New Index |
| --- | --- | --- | --- |
| 0 | 000 | 000 | 0 |
| 1 | 001 | 100 | 4 |
| 2 | 010 | 010 | 2 |
| 3 | 011 | 110 | 6 |
| 4 | 100 | 001 | 1 |
| 5 | 101 | 101 | 5 |
| 6 | 110 | 011 | 3 |
| 7 | 111 | 111 | 7 |

**Sources:** [algorithms/bfv/helper.py L29-L40](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L29-L40)

## Parameter Generation and Helper Utilities

The helper module [algorithms/bfv/helper.py L1-L122](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L1-L122)

 provides utilities for BFV parameter setup and modular arithmetic operations.

### Modular Arithmetic Utilities

| Function | Purpose | Algorithm |
| --- | --- | --- |
| `egcd(a, b)` | Extended Euclidean algorithm | Returns (gcd, x, y) where ax + by = gcd |
| `modinv(a, m)` | Modular inverse | Computes a^(-1) mod m using egcd |
| `gcd(n1, n2)` | Greatest common divisor | Euclidean algorithm |

**Sources:** [algorithms/bfv/helper.py L6-L26](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L6-L26)

### Parameter Generation Workflow

The `ParamGen()` function [algorithms/bfv/helper.py L111-L121](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L111-L121)

 orchestrates the generation of BFV parameters given polynomial degree n and desired modulus bit-length logq:

[ERROR_PROCESSING_ELEMENT: PRE]

**Sources:** [algorithms/bfv/helper.py L78-L121](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L78-L121)

### NTT-Friendly Prime Search

The `GetProperPrime()` function [algorithms/bfv/helper.py L78-L87](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L78-L87)

 finds a prime q such that:

* q has approximately logq bits
* q ≡ 1 (mod 2n), ensuring that q-1 is divisible by 2n

This condition guarantees the existence of a 2n-th root of unity in Z_q*, which is required for NTT operations.

The algorithm starts with `value = 2^logq - 2n + 1` and decrements by `2n` until a prime is found or it drops below the lower bound `2^(logq-1)`.

**Sources:** [algorithms/bfv/helper.py L78-L87](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L78-L87)

### Primitive Root Finding

The `FindPrimitiveRoot()` function [algorithms/bfv/helper.py L90-L108](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L90-L108)

 searches for a primitive 2n-th root of unity:

1. Computes `g = (q-1) // (2n)`
2. Verifies that q-1 is divisible by 2n [algorithms/bfv/helper.py L93-L94](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L93-L94)
3. Randomly samples elements a ∈ [2, q-1] and computes `b = a^g mod q` [algorithms/bfv/helper.py L100-L101](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L100-L101)
4. Checks if b is a 2n-th root of unity using `isrootofunity()` [algorithms/bfv/helper.py 103](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L103-L103)
5. Returns the first valid root found, or 0 after 100 attempts

The `isrootofunity()` function [algorithms/bfv/helper.py L69-L75](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L69-L75)

 verifies that `w^(m/2) ≡ -1 (mod q)`, which is the defining property of an m-th root of unity.

**Sources:** [algorithms/bfv/helper.py L69-L108](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L69-L108)

## Cryptographic Prime Generation

The prime generation module [algorithms/bfv/generate_prime.py L1-L85](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L1-L85)

 implements probabilistic primality testing for generating large cryptographic primes.

### Miller-Rabin Primality Test

The `miller_rabin()` function [algorithms/bfv/generate_prime.py L19-L42](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L19-L42)

 implements the Miller-Rabin probabilistic primality test:

```mermaid
flowchart TD

Input["Input: p (candidate), s (security parameter)"]
Decompose["Decompose p-1:Find u, r such thatp-1 = 2^u * r(r is odd)"]
LoopStart["Repeat s times"]
Sample["Sample random a ∈ [2, p-2]"]
Compute["Compute z = a^r mod p"]
Check1["z = 1 orz = p-1?"]
InnerLoop["For j = 0 to u-2:"]
Check2["z = p-1?"]
Square["z = z^2 mod p"]
Check3["z = 1?"]
ReturnFalse["Return False(composite)"]
CheckFinal["z = p-1?"]
ReturnTrue["Return True(probably prime)"]
subgraph MillerRabin_Algorithm ["Miller-Rabin Algorithm"]
    Input
    Decompose
    LoopStart
    Sample
    Compute
    Check1
    InnerLoop
    Check2
    Square
    Check3
    ReturnFalse
    CheckFinal
    ReturnTrue
    Input --> Decompose
    Decompose --> LoopStart
    LoopStart -->|All pass| Sample
    Sample -->|Yes| Compute
    Compute --> Check1
    Check1 -->|Yes| LoopStart
    Check1 -->|No| InnerLoop
    InnerLoop -->|No| Check2
    Check2 --> LoopStart
    Check2 -->|No| Square
    Square --> Check3
    Check3 -->|Yes| ReturnFalse
    Check3 -->|No| Check2
    InnerLoop --> CheckFinal
    CheckFinal --> LoopStart
    CheckFinal -->|No| ReturnFalse
    LoopStart -->|All pass| ReturnTrue
end
```

The algorithm achieves error probability of at most 2^(-2s). With the default s=11, the probability of incorrectly identifying a composite as prime is less than 2^(-22) ≈ 2.4 × 10^(-7).

**Sources:** [algorithms/bfv/generate_prime.py L19-L42](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L19-L42)

### Composite Filtering

The `is_prime()` function [algorithms/bfv/generate_prime.py L45-L67](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L45-L67)

 first filters candidates using trial division:

1. Checks if n is even [algorithms/bfv/generate_prime.py 60](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L60-L60)
2. Tests divisibility by small primes up to 997 [algorithms/bfv/generate_prime.py L49-L65](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L49-L65)
3. Only invokes expensive Miller-Rabin test if candidate passes initial checks [algorithms/bfv/generate_prime.py 66](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L66-L66)

This optimization significantly reduces the number of Miller-Rabin invocations, as most composites are quickly eliminated.

**Sources:** [algorithms/bfv/generate_prime.py L45-L67](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L45-L67)

### Large Prime Generation

The `generate_large_prime()` function [algorithms/bfv/generate_prime.py L69-L84](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L69-L84)

 generates k-bit primes:

1. Computes maximum attempts: `r = 100 * (log₂(k) + 1)` [algorithms/bfv/generate_prime.py 76](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L76-L76)
2. Randomly samples k-bit candidates [algorithms/bfv/generate_prime.py 80](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L80-L80)
3. Tests each candidate with `is_prime()` [algorithms/bfv/generate_prime.py 82](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L82-L82)
4. Returns first prime found or raises exception after max attempts [algorithms/bfv/generate_prime.py 84](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L84-L84)

The number of attempts is based on the prime number theorem, which states that the density of primes near n is approximately 1/ln(n).

**Sources:** [algorithms/bfv/generate_prime.py L69-L84](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L69-L84)

## Integration with BFV Core

The following diagram shows how the mathematical foundation components are utilized by the BFV core implementation:

```mermaid
flowchart TD

BFV["BFV Class"]
KeyGen["Key Generation"]
Encrypt["Encryption"]
HomOps["Homomorphic Operations"]
Relin["Relinearization"]
Poly["Poly Class"]
NTT["NTT/INTT"]
ParamGen["ParamGen()"]
Helper["Helper utilities"]
PrimeGen["generate_large_prime()"]

    KeyGen -->|creates sk, pk, rlk| Poly
    Encrypt -->|creates ciphertexts| Poly
    HomOps -->|add, sub, mul| Poly
    Relin -->|applies rlk| Poly
    BFV -->|creates sk, pk, rlk| ParamGen
subgraph Mathematical_Foundation ["Mathematical Foundation"]
    Poly
    NTT
    ParamGen
    Helper
    PrimeGen
    ParamGen -->|finds primes| PrimeGen
    ParamGen -->|finds roots| Helper
    Poly -->|multiplication| NTT
    Poly -->|toNTT/toPOL| NTT
    NTT -->|bit reversal| Helper
end

subgraph BFV_Core_Layer ["BFV Core Layer"]
    BFV
    KeyGen
    Encrypt
    HomOps
    Relin
    BFV -->|creates sk, pk, rlk| KeyGen
    BFV -->|creates ciphertexts| Encrypt
    BFV -->|add, sub, mul| HomOps
    BFV -->|applies rlk| Relin
end
```

The mathematical foundation provides:

* **Polynomial arithmetic** for all ciphertext and key operations
* **NTT optimization** for efficient multiplication (critical for homomorphic operations)
* **Parameter generation** to establish cryptographic parameters during BFV initialization
* **Prime generation** for creating secure moduli

For detailed information on how these components are used in cryptographic operations, see [BFV Core Implementation](/pfsongzw/HE/2.1-bfv-core-implementation).

**Sources:** [algorithms/bfv/poly.py L1-L145](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L1-L145)

 [algorithms/bfv/ntt.py L1-L68](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/ntt.py#L1-L68)

 [algorithms/bfv/helper.py L1-L122](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L1-L122)

 [algorithms/bfv/generate_prime.py L1-L85](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L1-L85)