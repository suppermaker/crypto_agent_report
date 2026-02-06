# Low-Level Implementation

> **Relevant source files**
> * [native/src/seal/evaluator.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp)
> * [native/src/seal/evaluator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h)
> * [native/src/seal/util/dwthandler.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/dwthandler.h)
> * [native/src/seal/util/iterator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h)
> * [native/src/seal/util/ntt.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.cpp)
> * [native/src/seal/util/ntt.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.h)
> * [native/src/seal/util/polyarithsmallmod.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.cpp)
> * [native/src/seal/util/polyarithsmallmod.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.h)
> * [native/src/seal/util/rns.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp)
> * [native/src/seal/util/rns.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.h)
> * [native/src/seal/util/uintarithsmallmod.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.h)

## Purpose and Scope

This document explains the mathematical and algorithmic foundations underlying Microsoft SEAL's homomorphic operations. It covers the low-level primitives that power high-level operations like addition, multiplication, and relinearization, including:

* How polynomials are represented in memory using the Residue Number System (RNS)
* The iterator abstraction for traversing complex polynomial structures
* The flow of operations from high-level `Evaluator` methods to low-level arithmetic
* Performance optimization techniques including Barrett reduction and Intel HEXL integration

For detailed information on specific subsystems, see:

* [Residue Number System (RNS)](/pfsongzw/SEAL/5.1-residue-number-system-(rns)) for RNS representation and base conversion
* [Number Theoretic Transform (NTT)](/pfsongzw/SEAL/5.2-number-theoretic-transform-(ntt)) for fast polynomial multiplication
* [Polynomial and Modular Arithmetic](/pfsongzw/SEAL/5.3-polynomial-and-modular-arithmetic) for low-level arithmetic operations
* [Galois Automorphisms and Rotations](/pfsongzw/SEAL/5.4-galois-automorphisms-and-rotations) for rotation implementations

This page is intended for advanced users implementing custom operations or contributors optimizing SEAL's performance.

## Architectural Overview

SEAL's low-level architecture consists of layered abstractions that decompose high-level homomorphic operations into efficient arithmetic primitives. The following diagram illustrates the complete operation stack:

```mermaid
flowchart TD

subgraph Iterator_Abstraction ["Iterator Abstraction"]
end

subgraph Modular_Arithmetic ["Modular Arithmetic"]
end

subgraph RNS_System ["RNS System"]
end

subgraph Polynomial_Operations ["Polynomial Operations"]
end

subgraph HighLevel_API ["High-Level API"]
end

Evaluator["Evaluatoradd_inplace()multiply_inplace()relinearize_inplace()"]
PolyArith["PolyArithSmallModadd_poly_coeffmod()multiply_poly_scalar_coeffmod()"]
NTTOps["NTT Operationsntt_negacyclic_harvey()inverse_ntt_negacyclic_harvey()"]
RNSBase["RNSBasedecompose()compose()"]
BaseConverter["BaseConverterfast_convert()fast_convert_array()"]
RNSTool["RNSToolfastbconv_sk()fast_floor()"]
ModArith["UIntArithSmallModadd_uint_mod()multiply_uint_mod()"]
Barrett["Barrett Reductionbarrett_reduce_64()barrett_reduce_128()"]
PolyIter["PolyIterIterate over polynomials"]
RNSIter["RNSIterIterate over RNS components"]
CoeffIter["CoeffIterIterate over coefficients"]

    Evaluator --> PolyArith
    Evaluator --> NTTOps
    Evaluator --> RNSTool
    PolyArith --> RNSBase
    PolyArith --> ModArith
    NTTOps --> ModArith
    RNSTool --> BaseConverter
    RNSTool --> RNSBase
    BaseConverter --> ModArith
    RNSBase --> ModArith
    ModArith --> Barrett
    PolyArith --> PolyIter
    NTTOps --> RNSIter
    ModArith --> CoeffIter
    PolyIter --> RNSIter
    RNSIter --> CoeffIter
```

**Sources:** [native/src/seal/evaluator.cpp L1-L1000](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L1-L1000)

 [native/src/seal/util/rns.h L1-L404](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.h#L1-L404)

 [native/src/seal/util/polyarithsmallmod.h L1-L438](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.h#L1-L438)

 [native/src/seal/util/uintarithsmallmod.h L1-L456](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.h#L1-L456)

 [native/src/seal/util/iterator.h L1-L285](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L1-L285)

## Data Representation in Memory

SEAL represents ciphertext polynomials using a three-level nested structure optimized for RNS arithmetic. Understanding this memory layout is crucial for comprehending the iterator abstraction and low-level operations.

### Polynomial Storage Format

A ciphertext containing multiple RNS polynomials is stored contiguously in memory as follows:

```mermaid
flowchart TD

subgraph Ciphertext_Memory_Layout ["Ciphertext Memory Layout"]
end

Poly0["Polynomial 0(c₀)"]
RNS0_0["RNS Component 0mod q₀"]
RNS0_1["RNS Component 1mod q₁"]
RNS0_k["RNS Component kmod qₖ"]
Coeff0_0_0["coeff[0]"]
Coeff0_0_1["coeff[1]"]
Coeff0_0_N["coeff[N-1]"]
Poly1["Polynomial 1(c₁)"]
Poly2["Polynomial 2(c₂ if size=3)"]
```

**Memory Layout Details:**

* **Level 1 (Polynomials):** A ciphertext of size `K` contains `K` polynomials, each stored sequentially
* **Level 2 (RNS Components):** Each polynomial is decomposed into `L` RNS components (one per coefficient modulus `qᵢ`)
* **Level 3 (Coefficients):** Each RNS component contains `N` coefficients (where `N` is `poly_modulus_degree`)

**Total memory:** `K × L × N × sizeof(uint64_t)` bytes

**Example:** For a ciphertext with size=2, coeff_modulus_size=3, poly_modulus_degree=4096:

```
Memory layout: [c₀ mod q₀][c₀ mod q₁][c₀ mod q₂][c₁ mod q₀][c₁ mod q₁][c₁ mod q₂]
Each component: 4096 × 8 bytes = 32 KB
Total: 2 × 3 × 32 KB = 192 KB
```

**Sources:** [native/src/seal/util/iterator.h L28-L68](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L28-L68)

 [native/src/seal/evaluator.cpp L140-L146](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L140-L146)

### RNS Representation Benefits

The Residue Number System representation provides critical performance advantages:

| Aspect | Traditional Representation | RNS Representation |
| --- | --- | --- |
| Coefficient Size | Large multi-precision integers (hundreds of bits) | Native 64-bit integers |
| Modular Reduction | Expensive division operations | Cheap Barrett reduction per component |
| Parallelism | Sequential operations on large integers | Independent operations per RNS component |
| Cache Efficiency | Poor (scattered memory access) | Good (contiguous component access) |
| Modulus Switching | Complex multi-precision division | Simple dropping of last RNS component |

**Sources:** [native/src/seal/util/rns.h L22-L127](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.h#L22-L127)

 [native/src/seal/util/rns.cpp L18-L257](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L18-L257)

## The Iterator Abstraction

SEAL's iterator abstraction provides a unified interface for traversing the three-level polynomial structure. The iterator hierarchy directly mirrors the memory layout.

### Iterator Hierarchy

```mermaid
flowchart TD

subgraph Iteration_Operations ["Iteration Operations"]
end

subgraph Iterator_Construction ["Iterator Construction"]
end

CT["Ciphertext oruint64_t* pointer"]
PI["PolyIterpoly_modulus_degreecoeff_modulus_size"]
RI["RNSIterpoly_modulus_degree"]
CI["CoeffIter(aka PtrIter)"]
U64["uint64_t&single coefficient"]
PI2["Next Polynomial"]
RI2["Next RNS Component"]
CI2["Next Coefficient"]

    CT --> PI
    PI --> RI
    RI --> CI
    CI --> U64
    PI --> PI2
    RI --> RI2
    CI --> CI2
```

### Iterator Usage Patterns

**Creating Iterators:**

```
// From the Evaluator code
Ciphertext encrypted;
auto poly_iter = iter(encrypted);           // Creates PolyIter
auto rns_iter = *poly_iter;                 // Dereference to get RNSIter
auto coeff_iter = *rns_iter;                // Dereference to get CoeffIter
uint64_t& coeff = *coeff_iter;              // Dereference to get coefficient
```

**SEAL_ITERATE Macro:**

The primary way to use iterators is through the `SEAL_ITERATE` macro, which expands to `std::for_each_n` in C++17:

```
// Example from evaluator.cpp:483
SEAL_ITERATE(iter(encrypted1, encrypted1_q, encrypted1_Bsk), encrypted1_size, 
    behz_extend_base_convert_to_ntt);
```

This creates an `IterTuple<PolyIter, PolyIter, PolyIter>`, advances it `encrypted1_size` times, and calls the lambda function with the dereferenced tuple at each step.

**Sources:** [native/src/seal/util/iterator.h L36-L284](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L36-L284)

 [native/src/seal/evaluator.cpp L483-L489](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L483-L489)

 [native/src/seal/evaluator.cpp L190-L209](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L190-L209)

### IterTuple for Multi-Parameter Operations

Most low-level operations require multiple inputs (e.g., two operands and a result buffer). The `IterTuple` class zips multiple iterators together:

```mermaid
flowchart TD

subgraph IterTuple_Example ["IterTuple Example"]
end

IT["IterTuplePolyIter APolyIter BPolyIter Result"]
Tuple["std::tupleRNSIter ARNSIter BRNSIter Result>"]
RNSA["RNSIter A"]
RNSB["RNSIter B"]
RNSR["RNSIter Result"]

    IT --> Tuple
    Tuple --> RNSA
    Tuple --> RNSB
    Tuple --> RNSR
```

**Accessing Nested IterTuples:**

For nested structures, use multi-index `get<I, J, K>(...)`:

```
// From iterator.h documentation
auto I = iter(encrypted1, encrypted2);
auto J = iter(I, destination);
auto encrypted1_iter = get<0, 0>(J);  // Access nested element
auto encrypted2_iter = get<0, 1>(J);  // Innermost index first
```

**Sources:** [native/src/seal/util/iterator.h L103-L176](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L103-L176)

 [native/src/seal/evaluator.cpp L195-L233](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L195-L233)

## Operation Flow: Addition Example

To illustrate how high-level operations decompose into low-level primitives, consider the ciphertext addition operation `add_inplace(encrypted1, encrypted2)`:

### Addition Operation Stack

```mermaid
flowchart TD

A1["Evaluator::add_inplace()encrypted1, encrypted2"]
V1["Validate Parameters• Check parms_id match• Check NTT form match• Check scale match"]
BGV["BGV scheme withdifferent correctionfactors?"]
B1["balance_correction_factors()Lines 56-118• Compute e1, e2 using Extended Euclidean• Minimize |e1| + |e2|"]
M1["multiply_poly_scalar_coeffmod()• Scale encrypted1 by e1• Scale encrypted2 by e2"]
A2["add_poly_coeffmod()encrypted1, encrypted2, min_count"]
A3["For each polynomial (PolyIter)"]
A4["For each RNS component (RNSIter)"]
A5["For each coefficient (CoeffIter)"]
A6["add_uint_mod()operand1, operand2, modulus"]
A7["result = operand1 + operand2SEAL_COND_SELECT()Lines 114-130"]

    A1 --> V1
    V1 --> BGV
    BGV --> B1
    B1 --> M1
    BGV --> A2
    M1 --> A2
    A2 --> A3
    A3 --> A4
    A4 --> A5
    A5 --> A6
    A6 --> A7
```

**Sources:** [native/src/seal/evaluator.cpp L155-L240](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L155-L240)

 [native/src/seal/evaluator.cpp L56-L118](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L56-L118)

 [native/src/seal/util/polyarithsmallmod.cpp L43-L86](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.cpp#L43-L86)

 [native/src/seal/util/uintarithsmallmod.h L114-L130](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.h#L114-L130)

### Code Flow Detail

**Step 1: High-Level Validation** ([evaluator.cpp L155-L177](https://github.com/pfsongzw/SEAL/blob/c9c807c3/evaluator.cpp#L155-L177)

)

```
Evaluator::add_inplace checks:
- Metadata validity
- Parameter ID match (same modulus chain level)
- NTT form consistency
- Scale match (for CKKS)
```

**Step 2: BGV Correction Factor Handling** ([evaluator.cpp L197-L215](https://github.com/pfsongzw/SEAL/blob/c9c807c3/evaluator.cpp#L197-L215)

)

```
If correction factors differ (BGV scheme):
- Call balance_correction_factors() to compute balanced multipliers
- Scale both ciphertexts by their respective factors
- Recursively call add_inplace with balanced values
```

**Step 3: Polynomial Addition** ([evaluator.cpp

222](https://github.com/pfsongzw/SEAL/blob/c9c807c3/evaluator.cpp#L222-L222)

)

```
add_poly_coeffmod(encrypted1, encrypted2, min_count, coeff_modulus, encrypted1)
├─ Iterates over polynomials using PolyIter
└─ For each polynomial, calls RNS-level addition
```

**Step 4: RNS Component Addition** ([polyarithsmallmod.h L166-L197](https://github.com/pfsongzw/SEAL/blob/c9c807c3/polyarithsmallmod.h#L166-L197)

)

```
add_poly_coeffmod(RNSIter, RNSIter, coeff_modulus_size, modulus, RNSIter)
├─ Iterates over RNS components
└─ For each component, calls coefficient-level addition
```

**Step 5: Coefficient-Level Addition** ([polyarithsmallmod.cpp L43-L86](https://github.com/pfsongzw/SEAL/blob/c9c807c3/polyarithsmallmod.cpp#L43-L86)

)

```
add_poly_coeffmod(CoeffIter, CoeffIter, coeff_count, modulus, CoeffIter)
├─ Uses SEAL_ITERATE macro
├─ For each coefficient: add_uint_mod(c1[i], c2[i], modulus)
└─ Result: sum = (c1[i] + c2[i]) mod modulus
```

**Step 6: Modular Addition Primitive** ([uintarithsmallmod.h L114-L130](https://github.com/pfsongzw/SEAL/blob/c9c807c3/uintarithsmallmod.h#L114-L130)

)

```
add_uint_mod(operand1, operand2, modulus):
├─ operand1 += operand2  (native 64-bit addition)
└─ SEAL_COND_SELECT(operand1 >= modulus.value(), 
                    operand1 - modulus.value(), 
                    operand1)
   // Branchless conditional subtraction
```

**Sources:** [native/src/seal/evaluator.cpp L155-L240](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L155-L240)

 [native/src/seal/util/polyarithsmallmod.cpp L43-L86](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.cpp#L43-L86)

 [native/src/seal/util/polyarithsmallmod.h L166-L197](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.h#L166-L197)

 [native/src/seal/util/uintarithsmallmod.h L114-L130](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.h#L114-L130)

## Operation Flow: Multiplication Example

Multiplication is significantly more complex than addition, involving NTT transforms, base extensions, and multiple temporary allocations. The BFV multiplication demonstrates the full power of SEAL's low-level architecture.

### BFV Multiplication Stack (BEHZ Algorithm)

```mermaid
flowchart TD

M1["Evaluator::bfv_multiply()encrypted1, encrypted2"]
M2["Setup RNS Bases• base_q (coefficient modulus)• base_Bsk (auxiliary base)• base_Bsk_m_tilde (extended base)"]
M3["BEHZ Step 1-3:behz_extend_base_convert_to_ntt"]
M31["For each input polynomial:"]
M32[""]
M33[""]
M34[""]
M35[""]
M4["BEHZ Step 4:Dyadic Multiplication"]
M41["For output polynomial i:"]
M42["Compute c_i = Σ(c1_j × c2_{i-j})dyadic_product_coeffmod()"]
M43["In both base q and base Bsk"]
M5["BEHZ Step 5:Inverse NTT"]
M51["inverse_ntt_negacyclic_harvey_lazy()in base q"]
M52["inverse_ntt_negacyclic_harvey_lazy()in base Bsk"]
M6["BEHZ Step 6-8"]
M61[""]
M62[""]
M63[""]

    M1 --> M2
    M2 --> M3
    M3 --> M31
    M31 --> M32
    M32 --> M33
    M33 --> M34
    M34 --> M35
    M35 --> M4
    M4 --> M41
    M41 --> M42
    M42 --> M43
    M43 --> M5
    M5 --> M51
    M51 --> M52
    M52 --> M6
    M6 --> M61
    M61 --> M62
    M62 --> M63
```

**Sources:** [native/src/seal/evaluator.cpp L395-L567](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L395-L567)

 [native/src/seal/util/rns.cpp L1-L765](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L1-L765)

### Key Components in BFV Multiplication

**Base Extension** ([evaluator.cpp L456-L474](https://github.com/pfsongzw/SEAL/blob/c9c807c3/evaluator.cpp#L456-L474)

)

The BEHZ algorithm requires converting polynomials from base `q` to extended base `Bsk ∪ {m_tilde}`:

```
fastbconv_m_tilde(input_q, output_Bsk_m_tilde):
├─ Uses BaseConverter with precomputed punctured products
├─ Implements Chinese Remainder Theorem (CRT)
└─ Output valid in extended base for Montgomery reduction
```

**Montgomery Reduction** ([evaluator.cpp

469](https://github.com/pfsongzw/SEAL/blob/c9c807c3/evaluator.cpp#L469-L469)

)

Remove extra multiples of `q` after base extension:

```
sm_mrq(input_Bsk_m_tilde, output_Bsk):
├─ Multiply by precomputed -q^(-1) mod m_tilde
├─ Add multiple of q to make result divisible by m_tilde
└─ Divide by m_tilde, leaving result in base Bsk
```

**Dyadic Product** ([evaluator.cpp L518-L540](https://github.com/pfsongzw/SEAL/blob/c9c807c3/evaluator.cpp#L518-L540)

)

Compute element-wise product of two polynomials in NTT form:

```
dyadic_product_coeffmod(poly1_NTT, poly2_NTT, coeff_count, modulus, result):
├─ For each coefficient i:
│  ├─ multiply_uint64(poly1[i], poly2[i], temp128)
│  └─ barrett_reduce_128(temp128, modulus)
└─ Result: polynomial product in NTT domain
```

**Fast Floor** ([evaluator.cpp

562](https://github.com/pfsongzw/SEAL/blob/c9c807c3/evaluator.cpp#L562-L562)

)

Compute `⌊result / q⌋` efficiently:

```
fast_floor(input_q_Bsk, output_Bsk):
├─ Use precomputed prod(B) mod q
├─ Perform fast base conversion q → Bsk
└─ Subtract and divide to get floor result
```

**Sources:** [native/src/seal/evaluator.cpp L395-L567](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L395-L567)

 [native/src/seal/util/rns.cpp L402-L539](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L402-L539)

 [native/src/seal/util/polyarithsmallmod.cpp L226-L284](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.cpp#L226-L284)

## Performance Optimizations

SEAL employs several critical optimizations at the low-level to achieve practical performance for homomorphic encryption.

### Barrett Reduction

Barrett reduction is the fundamental modular reduction technique used throughout SEAL. It avoids expensive division operations by using precomputed constants.

**Standard Barrett Reduction** ([uintarithsmallmod.h L211-L230](https://github.com/pfsongzw/SEAL/blob/c9c807c3/uintarithsmallmod.h#L211-L230)

)

For reducing a 64-bit value modulo a 63-bit modulus:

```
barrett_reduce_64(input, modulus):
├─ Precomputed: const_ratio = ⌊2^128 / modulus⌋
├─ Multiply: tmp = (input × const_ratio[1]) >> 64
├─ Subtract: result = input - (tmp × modulus.value())
└─ Conditional: result >= modulus ? result - modulus : result
```

**128-bit Barrett Reduction** ([uintarithsmallmod.h L167-L204](https://github.com/pfsongzw/SEAL/blob/c9c807c3/uintarithsmallmod.h#L167-L204)

)

For reducing a 128-bit product:

```
barrett_reduce_128(input[2], modulus):
├─ Compute quotient approximation using const_ratio
├─ Multiply quotient by modulus
├─ Subtract to get remainder
└─ At most one additional subtraction needed
```

**Optimized Multiply-Mod** ([uintarithsmallmod.h L292-L306](https://github.com/pfsongzw/SEAL/blob/c9c807c3/uintarithsmallmod.h#L292-L306)

)

Using precomputed `MultiplyUIntModOperand`:

```
struct MultiplyUIntModOperand {
    uint64_t operand;    // The value
    uint64_t quotient;   // Precomputed (operand << 64) / modulus
};

multiply_uint_mod(x, y_precomputed, modulus):
├─ tmp1 = (x × y.quotient) >> 64
├─ tmp2 = (y.operand × x) - (tmp1 × modulus)
└─ Conditional subtract if tmp2 >= modulus
```

This reduces multiplication-modulo from ~20 cycles to ~10 cycles on modern CPUs.

**Sources:** [native/src/seal/util/uintarithsmallmod.h L167-L306](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.h#L167-L306)

### Lazy Reduction

Many operations can be performed with results in the range `<FileRef file-url="https://github.com/pfsongzw/SEAL/blob/c9c807c3/0, 2×modulus)` rather than fully reduced to `[0, modulus)`. This saves conditional subtractions.\n\n**Lazy Modular Multiplication** ([uintarithsmallmod.h#L313-L326" min=313 max=326 file-path="0, 2×modulus)`rather than fully reduced to`[0, modulus)`. This saves conditional subtractions.\n\n**Lazy Modular Multiplication** ([uintarithsmallmod.h">Hii)

```
multiply_uint_mod_lazy(x, y, modulus):
├─ Compute product without final conditional subtraction
└─ Result in <FileRef file-url="https://github.com/pfsongzw/SEAL/blob/c9c807c3/0, 2×modulus), not [0, modulus)\n```\n\n**Lazy NTT** ([ntt.cpp#L195-L212" min=195 max=212 file-path="0, 2×modulus), not [0, modulus)\n```\n\n**Lazy NTT** ([ntt.cpp">Hii</FileRef> <FileRef file-url="https://github.com/pfsongzw/SEAL/blob/c9c807c3/ntt.h#L195-L213" min=195 max=213 file-path="ntt.h">Hii</FileRef>)
```

ntt_negacyclic_harvey_lazy(operand, tables):
├─ Performs NTT without final reduction passes
├─ Outputs coefficients in [0, 2×modulus)\n└─ Sufficient for subsequent operations\n```\n\n**Guard Operation** ([dwthandler.h

58-61](https://github.com/pfsongzw/SEAL/blob/c9c807c3/0, 2×modulus)\n└─ Sufficient for subsequent operations\n```\n\n**Guard Operation** ([dwthandler.h#L58-L61)

)

The `guard()` operation conditionally reduces lazy values:

```
guard(a):
├─ If a >= 2×modulus: return a - 2×modulus
└─ Else: return a
```

Guards are strategically placed to prevent overflow while minimizing reductions.

**Sources:** [native/src/seal/util/uintarithsmallmod.h L313-L326](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.h#L313-L326)

 [native/src/seal/util/ntt.cpp L195-L212](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.cpp#L195-L212)

 [native/src/seal/util/dwthandler.h L58-L61](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/dwthandler.h#L58-L61)

### Intel HEXL Integration

When compiled with `SEAL_USE_INTEL_HEXL`, SEAL delegates key operations to Intel's Homomorphic Encryption Acceleration Library (HEXL) for hardware-optimized performance.

**HEXL Operation Dispatch**

```mermaid
flowchart TD

subgraph Native_Path ["Native Path"]
end

subgraph HEXL_Path ["HEXL Path"]
end

subgraph Conditional_Compilation ["Conditional Compilation"]
end

subgraph SEAL_Operation ["SEAL Operation"]
end

OP["ntt_negacyclic_harvey()ordyadic_product_coeffmod()oradd_poly_coeffmod()"]
HEXL["#ifdefSEAL_USE_INTEL_HEXL"]
HOP["intel::hexl::NTT::ComputeForward()orintel::hexl::EltwiseMultMod()orintel::hexl::EltwiseAddMod()"]
AVX512["AVX-512 vectorizedimplementation"]
NOP["SEAL nativeimplementationusing SEAL_ITERATE"]

    HOP --> AVX512
    OP --> HEXL
    HEXL --> HOP
    HEXL --> NOP
```

**HEXL Operations** ([polyarithsmallmod.cpp L35-L40](https://github.com/pfsongzw/SEAL/blob/c9c807c3/polyarithsmallmod.cpp#L35-L40)

 [polyarithsmallmod.cpp L67-L68](https://github.com/pfsongzw/SEAL/blob/c9c807c3/polyarithsmallmod.cpp#L67-L68)

 [polyarithsmallmod.cpp L252-L253](https://github.com/pfsongzw/SEAL/blob/c9c807c3/polyarithsmallmod.cpp#L252-L253)

)

| SEAL Function | HEXL Equivalent | Performance Gain |
| --- | --- | --- |
| `add_poly_coeffmod` | `EltwiseAddMod` | 2-4× speedup |
| `dyadic_product_coeffmod` | `EltwiseMultMod` | 3-5× speedup |
| `ntt_negacyclic_harvey` | `NTT::ComputeForward` | 4-8× speedup |
| `modulo_poly_coeffs` | `EltwiseReduceMod` | 2-3× speedup |

**HEXL NTT Caching** ([ntt.cpp L149-L185](https://github.com/pfsongzw/SEAL/blob/c9c807c3/ntt.cpp#L149-L185)

)

HEXL NTT objects are cached in a thread-safe map:

```
get_ntt(N, modulus, root):
├─ Check cache with ReaderWriterLock
├─ If not found, acquire write lock and create
├─ NTT object contains precomputed twiddle factors
└─ Reused across multiple transforms with same parameters
```

**Sources:** [native/src/seal/util/polyarithsmallmod.cpp L35-L284](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.cpp#L35-L284)

 [native/src/seal/util/ntt.cpp L149-L222](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.cpp#L149-L222)

### Memory Access Patterns

SEAL's iterator abstraction and data layout are designed for optimal cache utilization.

**Coalesced Access with SEAL_ITERATE** ([evaluator.cpp L634-L662](https://github.com/pfsongzw/SEAL/blob/c9c807c3/evaluator.cpp#L634-L662)

)

The `SEAL_ITERATE` macro with iterator tuples creates coalesced memory access:

```
// CKKS multiplication with tiled access for L1 cache efficiency
size_t tile_size = min(coeff_count, 256);  // Fit in L1 cache

SEAL_ITERATE(coeff_modulus, coeff_modulus_size, [&](auto I) {
    SEAL_ITERATE(iter(size_t(0)), num_tiles, [&](auto J) {
        // Process tile_size coefficients at a time
        // All operands fit in L1 cache simultaneously
        dyadic_product_coeffmod(
            encrypted1_0_iter[0], encrypted2_0_iter[0], 
            tile_size, I, encrypted1_0_iter[0]);
        // ...
    });
});
```

**Cache-Friendly Loop Unrolling** ([dwthandler.h L137-L158](https://github.com/pfsongzw/SEAL/blob/c9c807c3/dwthandler.h#L137-L158)

)

The DWT handler unrolls loops by factor of 4 when `gap >= 4`:

```
for (size_t j = 0; j < gap; j += 4) {
    // Process 4 elements per iteration
    // Reduces loop overhead
    // Enables better instruction pipelining
}
```

**Sources:** [native/src/seal/evaluator.cpp L604-L662](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L604-L662)

 [native/src/seal/util/dwthandler.h L110-L163](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/dwthandler.h#L110-L163)

## Summary

SEAL's low-level implementation demonstrates a carefully designed hierarchy:

1. **Data Representation**: RNS form with nested polynomial structure enables efficient 64-bit arithmetic
2. **Iterator Abstraction**: Three-level hierarchy (`PolyIter` → `RNSIter` → `CoeffIter`) provides clean traversal
3. **Operation Decomposition**: High-level operations systematically decompose into optimized primitives
4. **Performance Optimizations**: Barrett reduction, lazy reduction, HEXL integration, and cache-aware access patterns

This architecture achieves practical performance for homomorphic encryption while maintaining code clarity through the iterator abstraction. The following subsections provide detailed coverage of each component:

* [RNS System](/pfsongzw/SEAL/5.1-residue-number-system-(rns)): Base representation, conversion algorithms, and CRT
* [NTT Operations](/pfsongzw/SEAL/5.2-number-theoretic-transform-(ntt)): Fast polynomial multiplication and DWT implementation
* [Modular Arithmetic](/pfsongzw/SEAL/5.3-polynomial-and-modular-arithmetic): Low-level primitives and optimization techniques
* [Galois Automorphisms](/pfsongzw/SEAL/5.4-galois-automorphisms-and-rotations): Rotation implementation and permutation tables

**Sources:** [native/src/seal/evaluator.cpp L1-L1000](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L1-L1000)

 [native/src/seal/util/rns.cpp L1-L765](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L1-L765)

 [native/src/seal/util/iterator.h L1-L285](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L1-L285)

 [native/src/seal/util/polyarithsmallmod.cpp L1-L372](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.cpp#L1-L372)

 [native/src/seal/util/uintarithsmallmod.h L1-L456](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.h#L1-L456)

 [native/src/seal/util/ntt.cpp L1-L400](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.cpp#L1-L400)

 [native/src/seal/util/dwthandler.h L1-L363](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/dwthandler.h#L1-L363)