# Galois Automorphisms and Rotations

> **Relevant source files**
> * [native/examples/1_bfv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp)
> * [native/examples/examples.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp)
> * [native/examples/examples.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h)
> * [native/src/seal/evaluator.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp)
> * [native/src/seal/evaluator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h)
> * [native/src/seal/util/common.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.cpp)
> * [native/src/seal/util/config.h.in](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/config.h.in)
> * [native/src/seal/util/croots.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/croots.cpp)
> * [native/src/seal/util/croots.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/croots.h)
> * [native/src/seal/util/galois.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.cpp)
> * [native/src/seal/util/galois.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.h)
> * [native/src/seal/util/hash.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/hash.cpp)
> * [native/src/seal/util/iterator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h)
> * [native/src/seal/util/mempool.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/mempool.cpp)
> * [native/src/seal/util/uintcore.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintcore.h)

## Purpose and Scope

This page explains how rotations and complex conjugation operations in Microsoft SEAL are implemented using Galois automorphisms of the polynomial quotient ring. It covers the `GaloisTool` class, which computes and applies permutations on polynomial coefficients, and how the `Evaluator` class uses Galois keys to perform rotation operations on encrypted data. For information about how Galois keys are generated, see [KeyGenerator](/pfsongzw/SEAL/4.2-keygenerator). For details on batch encoding and SIMD-style operations that motivate rotations, see [Encoders - Data Encoding](/pfsongzw/SEAL/4.4-encoders-data-encoding).

---

## Mathematical Foundation

### The Polynomial Ring and Automorphisms

In homomorphic encryption schemes like BFV, BGV, and CKKS, plaintexts and ciphertexts are polynomials in the quotient ring **R = Z[X]/(X^N + 1)**, where N is the polynomial modulus degree (a power of 2). A **Galois automorphism** is a ring automorphism that maps **X → X^k** for some odd integer k coprime to 2N.

For a polynomial **p(X) = Σ a_i X^i**, the Galois automorphism σ_k transforms it to **p(X^k) mod (X^N + 1)**. This permutes the coefficients in a specific way. When batching is enabled, these automorphisms correspond to:

* **Row rotations**: Cyclically shifting slots within each row
* **Column rotation (conjugation)**: Swapping the two rows (for k = 2N-1)

Sources: [native/src/seal/util/galois.h L19-L176](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.h#L19-L176)

 [native/src/seal/util/galois.cpp L1-L221](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.cpp#L1-L221)

---

## GaloisTool Class Architecture

The `GaloisTool` class manages the computation and application of Galois automorphisms on polynomial data.

```mermaid
flowchart TD

subgraph Data_Structures ["Data Structures"]
end

subgraph Table_Generation ["Table Generation"]
end

subgraph Core_Methods ["Core Methods"]
end

subgraph GaloisTool_Class ["GaloisTool Class"]
end

GT["GaloisToolcoeff_count_power_coeff_count_generator_ = 3"]
PERM["permutation_tables_Lazy-initializedprecomputed tables"]
GET_ELT["get_elt_from_step(int step)Maps rotation step → Galois element"]
GET_ALL["get_elts_all()Returns all needed elements"]
APPLY["apply_galois(...)Coefficient form permutation"]
APPLY_NTT["apply_galois_ntt(...)NTT form permutation"]
GEN_TABLE["generate_table_ntt()Builds permutation tablefor specific galois_elt"]
POOL["MemoryPoolHandle pool_Memory allocation"]
LOCKER["ReaderWriterLockerThread-safe table access"]

    GT --> PERM
    GT --> APPLY
    GT --> POOL
    PERM --> LOCKER
```

**Key Components:**

* **`coeff_count_power_`**: Log₂(N) where N is polynomial modulus degree
* **`coeff_count_`**: N = 2^coeff_count_power_
* **`generator_`**: Fixed constant 3, used to generate Galois elements
* **`permutation_tables_`**: Lazily-initialized precomputed permutation indices for NTT form operations

Sources: [native/src/seal/util/galois.h L19-L176](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.h#L19-L176)

 [native/src/seal/util/galois.cpp L133-L146](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.cpp#L133-L146)

---

## Galois Elements and Rotation Steps

### Computing Galois Elements from Rotation Steps

The method `get_elt_from_step(int step)` converts a rotation step (number of slots to rotate) into the corresponding Galois element k.

```mermaid
flowchart TD

subgraph Element_Computation ["Element Computation"]
end

subgraph Rotation_Step_Interpretation ["Rotation Step Interpretation"]
end

STEP["step (int)Positive = left rotationNegative = right rotationZero = column swap"]
CHECK_ZERO["step == 0?"]
RETURN_M1["Return 2N - 1(column rotation)"]
POS_STEP["pos_step = abs(step)"]
SIGN["sign = step < 0"]
ADJ["Adjust for sign:if negative, pos_step = N/2 - pos_step"]
GEN_POWER["galois_elt = 1Multiply by generator_ = 3pos_step timesTake mod 2N"]

    SIGN --> ADJ
```

**Algorithm Details:**

* For step = 0: Returns **2N - 1**, which swaps rows (complex conjugation in CKKS)
* For step ≠ 0:
* Compute **galois_elt = 3^step mod 2N** for positive steps
* For negative steps, adjust to **3^(N/2 - |step|) mod 2N**
* Result is always odd and coprime to 2N

Sources: [native/src/seal/util/galois.cpp L53-L95](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.cpp#L53-L95)

### Example: N = 8192

| Rotation Step | Galois Element (k) | Operation |
| --- | --- | --- |
| 0 | 16383 (2N-1) | Swap rows / conjugate |
| 1 | 3 | Rotate left 1 slot |
| 2 | 9 (3²) | Rotate left 2 slots |
| -1 | 10923 (3^4095) | Rotate right 1 slot |
| 4096 | 16381 (3^4096) | Rotate left N/2 slots |

---

## Permutation Tables for NTT Form

### Why Permutation Tables?

When polynomials are in NTT (Number Theoretic Transform) form, coefficients are stored in a specific bit-reversed order. To apply Galois automorphisms efficiently in NTT form, SEAL precomputes permutation tables that map source indices to destination indices.

```mermaid
flowchart TD

subgraph Table_Generation_Process ["Table Generation Process"]
end

INPUT["Galois element k(odd, coprime to 2N)"]
CHECK["Check if table existsin permutation_tables_[GetIndexFromElt(k)]"]
COMPUTE["For each index i in [N, 2N):1. reversed = reverse_bits(i, log₂(2N))2. index_raw = (k * reversed) >> 13. index_raw &= (N - 1)4. result = reverse_bits(index_raw, log₂(N))"]
STORE["Store in permutation_tables_Thread-safe with ReaderWriterLocker"]
RETURN["Return existing table"]

    INPUT --> CHECK
    CHECK --> COMPUTE
    CHECK --> RETURN
    COMPUTE --> STORE
```

**Key Insight:** The table stores, for each NTT coefficient position, the source position to read from when applying the automorphism. This allows vectorized permutation without decoding from NTT form.

Sources: [native/src/seal/util/galois.cpp L18-L51](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.cpp#L18-L51)

### Table Indexing

The `GetIndexFromElt(uint32_t galois_elt)` static method converts a Galois element to an array index:

```
// galois_elt is odd, so (galois_elt - 1) is even
// Divide by 2 to get index in range [0, N-1]
index = (galois_elt - 1) >> 1
```

Sources: [native/src/seal/util/galois.h L139-L148](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.h#L139-L148)

---

## Applying Galois Automorphisms

The `GaloisTool` provides two primary methods for applying automorphisms, depending on whether the polynomial is in coefficient form or NTT form.

### Coefficient Form: apply_galois

```mermaid
flowchart TD

subgraph Algorithm ["Algorithm"]
end

subgraph Input ["Input"]
end

OPERAND["operand: ConstCoeffIterSource polynomial coefficients"]
GALOIS_ELT["galois_elt: uint32_tGalois element (odd)"]
MODULUS["modulus: ModulusCoefficient modulus"]
INIT["index_raw = 0coeff_count_minus_one = N - 1"]
LOOP["For i = 0 to N-1:index_raw += galois_elt"]
COMPUTE_IDX["index = index_raw & (N - 1)(Modulo N using bitmask)"]
CHECK_NEG["Check if (index_raw >> log₂(N)) & 1"]
NEGATE["result_value = -operand[i] mod modulus"]
COPY["result_value = operand[i]"]
STORE["result[index] = result_value"]

    OPERAND --> LOOP
    NEGATE --> STORE
    COPY --> STORE
    MODULUS --> NEGATE
```

**Key Details:**

* **index_raw** accumulates multiples of galois_elt
* The index is computed modulo N using bitwise AND with (N-1)
* If **(index_raw >> log₂(N)) & 1 == 1**, the coefficient is negated modulo the modulus
* This handles the polynomial modulus reduction **X^N + 1**

Sources: [native/src/seal/util/galois.cpp L148-L190](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.cpp#L148-L190)

### NTT Form: apply_galois_ntt

```mermaid
flowchart TD

subgraph Process ["Process"]
end

subgraph Input ["Input"]
end

NTT_OP["operand: ConstCoeffIterNTT-form polynomial"]
GALOIS["galois_elt: uint32_t"]
GET_TABLE["generate_table_ntt(galois_elt)Retrieve or computepermutation table"]
PERMUTE["For each i in [0, N):result[i] = operand[table[i]]"]
```

**Advantages:**

* No negation needed (NTT form handles this implicitly)
* Simple array indexing using precomputed table
* Highly cache-friendly and vectorizable

Sources: [native/src/seal/util/galois.cpp L192-L218](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.cpp#L192-L218)

### Overloaded Variants

Both `apply_galois` and `apply_galois_ntt` have overloaded versions that work with:

* **Single RNS component** (`CoeffIter`)
* **Full RNS polynomial** (`RNSIter` + modulus count)
* **Multiple polynomials** (`PolyIter` + size)

These use the iterator abstraction to apply the operation across all RNS components in a ciphertext.

Sources: [native/src/seal/util/galois.h L32-L119](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.h#L32-L119)

---

## Integration with Evaluator: Rotation Operations

### Evaluator Rotation Methods

The `Evaluator` class exposes rotation operations to users, internally delegating to `GaloisTool` after performing key switching.

```mermaid
flowchart TD

subgraph Internal_Implementation ["Internal Implementation"]
end

subgraph UserFacing_API ["User-Facing API"]
end

ROT_ROWS["rotate_rows(Ciphertext, int steps, GaloisKeys)"]
ROT_COLS["rotate_columns(Ciphertext, GaloisKeys)"]
ROT_VEC["rotate_vector(Ciphertext, int steps, GaloisKeys)"]
GET_GT["context.first_context_data()→galois_tool()"]
COMPUTE_ELT["galois_tool.get_elt_from_step(steps)"]
ROTATE_INT["rotate_internal(encrypted, galois_elt, galois_keys)"]
APPLY_GALOIS["Apply galois automorphism using GaloisTool"]
KEY_SWITCH["switch_key_inplace(encrypted[2...], galois_keys)"]
```

**Rotation Workflow:**

1. **Compute Galois element** from rotation step using `GaloisTool::get_elt_from_step()`
2. **Apply automorphism** to ciphertext using `GaloisTool::apply_galois_ntt()`
3. **Key switch** the result using the appropriate Galois key to restore ciphertext size to 2

Sources: [native/src/seal/evaluator.h L490-L650](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L490-L650)

 [native/src/seal/evaluator.cpp L1756-L1842](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L1756-L1842)

### BFV/BGV vs. CKKS Differences

| Aspect | BFV/BGV | CKKS |
| --- | --- | --- |
| **Encoding** | BatchEncoder: 2×(N/2) matrix | CKKSEncoder: N/2 complex slots |
| **rotate_rows** | Rotates within each row | Rotates complex vector |
| **rotate_columns** | Swaps two rows | Complex conjugation |
| **NTT Form** | Not required | Always in NTT form |

For BFV/BGV, rotations work on batched integer matrices. For CKKS, they work on complex number slots, with column rotation performing complex conjugation.

Sources: [native/examples/2_encoders.cpp L30-L204](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L30-L204)

 [native/examples/2_encoders.cpp L206-L346](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L206-L346)

---

## Galois Key Requirements

### Key Generation

To perform rotations, users must generate Galois keys using `KeyGenerator::create_galois_keys()`:

```mermaid
flowchart TD

subgraph Internal_Process ["Internal Process"]
end

subgraph Key_Generation_Options ["Key Generation Options"]
end

ALL["create_galois_keys()Generate all rotation keys"]
STEPS["create_galois_keys(vector steps)Generate keys for specific rotations"]
ELTS["create_galois_keys(vector elts)Generate keys for specific Galois elements"]
GET_ELTS["get_elts_all() orget_elts_from_steps(steps)"]
GEN_KEYS["For each Galois element:Generate key switching keyfrom s(X) to s(X^k)"]
```

**Key Details:**

* **Full key set**: `get_elts_all()` returns 2×log₂(N) + 1 elements (all powers of generator and column swap)
* **Selective keys**: Users can specify only needed rotation steps to reduce key size
* Each Galois key enables key switching from **s(X)** to **s(X^k)** for the secret key **s**

Sources: [native/src/seal/util/galois.cpp L97-L131](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.cpp#L97-L131)

 [native/src/seal/evaluator.h L490-L650](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L490-L650)

---

## Performance Considerations

### Memory vs. Computation Trade-off

The `GaloisTool` uses lazy initialization of permutation tables:

* **First rotation** with a new Galois element: Computes and stores permutation table (O(N) space and time)
* **Subsequent rotations** with same element: Reuses precomputed table (O(1) lookup, O(N) memory access)

### Thread Safety

Permutation table generation is protected by a `ReaderWriterLocker`:

* Multiple threads can **read** existing tables simultaneously
* Table creation acquires **write lock** to prevent race conditions
* After first use, rotations with the same element are lock-free reads

Sources: [native/src/seal/util/galois.cpp L18-L51](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.cpp#L18-L51)

### Cache Efficiency

NTT form rotations (`apply_galois_ntt`) are more cache-friendly than coefficient form because:

* Simple array indexing with precomputed table
* No conditional negation
* Sequential memory access pattern

---

## Code Examples

### Basic Rotation Usage

```
// Assume encrypted is a Ciphertext, evaluator is Evaluator, galois_keys are generated
int rotation_step = 3;  // Rotate left by 3 slots

// For BFV/BGV row rotation
evaluator.rotate_rows_inplace(encrypted, rotation_step, galois_keys);

// For CKKS vector rotation
evaluator.rotate_vector_inplace(encrypted, rotation_step, galois_keys);

// Column rotation (row swap in BFV/BGV, conjugation in CKKS)
evaluator.rotate_columns_inplace(encrypted, galois_keys);
```

Sources: [native/src/seal/evaluator.h L490-L650](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L490-L650)

### Computing Required Galois Keys

```
// Generate keys for specific rotation steps
std::vector<int> steps = {1, 2, -1, -2, 0};  // 0 = column rotation
keygen.create_galois_keys(steps, galois_keys);

// Or generate all possible rotation keys
keygen.create_galois_keys(galois_keys);
```

### Direct GaloisTool Usage (Advanced)

```
// Access GaloisTool from context
auto &context_data = *context.first_context_data();
auto galois_tool = context_data.galois_tool();

// Compute Galois element for rotating left by 5 slots
uint32_t galois_elt = galois_tool->get_elt_from_step(5);

// Apply automorphism to a polynomial in NTT form
// (Normally done internally by Evaluator)
galois_tool->apply_galois_ntt(
    source_polynomial, 
    galois_elt, 
    destination_polynomial
);
```

Sources: [native/src/seal/util/galois.h L19-L176](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.h#L19-L176)

 [native/src/seal/util/galois.cpp L1-L221](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.cpp#L1-L221)

---

## Summary

**Galois automorphisms** enable efficient rotation and conjugation operations in homomorphic encryption by permuting polynomial coefficients. Microsoft SEAL's `GaloisTool` class:

1. **Maps rotation steps to Galois elements** using powers of generator 3
2. **Precomputes permutation tables** for NTT form operations
3. **Applies automorphisms** in both coefficient and NTT forms
4. **Integrates with Evaluator** to provide high-level rotation APIs

These operations require **Galois keys** generated by `KeyGenerator`, which enable key switching after automorphism application. Rotations are fundamental to SIMD-style batched operations in BFV/BGV and to operating on encoded complex/real vectors in CKKS.

Sources: [native/src/seal/util/galois.h L19-L176](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.h#L19-L176)

 [native/src/seal/util/galois.cpp L1-L221](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/galois.cpp#L1-L221)

 [native/src/seal/evaluator.h L490-L650](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L490-L650)

 [native/src/seal/evaluator.cpp L1756-L1842](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L1756-L1842)