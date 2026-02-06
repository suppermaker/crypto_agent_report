# Evaluator - Homomorphic Operations

> **Relevant source files**
> * [native/examples/1_bfv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp)
> * [native/examples/examples.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp)
> * [native/examples/examples.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h)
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

This page documents the `Evaluator` class, which provides methods for performing homomorphic operations on encrypted data. The Evaluator allows arithmetic computations (addition, multiplication, etc.) and transformations (rotations, modulus switching) to be executed directly on `Ciphertext` objects without decryption.

For information about encoding/decoding data before encryption, see [Encoders - Data Encoding](/pfsongzw/SEAL/4.4-encoders-data-encoding). For details on encryption and decryption, see [Encryptor and Decryptor](/pfsongzw/SEAL/4.1-encryptor-and-decryptor). For low-level implementation details of RNS and NTT, see [Residue Number System](/pfsongzw/SEAL/5.1-residue-number-system-(rns)) and [Number Theoretic Transform](/pfsongzw/SEAL/5.2-number-theoretic-transform-(ntt)).

---

## Class Overview

The `Evaluator` class is instantiated with a `SEALContext` and provides homomorphic operations that work across all three supported schemes (BFV, BGV, CKKS). Each operation validates ciphertext metadata and performs scheme-appropriate computations.

```mermaid
flowchart TD

subgraph Data_Objects ["Data Objects"]
end

subgraph Core_Operations ["Core Operations"]
end

subgraph Evaluator_Construction ["Evaluator Construction"]
end

CTX["SEALContext"]
EVAL["Evaluator(context)"]
ARITH["Arithmetic Operationsadd, sub, multiply, square, negate"]
PLAIN["Plain Operationsadd_plain, sub_plain, multiply_plain"]
RELIN["Relinearizationrelinearize"]
MODSWITCH["Modulus Switchingmod_switch_to_next, mod_switch_to"]
RESCALE["Rescaling (CKKS)rescale_to_next, rescale_to"]
ROTATE["Rotationsrotate_rows, rotate_columns, rotate_vector"]
NTT_OPS["NTT Transformstransform_to_ntt, transform_from_ntt"]
CT1["Ciphertext"]
CT2["Ciphertext"]
PT["Plaintext"]
KEYS["RelinKeysGaloisKeys"]

    CTX --> EVAL
    EVAL --> ARITH
    EVAL --> PLAIN
    EVAL --> RELIN
    EVAL --> MODSWITCH
    EVAL --> RESCALE
    EVAL --> ROTATE
    CT1 --> ARITH
    CT2 --> ARITH
    PT --> PLAIN
    KEYS --> RELIN
    KEYS --> ROTATE
    ARITH --> CT1
    PLAIN --> CT1
    RELIN --> CT1
    MODSWITCH --> CT1
    RESCALE --> CT1
    ROTATE --> CT1
```

**Sources:** [native/src/seal/evaluator.h L74-L83](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L74-L83)

 [native/src/seal/evaluator.cpp L121-L128](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L121-L128)

---

## Arithmetic Operations

### Addition and Subtraction

Addition and subtraction are the cheapest homomorphic operations in terms of noise budget consumption. They work by adding/subtracting corresponding polynomial coefficients modulo the coefficient modulus.

| Operation | Method | Description | Noise Cost |
| --- | --- | --- | --- |
| Add | `add(ct1, ct2, dest)` | Adds two ciphertexts | ~1-2 bits |
| Add (in-place) | `add_inplace(ct1, ct2)` | Adds ct2 to ct1 | ~1-2 bits |
| Add Many | `add_many(cts, dest)` | Adds vector of ciphertexts | ~1-2 bits per addition |
| Subtract | `sub(ct1, ct2, dest)` | Subtracts ct2 from ct1 | ~1-2 bits |
| Subtract (in-place) | `sub_inplace(ct1, ct2)` | Subtracts ct2 from ct1 | ~1-2 bits |
| Negate | `negate(ct, dest)` | Negates all coefficients | Minimal |
| Negate (in-place) | `negate_inplace(ct)` | Negates in-place | Minimal |

**Requirements:**

* Both ciphertexts must have same `parms_id` (same level)
* Both must be in same NTT form state
* For CKKS, both must have same scale
* For BGV, correction factors are automatically balanced if different

```mermaid
flowchart TD

subgraph Addition_Process ["Addition Process"]
end

CT1["Ciphertext 1size: K1+1parms_id: Pscale: S"]
VALIDATE["Validate:- Same parms_id- Same NTT form- Same scale (CKKS)"]
CT2["Ciphertext 2size: K2+1parms_id: Pscale: S"]
BALANCE["BGV: Balancecorrection factors(if needed)"]
RESIZE["Resize to max(K1, K2)+1"]
ADD_POLY["add_poly_coeffmodAdd polynomialscomponent-wise"]
RESULT["Result Ciphertextsize: max(K1, K2)+1parms_id: Pscale: S"]

    CT1 --> VALIDATE
    CT2 --> VALIDATE
    VALIDATE --> BALANCE
    BALANCE --> RESIZE
```

**Implementation Details:**

* Addition resizes destination to `max(size1, size2)`
* For BGV with different correction factors, `balance_correction_factors()` is called to find optimal scalar multipliers
* Addition operates on RNS components via `add_poly_coeffmod` iterators

**Sources:** [native/src/seal/evaluator.cpp L155-L240](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L155-L240)

 [native/src/seal/evaluator.h L109-L158](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L109-L158)

 [native/src/seal/util/polyarithsmallmod.cpp L43-L86](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.cpp#L43-L86)

### Multiplication

Multiplication is the most expensive homomorphic operation. It increases ciphertext size from 2 polynomials to 3 and consumes significant noise budget (~log₂(plain_modulus) bits for BFV/BGV).

| Method | Description | Output Size |
| --- | --- | --- |
| `multiply(ct1, ct2, dest)` | Multiplies two ciphertexts | size1 + size2 - 1 |
| `multiply_inplace(ct1, ct2)` | Multiplies ct1 by ct2 | size1 + size2 - 1 |
| `square(ct, dest)` | Squares a ciphertext | 2 * size - 1 |
| `square_inplace(ct)` | Squares in-place | 2 * size - 1 |

**Scheme-Specific Implementations:**

```mermaid
flowchart TD

subgraph BFV_Multiplication_Steps ["BFV Multiplication Steps"]
end

subgraph Multiplication_Dispatch ["Multiplication Dispatch"]
end

MULT["multiply_inplace(ct1, ct2)"]
CHECK_SCHEME["Check scheme_type"]
BFV_MULT["bfv_multiplyBEHZ algorithm"]
BGV_MULT["bgv_multiplyTiled dyadic product"]
CKKS_MULT["ckks_multiplyTiled dyadic product"]
BEHZ1[""]
BEHZ2[""]
BEHZ3[""]
BEHZ4[""]
BEHZ5[""]
BEHZ6[""]
BEHZ7[""]
BEHZ8[""]

    BEHZ1 --> BEHZ2
    BEHZ2 --> BEHZ3
    BEHZ3 --> BEHZ4
    BEHZ4 --> BEHZ5
    BEHZ5 --> BEHZ6
    BEHZ6 --> BEHZ7
    BEHZ7 --> BEHZ8
```

**BFV Multiplication (BEHZ Algorithm):**
The BFV scheme uses the BEHZ (Brakerski-Halevi-Gentry-Zvika) variant which requires base extension and multiple RNS conversions.

**BGV/CKKS Multiplication:**
Both schemes use dyadic (element-wise) multiplication in NTT form with tiling optimization for cache efficiency.

**Tiling Optimization:**
For size-3 output (most common case), multiplication uses 256-coefficient tiles to keep 6 polynomials in L1 cache:

* 3 from encrypted1: `x[0], x[1], x[2]`
* 2 from encrypted2: `y[0], y[1]`
* 1 temporary buffer

**CKKS Scale Handling:**
For CKKS, the output scale is `scale1 * scale2`. The scale must remain within bounds defined by the coefficient modulus bit count.

**Sources:** [native/src/seal/evaluator.cpp L352-L393](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L352-L393)

 [native/src/seal/evaluator.cpp L395-L567](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L395-L567)

 [native/src/seal/evaluator.cpp L569-L708](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L569-L708)

 [native/src/seal/evaluator.cpp L710-L849](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L710-L849)

---

## Plain Operations

Plain operations perform arithmetic between a ciphertext and a plaintext, which is more efficient than ciphertext-ciphertext operations since plaintext doesn't have noise.

```mermaid
flowchart TD

subgraph Plain_Operation_Flow ["Plain Operation Flow"]
end

CT["Ciphertextparms_id: PNTT: N"]
PLAIN_OP["Plain Operationadd_plain_inplacesub_plain_inplacemultiply_plain_inplace"]
PT["Plaintextparms_id: P'NTT: N'"]
SWITCH["mod_switch_to_inplaceif P ≠ P'"]
NTT_CHECK["Check NTT forms"]
NTT_TRANS["Transform plaintextif needed"]
RESULT["Result Ciphertext"]

    PT --> SWITCH
```

| Operation | Method | Noise Cost | Notes |
| --- | --- | --- | --- |
| Add Plain | `add_plain_inplace(ct, pt)` | Minimal | Plaintext added to ct[0] |
| Subtract Plain | `sub_plain_inplace(ct, pt)` | Minimal | Plaintext subtracted from ct[0] |
| Multiply Plain | `multiply_plain_inplace(ct, pt)` | ~log₂(pt_norm) bits | All components multiplied |

**Plain Multiplication Details:**

* BFV: Plaintext scaled by Δ = q/t, then multiplied with each ciphertext component
* BGV: Direct multiplication, correction factor updated
* CKKS: Scale multiplied by plaintext scale

**Sources:** [native/src/seal/evaluator.cpp L851-L954](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L851-L954)

 [native/src/seal/evaluator.cpp L956-L1059](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L956-L1059)

 [native/src/seal/evaluator.cpp L1061-L1309](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L1061-L1309)

---

## Relinearization

Relinearization reduces ciphertext size back to 2 after multiplication. Without relinearization, ciphertext size grows with each multiplication, increasing computational cost exponentially.

```mermaid
flowchart TD

subgraph Relinearization_Process ["Relinearization Process"]
end

CT_IN["Input Ciphertextsize: K+1(K ≥ 2)"]
SWITCH["Key Switchingfor each componenti = 2 to K"]
RELIN_KEYS["RelinKeys(K-1 keys minimum)"]
DECOMPOSE["RNS decompositionof ct[i]"]
KEYSWITCH["switch_key_inplaceusing relin_keys[i-2]"]
ADD_RESULT["Add to ct[0] and ct[1]"]
CT_OUT["Output Ciphertextsize: 2"]

    SWITCH --> DECOMPOSE
    DECOMPOSE --> KEYSWITCH
```

**Method Signatures:**

* `relinearize_inplace(encrypted, relin_keys)` - Reduces to size 2
* `relinearize_inplace(encrypted, relin_keys, destination_size)` - Reduces to specified size

**Key Switching Operation:**
The core of relinearization is key switching, which converts encryption under one key to encryption under another. The process involves:

1. Decomposing ciphertext component into RNS representation
2. Using evaluation keys to perform base conversion
3. Performing NTT transforms for efficient multiplication
4. Accumulating results back to base ciphertext components

**Cost:**

* Consumes moderate noise budget
* Required after every multiplication in most applications
* Computational cost proportional to (size - 2) × decomposition_modulus_count

**Sources:** [native/src/seal/evaluator.cpp L1311-L1635](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L1311-L1635)

 [native/src/seal/evaluator.h L285-L331](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L285-L331)

---

## Modulus Switching and Rescaling

### Modulus Switching (BFV/BGV)

Modulus switching moves a ciphertext down the modulus chain by removing the last prime from the coefficient modulus. This reduces computational cost and noise without affecting the encrypted plaintext.

```mermaid
flowchart TD

subgraph Modulus_Switching_Operation ["Modulus Switching Operation"]
end

subgraph Modulus_Switching_Chain ["Modulus Switching Chain"]
end

CT_HIGH["Ciphertext at Level 3"]
DIVIDE["Divide and round:ct' = round(ct × q_new / q_old)"]
CT_LOW["Ciphertext at Level 2"]
BENEFIT["Benefits:- Reduced computation- Preserved noise budget- Smaller memory"]
L3["Level 3q = {q0, q1, q2, q3}160 bits"]
L2["Level 2q = {q0, q1, q2}110 bits"]
L1["Level 1q = {q0, q1}80 bits"]
L0["Level 0q = {q0}50 bits"]

    L3 --> L2
    L2 --> L1
    L1 --> L0
```

**Methods:**

* `mod_switch_to_next(ct, dest)` - Switch down one level
* `mod_switch_to_next_inplace(ct)` - Switch down one level in-place
* `mod_switch_to(ct, parms_id, dest)` - Switch to specific level
* `mod_switch_to_inplace(ct, parms_id)` - Switch to specific level in-place

**Algorithm:**

1. Extract `q_last` (last prime in current modulus)
2. For each polynomial coefficient: `new_coeff = round(coeff / q_last)`
3. Update ciphertext `parms_id` to next level
4. For BGV: Update correction factor

**Sources:** [native/src/seal/evaluator.cpp L1637-L1751](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L1637-L1751)

 [native/src/seal/evaluator.h L333-L389](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L333-L389)

### Rescaling (CKKS)

Rescaling in CKKS is similar to modulus switching but also divides the scale by the dropped prime. This is essential for managing the fixed-point precision in CKKS.

```mermaid
flowchart TD

subgraph CKKS_Rescaling ["CKKS Rescaling"]
end

CT_IN["Ciphertextlevel: 3scale: s × q3"]
CHECK["Validate:- Not at lowest level- Scale ≤ q_last"]
DIV_ROUND["Divide and roundby q_last"]
UPDATE["Update:- level: 2- scale: s"]
CT_OUT["Rescaled Ciphertextlevel: 2scale: s"]
```

**Methods:**

* `rescale_to_next(ct, dest)` - Rescale down one level
* `rescale_to_next_inplace(ct)` - Rescale in-place
* `rescale_to(ct, parms_id, dest)` - Rescale to specific level
* `rescale_to_inplace(ct, parms_id)` - Rescale to specific level in-place

**Key Difference from Modulus Switching:**

* Modulus switching (BFV/BGV): Preserves encrypted value, manages noise
* Rescaling (CKKS): Divides both ciphertext coefficients AND scale, manages precision

**Usage Pattern in CKKS:**
After every multiplication, the scale becomes `scale1 * scale2`. Rescaling brings it back to the target scale, allowing further operations.

**Sources:** [native/src/seal/evaluator.cpp L1753-L1819](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L1753-L1819)

 [native/src/seal/evaluator.h L391-L466](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L391-L466)

---

## NTT Transformations

The Number Theoretic Transform (NTT) is the polynomial representation used for efficient multiplication. Transforming to/from NTT form is explicitly exposed for advanced use cases.

```mermaid
flowchart TD

subgraph Scheme_Default_States ["Scheme Default States"]
end

subgraph NTT_State_Management ["NTT State Management"]
end

BFV_DEFAULT["BFV/BGV Default:Coefficient form"]
CKKS_DEFAULT["CKKS Default:NTT form"]
COEFF["Coefficient FormStandard polynomialrepresentation"]
TO_NTT["transform_to_ntt_inplaceForward NTT"]
NTT_FORM["NTT FormEvaluation pointsrepresentation"]
FROM_NTT["transform_from_ntt_inplaceInverse NTT"]
```

**Methods:**

* `transform_to_ntt(ct, dest)` - Transform ciphertext to NTT form
* `transform_to_ntt_inplace(ct)` - Transform in-place
* `transform_to_ntt(pt, parms_id, dest)` - Transform plaintext to NTT form
* `transform_to_ntt_inplace(pt, parms_id)` - Transform plaintext in-place
* `transform_from_ntt(ct, dest)` - Transform from NTT form
* `transform_from_ntt_inplace(ct)` - Transform from NTT in-place

**Default NTT States:**

| Scheme | Default State | Reason |
| --- | --- | --- |
| BFV | Coefficient form | Allows addition with plaintexts directly |
| BGV | NTT form | Optimized for multiplication |
| CKKS | NTT form | Natural representation for approximate arithmetic |

**Advanced Use Case - Fast Plain Multiplication:**
When multiplying a ciphertext by the same plaintext multiple times:

```
1. Transform plaintext to NTT once: transform_to_ntt(pt)
2. For each ciphertext ct:
   - Ensure ct is in NTT form
   - multiply_plain_inplace(ct, pt)  // Fast, no NTT overhead
```

**Sources:** [native/src/seal/evaluator.cpp L2062-L2152](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L2062-L2152)

 [native/src/seal/evaluator.h L468-L582](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L468-L582)

---

## Rotations and Galois Automorphisms

Rotations enable powerful SIMD operations on batched data by cyclically shifting slots in encrypted vectors or matrices. All rotations are implemented via Galois automorphisms and require Galois keys.

```mermaid
flowchart TD

subgraph Complex_Conjugate_CKKS ["Complex Conjugate (CKKS)"]
end

subgraph Vector_Rotation_CKKS ["Vector Rotation (CKKS)"]
end

subgraph Column_Rotation_BFVBGVCKKS ["Column Rotation (BFV/BGV/CKKS)"]
end

subgraph Row_Rotations_BFVBGVCKKS ["Row Rotations (BFV/BGV/CKKS)"]
end

subgraph Rotation_Types ["Rotation Types"]
end

BATCH_VIEW["Batched View2 × (N/2) matrixfor BFV/BGV"]
VECTOR_VIEW["Vector ViewN/2 complex slotsfor CKKS"]
ROW_LEFT["rotate_rows(ct, steps, gal_keys)Shift left by steps"]
ROW_RIGHT["rotate_rows(ct, -steps, gal_keys)Shift right by steps"]
COL_SWAP["rotate_columns(ct, gal_keys)Swap rows"]
VEC_ROT["rotate_vector(ct, steps, gal_keys)Cyclic rotation"]
CONJ["complex_conjugate(ct, gal_keys)Element-wise conjugation"]
```

### Rotation Methods

| Method | Description | Applies To | Galois Key Required |
| --- | --- | --- | --- |
| `rotate_rows(ct, steps, gal_keys)` | Rotate matrix rows left by `steps` | BFV/BGV/CKKS | Yes (for steps) |
| `rotate_columns(ct, gal_keys)` | Swap matrix rows | BFV/BGV/CKKS | Yes (for swap) |
| `rotate_vector(ct, steps, gal_keys)` | Rotate vector cyclically | CKKS only | Yes (for steps) |
| `complex_conjugate(ct, gal_keys)` | Conjugate all slots | CKKS only | Yes (for conjugate) |

### Galois Automorphism Implementation

All rotations use Galois automorphisms, which permute polynomial coefficients according to a specific pattern. The core operation is `apply_galois`.

```mermaid
flowchart TD

subgraph Permutation ["Permutation"]
end

subgraph apply_galois_Steps ["apply_galois Steps"]
end

subgraph Galois_Automorphism_Process ["Galois Automorphism Process"]
end

CT_IN["Input Ciphertext"]
GALOIS_ELT["Galois ElementDetermines permutation"]
GALOIS_KEYS["GaloisKeysKey switching keys"]
STEP1[""]
STEP2[""]
STEP3[""]
GALOIS_TOOL["GaloisToolCompute permutation tables"]
APPLY_GALOIS["apply_galois_inplacePermute coefficients"]

    STEP1 --> STEP2
    STEP2 --> STEP3
```

**Galois Element Calculation:**
Different operations use different Galois elements:

* Row rotation by `steps`: Computed from `steps` and `poly_modulus_degree`
* Column swap: Fixed Galois element based on scheme
* Vector rotation: Same as row rotation for CKKS
* Complex conjugate: Fixed conjugation element

**Key Requirement:**
For each rotation step value, a corresponding Galois key must exist in the `GaloisKeys` object. Keys are generated during key generation by specifying which rotations will be needed.

**Sources:** [native/src/seal/evaluator.cpp L1946-L2060](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L1946-L2060)

 [native/src/seal/evaluator.h L584-L718](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L584-L718)

---

## Exponentiation

The Evaluator provides a method to raise a ciphertext to a positive integer power using repeated squaring and multiplication.

```mermaid
flowchart TD

subgraph Exponentiation_Algorithm ["Exponentiation Algorithm"]
end

CT_IN["Ciphertextbase"]
SQ_MULT["Repeated Squaringand Multiplication"]
EXPONENT["uint64_t exponent"]
RELIN["Relinearizeafter each operation"]
CT_OUT["Ciphertextbase^exponent"]
```

**Method:**

* `exponentiate_inplace(ct, exponent, relin_keys)` - Raise to power in-place

**Algorithm (Binary Exponentiation):**

1. Start with result = 1 (encrypted)
2. For each bit in exponent (from LSB to MSB):
* Square the base
* Relinearize
* If bit is 1, multiply result by base and relinearize
3. Return result

**Noise Considerations:**
Exponentiation consumes noise budget rapidly. For exponent `e`, approximately `⌈log₂(e)⌉` multiplications are needed, each consuming ~log₂(plain_modulus) bits of noise.

**Sources:** [native/src/seal/evaluator.cpp L1821-L1944](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L1821-L1944)

 [native/src/seal/evaluator.h L720-L755](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L720-L755)

---

## Scheme-Specific Operation Behaviors

Different schemes have different requirements and behaviors for the same operations.

### Operation Compatibility Matrix

| Operation | BFV | BGV | CKKS | Notes |
| --- | --- | --- | --- | --- |
| Add/Subtract | ✓ | ✓ | ✓ | All schemes supported |
| Multiply | ✓ (BEHZ) | ✓ (Dyadic) | ✓ (Dyadic) | Different algorithms |
| Plain Multiply | ✓ | ✓ | ✓ | Scale handling differs |
| Modulus Switch | ✓ | ✓ | ✗ | Not used in CKKS |
| Rescale | ✗ | ✗ | ✓ | CKKS only |
| Rotate Rows | ✓ | ✓ | ✓ | All schemes |
| Rotate Vector | ✗ | ✗ | ✓ | CKKS only |
| Complex Conjugate | ✗ | ✗ | ✓ | CKKS only |

### NTT Form Requirements

```mermaid
flowchart TD

subgraph CKKS_NTT_Requirements ["CKKS NTT Requirements"]
end

subgraph BGV_NTT_Requirements ["BGV NTT Requirements"]
end

subgraph BFV_NTT_Requirements ["BFV NTT Requirements"]
end

CKKS_ADD["Addition: Any form OK"]
CKKS_MULT["Multiplication: NTT form required"]
CKKS_PLAIN["Plain operations: Matching form required"]
BGV_ADD["Addition: Any form OK"]
BGV_MULT["Multiplication: NTT form required"]
BGV_PLAIN["Plain operations: Matching form required"]
BFV_ADD["Addition: Any form OK"]
BFV_MULT["Multiplication: Coefficient form required"]
BFV_PLAIN["Plain operations: Any form OK"]
```

### Scale Management (CKKS)

CKKS operations affect the scale (fixed-point precision factor):

| Operation | Scale Behavior |
| --- | --- |
| Addition | Requires same scale; preserved |
| Multiplication | `scale_out = scale1 × scale2` |
| Plain Multiplication | `scale_out = scale × plain_scale` |
| Rescale | `scale_out = scale / q_last` |

**Typical CKKS Pattern:**

```
1. Encode with scale = 2^40
2. Encrypt at level 3
3. Multiply: scale becomes 2^80
4. Rescale: scale back to 2^40, level to 2
5. Multiply again: scale becomes 2^80
6. Rescale: scale back to 2^40, level to 1
```

### BGV Correction Factor

BGV maintains a `correction_factor` for each ciphertext. Operations handle this automatically:

* **Addition/Subtraction**: If factors differ, they are balanced using `balance_correction_factors()`
* **Multiplication**: Factor is updated based on operation
* **Modulus Switching**: Factor is adjusted for new level

**Sources:** [native/src/seal/evaluator.cpp L369-L385](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L369-L385)

 [native/src/seal/evaluator.cpp L197-L216](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L197-L216)

 [native/src/seal/evaluator.h L22-L73](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L22-L73)

---

## Memory Management

All Evaluator operations that require temporary allocations accept an optional `MemoryPoolHandle` parameter. If not provided, the global memory pool is used.

```mermaid
flowchart TD

subgraph Allocation_Patterns ["Allocation Patterns"]
end

subgraph Memory_Pool_Usage ["Memory Pool Usage"]
end

GLOBAL["MemoryManager::GetPool()Global pool (default)"]
CUSTOM["Custom MemoryPoolHandleThread-local or fixed"]
ALLOC["SEAL_ALLOCATE macrosTemporary allocations"]
MULTIPLY["multiply_inplaceLarge temp buffers"]
RELIN["relinearize_inplaceKey switching buffers"]
ROTATE["rotate_rowsPermutation buffers"]

    GLOBAL --> ALLOC
    CUSTOM --> ALLOC
    ALLOC --> MULTIPLY
    ALLOC --> RELIN
    ALLOC --> ROTATE
```

**Memory-Intensive Operations:**

1. **Multiplication** (especially BFV): Allocates temporary space for base extensions and RNS conversions
2. **Relinearization**: Allocates buffers for key switching and RNS decomposition
3. **Rotations**: Allocates space for permuted polynomials

**Memory Pool Selection:**

```
// Use global pool (default)
evaluator.multiply_inplace(ct1, ct2);

// Use thread-local pool
auto pool = MemoryManager::GetPool(mm_prof_opt::mm_force_thread_local);
evaluator.multiply_inplace(ct1, ct2, pool);

// Use custom pool
MemoryPoolHandle custom_pool = MemoryPoolHandle::New();
evaluator.multiply_inplace(ct1, ct2, custom_pool);
```

**Sources:** [native/src/seal/evaluator.cpp L352-L393](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L352-L393)

 [native/src/seal/evaluator.h L199-L247](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L199-L247)

---

## Operation Validation

Every Evaluator operation performs extensive validation before execution:

```mermaid
flowchart TD

subgraph Error_Handling ["Error Handling"]
end

subgraph Validation_Checks ["Validation Checks"]
end

META["is_metadata_valid_for(ct, context)Verify parms_id validity"]
BUFFER["is_buffer_valid(ct)Verify data integrity"]
PARMS_MATCH["parms_id equalityCheck level match"]
NTT_MATCH["is_ntt_form matchVerify transform state"]
SCALE_MATCH["Scale match (CKKS)Verify scale equality"]
SIZE_CHECK["Size boundsPrevent overflow"]
INVALID_ARG["throw invalid_argumentParameter errors"]
LOGIC_ERROR["throw logic_errorState errors"]
TRANSPARENT["Conditional: throw logic_errorif SEAL_THROW_ON_TRANSPARENT_CIPHERTEXT"]
```

**Common Validation Errors:**

* `"encrypted is not valid for encryption parameters"` - Invalid parms_id
* `"encrypted1 and encrypted2 parameter mismatch"` - Different levels
* `"NTT form mismatch"` - One in NTT form, other not
* `"scale mismatch"` - CKKS ciphertexts have different scales
* `"encrypted is already at lowest level"` - Cannot modulus switch further
* `"result ciphertext is transparent"` - Ciphertext decrypts to zero (if check enabled)

**Transparent Ciphertext Detection:**
When compiled with `SEAL_THROW_ON_TRANSPARENT_CIPHERTEXT`, operations throw an error if the result is transparent (encrypts to zero). This can occur through:

* Subtracting identical ciphertexts
* Multiplying by zero (plaintext)
* Other cancellation operations

**Sources:** [native/src/seal/evaluator.cpp L132-L153](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L132-L153)

 [native/src/seal/evaluator.cpp L155-L177](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L155-L177)

 [native/src/seal/valcheck.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/valcheck.h)

---

## Usage Examples

### Basic Arithmetic

```
SEALContext context(parms);
Evaluator evaluator(context);
Ciphertext ct1, ct2, ct3;
// ... encrypt ct1 and ct2 ...

// Addition
evaluator.add(ct1, ct2, ct3);  // ct3 = ct1 + ct2

// Multiplication and relinearization
evaluator.multiply_inplace(ct1, ct2);      // ct1 = ct1 * ct2 (size 3)
evaluator.relinearize_inplace(ct1, relin_keys);  // ct1 size reduced to 2
```

### CKKS Computation with Rescaling

```
// Compute (ct1 * ct2) + (ct3 * ct4)
Ciphertext temp1, temp2, result;

// First product
evaluator.multiply(ct1, ct2, temp1);         // Scale: s^2
evaluator.rescale_to_next_inplace(temp1);   // Scale: s, level decreased

// Second product
evaluator.multiply(ct3, ct4, temp2);         // Scale: s^2
evaluator.rescale_to_next_inplace(temp2);   // Scale: s, level decreased

// Addition (scales and levels now match)
evaluator.add(temp1, temp2, result);
```

### Batched Matrix Operations

```
// Rotate rows in batched representation
Ciphertext rotated;
evaluator.rotate_rows(encrypted_matrix, 1, galois_keys, rotated);

// Swap rows (column rotation)
evaluator.rotate_columns_inplace(encrypted_matrix, galois_keys);

// Sum all elements (needs log(N/2) rotations)
Ciphertext sum = encrypted_vector;
for (int i = 1; i < slot_count; i *= 2) {
    Ciphertext rotated;
    evaluator.rotate_vector(sum, i, galois_keys, rotated);
    evaluator.add_inplace(sum, rotated);
}
// sum now contains total sum in all slots
```

**Sources:** [native/examples/1_bfv_basics.cpp L140-L350](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L140-L350)

 [native/examples/5_ckks_basics.cpp L100-L400](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/5_ckks_basics.cpp#L100-L400)

 [native/examples/6_rotation.cpp L50-L200](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/6_rotation.cpp#L50-L200)