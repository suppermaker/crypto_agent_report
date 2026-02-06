# CKKS Advanced Features

> **Relevant source files**
> * [src/binfhe/examples/boolean-truth-tables.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp)
> * [src/pke/examples/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md)
> * [src/pke/include/scheme/ckksrns/ckksrns-fhe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h)
> * [src/pke/lib/encoding/ckkspackedencoding.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp)
> * [src/pke/unittest/utckksrns/UnitTestBootstrap.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestBootstrap.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp)

## Purpose and Scope

This document covers advanced operations and security features of the CKKS scheme beyond basic arithmetic operations. These features enable:

* **Non-polynomial function evaluation** using Chebyshev and power series approximations
* **Functional bootstrapping** for discrete function evaluation with lookup tables
* **Interactive bootstrapping** for multiparty computation scenarios
* **Noise flooding modes** for enhanced security guarantees

For basic CKKS encoding and arithmetic operations, see [CKKS Encoding and Basic Operations](/pfsongzw/openfhe-development/4.1-ckks-encoding-and-basic-operations). For bootstrapping fundamentals, see [CKKS Bootstrapping](/pfsongzw/openfhe-development/4.3-ckks-bootstrapping). For scaling and noise management, see [CKKS Scaling and Rescaling](/pfsongzw/openfhe-development/4.2-ckks-scaling-and-rescaling).

---

## Overview of Advanced CKKS Operations

The following diagram shows how advanced CKKS features extend the basic scheme capabilities:

```mermaid
flowchart TD

subgraph Security_Enhancements ["Security Enhancements"]
end

subgraph Interactive_Bootstrapping ["Interactive Bootstrapping"]
end

subgraph Functional_Bootstrapping ["Functional Bootstrapping"]
end

subgraph Advanced_Function_Evaluation ["Advanced Function Evaluation"]
end

subgraph Basic_CKKS_Operations ["Basic CKKS Operations"]
end

Enc["Encrypt"]
Add["EvalAdd"]
Mult["EvalMult"]
Dec["Decrypt"]
ChebSetup["EvalChebyshevSeriesApproximate sin, cos, exp, etc."]
PolyEval["EvalPolyPower series evaluation"]
HermiteTrig["EvalHermiteTrigSeriesCombined Hermite & trig series"]
FBTSetup["EvalFBTSetupSetup for functional bootstrap"]
FBT["EvalFBTDiscrete LUT evaluation"]
MVB["EvalMVBMulti-value bootstrap"]
FBTNoDecoding["EvalFBTNoDecodingBootstrap without decoding"]
IntBootDec["IntBootDecryptPartial decryption"]
IntBootEnc["IntBootEncryptRe-encryption"]
IntBootAdd["IntBootAddCombine partial results"]
NoiseFlood["NOISE_FLOODING_DECRYPTEnhanced IND-CPA-D security"]
NoiseEst["Noise EstimationDynamic noise tracking"]

    Mult --> ChebSetup
    ChebSetup --> PolyEval
    PolyEval --> HermiteTrig
    Enc --> FBTSetup
    FBTSetup --> FBT
    FBT --> MVB
    Enc --> IntBootDec
    IntBootDec --> IntBootEnc
    IntBootEnc --> IntBootAdd
    Dec --> NoiseFlood
    NoiseFlood --> NoiseEst
```

**Sources:**

* [src/pke/include/scheme/ckksrns/ckksrns-fhe.h L160-L221](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h#L160-L221)
* [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L2877-L3200](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L2877-L3200)

---

## Chebyshev Approximation and Polynomial Evaluation

CKKS supports evaluation of non-polynomial functions through Chebyshev series approximation and power series evaluation. These methods enable computation of trigonometric, exponential, and other smooth functions on encrypted data.

### Function Evaluation Architecture

```mermaid
flowchart TD

subgraph HermiteTrigonometric_Series ["Hermite-Trigonometric Series"]
end

subgraph Power_Series_Evaluation ["Power Series Evaluation"]
end

subgraph Chebyshev_Evaluation ["Chebyshev Evaluation"]
end

subgraph Input ["Input"]
end

CT["Ciphertext"]
Coeffs["Function Coefficientsvector"]
Range["Domain [a,b]"]
ChebImpl["FHECKKSRNS::EvalChebyshevSeries"]
Transform["Linear Transformto [-1,1]"]
ChebPoly["Evaluate Chebyshevpolynomial T_n(x)"]
DoubleAngle["ApplyDoubleAngleIterationsfor sine/cosine"]
PolyImpl["AdvancedSHERNS::EvalPoly"]
PowerTree["Binary tree evaluationx^2, x^4, x^8, ..."]
Combine["Combine termsc0 + c1x + c2x^2 + ..."]
HermiteImpl["FHECKKSRNS::EvalHermiteTrigSeries"]
ChebPart["Chebyshev series"]
HermitePart["Hermite polynomial"]

    ChebPart --> HermiteImpl
    HermitePart --> HermiteImpl
    CT --> ChebImpl
    Coeffs --> ChebImpl
    Range --> Transform
    Transform --> ChebPoly
    ChebPoly --> DoubleAngle
    CT --> PolyImpl
    PolyImpl --> PowerTree
    PowerTree --> Combine
    CT --> HermiteImpl
```

**Sources:**

* [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L2877-L3200](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L2877-L3200)
* [src/pke/include/scheme/ckksrns/ckksrns-fhe.h L213-L221](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h#L213-L221)

### EvalChebyshevSeries

The `EvalChebyshevSeries` method approximates smooth functions using Chebyshev polynomials. This is the core method used during CKKS bootstrapping for approximate modular reduction.

**Key Parameters:**

* `ciphertext`: Input ciphertext to evaluate
* `coefficients`: Chebyshev series coefficients for target function
* `a`, `b`: Domain bounds (function evaluated on [a, b])

**Implementation Details:**

| Component | Description | File Reference |
| --- | --- | --- |
| **Linear Transformation** | Maps [a,b] to [-1,1] for Chebyshev evaluation | [ckksrns-advancedshe.cpp L700-L715](https://github.com/pfsongzw/openfhe-development/blob/d8676598/ckksrns-advancedshe.cpp#L700-L715) |
| **Chebyshev Recursion** | T_{n+1}(x) = 2x*T_n(x) - T_{n-1}(x) | [ckksrns-advancedshe.cpp L724-L750](https://github.com/pfsongzw/openfhe-development/blob/d8676598/ckksrns-advancedshe.cpp#L724-L750) |
| **Optimization** | Uses baby-step giant-step for large degree | [ckksrns-advancedshe.cpp L755-L820](https://github.com/pfsongzw/openfhe-development/blob/d8676598/ckksrns-advancedshe.cpp#L755-L820) |
| **Double-Angle Iterations** | For sine wave: sin(2x) = 2sin(x)cos(x) | [ckksrns-fhe.cpp L337-L356](https://github.com/pfsongzw/openfhe-development/blob/d8676598/ckksrns-fhe.cpp#L337-L356) |

**Typical Usage Pattern:**

```
// Approximate sine function on [-1, 1]
std::vector<double> coefficients = g_coefficientsUniform; // Pre-computed
double lowerBound = -1.0;
double upperBound = 1.0;
auto result = cc->EvalChebyshevSeries(ciphertext, coefficients, lowerBound, upperBound);
```

**Sources:**

* [src/pke/lib/scheme/ckksrns/ckksrns-advancedshe.cpp L684-L850](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-advancedshe.cpp#L684-L850)
* [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L577-L600](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L577-L600)

### EvalPoly - Power Series Evaluation

The `EvalPoly` method evaluates polynomials in power series form: f(x) = c₀ + c₁x + c₂x² + ... + cₙxⁿ.

**Algorithm:**

1. Compute powers of x using binary tree: x², x⁴, x⁸, ... up to x^⌈log₂(n)⌉
2. Decompose each term cᵢx^i using precomputed powers
3. Sum all terms with appropriate scaling

**Performance:**

* **Depth**: O(log n) multiplicative depth for degree n polynomial
* **Rotations**: Minimal, only for coefficient packing
* **Precision**: Maintains CKKS precision throughout

**Sources:**

* [src/pke/lib/scheme/ckksrns/ckksrns-advancedshe.cpp L1156-L1285](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-advancedshe.cpp#L1156-L1285)
* [src/pke/examples/README.md

36](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L36-L36)

### ApplyDoubleAngleIterations

Used internally during bootstrapping to refine sine wave approximations. The method applies the double-angle formula iteratively:

sin(2^k * x) = 2 * sin(2^(k-1) * x) * cos(2^(k-1) * x)

**Constants:**

* `R_UNIFORM = 6`: iterations for uniform ternary secret
* `R_SPARSE = 3`: iterations for sparse ternary secret

**Sources:**

* [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L2361-L2406](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L2361-L2406)
* [src/pke/include/scheme/ckksrns/ckksrns-fhe.h L415-L418](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h#L415-L418)

---

## Functional Bootstrapping

Functional bootstrapping extends standard CKKS bootstrapping to evaluate arbitrary discrete functions (lookup tables) during the bootstrapping process. This enables efficient evaluation of non-smooth functions like step functions, sign, and discrete mappings.

### Functional Bootstrapping Workflow

```mermaid
flowchart TD

subgraph Execution_Phase ["Execution Phase"]
end

subgraph Setup_Phase ["Setup Phase"]
end

FBTSetup["EvalFBTSetupSetup parameters and keys"]
LUT["Lookup Tablecoefficients (complex or int64)"]
Params["Bootstrap ParameterslevelBudget, dim1, numSlots"]
PubKey["Public Keyfor precomputation"]
Input["Input Ciphertextwith small values"]
MVBPrecomp["EvalMVBPrecomputeCompute series powers"]
Encode["CoeffsToSlotsHomomorphic encoding"]
ApproxMod["Approximate Modular Reductionvia Chebyshev series"]
FuncEval["Function EvaluationLUT[round(x)]"]
Decode["SlotsToCoeffsHomomorphic decoding"]
Output["Output Ciphertextf(input) evaluated"]

    LUT --> FBTSetup
    Params --> FBTSetup
    PubKey --> FBTSetup
    FBTSetup --> MVBPrecomp
    Input --> MVBPrecomp
    MVBPrecomp --> Encode
    Encode --> ApproxMod
    ApproxMod --> FuncEval
    FuncEval --> Decode
    Decode --> Output
```

**Sources:**

* [src/pke/include/scheme/ckksrns/ckksrns-fhe.h L160-L211](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h#L160-L211)
* [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L3400-L3600](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L3400-L3600)

### EvalFBTSetup

Prepares parameters and precomputations for functional bootstrapping. Must be called before `EvalFBT`.

**Function Signature:**

```
void EvalFBTSetup(
    const CryptoContextImpl<DCRTPoly>& cc,
    const std::vector<std::complex<double>>& coefficients,  // LUT values
    uint32_t numSlots,
    const BigInteger& PIn,          // Input scaling
    const BigInteger& POut,         // Output scaling
    const BigInteger& Bigq,         // Modulus
    const PublicKey<DCRTPoly>& pubKey,
    const std::vector<uint32_t>& dim1,
    const std::vector<uint32_t>& levelBudget,
    uint32_t lvlsAfterBoot = 0,
    uint32_t depthLeveledComputation = 0,
    size_t order = 1
);
```

**Key Parameters:**

| Parameter | Description |
| --- | --- |
| `coefficients` | Lookup table values (complex or int64) |
| `numSlots` | Number of slots for packing |
| `PIn` | Input plaintext modulus (determines input range) |
| `POut` | Output plaintext modulus (determines output range) |
| `levelBudget` | [encoding_budget, decoding_budget] |
| `dim1` | Baby-step dimensions for FFT |
| `order` | Order for multi-value bootstrapping |

**Sources:**

* [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L3400-L3520](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L3400-L3520)
* [src/pke/include/scheme/ckksrns/ckksrns-fhe.h L160-L170](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h#L160-L170)

### EvalFBT - Functional Bootstrap Execution

Performs functional bootstrapping to evaluate a discrete function on encrypted data.

```mermaid
sequenceDiagram
  participant App
  participant FBT
  participant MVB
  participant Cheb
  participant Dec

  App->FBT: ciphertext, coefficients
  FBT->MVB: Precompute series powers
  MVB-->FBT: seriesPowers object
  FBT->Cheb: EvalMVBNoDecoding (LUT eval)
  FBT->Dec: Apply Hermite-Trig series
  Dec-->App: Homomorphic decoding
```

**Execution Steps:**

1. **Precomputation**: `EvalMVBPrecompute` computes powers of input for multi-value evaluation
2. **Encoding**: `EvalCoeffsToSlots` transforms coefficients to slot representation
3. **Function Application**: Evaluate LUT using Hermite-trigonometric series
4. **Decoding**: `EvalHomDecoding` transforms back to coefficient representation
5. **Scaling**: Adjust output scaling factor

**Sources:**

* [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L3650-L3800](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L3650-L3800)
* [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L4000-L4100](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L4000-L4100)

### Multi-Value Bootstrapping (MVB)

Multi-value bootstrapping enables more efficient evaluation of functions with multiple inputs or higher-order functions.

**Key Methods:**

| Method | Purpose | File Reference |
| --- | --- | --- |
| `EvalMVBPrecompute` | Precompute powers for order-n evaluation | [ckksrns-fhe.cpp L4200-L4350](https://github.com/pfsongzw/openfhe-development/blob/d8676598/ckksrns-fhe.cpp#L4200-L4350) |
| `EvalMVB` | Execute multi-value bootstrap with decoding | [ckksrns-fhe.cpp L4450-L4550](https://github.com/pfsongzw/openfhe-development/blob/d8676598/ckksrns-fhe.cpp#L4450-L4550) |
| `EvalMVBNoDecoding` | Execute without final decoding step | [ckksrns-fhe.cpp L4650-L4750](https://github.com/pfsongzw/openfhe-development/blob/d8676598/ckksrns-fhe.cpp#L4650-L4750) |

**Order Parameter:**

* `order = 1`: Standard functional bootstrapping
* `order = 2`: Second-order (quadratic) functional evaluation
* `order ≥ 3`: Higher-order polynomial functions

**Sources:**

* [src/pke/include/scheme/ckksrns/ckksrns-fhe.h L190-L211](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h#L190-L211)
* [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L4200-L4800](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L4200-L4800)

### Depth Calculation for Functional Bootstrapping

The total depth required for functional bootstrapping depends on several factors:

```
uint32_t depth = GetFBTDepth(levelBudget, coefficients, PInput, order, secretKeyDist);
```

**Depth Components:**

* **Encoding depth**: `levelBudget[0]` (typically 1-3)
* **Modular reduction depth**: Depends on `secretKeyDist` (6 for UNIFORM_TERNARY, 3 for SPARSE_TERNARY)
* **Function evaluation depth**: Depends on LUT complexity and `order`
* **Decoding depth**: `levelBudget[1]` (typically 1-3)

**Sources:**

* [src/pke/include/scheme/ckksrns/ckksrns-fhe.h L285-L291](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h#L285-L291)
* [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L1100-L1200](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L1100-L1200)

---

## Interactive Bootstrapping

Interactive bootstrapping enables multiparty computation where multiple parties jointly bootstrap a ciphertext without revealing individual secret key shares. This is essential for threshold FHE applications.

### Interactive Bootstrapping Protocol

```mermaid
sequenceDiagram
  participant P1
  participant P2
  participant PN
  participant CC

  Note over P1,PN: Phase 1: Partial Decryption
  P1->CC: IntBootDecrypt(ct, sk1)
  CC-->P1: partialCt1
  P2->CC: IntBootDecrypt(ct, sk2)
  CC-->P2: partialCt2
  PN->CC: IntBootDecrypt(ct, skN)
  CC-->PN: partialCtN
  Note over P1,PN: Phase 2: Aggregation
  P1->CC: IntBootAdd(partialCt1, partialCt2)
  CC-->P1: aggregated
  P1->CC: IntBootAdd(aggregated, partialCtN)
  CC-->P1: fullyAggregated
  Note over P1,PN: Phase 3: Re-encryption
  P1->CC: IntBootEncrypt(fullyAggregated, pk)
  CC-->P1: bootstrappedCt
```

**Sources:**

* [src/pke/examples/README.md L32-L34](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L32-L34)
* [src/pke/examples/interactive-bootstrapping.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/interactive-bootstrapping.cpp)

### IntBootDecrypt - Partial Decryption

Each party performs partial decryption with their secret key share. This step reduces noise without fully decrypting.

**Function Signature:**

```
Ciphertext<DCRTPoly> IntBootDecrypt(
    ConstCiphertext<DCRTPoly>& ciphertext,
    const PrivateKey<DCRTPoly>& privateKey
) const;
```

**Operation:**

* Computes partial decryption: `b - s*a` where `s` is the party's secret key share
* Maintains RNS representation to prevent information leakage
* Adds noise for security (when using NOISE_FLOODING_MULTIPARTY mode)

**Sources:**

* [src/pke/lib/scheme/ckksrns/ckksrns-multiparty.cpp L150-L220](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-multiparty.cpp#L150-L220)

### IntBootAdd - Aggregating Partial Results

Combines multiple partial decryptions into a single aggregate.

**Function Signature:**

```
Ciphertext<DCRTPoly> IntBootAdd(
    ConstCiphertext<DCRTPoly>& ciphertext1,
    ConstCiphertext<DCRTPoly>& ciphertext2
) const;
```

**Properties:**

* Commutative: order of addition doesn't matter
* Associative: can aggregate in any tree structure
* Preserves noise bounds for security analysis

**Sources:**

* [src/pke/lib/scheme/ckksrns/ckksrns-multiparty.cpp L280-L320](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-multiparty.cpp#L280-L320)

### IntBootEncrypt - Re-encryption

After aggregation, any party can re-encrypt using the shared public key to obtain a bootstrapped ciphertext.

**Function Signature:**

```
Ciphertext<DCRTPoly> IntBootEncrypt(
    ConstCiphertext<DCRTPoly>& ciphertext,
    const PublicKey<DCRTPoly>& publicKey
) const;
```

**Process:**

1. Applies homomorphic encoding (CoeffsToSlots)
2. Performs approximate modular reduction (EvalChebyshevSeries)
3. Applies homomorphic decoding (SlotsToCoeffs)
4. Re-encrypts with public key

**Sources:**

* [src/pke/lib/scheme/ckksrns/ckksrns-multiparty.cpp L380-L480](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-multiparty.cpp#L380-L480)

### Security Considerations for Interactive Bootstrapping

**Compression Levels:**
The `interactiveBootCompressionLevel` parameter controls security vs. efficiency tradeoff:

| Level | Security Assumption | Efficiency |
| --- | --- | --- |
| `SLACK` | Weaker assumption (safer) | Less efficient |
| `COMPACT` | Stronger assumption (ring-LWE) | More efficient |

**Noise Flooding:**
When `NOISE_FLOODING_MULTIPARTY` mode is enabled:

* Each party adds statistical noise during `IntBootDecrypt`
* Noise magnitude determined by `statisticalSecurity` parameter (default: 30 bits)
* Protects against adversarial queries with probability ≥ 1 - 2^(-statisticalSecurity)

**Sources:**

* [src/pke/examples/README.md

205](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L205-L205)
* [src/pke/lib/scheme/ckksrns/ckksrns-multiparty.cpp L150-L500](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-multiparty.cpp#L150-L500)

---

## Noise Flooding Modes

CKKS supports noise flooding for enhanced security, particularly for $IND-CPA^D$ security (security against decryption queries). This feature adds carefully calibrated noise to decryption results to prevent key recovery attacks.

### Noise Flooding Architecture

```mermaid
flowchart TD

subgraph Noise_Flooding_Process ["Noise Flooding Process"]
end

subgraph Noise_Estimation_Process ["Noise Estimation Process"]
end

subgraph Execution_Modes ["Execution Modes"]
end

subgraph Decryption_Modes ["Decryption Modes"]
end

FixedNoise["FIXED_NOISE_DECRYPTStandard decryption"]
FloodNoise["NOISE_FLOODING_DECRYPTEnhanced security"]
NoiseEst["EXEC_NOISE_ESTIMATIONMeasure noise"]
Evaluation["EXEC_EVALUATIONSecure computation"]
Decode1["Decode ciphertext"]
ExtractImag["Extract imaginary part"]
ComputeStd["StdDev computation"]
LogError["m_logError = log2(stddev)"]
Decode2["Decode ciphertext"]
ExtractImag2["Extract imaginary part"]
EstStd["Estimated stddev"]
AddNoise["Add Gaussian noiseN(0, sqrt(M+1)*stddev)"]
FFTBack["FFT back to message space"]
ClearImag["Clear imaginary values"]

    FloodNoise --> NoiseEst
    FloodNoise --> Evaluation
    NoiseEst --> Decode1
    Decode1 --> ExtractImag
    ExtractImag --> ComputeStd
    ComputeStd --> LogError
    Evaluation --> Decode2
    Decode2 --> ExtractImag2
    ExtractImag2 --> EstStd
    EstStd --> AddNoise
    AddNoise --> FFTBack
    FFTBack --> ClearImag
```

**Sources:**

* [src/pke/lib/encoding/ckkspackedencoding.cpp L336-L513](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L336-L513)
* [src/pke/examples/README.md L25-L157](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L25-L157)

### DecryptionNoiseMode Enumeration

CKKS supports two decryption modes:

| Mode | Security Level | Performance | Use Case |
| --- | --- | --- | --- |
| `FIXED_NOISE_DECRYPT` | Standard IND-CPA | Fast | Most applications |
| `NOISE_FLOODING_DECRYPT` | IND-CPA-D (provable) | 2x slower | High-security scenarios |

**Configuration:**

```
CCParams<CryptoContextCKKS> params;
params.SetDecryptionNoiseMode(NOISE_FLOODING_DECRYPT);
params.SetStatisticalSecurity(30);  // bits of statistical security
params.SetNumAdversarialQueries(10000);  // expected attack queries
```

**Sources:**

* [src/pke/examples/README.md L156-L169](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L156-L169)
* [src/pke/include/scheme/gen-cryptocontext-params-defaults.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params-defaults.h)

### Noise Estimation Process

When using `NOISE_FLOODING_DECRYPT` mode, the application must first estimate noise by running in `EXEC_NOISE_ESTIMATION` mode:

**Step 1: Noise Estimation Mode**

```
params.SetExecutionMode(EXEC_NOISE_ESTIMATION);
auto cc = GenCryptoContext(params);
// Run computation...
auto result = cc->Decrypt(sk, ciphertext);
double noiseEstimate = result->GetLogError();  // Get noise estimate
```

**Step 2: Evaluation Mode**

```
params.SetExecutionMode(EXEC_EVALUATION);
params.SetNoiseEstimate(noiseEstimate);
auto cc = GenCryptoContext(params);
// Run secure computation with noise flooding
```

**Noise Computation:**

The noise standard deviation is estimated from the imaginary component of the decoded message:

```
// From ckkspackedencoding.cpp:68-113
double StdDev(const std::vector<std::complex<double>>& vec, 
              const std::vector<std::complex<double>>& conjugate) {
    // Compute m(X) - m(1/X) as proxy for 2*Im(z)
    // Calculate mean and variance of imaginary components
    // Return sqrt(variance) / 2
}
```

**Sources:**

* [src/pke/lib/encoding/ckkspackedencoding.cpp L63-L113](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L63-L113)
* [src/pke/lib/encoding/ckkspackedencoding.cpp L409-L509](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L409-L509)

### Noise Flooding Implementation

During actual decryption with `NOISE_FLOODING_DECRYPT` mode:

**Algorithm:**

1. Decode ciphertext to complex values
2. Compute conjugate: `m(1/X)` for Conj(z)
3. Estimate noise stddev from imaginary part
4. Add Gaussian noise: `N(0, sqrt(M+1) * stddev)` where M is security parameter
5. Apply FFT to transform back
6. Clear imaginary components for security

**Key Constants:**

| Constant | Default Value | Description |
| --- | --- | --- |
| `CKKS_M_FACTOR` | 1 | Multiplier for noise amplification (compile-time) |
| `statisticalSecurity` | 30 | Bits of statistical security |
| Noise multiplier | `sqrt(CKKS_M_FACTOR + 1)` | Applied to estimated stddev |

**Security Guarantee:**

The probability that an adversary succeeds after `Q` queries is bounded by:

```
P(success) ≤ Q * 2^(-statisticalSecurity)
```

**Sources:**

* [src/pke/lib/encoding/ckkspackedencoding.cpp L420-L509](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L420-L509)
* [src/pke/examples/README.md L167-L169](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L167-L169)

### CKKSDataType and Noise Management

The `CKKSDataType` parameter affects noise flooding behavior:

| Type | Noise Estimation | Use Case |
| --- | --- | --- |
| `REAL` | Uses imaginary component | Real number operations (recommended) |
| `COMPLEX` | Disabled (manual noise estimate) | Complex number operations |

**Setting:**

```
params.SetCKKSDataType(REAL);  // Enable dynamic noise estimation
// or
params.SetCKKSDataType(COMPLEX);  // Disable, must set noise manually
params.SetNoiseEstimate(logError);
```

**Why REAL mode uses imaginary component:**

* Real inputs should produce real outputs
* Imaginary component contains only noise
* Provides unbiased estimate of approximation error
* No information leakage about message

**Sources:**

* [src/pke/examples/README.md L211-L212](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L211-L212)
* [src/pke/lib/encoding/ckkspackedencoding.cpp L450-L506](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/encoding/ckkspackedencoding.cpp#L450-L506)

### Security Parameters

**Statistical Security (`statisticalSecurity`):**

* Default: 30 bits
* Recommended range: 30-40 bits
* Higher values increase noise but improve security

**Adversarial Queries (`numAdversarialQueries`):**

* Expected number of decryption queries attacker can make
* Used to calibrate noise flooding
* Higher values require more noise for same security level

**Desired Precision (`desiredPrecision`):**

* For 128-bit CKKS only
* Determines minimum precision after noise flooding
* Used to compute appropriate scaling factors

**Sources:**

* [src/pke/examples/README.md L163-L169](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L163-L169)

---

## Advanced Feature Integration

### Combining Function Evaluation with Bootstrapping

Functional bootstrapping combines standard bootstrapping with arbitrary function evaluation:

```mermaid
flowchart TD

Input["Low-precisionCiphertext"]
FBT["Functional BootstrapEvalFBT"]
Function["Arbitrary Function f(x)via LUT"]
Output["Fresh Ciphertextcontaining f(x)"]
Note1["Noise refresh + function evalin single operation"]

    Input --> FBT
    FBT --> Function
    Function --> Output
    Function --> Note1
```

**Use Cases:**

* Non-smooth functions (sign, step, floor, ceiling)
* Discrete classifications
* Table lookups
* Quantization/rounding

**Sources:**

* [src/pke/examples/README.md

30](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L30-L30)
* [src/pke/examples/functional-bootstrapping-ckks.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/functional-bootstrapping-ckks.cpp)

### Multi-Party with Noise Flooding

Combining interactive bootstrapping with noise flooding provides security in multiparty scenarios:

**Configuration:**

```
params.SetMultipartyMode(NOISE_FLOODING_MULTIPARTY);
params.SetStatisticalSecurity(30);
params.SetDecryptionNoiseMode(NOISE_FLOODING_DECRYPT);
```

**Security Properties:**

* Protects against malicious parties during bootstrapping
* Prevents key leakage from partial decryptions
* Maintains IND-CPA-D security in threshold setting

**Sources:**

* [src/pke/examples/README.md L154-L167](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L154-L167)

---

## Performance Considerations

### Depth Requirements Summary

| Feature | Typical Depth | Optimization Techniques |
| --- | --- | --- |
| Chebyshev (degree 32) | 5-6 levels | Baby-step giant-step |
| Power Series (degree 16) | 4 levels | Binary tree evaluation |
| Functional Bootstrap | 8-15 levels | Level budget tuning |
| Interactive Bootstrap | 8-12 levels | Compression level |
| Noise Flooding | +0 levels | No depth overhead |

### Memory and Precomputation

**Precomputation Storage:**

* CoeffsToSlots matrices: O(slots²) complex numbers
* SlotsToCoeffs matrices: O(slots²) complex numbers
* Chebyshev coefficients: O(degree) doubles

**Runtime Memory:**

* Functional bootstrap: ~2x ciphertext memory for intermediate results
* Interactive bootstrap: 1 ciphertext per party for partial decryptions

**Sources:**

* [src/pke/include/scheme/ckksrns/ckksrns-fhe.h L56-L124](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-fhe.h#L56-L124)

---

## Example Usage Patterns

### Function Evaluation Example

```
// Setup
CCParams<CryptoContextCKKS> params;
params.SetMultiplicativeDepth(10);
params.SetScalingModSize(50);
auto cc = GenCryptoContext(params);
cc->Enable(PKE | KEYSWITCH | LEVELEDSHE | ADVANCEDSHE);

// Approximate sine function using Chebyshev
std::vector<double> coeffs = {0.0, 1.0, 0.0, -0.166666, ...}; // sin(x) series
auto result = cc->EvalChebyshevSeries(ciphertext, coeffs, -1.0, 1.0);
```

### Functional Bootstrapping Example

```
// Setup phase
std::vector<std::complex<double>> lut = {0, 1, 1, 2, 3, 5, 8, 13}; // Fibonacci
cc->EvalFBTSetup(lut, numSlots, PIn, POut, Bigq, pubKey, {32, 32}, {1, 1});

// Bootstrap phase  
auto keyMap = cc->EvalBootstrapKeyGen(sk, numSlots);
auto bootstrapped = cc->EvalFBT(ciphertext, lut, digitSize, PIn, POut);
```

### Interactive Bootstrapping Example

```
// Party 1: Partial decrypt
auto partial1 = cc->IntBootDecrypt(ciphertext, sk1);

// Party 2: Partial decrypt
auto partial2 = cc->IntBootDecrypt(ciphertext, sk2);

// Aggregate
auto aggregated = cc->IntBootAdd(partial1, partial2);

// Re-encrypt
auto bootstrapped = cc->IntBootEncrypt(aggregated, publicKey);
```

**Sources:**

* [src/pke/examples/function-evaluation.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/function-evaluation.cpp)
* [src/pke/examples/functional-bootstrapping-ckks.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/functional-bootstrapping-ckks.cpp)
* [src/pke/examples/interactive-bootstrapping.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/interactive-bootstrapping.cpp)

---

## Related Documentation

* [CKKS Encoding and Basic Operations](/pfsongzw/openfhe-development/4.1-ckks-encoding-and-basic-operations) - Basic CKKS arithmetic
* [CKKS Scaling and Rescaling](/pfsongzw/openfhe-development/4.2-ckks-scaling-and-rescaling) - Noise and scaling management
* [CKKS Bootstrapping](/pfsongzw/openfhe-development/4.3-ckks-bootstrapping) - Standard bootstrapping process
* [Advanced Homomorphic Operations](/pfsongzw/openfhe-development/9-advanced-homomorphic-operations) - Cross-scheme operations
* [Multiparty and Threshold FHE](/pfsongzw/openfhe-development/11-multiparty-and-threshold-fhe) - Threshold protocols