# Number Theoretic Transform (NTT)

> **Relevant source files**
> * [native/bench/bench.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp)
> * [native/bench/bench.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h)
> * [native/bench/bfv.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bfv.cpp)
> * [native/bench/bgv.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bgv.cpp)
> * [native/bench/ckks.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/ckks.cpp)
> * [native/bench/keygen.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/keygen.cpp)
> * [native/bench/ntt.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/ntt.cpp)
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

The Number Theoretic Transform (NTT) is a critical optimization technique in Microsoft SEAL that enables fast polynomial multiplication over finite fields. This page documents the NTT implementation in SEAL, including the core data structures, forward and inverse transforms, and integration with homomorphic encryption operations.

For information about the Residue Number System that works alongside NTT, see [Residue Number System (RNS)](/pfsongzw/SEAL/5.1-residue-number-system-(rns)). For polynomial arithmetic primitives that use NTT, see [Polynomial and Modular Arithmetic](/pfsongzw/SEAL/5.3-polynomial-and-modular-arithmetic).

---

## Mathematical Foundation

### NTT as Discrete Weighted Transform

The NTT in SEAL is implemented as a **Discrete Weighted Transform (DWT)**, which is a variation of the Discrete Fourier Transform (DFT) that enables **negacyclic convolution**. While the DFT requires a primitive n-th root of unity, the DWT requires a primitive 2n-th root of unity (ψ).

The DWT process consists of:

1. **Forward Transform**: Input is multiplied element-wise by powers of ψ, then transformed using ψ²
2. **Inverse Transform**: Transformed data uses ψ⁻² for the inverse transform, then multiplied by powers of ψ⁻¹

This allows polynomial multiplication in the ring Z_q[X]/(X^N + 1) to be performed efficiently:

* Without NTT: O(N²) operations
* With NTT: O(N log N) operations

Sources: [native/src/seal/util/dwthandler.h L40-L67](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/dwthandler.h#L40-L67)

 [native/src/seal/util/ntt.cpp L229-L299](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.cpp#L229-L299)

---

## Core Data Structures

### NTTTables Class

The `NTTTables` class stores precomputed values needed for NTT operations on a specific modulus.

```mermaid
flowchart TD

NTTTables["NTTTables"]
root_["root_Primitive 2N-th root of unity"]
inv_root_["inv_root_Inverse root"]
root_powers_["root_powers_[N]Powers of root in bit-reversed order"]
inv_root_powers_["inv_root_powers_[N]Powers of inverse root"]
inv_degree_modulo_["inv_degree_modulo_N^(-1) mod q"]
modulus_["modulus_Modulus for this NTT"]
ntt_handler_["ntt_handler_DWTHandler instance"]
```

**Key Members:**

| Member | Type | Purpose |
| --- | --- | --- |
| `root_` | `uint64_t` | Primitive 2N-th root of unity modulo q |
| `root_powers_` | `Pointer<MultiplyUIntModOperand>` | Precomputed powers in scrambled order for forward NTT |
| `inv_root_powers_` | `Pointer<MultiplyUIntModOperand>` | Precomputed inverse powers for inverse NTT |
| `inv_degree_modulo_` | `MultiplyUIntModOperand` | N^(-1) mod q for final scaling |
| `modulus_` | `Modulus` | The coefficient modulus |
| `ntt_handler_` | `NTTHandler` | Performs the actual transform |

Sources: [native/src/seal/util/ntt.h L69-L151](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.h#L69-L151)

 [native/src/seal/util/ntt.cpp L229-L299](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.cpp#L229-L299)

### DWTHandler Template

The `DWTHandler` is a template class that implements the Cooley-Tukey FFT algorithm specialized for negacyclic convolution.

```mermaid
flowchart TD

DWTHandler["DWTHandler<ValueType, RootType, ScalarType>"]
Arithmetic["Arithmetic<...>Provides add, sub, mul operations"]
forward["transform_to_revForward DWT"]
inverse["transform_from_revInverse DWT"]
ModArithLazy["Specialized forMultiplyUIntModOperand"]

    DWTHandler --> Arithmetic
    DWTHandler --> forward
    DWTHandler --> inverse
    Arithmetic --> ModArithLazy
```

Sources: [native/src/seal/util/dwthandler.h L69-L260](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/dwthandler.h#L69-L260)

 [native/src/seal/util/ntt.h L20-L67](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.h#L20-L67)

---

## NTT Operations

### Forward NTT Transform

The forward NTT transforms a polynomial from coefficient representation to NTT (evaluation) form. In NTT form, polynomial multiplication becomes element-wise multiplication.

```mermaid
flowchart TD

Input["Polynomial Coefficientsa(X) = Σ a_i X^i"]
WeightInput["Multiply by powers of ψ"]
FFT["Cooley-Tukey FFTusing ψ²"]
NTTForm["NTT FormEvaluations at powers of ψ"]

    Input --> WeightInput
    WeightInput --> FFT
    FFT --> NTTForm
```

**Key Functions:**

| Function | Description | Lazy Reduction |
| --- | --- | --- |
| `ntt_negacyclic_harvey` | Standard forward NTT | No - fully reduced |
| `ntt_negacyclic_harvey_lazy` | Lazy forward NTT | Yes - faster but values may exceed modulus |

**Usage Example in Code:**

The forward NTT is used extensively in multiplication operations:

```
// BFV multiplication step: convert to NTT form
set_poly(get<0>(I), coeff_count, base_q_size, get<1>(I));
ntt_negacyclic_harvey_lazy(get<1>(I), base_q_size, base_q_ntt_tables);
```

Sources: [native/src/seal/evaluator.cpp L456-L460](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L456-L460)

 [native/src/seal/util/ntt.h L181-L226](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.h#L181-L226)

### Inverse NTT Transform

The inverse NTT transforms from NTT form back to coefficient representation.

```mermaid
flowchart TD

NTTForm["NTT FormEvaluations"]
InverseFFT["Inverse FFTusing ψ^(-2)"]
WeightOutput["Multiply by powers of ψ^(-1)and by N^(-1)"]
Coeffs["Polynomial Coefficients"]

    NTTForm --> InverseFFT
    InverseFFT --> WeightOutput
    WeightOutput --> Coeffs
```

**Key Functions:**

| Function | Description | Lazy Reduction |
| --- | --- | --- |
| `inverse_ntt_negacyclic_harvey` | Standard inverse NTT | No - fully reduced |
| `inverse_ntt_negacyclic_harvey_lazy` | Lazy inverse NTT | Yes - faster |

**Usage Example in Code:**

After multiplication in NTT form, results are transformed back:

```
// BFV multiplication step 5: transform from NTT form
inverse_ntt_negacyclic_harvey_lazy(temp_dest_q, dest_size, base_q_ntt_tables);
inverse_ntt_negacyclic_harvey_lazy(temp_dest_Bsk, dest_size, base_Bsk_ntt_tables);
```

Sources: [native/src/seal/evaluator.cpp L543-L546](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L543-L546)

 [native/src/seal/util/ntt.h L228-L273](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.h#L228-L273)

---

## Integration with SEAL Operations

### NTT in Polynomial Multiplication

NTT is fundamental to efficient polynomial multiplication across all SEAL schemes. The pattern differs by scheme:

```mermaid
flowchart TD

subgraph CKKSBGV_Multiplication ["CKKS/BGV Multiplication"]
end

subgraph BFV_Multiplication ["BFV Multiplication"]
end

CKKS_Start["Input: Already in NTT Form"]
CKKS_Mul["Dyadic Multiplication"]
CKKS_End["Output: NTT Form"]
BFV_Start["Input: Coefficient Form"]
BFV_NTT["Forward NTT"]
BFV_Mul["Dyadic Multiplication"]
BFV_INTT["Inverse NTT"]
BFV_End["Output: Coefficient Form"]
```

**BFV Scheme**: Ciphertexts stored in coefficient form

* Convert to NTT before multiplication: [native/src/seal/evaluator.cpp L456-L473](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L456-L473)
* Perform dyadic multiplication in NTT form: [native/src/seal/evaluator.cpp L529-L533](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L529-L533)
* Convert back to coefficient form: [native/src/seal/evaluator.cpp L543-L546](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L543-L546)

**CKKS/BGV Schemes**: Ciphertexts stored in NTT form

* Multiplication is pure dyadic product: [native/src/seal/evaluator.cpp L638-L653](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L638-L653)
* No transform needed before or after

Sources: [native/src/seal/evaluator.cpp L395-L567](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L395-L567)

 [native/src/seal/evaluator.cpp L569-L708](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L569-L708)

 [native/src/seal/evaluator.cpp L710-L799](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L710-L799)

### NTT Form State Management

Each ciphertext tracks whether it's in NTT form via the `is_ntt_form()` flag:

| Scheme | Default State | Transform Operations |
| --- | --- | --- |
| BFV | Coefficient form | `transform_to_ntt`, `transform_from_ntt` |
| BGV | NTT form | `transform_to_ntt`, `transform_from_ntt` |
| CKKS | NTT form | `transform_to_ntt`, `transform_from_ntt` |

**Validation**: Operations check NTT form compatibility:

```
if (encrypted1.is_ntt_form() != encrypted2.is_ntt_form())
{
    throw invalid_argument("NTT form mismatch");
}
```

Sources: [native/src/seal/evaluator.cpp L170-L173](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L170-L173)

 [native/src/seal/evaluator.cpp L397-L400](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L397-L400)

### Iterator-Based NTT Operations

SEAL provides iterator-based NTT operations for efficient batch processing:

```mermaid
flowchart TD

RNSIter["RNSIterIterates over RNS components"]
NTT_Each["For each RNS component"]
CoeffIter["CoeffIterAccess coefficients"]
NTT_Tables["NTTTablesComponent-specific tables"]
Transform["ntt_negacyclic_harvey"]
```

**Example**: Transforming all RNS components:

```
SEAL_ITERATE(iter(operand, tables), coeff_modulus_size, [&](auto I) {
    ntt_negacyclic_harvey_lazy(get<0>(I), get<1>(I));
});
```

Sources: [native/src/seal/util/ntt.cpp L421-L423](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.cpp#L421-L423)

 [native/src/seal/util/iterator.h L28-L284](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L28-L284)

---

## Intel HEXL Acceleration

When compiled with Intel HEXL support, SEAL delegates NTT operations to highly optimized HEXL implementations.

```mermaid
flowchart TD

SEAL_NTT["SEAL NTT Call"]
Check["SEAL_USE_INTEL_HEXLdefined?"]
HEXL["Intel HEXL NTTAVX-512 optimized"]
Native["Native SEAL NTTharvey algorithm"]
Cache["NTT object cacheindexed by (N, modulus)"]
Forward["hexl::NTT::ComputeForward"]
Inverse["hexl::NTT::ComputeInverse"]

    Check --> HEXL
    Check --> Native
    HEXL --> Cache
    Cache --> Forward
    Cache --> Inverse
```

**HEXL Integration Points:**

| Operation | Native Function | HEXL Function |
| --- | --- | --- |
| Forward NTT | `ntt_negacyclic_harvey_lazy` | `intel::seal_ext::compute_forward_ntt` |
| Inverse NTT | `inverse_ntt_negacyclic_harvey_lazy` | `intel::seal_ext::compute_inverse_ntt` |
| Dyadic Product | Manual loop | `intel::hexl::EltwiseMultMod` |

**NTT Object Caching**: HEXL NTT objects are cached in a thread-safe map:

```
static unordered_map<pair<uint64_t, uint64_t>, hexl::NTT, HashPair> ntt_cache_;
```

The cache is indexed by `(polynomial_degree, modulus)` and uses reader-writer locks for thread safety.

Sources: [native/src/seal/util/ntt.cpp L19-L223](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.cpp#L19-L223)

 [native/src/seal/util/polyarithsmallmod.cpp L252-L254](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.cpp#L252-L254)

---

## Performance Characteristics

### Lazy vs Non-Lazy Variants

SEAL provides lazy reduction variants for better performance when values don't need to be fully reduced:

| Variant | Output Range | Use Case | Performance |
| --- | --- | --- | --- |
| `ntt_negacyclic_harvey` | <FileRef file-url="[https://github.com/pfsongzw/SEAL/blob/c9c807c3/0](https://github.com/pfsongzw/SEAL/blob/c9c807c3/0), q) | Final results | Slower, fully reduced |

### Benchmark Results

The NTT benchmarks measure low-level performance:

```mermaid
flowchart TD

Bench1["bm_util_ntt_forwardHigh-level API"]
Bench2["bm_util_ntt_forward_low_levelDirect NTT call"]
Bench3["bm_util_ntt_forward_low_level_lazyLazy variant"]
Overhead["Includes validationand state management"]
Pure["Pure NTT time"]
Fastest["Fastest: ~15-20% fasterthan non-lazy"]

    Bench1 --> Overhead
    Bench2 --> Pure
    Bench3 --> Fastest
```

**Key Observations:**

* Lazy variants are ~15-20% faster for forward transforms
* Intel HEXL provides 2-4× speedup on AVX-512 capable processors
* Most time in multiplication is spent in NTT transforms and dyadic products

Sources: [native/bench/ntt.cpp L1-L110](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/ntt.cpp#L1-L110)

 [native/bench/bench.h

189](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h#L189-L189)

---

## Root of Unity Computation

### Primitive Root Finding

NTT requires a primitive 2N-th root of unity modulo q. SEAL uses `try_minimal_primitive_root`:

```mermaid
flowchart TD

Start["Input: 2N, modulus q"]
Check["Check if φ(q) divides 2N"]
Search["Search for generator g"]
Compute["Compute ψ = g^(φ(q)/2N)"]
Verify["Verify ψ^(2N) ≡ 1 mod qand ψ^N ≡ -1 mod q"]
Store["Store ψ as root_"]
Fail["Invalid modulus"]

    Start --> Check
    Check --> Search
    Search --> Compute
    Compute --> Verify
    Verify --> Store
    Check --> Fail
    Verify --> Fail
```

**Power Tables**: Powers are stored in **bit-reversed order** for cache-efficient access during the Cooley-Tukey algorithm:

```
for (size_t i = 1; i < coeff_count; i++) {
    root_powers_[reverse_bits(i, coeff_count_power_)].set(power, modulus_);
    power = multiply_uint_mod(power, root, modulus_);
}
```

Sources: [native/src/seal/util/ntt.cpp L254-L278](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.cpp#L254-L278)

 [native/src/seal/util/ntt.cpp L280-L288](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.cpp#L280-L288)

---

## Memory Layout and Optimization

### Scrambled Order Storage

The root powers are stored in a scrambled (not bit-reversed) order to optimize memory access patterns during the DWT:

```mermaid
flowchart TD

Linear["Linear Orderψ^0, ψ^1, ψ^2, ..."]
BitRev["Bit-Reversed Orderfor forward NTT"]
Scrambled["Scrambled Orderfor inverse NTT"]
Forward["Forward NTT:Coalesced memory access"]
Inverse["Inverse NTT:Coalesced memory access"]

    Linear --> BitRev
    Linear --> Scrambled
    BitRev --> Forward
    Scrambled --> Inverse
```

**Inverse Root Powers Scrambling**:

```
for (size_t i = 1; i < coeff_count; i++) {
    inv_root_powers_[reverse_bits(i - 1, coeff_count_power_) + 1].set(power, modulus_);
    power = multiply_uint_mod(power, root, modulus_);
}
```

This ensures that as the DWT algorithm accesses roots in sequence, the memory accesses are contiguous, improving cache performance.

Sources: [native/src/seal/util/ntt.cpp L280-L288](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.cpp#L280-L288)

 [native/src/seal/util/dwthandler.h L62-L67](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/dwthandler.h#L62-L67)

---

## Code Entity Reference

### Primary Classes

| Class | File | Purpose |
| --- | --- | --- |
| `NTTTables` | [native/src/seal/util/ntt.h L69-L170](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.h#L69-L170) | Stores precomputed NTT data for a modulus |
| `DWTHandler` | [native/src/seal/util/dwthandler.h L69-L260](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/dwthandler.h#L69-L260) | Implements Cooley-Tukey FFT algorithm |
| `Arithmetic<uint64_t, MultiplyUIntModOperand, MultiplyUIntModOperand>` | [native/src/seal/util/ntt.h L20-L67](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.h#L20-L67) | Modular arithmetic for NTT |

### Key Functions

| Function | File | Description |
| --- | --- | --- |
| `ntt_negacyclic_harvey` | [native/src/seal/util/ntt.h L181-L226](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.h#L181-L226) | Forward NTT with full reduction |
| `ntt_negacyclic_harvey_lazy` | [native/src/seal/util/ntt.h L181-L226](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.h#L181-L226) | Forward NTT with lazy reduction |
| `inverse_ntt_negacyclic_harvey` | [native/src/seal/util/ntt.h L228-L273](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.h#L228-L273) | Inverse NTT with full reduction |
| `inverse_ntt_negacyclic_harvey_lazy` | [native/src/seal/util/ntt.h L228-L273](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.h#L228-L273) | Inverse NTT with lazy reduction |
| `dyadic_product_coeffmod` | [native/src/seal/util/polyarithsmallmod.cpp L226-L284](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.cpp#L226-L284) | Element-wise multiplication in NTT form |
| `CreateNTTTables` | [native/src/seal/util/ntt.cpp L377-L396](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.cpp#L377-L396) | Factory for creating NTTTables for multiple moduli |

Sources: [native/src/seal/util/ntt.h L1-L310](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.h#L1-L310)

 [native/src/seal/util/ntt.cpp L1-L500](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.cpp#L1-L500)