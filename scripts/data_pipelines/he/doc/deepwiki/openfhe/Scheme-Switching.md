# Scheme Switching

> **Relevant source files**
> * [src/binfhe/examples/boolean-multi-input.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-multi-input.cpp)
> * [src/binfhe/examples/boolean-truth-tables.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp)
> * [src/binfhe/include/binfhe-constants.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhe-constants.h)
> * [src/binfhe/include/binfhecontext.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h)
> * [src/binfhe/lib/binfhe-constants-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhe-constants-impl.cpp)
> * [src/binfhe/lib/binfhecontext.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp)
> * [src/core/include/lattice/stdlatticeparms.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h)
> * [src/core/lib/lattice/stdlatticeparms.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp)
> * [src/core/lib/math/dftransform.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/math/dftransform.cpp)
> * [src/pke/examples/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md)
> * [src/pke/include/constants.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h)
> * [src/pke/include/scheme/scheme-swch-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-swch-params.h)
> * [src/pke/lib/constants-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp)

## Purpose and Scope

This document describes **Scheme Switching** functionality in OpenFHE, which enables hybrid homomorphic computations by converting ciphertexts between CKKS (approximate arithmetic over packed vectors) and FHEW (Boolean operations over individual bits). Scheme switching allows applications to leverage the strengths of both cryptosystems: CKKS for efficient arithmetic operations and FHEW for Boolean circuit evaluation, comparison operations, and non-polynomial function evaluation via lookup tables.

For information about the CKKS scheme, see [4. CKKS Scheme - Approximate Arithmetic](/pfsongzw/openfhe-development/4-ckks-scheme-approximate-arithmetic). For information about BinFHE Boolean operations, see [7.1 BinFHE Context and Operations](/pfsongzw/openfhe-development/7.1-binfhe-context-and-operations).

**Sources**: [src/pke/examples/README.md L41-L42](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L41-L42)

 [src/pke/include/constants.h

63](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h#L63-L63)

---

## Architectural Overview

Scheme switching bridges two independent cryptographic systems within OpenFHE, enabling bidirectional ciphertext conversion:

```

```

**Key Components**:

* **CKKS Domain**: Approximate arithmetic on packed vectors; uses `CryptoContext` with CKKS scheme
* **FHEW Domain**: Boolean operations on individual encrypted bits; uses `BinFHEContext`
* **SchSwchParams**: Configuration object that stores parameters for both directions of switching
* **Linear Transforms**: Matrix multiplications performed during switching to align data formats

**Use Cases**:

1. **Functional Bootstrapping**: Switch from CKKS to FHEW, evaluate discrete lookup table via `EvalFunc`, switch back
2. **Comparison Operations**: Use FHEW's `EvalSign` for sign/comparison after switching from CKKS
3. **Argmin/Argmax**: Compute minimum/maximum index using FHEW Boolean circuits
4. **Hybrid Circuits**: Combine arithmetic-heavy CKKS computations with Boolean logic in FHEW

**Sources**: [src/pke/include/scheme/scheme-swch-params.h L1-L234](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-swch-params.h#L1-L234)

 [src/pke/examples/README.md L41-L42](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L41-L42)

---

## SchSwchParams Configuration

The `SchSwchParams` class encapsulates all parameters required for scheme switching. It must be configured with information from both the CKKS `CryptoContext` and desired FHEW settings.

### SchSwchParams Class Structure

```

```

### Parameter Descriptions

| Parameter | Type | Purpose | Default |
| --- | --- | --- | --- |
| `securityLevelCKKS` | `SecurityLevel` | Security level for CKKS context | `HEStd_128_classic` |
| `securityLevelFHEW` | `BINFHE_PARAMSET` | Security level for FHEW context | `STD128` |
| `numSlotsCKKS` | `uint32_t` | Number of slots in CKKS encryption | 0 (must set) |
| `numValues` | `uint32_t` | Number of values to switch between schemes | 0 (must set) |
| `ctxtModSizeFHEWLargePrec` | `uint32_t` | Ciphertext modulus size in FHEW for large precision | 25 bits |
| `ctxtModSizeFHEWIntermedSwch` | `uint32_t` | Intermediate modulus size for security with FHEW ring dimension | 27 bits |
| `bStepLTrCKKStoFHEW` | `uint32_t` | Baby-step for linear transform in CKKS→FHEW direction | 0 (auto) |
| `bStepLTrFHEWtoCKKS` | `uint32_t` | Baby-step for linear transform in FHEW→CKKS direction | 0 (auto) |
| `levelLTrCKKStoFHEW` | `uint32_t` | Level at which to perform linear transform (CKKS→FHEW) | 1 |
| `levelLTrFHEWtoCKKS` | `uint32_t` | Level at which to perform linear transform (FHEW→CKKS) | 0 |
| `arbitraryFunctionEvaluation` | `bool` | Enable arbitrary function evaluation (affects FHEW plaintext modulus) | `false` |
| `useDynamicModeFHEW` | `bool` | Use dynamic bootstrapping in FHEW | `false` |
| `computeArgmin` | `bool` | Enable argmin/argmax computation | `false` |
| `oneHotEncoding` | `bool` | Return argmin result as one-hot encoding | `true` |
| `useAltArgmin` | `bool` | Use alternative argmin requiring fewer automorphism keys | `false` |

### Configuration Workflow

```

```

**Important**: The method `SetParamsFromCKKSCryptocontextCalled()` must be invoked (typically by `EvalCKKStoFHEWSetup()`) before any getter methods work. Attempting to access parameters before this initialization throws an exception.

**Sources**: [src/pke/include/scheme/scheme-swch-params.h L45-L229](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-swch-params.h#L45-L229)

---

## CKKS to FHEW Switching

Switching from CKKS to FHEW extracts individual values from a packed CKKS ciphertext and converts them to separate LWE ciphertexts for Boolean operations.

### Switching Process Overview

```

```

### Key Parameters

* **`levelLTrCKKStoFHEW`**: The CKKS level at which the linear transform is performed (default: 1). Lower levels have smaller moduli, affecting precision.
* **`bStepLTrCKKStoFHEW`**: Baby-step parameter for the baby-step giant-step strategy in the linear transform. Trades off computation time vs. automorphism key storage.
* **`ctxtModSizeFHEWIntermedSwch`**: Intermediate modulus size (in bits) used during the switch to ensure security with the FHEW ring dimension.
* **`arbitraryFunctionEvaluation`**: If `true`, configures the BinFHE context with plaintext modulus `q = ringDim` instead of `q = 2*ringDim`, enabling arbitrary function evaluation via `EvalFunc`.

### Linear Transform Configuration

The linear transform extracts specific slots from the CKKS ciphertext. The baby-step parameter controls the automorphism key usage:

* **Smaller `bStepLTrCKKStoFHEW`**: More automorphism keys required, faster computation
* **Larger `bStepLTrCKKStoFHEW`**: Fewer automorphism keys required, slower computation

**Sources**: [src/pke/include/scheme/scheme-swch-params.h L55-L63](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-swch-params.h#L55-L63)

---

## FHEW to CKKS Switching

Switching from FHEW to CKKS packs multiple LWE ciphertexts back into a single CKKS ciphertext, enabling further arithmetic operations.

### Switching Process Overview

```

```

### Key Parameters

* **`levelLTrFHEWtoCKKS`**: The CKKS level at which the resulting ciphertext is placed (default: 0). This is typically the highest level (smallest tower) to maximize remaining multiplicative depth.
* **`bStepLTrFHEWtoCKKS`**: Baby-step parameter for the linear transform in this direction.
* **`numValues`**: Number of LWE ciphertexts to pack into the CKKS ciphertext. Must be ≤ `numSlotsCKKS`.

### Modulus Considerations

The switch must account for:

1. **FHEW modulus size**: Determined by `ctxtModSizeFHEWLargePrec` for large-precision operations
2. **CKKS modulus chain**: The initial CKKS modulus and scaling factor affect the precision after switching
3. **Noise growth**: Each switch introduces noise; must ensure sufficient noise budget remains

**Sources**: [src/pke/include/scheme/scheme-swch-params.h L60-L65](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-swch-params.h#L60-L65)

---

## Common Use Cases

### Functional Bootstrapping (Lookup Table Evaluation)

Functional bootstrapping enables evaluation of arbitrary functions via discrete lookup tables:

```

```

**BinFHE Operations**:

* **`EvalFunc(ct, LUT)`**: Evaluates the lookup table on a single LWE ciphertext. The LUT is a vector of `NativeInteger` values indexed by the plaintext value modulo the plaintext modulus. [src/binfhe/include/binfhecontext.h L326-L332](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L326-L332)
* **`GenerateLUTviaFunction(f, p)`**: Generates a lookup table by evaluating function `f` at each possible plaintext value in Z_p. [src/binfhe/include/binfhecontext.h L335-L342](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L335-L342)

**Configuration**: Set `arbitraryFunctionEvaluation = true` when creating `SchSwchParams` to configure the BinFHE context appropriately (sets plaintext modulus to `ringDim` instead of `2*ringDim`).

**Sources**: [src/binfhe/lib/binfhecontext.cpp L340-L387](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L340-L387)

 [src/pke/include/scheme/scheme-swch-params.h

67](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-swch-params.h#L67-L67)

---

### Sign Function and Comparisons

The `EvalSign` operation in FHEW computes the sign of an encrypted value, enabling comparison operations:

```

```

**Method**: `EvalSign(ct, schemeSwitch)` where:

* **`ct`**: LWE ciphertext encrypting a value
* **`schemeSwitch`**: Boolean flag indicating compatibility with scheme switching (default: `false`)
* **Returns**: LWE ciphertext encrypting 0 if value < 0, or 1 if value ≥ 0

The sign function uses ciphertext decomposition (`EvalDecomp`) internally for large-precision evaluation:

* **`EvalDecomp(ct)`**: Decomposes a single LWE ciphertext into multiple ciphertexts, each encrypting a binary digit. [src/binfhe/include/binfhecontext.h L363-L368](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L363-L368)

**Sources**: [src/binfhe/include/binfhecontext.h L353-L360](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L353-L360)

 [src/binfhe/lib/binfhecontext.cpp L359-L370](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L359-L370)

---

### Argmin Computation

The `computeArgmin` feature enables finding the index of the minimum (or maximum) value in an encrypted vector:

```

```

**Configuration**:

* **`computeArgmin = true`**: Enables argmin computation
* **`oneHotEncoding = true`**: Returns index as one-hot vector (e.g., for n=5, index 2 → [0,0,1,0,0])
* **`oneHotEncoding = false`**: Returns index in binary representation (e.g., index 5 → [1,0,1] for binary 101)
* **`useAltArgmin = true`**: Uses alternative argmin algorithm requiring fewer automorphism keys but potentially slower

**Use Case**: Finding the minimum value in an encrypted dataset without revealing the data, useful for encrypted machine learning inference (e.g., finding nearest neighbor, winner-take-all).

**Sources**: [src/pke/include/scheme/scheme-swch-params.h L69-L73](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-swch-params.h#L69-L73)

---

## Parameter Selection Guidelines

### Security Level Coordination

The security levels for CKKS and FHEW must be coordinated:

```

```

**Recommended Pairings**:

| CKKS Security | FHEW Parameter Set | Description |
| --- | --- | --- |
| `HEStd_128_classic` | `STD128` | 128-bit classical security |
| `HEStd_128_quantum` | `STD128Q` | 128-bit quantum security |
| `HEStd_192_classic` | `STD192` | 192-bit classical security |
| `HEStd_192_quantum` | `STD192Q` | 192-bit quantum security |
| `HEStd_256_classic` | `STD256` | 256-bit classical security |
| `HEStd_256_quantum` | `STD256Q` | 256-bit quantum security |

**Sources**: [src/pke/include/scheme/scheme-swch-params.h L47-L49](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-swch-params.h#L47-L49)

 [src/binfhe/include/binfhe-constants.h L49-L96](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhe-constants.h#L49-L96)

---

### Modulus Size Selection

The FHEW modulus sizes affect precision and security:

| Parameter | Typical Range | Impact |
| --- | --- | --- |
| `ctxtModSizeFHEWLargePrec` | 11-29 bits | Larger = more precision, but requires larger FHEW ring dimension for security |
| `ctxtModSizeFHEWIntermedSwch` | 25-29 bits | Should be chosen to maintain security with the FHEW ring dimension |

**Guidelines**:

* For functional bootstrapping with high precision, use `ctxtModSizeFHEWLargePrec = 25-27`
* For simple Boolean operations, `ctxtModSizeFHEWLargePrec = 11-13` may suffice
* The intermediate modulus should typically be 1-2 bits larger than the large precision modulus

**Sources**: [src/pke/include/scheme/scheme-swch-params.h L55-L57](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-swch-params.h#L55-L57)

 [src/binfhe/lib/binfhecontext.cpp L55-L105](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L55-L105)

---

### Linear Transform Baby-Step Selection

The baby-step parameters control the tradeoff between key storage and computation time:

**Baby-Step Giant-Step Strategy**:

* Linear transforms in scheme switching use automorphism operations (rotations)
* For extracting/packing n slots, naively requires n-1 automorphism keys
* Baby-step giant-step reduces this to approximately 2√n keys at the cost of more operations

**Selection Guidance**:

* **`bStepLTrCKKStoFHEW = 0`**: Auto-select based on number of slots (recommended)
* **Manual selection**: For n values, baby-step ≈ √n is optimal
* Example: n=100 → baby-step ≈ 10
* Example: n=1024 → baby-step ≈ 32

**Sources**: [src/pke/include/scheme/scheme-swch-params.h L59-L62](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-swch-params.h#L59-L62)

---

## Example Usage Pattern

### Complete Scheme Switching Workflow

```

```

### Typical Code Structure

The following demonstrates the typical structure for using scheme switching (pseudocode based on documented APIs):

```
// 1. Create CKKS CryptoContext
CCParams<CryptoContextCKKS> parameters;
parameters.SetMultiplicativeDepth(5);
parameters.SetScalingModSize(50);
parameters.SetBatchSize(8);
parameters.SetSecurityLevel(HEStd_128_classic);

auto ccCKKS = GenCryptoContext(parameters);
ccCKKS->Enable(PKE);
ccCKKS->Enable(KEYSWITCH);
ccCKKS->Enable(LEVELEDSHE);
ccCKKS->Enable(SCHEMESWITCH);  // Enable scheme switching feature

// 2. Generate CKKS keys
auto keyPair = ccCKKS->KeyGen();
ccCKKS->EvalMultKeyGen(keyPair.secretKey);
ccCKKS->EvalRotateKeyGen(keyPair.secretKey);

// 3. Configure scheme switching parameters
SchSwchParams schemeSwchParams;
schemeSwchParams.SetSecurityLevelCKKS(HEStd_128_classic);
schemeSwchParams.SetSecurityLevelFHEW(STD128);
schemeSwchParams.SetNumSlotsCKKS(8);
schemeSwchParams.SetNumValues(8);
schemeSwchParams.SetArbitraryFunctionEvaluation(true);

// 4. Initialize scheme switching
ccCKKS->EvalCKKStoFHEWSetup(schemeSwchParams);
ccCKKS->EvalCKKStoFHEWKeyGen(keyPair);

// 5. Encrypt data in CKKS
std::vector<double> x = {0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0};
Plaintext ptxt = ccCKKS->MakeCKKSPackedPlaintext(x);
auto ct = ccCKKS->Encrypt(keyPair.publicKey, ptxt);

// 6. Switch to FHEW
auto ctFHEW = ccCKKS->EvalCKKStoFHEW(ct, 8);

// 7. Evaluate function in FHEW domain
auto ccFHEW = ccCKKS->GetBinFHEContext();
// Generate lookup table for f(x) = floor(x)
auto LUT = ccFHEW->GenerateLUTviaFunction(
    [](NativeInteger x, NativeInteger p) -> NativeInteger {
        return x;  // Custom function
    },
    p
);

std::vector<LWECiphertext> ctFHEWResults;
for (auto& ct : ctFHEW) {
    ctFHEWResults.push_back(ccFHEW->EvalFunc(ct, LUT));
}

// 8. Switch back to CKKS
auto ctResult = ccCKKS->EvalFHEWtoCKKS(ctFHEWResults, 8, 8);

// 9. Decrypt result
Plaintext result;
ccCKKS->Decrypt(keyPair.secretKey, ctResult, &result);
```

**Sources**: [src/pke/examples/README.md L41-L42](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L41-L42)

 [src/pke/include/constants.h

63](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h#L63-L63)

---

## Performance Considerations

### Switching Overhead

Scheme switching introduces computational overhead:

| Operation | Cost Factor | Dominant Operations |
| --- | --- | --- |
| CKKS → FHEW | ~10-50× single CKKS mult | Linear transform, modulus switching, format conversion |
| FHEW → CKKS | ~10-50× single CKKS mult | Format conversion, modulus switching, linear transform |
| FHEW `EvalFunc` | ~1ms per value (TOY params) | Bootstrapping with LUT |

**Optimization Strategies**:

1. **Minimize switches**: Batch operations in each domain before switching
2. **Use dynamic mode**: Set `useDynamicModeFHEW = true` for time-optimized bootstrapping [src/pke/include/scheme/scheme-swch-params.h

68](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-swch-params.h#L68-L68)
3. **Reduce values**: Only switch the minimum necessary number of values
4. **Tune baby-step**: Optimize `bStepLTrCKKStoFHEW` and `bStepLTrFHEWtoCKKS` for your hardware

### Memory Considerations

Scheme switching maintains two separate cryptographic contexts:

* **CKKS Context**: Stores CKKS parameters, evaluation keys (mult keys, rotation keys)
* **BinFHE Context**: Stores FHEW parameters, bootstrapping keys (refresh key, switching key)
* **Total Memory**: Sum of both contexts, plus temporary storage during switching

For resource-constrained environments, consider serializing and loading contexts on-demand.

**Sources**: [src/binfhe/lib/binfhecontext.cpp L285-L307](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L285-L307)

---

## Serialization Support

Scheme switching supports serialization for persistent storage and network transmission:

```

```

**Example Application**: `scheme-switching-serial.cpp` demonstrates serialization of scheme switching setup, including both CKKS and FHEW contexts and keys.

**Sources**: [src/pke/examples/README.md

42](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L42-L42)

 [src/binfhe/include/binfhecontext.h L410-L430](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L410-L430)

---

## Related Topics

* **CKKS Bootstrapping** [4.3](/pfsongzw/openfhe-development/4.3-ckks-bootstrapping): CKKS also has its own bootstrapping for noise reduction, separate from FHEW bootstrapping
* **BinFHE Operations** [7.1](/pfsongzw/openfhe-development/7.1-binfhe-context-and-operations): Details on Boolean gate evaluation, `EvalFunc`, and other FHEW operations
* **BinFHE Bootstrapping** [7.2](/pfsongzw/openfhe-development/7.2-binfhe-bootstrapping-methods): Internal details of FHEW bootstrapping methods (GINX, AP, LMKCDEY)
* **CKKS Encoding** [4.1](/pfsongzw/openfhe-development/4.1-ckks-encoding-and-basic-operations): Understanding CKKS plaintext encoding is crucial for interpreting switched values
* **Advanced Operations** [9](/pfsongzw/openfhe-development/9-advanced-homomorphic-operations): Rotations and summations used in the linear transforms during switching

**Sources**: [src/pke/examples/README.md L1-L212](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L1-L212)