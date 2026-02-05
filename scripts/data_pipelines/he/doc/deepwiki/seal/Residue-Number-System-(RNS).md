# Residue Number System (RNS)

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
> * [native/src/seal/util/uintarithsmallmod.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.cpp)
> * [native/src/seal/util/uintarithsmallmod.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.h)

## Purpose and Scope

This page explains the Residue Number System (RNS) representation and its critical role in Microsoft SEAL's performance. RNS enables efficient arithmetic on large integers by representing them modulo multiple small primes, allowing operations to be performed in parallel on smaller values. This document covers the `RNSBase`, `BaseConverter`, and `RNSTool` classes that implement RNS arithmetic and base conversion using the Chinese Remainder Theorem (CRT).

For information on how RNS interacts with polynomial arithmetic, see [Polynomial and Modular Arithmetic](/pfsongzw/SEAL/5.3-polynomial-and-modular-arithmetic). For details on the NTT transform that operates on RNS components, see [Number Theoretic Transform](/pfsongzw/SEAL/5.2-number-theoretic-transform-(ntt)).

## Why RNS? Performance Motivation

Homomorphic encryption operations work with polynomials whose coefficients are large integers, often hundreds of bits wide. Direct arithmetic on such large integers is expensive. RNS provides a solution by decomposing these large integers into residues modulo several smaller coprime moduli.

**Key Advantages:**

* **Parallelism**: Operations on different RNS components are independent and can be parallelized
* **Efficiency**: Modular operations with 60-bit primes fit in native 64-bit arithmetic
* **Avoids Multi-Precision**: No carries between components during addition/subtraction/multiplication

| Operation | Without RNS | With RNS (k components) |
| --- | --- | --- |
| Addition | O(n) multi-precision | O(n) per component, k parallel |
| Multiplication | O(n²) multi-precision | O(n²) per component, k parallel |
| Modular Reduction | O(n²) division | O(1) per component using Barrett reduction |

**Example**: A 200-bit coefficient might be represented as residues modulo four 50-bit primes. Operations on the four 50-bit values (which fit in 64-bit registers) replace operations on 200-bit integers.

Sources: [native/src/seal/util/rns.h L1-L127](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.h#L1-L127)

 [native/src/seal/util/rns.cpp L18-L257](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L18-L257)

## RNS Representation and RNSBase

### Core RNS Classes

```mermaid
flowchart TD

subgraph Key_Operations ["Key Operations"]
end

subgraph RNSBase_Data_Members ["RNSBase Data Members"]
end

subgraph RNS_System_Components ["RNS System Components"]
end

RNSBase["RNSBaseManages coprime moduliCRT data structures"]
BaseConverter["BaseConverterConverts between basesUses CRT"]
RNSTool["RNSToolBEHZ operationsBFV multiplication"]
base["base_Array of Modulus objects{q₀, q₁, ..., qₖ₋₁}"]
base_prod["base_prod_Product Q = q₀·q₁·...·qₖ₋₁"]
punct_prod["punctured_prod_array_Q̂ᵢ = Q / qᵢ for each i"]
inv_punct["inv_punctured_prod_mod_base_array_(Q̂ᵢ)⁻¹ mod qᵢ for CRT"]
decompose["decompose()Large int → RNS components"]
extend["extend()Add modulus to base"]
drop["drop()Remove modulus from base"]

    RNSBase --> base
    RNSBase --> decompose
    RNSBase --> compose
    RNSBase --> extend
    RNSBase --> drop
    BaseConverter --> RNSBase
    RNSTool --> RNSBase
    RNSTool --> BaseConverter
```

Sources: [native/src/seal/util/rns.h L22-L127](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.h#L22-L127)

 [native/src/seal/util/rns.cpp L18-L80](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L18-L80)

### RNSBase: Managing Coprime Moduli

The `RNSBase` class encapsulates a set of coprime moduli and precomputed data for Chinese Remainder Theorem operations.

**Constructor Requirements:**

* All moduli must be non-zero: [native/src/seal/util/rns.cpp L32-L36](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L32-L36)
* All moduli must be pairwise coprime: [native/src/seal/util/rns.cpp L38-L46](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L38-L46)

**Initialization Process:**

```mermaid
flowchart TD

A["Input: {q₀, q₁, ..., qₖ₋₁}"]
B["Verify coprimality"]
C["Compute base_prod_Q = Πqᵢ"]
D["Compute punctured_prod_array_Q̂ᵢ = Q/qᵢ"]
E["Compute inverses(Q̂ᵢ)⁻¹ mod qᵢ"]
F["RNSBase ready"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

**Key Members:**

| Member | Type | Purpose |
| --- | --- | --- |
| `base_` | `Pointer<Modulus>` | Array of k coprime moduli |
| `base_prod_` | `Pointer<uint64_t>` | Product Q of all moduli (multi-precision) |
| `punctured_prod_array_` | `Pointer<uint64_t>` | k punctured products Q̂ᵢ = Q/qᵢ |
| `inv_punctured_prod_mod_base_array_` | `Pointer<MultiplyUIntModOperand>` | Inverses for CRT reconstruction |

Sources: [native/src/seal/util/rns.h L105-L126](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.h#L105-L126)

 [native/src/seal/util/rns.cpp L212-L257](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L212-L257)

## Chinese Remainder Theorem and Base Conversion

### CRT Representation

The Chinese Remainder Theorem states that an integer x with 0 ≤ x < Q can be uniquely represented by its residues:

**x ≡ (x₀, x₁, ..., xₖ₋₁) where xᵢ = x mod qᵢ**

### Decompose: Integer to RNS

The `decompose()` method converts a multi-precision integer to its RNS representation:

```mermaid
flowchart TD

A["x (multi-precision)"]
B["x₀ = x mod q₀"]
C["x₁ = x mod q₁"]
D["x₂ = x mod q₂"]
E["xₖ₋₁ = x mod qₖ₋₁"]
F["RNS representation(x₀, x₁, ..., xₖ₋₁)"]

    A --> B
    A --> C
    A --> D
    A --> E
    B --> F
    C --> F
    D --> F
    E --> F
```

Implementation: [native/src/seal/util/rns.cpp L259-L280](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L259-L280)

Sources: [native/src/seal/util/rns.cpp L259-L280](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L259-L280)

 [native/src/seal/util/rns.cpp L282-L319](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L282-L319)

### Compose: RNS to Integer

The `compose()` method reconstructs the original integer using the CRT formula:

**x = Σᵢ (xᵢ · (Q̂ᵢ)⁻¹ mod qᵢ) · Q̂ᵢ mod Q**

where:

* Q̂ᵢ = Q/qᵢ (punctured product)
* (Q̂ᵢ)⁻¹ is the modular inverse of Q̂ᵢ modulo qᵢ

```mermaid
flowchart TD

A["RNS (x₀, x₁, ..., xₖ₋₁)"]
B["For each i:"]
C["temp = xᵢ · (Q̂ᵢ)⁻¹ mod qᵢ"]
D["partial = temp · Q̂ᵢ"]
E["result += partial mod Q"]
F["x = result mod Q"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Implementation: [native/src/seal/util/rns.cpp L321-L352](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L321-L352)

**Array Operations:**

* `decompose_array()`: Converts array of multi-precision integers [native/src/seal/util/rns.cpp L282-L319](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L282-L319)
* `compose_array()`: Reconstructs array of multi-precision integers [native/src/seal/util/rns.cpp L354-L400](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L354-L400)

Sources: [native/src/seal/util/rns.cpp L321-L400](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L321-L400)

## BaseConverter: Fast Base Conversion

The `BaseConverter` class converts RNS representations between different bases using a precomputed conversion matrix.

### Base Conversion Problem

Given x in base {q₀, q₁, ..., qₘ₋₁}, convert to base {p₀, p₁, ..., pₙ₋₁}:

* Input: (x mod q₀, x mod q₁, ..., x mod qₘ₋₁)
* Output: (x mod p₀, x mod p₁, ..., x mod pₙ₋₁)

### BaseConverter Architecture

```mermaid
flowchart TD

subgraph Conversion_Methods ["Conversion Methods"]
end

subgraph BaseConverter_Structure ["BaseConverter Structure"]
end

ibase["ibase_: RNSBaseInput base"]
obase["obase_: RNSBaseOutput base"]
matrix["base_change_matrix_Precomputed conversion matrix"]
fast_convert["fast_convert()Single coefficient conversion"]
fast_convert_array["fast_convert_array()Polynomial conversion"]
exact_convert["exact_convert_array()Exact conversion (single output)"]
```

Sources: [native/src/seal/util/rns.h L129-L188](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.h#L129-L188)

 [native/src/seal/util/rns.cpp L402-L463](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L402-L463)

### Fast Base Conversion Algorithm

The conversion uses the formula:

**x mod pⱼ = Σᵢ [(xᵢ · (Q̂ᵢ)⁻¹ mod qᵢ) · (Q̂ᵢ mod pⱼ)] mod pⱼ**

**Precomputation** (in `initialize()`):

* For each output prime pⱼ
* For each input prime qᵢ
* Store Q̂ᵢ mod pⱼ in `base_change_matrix_[j][i]`

[native/src/seal/util/rns.cpp L541-L562](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L541-L562)

**Runtime Computation** (in `fast_convert_array()`):

```
1. For each input component i:
   temp[i] = input[i] * (Q̂ᵢ)⁻¹ mod qᵢ
2. For each output component j:
   output[j] = dot_product(temp, base_change_matrix_[j]) mod pⱼ
```

[native/src/seal/util/rns.cpp L418-L463](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L418-L463)

### Exact Base Conversion

The `exact_convert_array()` method provides exact conversion (no modulo reduction error) when converting to a single output prime. This is used in BFV decryption.

**Algorithm:**

1. Compute weighted sum: v = Σᵢ (xᵢ · (Q̂ᵢ)⁻¹ mod qᵢ) / qᵢ
2. Round: ⌊v + 0.5⌋ to get quotient k
3. Result: x mod p = [Σᵢ (xᵢ · (Q̂ᵢ)⁻¹ mod qᵢ) · (Q̂ᵢ mod p) - k · (Q mod p)] mod p

[native/src/seal/util/rns.cpp L466-L539](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L466-L539)

Sources: [native/src/seal/util/rns.cpp L402-L562](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L402-L562)

## RNSTool: BEHZ Operations for BFV

The `RNSTool` class implements the BEHZ (Behz-Halevi-Zhu) multiplication method for BFV, which uses multiple auxiliary RNS bases for efficient ciphertext multiplication.

### RNSTool Base System

```mermaid
flowchart TD

subgraph Base_Converters ["Base Converters"]
end

subgraph Special_Primes ["Special Primes"]
end

subgraph RNS_Bases_in_RNSTool ["RNS Bases in RNSTool"]
end

base_q["base_q_Coefficient modulus{q₀, q₁, ..., qₖ₋₁}"]
base_B["base_B_Auxiliary base B{b₀, b₁, ..., bₗ₋₁}"]
base_Bsk["base_Bsk_Extended base B ∪ {mₛₖ}"]
base_Bsk_m_tilde["base_Bsk_m_tilde_B ∪ {mₛₖ, m̃}"]
base_t_gamma["base_t_gamma_For BFV: {t, γ}"]
m_sk["mₛₖ: Auxiliary primeFor Shenoy-Kumaresan"]
q_to_Bsk["base_q_to_Bsk_conv_q → Bsk"]
q_to_m_tilde["base_q_to_m_tilde_conv_q → {m̃}"]
B_to_q["base_B_to_q_conv_B → q"]
B_to_m_sk["base_B_to_m_sk_conv_B → {mₛₖ}"]
q_to_t_gamma["base_q_to_t_gamma_conv_q → {t, γ}"]
```

Sources: [native/src/seal/util/rns.h L190-L374](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.h#L190-L374)

 [native/src/seal/util/rns.cpp L564-L765](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L564-L765)

### BEHZ Multiplication Pipeline

BFV multiplication using BEHZ method (as seen in `Evaluator::bfv_multiply()`):

```mermaid
flowchart TD

A["Input: c₁ = (c₁⁽⁰⁾, c₁⁽¹⁾)c₂ = (c₂⁽⁰⁾, c₂⁽¹⁾)in base q"]
B["Step 1: fastbconv_m_tilde()Extend to base q ∪ Bsk ∪ {m̃}"]
C["Step 2: sm_mrq()Montgomery reductionSwitch to base q ∪ Bsk"]
D["Step 3: NTT transformin both bases"]
E["Step 4: Dyadic productCompute c₁ * c₂in NTT form"]
F["Step 5: Inverse NTTBack to coefficient form"]
G["Step 6: Multiply by tScale by plaintext modulus"]
H["Step 7: fast_floor()Divide by q and floorResult in base Bsk"]
I["Step 8: fastbconv_sk()Shenoy-KumaresanConvert to base q"]
J["Output: c₃ = c₁ * c₂in base q"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

Sources: [native/src/seal/evaluator.cpp L395-L567](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L395-L567)

### Key RNSTool Methods

| Method | Purpose | Input Base | Output Base |
| --- | --- | --- | --- |
| `fastbconv_m_tilde()` | Fast base extension | q | q ∪ Bsk ∪ {m̃} |
| `sm_mrq()` | Montgomery reduction | q ∪ Bsk ∪ {m̃} | q ∪ Bsk |
| `fast_floor()` | Divide and floor | q ∪ Bsk | Bsk |
| `fastbconv_sk()` | Shenoy-Kumaresan conversion | Bsk | q |
| `divide_and_round_q_last_inplace()` | Modulus switching | q | q' (drop last) |
| `decrypt_scale_and_round()` | BFV decryption | q | t |

Sources: [native/src/seal/util/rns.h L190-L310](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.h#L190-L310)

### Fast Base Extension (fastbconv_m_tilde)

Extends from base q to base q ∪ Bsk ∪ {m̃}:

1. Use `base_q_to_Bsk_conv_` to convert to Bsk components
2. Use `base_q_to_m_tilde_conv_` to convert to m̃ component
3. Result has components in both original and extended bases

[native/src/seal/util/rns.cpp L1076-L1096](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L1076-L1096)

### Montgomery Reduction (sm_mrq)

Removes multiples of Q using Montgomery reduction:

1. Input in base q ∪ Bsk ∪ {m̃}
2. Compute k = (x mod m̃) · (-Q⁻¹ mod m̃) mod m̃
3. Output = (x + k·Q) / m̃ in base q ∪ Bsk

[native/src/seal/util/rns.cpp L1054-L1074](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L1054-L1074)

### Fast Floor (fast_floor)

Efficiently computes ⌊t·x/Q⌋:

1. Input in base q ∪ Bsk
2. Multiply by t in both bases
3. Use precomputed division by Q
4. Output in base Bsk

[native/src/seal/util/rns.cpp L1098-L1127](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L1098-L1127)

### Shenoy-Kumaresan Conversion (fastbconv_sk)

Converts from base Bsk back to base q:

1. Convert from Bsk to base B using `base_B_to_m_sk_conv_`
2. Compute correction term using mₛₖ
3. Convert to base q using `base_B_to_q_conv_`
4. Apply correction

[native/src/seal/util/rns.cpp L1032-L1052](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L1032-L1052)

Sources: [native/src/seal/util/rns.cpp L1032-L1127](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L1032-L1127)

## Usage in Homomorphic Operations

### BFV Multiplication Example

The evaluator uses RNS throughout BFV multiplication:

```mermaid
flowchart TD

A["encrypted1PolyIter"]
B["RNSIter per poly"]
C["CoeffIter per RNS component"]
D["RNSTool methods"]
E["fastbconv_m_tilde"]
F["sm_mrq"]
G["fast_floor"]
H["fastbconv_sk"]
I["Result in base q"]

    A --> B
    B --> C
    D --> E
    E --> F
    F --> G
    G --> H
    C --> D
    H --> I
```

**Code Flow in bfv_multiply():**

1. Extract RNS tool: `auto rns_tool = context_data.rns_tool();` [native/src/seal/evaluator.cpp

411](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L411-L411)
2. Get base sizes:

* `base_q_size = parms.coeff_modulus().size()`
* `base_Bsk_size = rns_tool->base_Bsk()->size()`
* `base_Bsk_m_tilde_size = rns_tool->base_Bsk_m_tilde()->size()`

[native/src/seal/evaluator.cpp L406-L413](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L406-L413)
3. Extend to Bsk ∪ {m̃}: [native/src/seal/evaluator.cpp L456-L474](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L456-L474)
4. Perform multiplication in NTT form: [native/src/seal/evaluator.cpp L496-L541](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L496-L541)
5. Scale and convert back: [native/src/seal/evaluator.cpp L549-L566](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L549-L566)

Sources: [native/src/seal/evaluator.cpp L395-L567](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L395-L567)

### Modulus Switching

RNS enables efficient modulus switching (moving down the modulus chain):

```mermaid
flowchart TD

A["Ciphertext at level kbase = {q₀, ..., qₖ}"]
B["divide_and_round_q_last_inplace()"]
C["Scale by q_last⁻¹"]
D["Round to nearest"]
E["Drop q_last from base"]
F["Ciphertext at level k-1base = {q₀, ..., qₖ₋₁}"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

Implementation: [native/src/seal/util/rns.cpp L767-L844](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L767-L844)

Sources: [native/src/seal/util/rns.cpp L767-L844](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L767-L844)

 [native/src/seal/evaluator.cpp L1718-L1813](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L1718-L1813)

## Interaction with Iterator System

RNS operations use SEAL's iterator hierarchy extensively:

| Iterator Type | Purpose | Example |
| --- | --- | --- |
| `PolyIter` | Iterate over polynomials in ciphertext | `iter(encrypted1)` |
| `RNSIter` | Iterate over RNS components of polynomial | `*PolyIter` dereferences to `RNSIter` |
| `CoeffIter` | Iterate over coefficients in one component | `*RNSIter` dereferences to `CoeffIter` |

**Example from fast_convert_array():**

```
SEAL_ITERATE(iter(in, ibase_.inv_punctured_prod_mod_base_array(), 
                   ibase_.base(), size_t(0)), 
             ibase_size, 
             [&](auto I) { /* process each RNS component */ });
```

[native/src/seal/util/rns.cpp L433-L455](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L433-L455)

Sources: [native/src/seal/util/iterator.h L28-L284](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L28-L284)

 [native/src/seal/util/rns.cpp L418-L463](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L418-L463)

## Performance Considerations

### Memory Layout

RNS components are stored in **RNS-major order** for cache efficiency:

* All coefficients for q₀, then all for q₁, etc.
* Enables vectorization and SIMD operations
* `RNSIter` uses stride to access same coefficient across bases

### Barrett Reduction

All modular reductions use Barrett reduction for 60-bit primes:

* Precomputed constants in `Modulus` class
* Single multiplication and subtraction
* Avoids expensive division

[native/src/seal/util/uintarithsmallmod.h L166-L230](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.h#L166-L230)

### Base Selection

The `RNSTool` constructor carefully selects auxiliary bases:

* B must be large enough: 32 + log₂(t) + 2·log₂(Q) ≤ log₂(B) + log₂(mₛₖ)
* All primes are 61-bit internal primes
* Primes are chosen to support NTT

[native/src/seal/util/rns.cpp L601-L612](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L601-L612)

Sources: [native/src/seal/util/rns.cpp L564-L765](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp#L564-L765)

 [native/src/seal/util/uintarithsmallmod.h L166-L230](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.h#L166-L230)