# Homomorphic Encryption Schemes

> **Relevant source files**
> * [native/examples/1_bfv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp)
> * [native/examples/examples.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp)
> * [native/examples/examples.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h)
> * [native/src/seal/batchencoder.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.cpp)
> * [native/src/seal/batchencoder.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.h)
> * [native/src/seal/ckks.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.cpp)
> * [native/src/seal/ckks.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.h)
> * [native/src/seal/evaluator.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp)
> * [native/src/seal/evaluator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h)
> * [native/src/seal/util/iterator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h)

## Purpose and Scope

This page explains the three homomorphic encryption schemes supported by Microsoft SEAL: **BFV** (Brakerski-Fan-Vercauteren), **BGV** (Brakerski-Gentry-Vaikuntanathan), and **CKKS** (Cheon-Kim-Kim-Song). Each scheme has distinct characteristics, use cases, and parameter requirements. This page describes what each scheme does, when to use each one, and how they differ in implementation.

For information about encryption parameters and the `SEALContext` object that validates parameters for each scheme, see [Encryption Parameters and SEALContext](/pfsongzw/SEAL/3.1-encryption-parameters-and-sealcontext). For details about noise management specific to each scheme, see [Noise Budget and Modulus Switching](/pfsongzw/SEAL/3.3-noise-budget-and-modulus-switching).

## Scheme Overview

SEAL supports three homomorphic encryption schemes, each designed for different computational needs:

```mermaid
flowchart TD

subgraph Evaluator_Methods ["Evaluator Methods"]
end

subgraph Encoders ["Encoders"]
end

subgraph Scheme_Selection ["Scheme Selection"]
end

SCHEME_TYPE["scheme_type enum(native/src/seal/encryptionparams.h)"]
BFV["scheme_type::bfvExact Integer ArithmeticScale by Δ = q/t"]
BGV["scheme_type::bgvExact Integer ArithmeticCorrection Factor Management"]
CKKS["scheme_type::ckksApproximate Real/ComplexScale Management"]
BATCH["BatchEncoder(native/src/seal/batchencoder.h)N slots (2×N/2 matrix)Integer mod t"]
CKKS_ENC["CKKSEncoder(native/src/seal/ckks.h)N/2 slotsComplex numbers"]
BFV_MUL["bfv_multiply()(native/src/seal/evaluator.cpp:395-567)BEHZ approach"]
BGV_MUL["bgv_multiply()(native/src/seal/evaluator.cpp:710-848)Correction factors"]
CKKS_MUL["ckks_multiply()(native/src/seal/evaluator.cpp:569-708)Scale multiplication"]

    BFV --> BATCH
    BGV --> BATCH
    CKKS --> CKKS
    BFV --> BFV
    BGV --> BGV
```

**Sources:** [native/src/seal/evaluator.cpp L369-L385](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L369-L385)

 [native/src/seal/batchencoder.cpp L26-L29](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.cpp#L26-L29)

 [native/src/seal/ckks.cpp L13-L25](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.cpp#L13-L25)

## BFV Scheme

### Overview

BFV (Brakerski-Fan-Vercauteren) performs **exact integer arithmetic** on encrypted data. The scheme uses a scaling factor Δ = ⌊q/t⌋ where `q` is the coefficient modulus and `t` is the plaintext modulus. BFV is suitable for computations that require exact results, such as database queries, statistical computations on integers, and machine learning inference on quantized models.

### Parameter Requirements

```mermaid
flowchart TD

subgraph BFV_Parameters ["BFV Parameters"]
end

PARMS["EncryptionParametersscheme_type::bfv"]
POLY["poly_modulus_degreePower of 2: 1024-32768"]
COEFF["coeff_modulusProduct of primes"]
PLAIN["plain_modulusInteger modulus tREQUIRED"]
BATCHING["t ≡ 1 (mod 2N)t must be prime"]

    PARMS --> POLY
    PARMS --> COEFF
    PARMS --> PLAIN
    PLAIN --> BATCHING
```

**Key characteristics:**

* **Requires `plain_modulus`**: Must be set to a positive integer (typically prime)
* **Batching support**: If `plain_modulus` is prime and ≡ 1 (mod 2N), enables `BatchEncoder` for SIMD operations
* **Noise budget**: Fresh ciphertext has ~log₂(q/t) bits of noise budget
* **Noise consumption**: Multiplication consumes ~log₂(t) + overhead bits

**Sources:** [native/examples/1_bfv_basics.cpp L43-L120](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L43-L120)

 [native/src/seal/evaluator.cpp L35-L38](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L35-L38)

### Encoding and Encryption

BFV uses `BatchEncoder` to pack multiple integers into a single plaintext:

```mermaid
flowchart TD

subgraph BFV_Encoding_Flow ["BFV Encoding Flow"]
end

INPUT["vectorUp to N integersmod t"]
BATCH_ENC["BatchEncoder::encode()(batchencoder.cpp:110-149)"]
PLAIN["PlaintextPolynomial coefficients"]
ENCRYPTOR["Encryptor::encrypt()"]
CIPHER["CiphertextSize 2NTT form: false"]

    PLAIN --> ENCRYPTOR
    ENCRYPTOR --> CIPHER
```

The `BatchEncoder` views the plaintext as a 2×(N/2) matrix, enabling efficient SIMD operations. The first N/2 elements form the first row, and the second N/2 elements form the second row.

**Sources:** [native/src/seal/batchencoder.cpp L110-L149](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.cpp#L110-L149)

 [native/examples/2_encoders.cpp L30-L204](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L30-L204)

### Multiplication Implementation

BFV multiplication uses the BEHZ (Bajard-Eynard-Hasan-Zucca) RNS variant:

```mermaid
flowchart TD

START["Input: encrypted1, encrypted2Both in coefficient form"]
CHECK["Check: NOT in NTT form(evaluator.cpp:397-400)"]
EXTEND["Step 1-2: Extend to base q∪Bsk∪{m_tilde}Montgomery reduction(evaluator.cpp:456-469)"]
NTT["Step 3: Transform to NTT form(evaluator.cpp:460,472)"]
DYADIC["Step 4: Dyadic multiplication(evaluator.cpp:496-541)"]
INTT["Step 5: Inverse NTT(evaluator.cpp:545-546)"]
SCALE["Step 6: Multiply by t(evaluator.cpp:554,556)"]
FLOOR["Step 7: Fast floor(·/q)(evaluator.cpp:562)"]
CONVERT["Step 8: Convert back to base q(evaluator.cpp:565)"]
RESULT["Output: encrypted1Size 3 (2+2-1)"]

    START --> CHECK
    CHECK --> EXTEND
    EXTEND --> NTT
    NTT --> DYADIC
    DYADIC --> INTT
    INTT --> SCALE
    SCALE --> FLOOR
    FLOOR --> CONVERT
    CONVERT --> RESULT
```

**Sources:** [native/src/seal/evaluator.cpp L395-L567](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L395-L567)

## BGV Scheme

### Overview

BGV (Brakerski-Gentry-Vaikuntanathan) is similar to BFV but uses **correction factors** to manage ciphertext scaling. BGV is more efficient for certain computation patterns and provides better noise management for deep circuits compared to BFV.

### Correction Factors

The key difference between BGV and BFV is the use of correction factors stored in `Ciphertext::correction_factor()`:

```mermaid
flowchart TD

subgraph BGV_Addition_with_Different_Factors ["BGV Addition with Different Factors"]
end

CT1["Ciphertext 1correction_factor = f1"]
BALANCE["balance_correction_factors()(evaluator.cpp:56-118)Find e1, e2 such thate1·f1 = e2·f2 = f (mod t)"]
CT2["Ciphertext 2correction_factor = f2"]
SCALE1["Multiply CT1 by e1"]
SCALE2["Multiply CT2 by e2"]
ADD["Coefficient-wise addition"]
RESULT["Resultcorrection_factor = f"]

    CT1 --> BALANCE
    CT2 --> BALANCE
    BALANCE --> SCALE1
    BALANCE --> SCALE2
    SCALE1 --> ADD
    SCALE2 --> ADD
    ADD --> RESULT
```

When adding ciphertexts with different correction factors, BGV balances them using the Extended Euclidean Algorithm to minimize the absolute values of the scaling factors.

**Sources:** [native/src/seal/evaluator.cpp L56-L118](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L56-L118)

 [native/src/seal/evaluator.cpp L197-L216](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L197-L216)

### Multiplication Implementation

BGV multiplication is similar to BFV but operates in NTT form and maintains correction factors:

```mermaid
flowchart TD

START["Input: encrypted1, encrypted2Both in NTT form"]
CHECK["Check: Must be in NTT form(evaluator.cpp:712-715)"]
DYADIC["Dyadic multiplicationTiled implementation(evaluator.cpp:740-798)"]
FACTOR["Update correction_factorproduct of input factors"]
RESULT["Output: encrypted1Size 3Still in NTT form"]

    START --> CHECK
    CHECK --> DYADIC
    DYADIC --> FACTOR
    FACTOR --> RESULT
```

**Sources:** [native/src/seal/evaluator.cpp L710-L848](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L710-L848)

## CKKS Scheme

### Overview

CKKS (Cheon-Kim-Kim-Song) performs **approximate arithmetic on real or complex numbers**. Unlike BFV/BGV which provide exact results, CKKS introduces a controlled amount of error to enable efficient floating-point-like operations. CKKS is ideal for machine learning, signal processing, and numerical computations where approximate results are acceptable.

### Parameter Requirements

```mermaid
flowchart TD

subgraph CKKS_Parameters ["CKKS Parameters"]
end

PARMS["EncryptionParametersscheme_type::ckks"]
POLY["poly_modulus_degreePower of 2"]
COEFF["coeff_modulusCarefully selected primes"]
PLAIN["plain_modulusNOT USED (set to 0)"]
SCALE["scale parameterEncoding precisionTypically 2^30 to 2^60"]
NOTE["Message storedmodulo coeff_modulus"]

    PARMS --> POLY
    PARMS --> COEFF
    PARMS --> PLAIN
    PARMS --> SCALE
    PLAIN --> NOTE
```

**Key characteristics:**

* **No `plain_modulus`**: Set to 0 or omitted; not used in CKKS
* **Scale parameter**: Specified during encoding, determines precision
* **Always in NTT form**: All operations performed in NTT domain
* **N/2 slots**: Half the polynomial degree, each slot holds a complex number

**Sources:** [native/examples/2_encoders.cpp L218-L229](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L218-L229)

 [native/src/seal/evaluator.cpp L39-L41](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L39-L41)

### Encoding and Encryption

CKKS uses `CKKSEncoder` to encode real or complex vectors:

```mermaid
flowchart TD

subgraph CKKS_Encoding_Flow ["CKKS Encoding Flow"]
end

INPUT["vector orvector>Up to N/2 values"]
CKKS_ENC["CKKSEncoder::encode()(ckks.cpp:75-214)"]
SCALE_PARAM["scale parametere.g., 2^30"]
PLAIN["PlaintextN coefficients in NTT formscale metadata"]
ENCRYPTOR["Encryptor::encrypt()"]
CIPHER["CiphertextSize 2NTT form: truescale metadata"]

    PLAIN --> ENCRYPTOR
    ENCRYPTOR --> CIPHER
```

The encoding process:

1. Apply DFT (Discrete Fourier Transform) to input vector
2. Scale by the `scale` parameter
3. Round to nearest integers
4. Perform inverse NTT to get polynomial coefficients
5. Decompose into RNS representation

**Sources:** [native/src/seal/ckks.cpp L75-L214](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.cpp#L75-L214)

 [native/examples/2_encoders.cpp L262-L346](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L262-L346)

### Scale Management

CKKS multiplication multiplies the scales of input ciphertexts:

```mermaid
flowchart TD

START["Input: CT1 (scale s1)CT2 (scale s2)"]
CHECK["Check: Both in NTT form(evaluator.cpp:571-574)"]
DYADIC["Dyadic multiplicationOptimized tiling for size=3(evaluator.cpp:604-663)"]
SCALE["Result scale = s1 × s2(evaluator.cpp:703)"]
RESCALE["Rescaling requiredto reduce scale back(separate operation)"]

    START --> CHECK
    CHECK --> DYADIC
    DYADIC --> SCALE
    SCALE --> RESCALE
```

After multiplication, the scale grows (e.g., 2³⁰ × 2³⁰ = 2⁶⁰). The **rescaling** operation must be applied to reduce the scale back down by dividing by a coefficient modulus prime and switching down one level in the modulus chain.

**Sources:** [native/src/seal/evaluator.cpp L569-L708](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L569-L708)

## Scheme Comparison

| Feature | BFV | BGV | CKKS |
| --- | --- | --- | --- |
| **Arithmetic Type** | Exact integers | Exact integers | Approximate real/complex |
| **plain_modulus** | Required (integer) | Required (integer) | Not used (0) |
| **Encoding** | `BatchEncoder` | `BatchEncoder` | `CKKSEncoder` |
| **Slot Count** | N | N | N/2 |
| **Slot Type** | Integer mod t | Integer mod t | Complex number |
| **Default NTT Form** | No (coefficient) | Yes (NTT) | Yes (NTT) |
| **Scale Management** | Implicit (Δ=q/t) | Correction factors | Explicit scale parameter |
| **Multiplication Output** | Size 3, coefficient | Size 3, NTT | Size 3, NTT |
| **Post-Multiply Operation** | Relinearize | Relinearize | Rescale then relinearize |
| **Best For** | Integer computations, exact results | Integer circuits, better noise control | ML, signal processing, approximate |

**Sources:** [native/src/seal/evaluator.cpp L369-L385](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L369-L385)

 [native/examples/examples.h L58-L108](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h#L58-L108)

## Choosing a Scheme

```mermaid
flowchart TD

START["Select Encryption Scheme"]
EXACT["Need exactinteger results?"]
COMPLEX["Working withreal/complex numbers?"]
NOISE["Need better noisemanagement fordeep circuits?"]
BFV_USE["Use BFVscheme_type::bfvExample: 1_bfv_basics.cpp"]
BGV_USE["Use BGVscheme_type::bgvExample: 4_bgv_basics.cpp"]
CKKS_USE["Use CKKSscheme_type::ckksExample: 5_ckks_basics.cpp"]

    START --> EXACT
    EXACT --> NOISE
    EXACT --> COMPLEX
```

**Use BFV when:**

* You need exact integer arithmetic
* Results must be deterministic
* Application: database queries, voting systems, simple statistics

**Use BGV when:**

* You need exact integer arithmetic
* You have deep multiplicative circuits
* You want better control over noise growth
* Application: complex integer computations, some ML inference

**Use CKKS when:**

* Working with real or complex numbers
* Approximate results are acceptable
* Need efficient floating-point-like operations
* Application: machine learning training/inference, signal processing, numerical analysis

**Sources:** [native/examples/1_bfv_basics.cpp L9-L42](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L9-L42)

 [native/examples/2_encoders.cpp L210-L223](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L210-L223)

## Implementation Code Mapping

### Setting the Scheme

```
// Define in EncryptionParameters constructor
EncryptionParameters parms(scheme_type::bfv);   // or
EncryptionParameters parms(scheme_type::bgv);   // or
EncryptionParameters parms(scheme_type::ckks);
```

**Source:** [native/examples/1_bfv_basics.cpp

43](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L43-L43)

### Scheme Detection in Evaluator

The `Evaluator::multiply_inplace()` method dispatches to scheme-specific implementations:

```mermaid
flowchart TD

MULT["Evaluator::multiply_inplace()(evaluator.cpp:352-393)"]
SWITCH["switch(scheme())"]
BFV["case scheme_type::bfv:bfv_multiply()(line 372)"]
CKKS["case scheme_type::ckks:ckks_multiply()(line 376)"]
BGV["case scheme_type::bgv:bgv_multiply()(line 380)"]

    MULT --> SWITCH
    SWITCH --> BFV
    SWITCH --> CKKS
    SWITCH --> BGV
```

**Source:** [native/src/seal/evaluator.cpp L369-L385](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L369-L385)

### Encoder Validation

Both `BatchEncoder` and `CKKSEncoder` validate the scheme during construction:

**BatchEncoder:**

```
// Checks scheme is BFV or BGV
if (context_data.parms().scheme() != scheme_type::bfv && 
    context_data.parms().scheme() != scheme_type::bgv)
{
    throw invalid_argument("unsupported scheme");
}
```

**CKKSEncoder:**

```
// Checks scheme is CKKS
if (context_data.parms().scheme() != scheme_type::ckks)
{
    throw invalid_argument("unsupported scheme");
}
```

**Sources:** [native/src/seal/batchencoder.cpp L26-L29](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.cpp#L26-L29)

 [native/src/seal/ckks.cpp L22-L25](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.cpp#L22-L25)