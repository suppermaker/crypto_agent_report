# Parameter System

> **Relevant source files**
> * [src/pke/include/constants-defs.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants-defs.h)
> * [src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h)
> * [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h)
> * [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h)
> * [src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h)
> * [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h)
> * [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h)
> * [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h)
> * [src/pke/include/scheme/gen-cryptocontext-params-defaults.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params-defaults.h)
> * [src/pke/include/scheme/gen-cryptocontext-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params.h)
> * [src/pke/include/schemebase/rlwe-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h)
> * [src/pke/include/schemerns/rns-cryptoparameters.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h)
> * [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp)
> * [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp)
> * [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp)
> * [src/pke/lib/scheme/gen-cryptocontext-params-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-impl.cpp)
> * [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.csv](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.csv)
> * [src/pke/unittest/utckksrns/UnitTestInteractiveBootstrap.csv](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestInteractiveBootstrap.csv)

## Purpose and Scope

The Parameter System is OpenFHE's comprehensive infrastructure for configuring, validating, generating, and managing cryptographic parameters for all supported schemes (CKKS, BFV, BGV). It encompasses the complete lifecycle from user-specified high-level parameters (security level, multiplicative depth) to low-level mathematical structures (RNS moduli chains, precomputed CRT tables).

This page covers parameter configuration using `CCParams` classes, validation logic, automatic parameter generation algorithms, and the `CryptoParameters` class hierarchy. For information about how these parameters are used during actual operations, see [Basic Operations](/pfsongzw/openfhe-development/2.3-basic-operations). For details on the RNS representation itself, see [RNS Representation and ILDCRTParams](/pfsongzw/openfhe-development/3.3-rns-representation-and-ildcrtparams).

---

## Parameter Configuration with CCParams

OpenFHE provides scheme-specific `CCParams` classes that serve as the user-facing parameter configuration interface. Each scheme has its own specialized parameter class that exposes only the relevant parameters for that scheme.

### CCParams Class Hierarchy

```mermaid
flowchart TD

Params["Params(Base Class)src/pke/include/scheme/gen-cryptocontext-params.h"]
CCParamsCKKS["CCParams<CryptoContextCKKSRNS>CKKS Parameters"]
CCParamsBFV["CCParams<CryptoContextBFVRNS>BFV Parameters"]
CCParamsBGV["CCParams<CryptoContextBGVRNS>BGV Parameters"]
BFVOnlyParams["• plaintextModulus• evalAddCount• keySwitchCount"]
CKKSOnlyParams["• scalingTechnique• firstModSize• noiseEstimate"]
BGVSpecific["• PRENumHops• statisticalSecurity"]

    Params --> CCParamsCKKS
    Params --> CCParamsBFV
    Params --> CCParamsBGV
    CCParamsCKKS --> BFVOnlyParams
    CCParamsBFV --> CKKSOnlyParams
    CCParamsBGV --> BGVSpecific
```

**Sources:** [src/pke/include/scheme/gen-cryptocontext-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params.h)

 [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h)

 [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h)

 [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h)

### Common Parameters

All schemes share a set of common parameters defined in the base `Params` class:

| Parameter | Type | Description | Default Value |
| --- | --- | --- | --- |
| `ringDim` | `uint32_t` | Ring dimension (must be power of 2) | 0 (auto-computed) |
| `multiplicativeDepth` | `uint32_t` | Maximum multiplication depth | 1 |
| `scalingModSize` | `uint32_t` | Bit size of scaling moduli | Scheme-dependent |
| `batchSize` | `uint32_t` | Number of plaintext slots | 0 (full packing) |
| `securityLevel` | `SecurityLevel` | HE standard security level | `HEStd_128_classic` |
| `secretKeyDist` | `SecretKeyDist` | Secret key distribution | `UNIFORM_TERNARY` |
| `digitSize` | `uint32_t` | Digit size for BV key switching | 0 |
| `ksTech` | `KeySwitchTechnique` | Key switching method (BV/HYBRID) | Scheme-dependent |
| `maxRelinSkDeg` | `uint32_t` | Max relinearization degree | 2 |
| `standardDeviation` | `float` | Gaussian error std deviation | 3.19 |

**Sources:** [src/pke/include/scheme/gen-cryptocontext-params.h L52-L201](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params.h#L52-L201)

### Scheme-Specific Parameters

#### CKKS-Specific Parameters

```
// CKKS supports multiple scaling techniques
CCParams<CryptoContextCKKSRNS> params;
params.SetScalingTechnique(FLEXIBLEAUTO);  // or FIXEDMANUAL, FLEXIBLEAUTOEXT, etc.
params.SetFirstModSize(60);                 // First modulus bit size
params.SetScalingModSize(59);               // Scaling moduli bit size
params.SetMultiplicativeDepth(10);          // Number of multiplication levels

// CKKS noise flooding mode (optional)
params.SetExecutionMode(EXEC_EVALUATION);
params.SetDecryptionNoiseMode(NOISE_FLOODING_DECRYPT);
params.SetNoiseEstimate(25.0);              // Bits of noise
```

**Sources:** [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h L55-L80](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-params.h#L55-L80)

#### BFV-Specific Parameters

```
// BFV requires plaintext modulus and uses evalAddCount for parameter estimation
CCParams<CryptoContextBFVRNS> params;
params.SetPlaintextModulus(65537);          // Must be set explicitly
params.SetMultiplicativeDepth(2);           // Or set evalAddCount/keySwitchCount
params.SetEvalAddCount(10);                 // Number of additions per level
params.SetKeySwitchCount(3);                // Number of key switches
params.SetScalingModSize(60);               // Modulus size for RNS limbs
```

**Sources:** [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h L56-L90](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-params.h#L56-L90)

#### BGV-Specific Parameters

```
// BGV supports both FHE and PRE modes
CCParams<CryptoContextBGVRNS> params;
params.SetPlaintextModulus(65537);
params.SetScalingTechnique(FIXEDMANUAL);    // Required for PRE
params.SetMultiplicativeDepth(10);          // For FHE operations

// For Proxy Re-Encryption with noise flooding
params.SetPREMode(NOISE_FLOODING_HRA);
params.SetPRENumHops(5);                    // Number of re-encryption hops
params.SetStatisticalSecurity(30);          // Statistical security parameter
```

**Sources:** [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h L55-L80](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-params.h#L55-L80)

### Default Values by Scheme

Default parameter values are defined in `gen-cryptocontext-params-defaults.h`:

| Parameter | CKKS Default | BFV Default | BGV Default |
| --- | --- | --- | --- |
| `ksTech` | `HYBRID` | `BV` | `BV` |
| `scalTech` | `FIXEDAUTO` (64-bit)`FIXEDAUTO` (128-bit) | `FIXEDMANUAL` | `FIXEDMANUAL` |
| `firstModSize` | 60 (64-bit)89 (128-bit) | 0 | 0 |
| `scalingModSize` | 59 (64-bit)78 (128-bit) | 60 | 60 |
| `batchSize` | 0 | 0 | 0 |
| `digitSize` | 0 | 0 | 0 |

**Sources:** [src/pke/include/scheme/gen-cryptocontext-params-defaults.h L46-L131](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/gen-cryptocontext-params-defaults.h#L46-L131)

---

## Parameter Validation

Before parameter generation begins, all user-provided parameters are validated by `validateParametersForCryptocontext` to ensure consistency and prevent unsupported configurations.

### Validation Flow

```mermaid
flowchart TD

UserParams["User CCParams Configuration"]
Validate["validateParametersForCryptocontext()src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp"]
SchemeCheck["Scheme Type?"]
CKKSVal["CKKS Validations"]
BFVVal["BFV Validations"]
BGVVal["BGV Validations"]
CKKSChecks["• NORESCALE not supported• compositeDegree ∈ {1,2,3,4}• scalingModSize ∈ (15, 60)• firstModSize ≥ scalingModSize• NOISE_FLOODING_MULTIPARTY not supported"]
BFVChecks["• plaintextModulus must be set• NOISE_FLOODING_HRA not supported• SPARSE_ENCAPSULATED not supported"]
BGVChecks["• plaintextModulus must be set• NORESCALE not supported• PRE mode constraints• scalingTechnique constraints"]
CommonVal["Common Validations• ringDim is power of 2• multiplicativeDepth ≤ 1000• digitSize constraints for BV"]
Result["Valid?"]
ProceedGen["Proceed to Generation"]
ThrowError["OPENFHE_THROW with error message"]

    UserParams --> Validate
    Validate --> SchemeCheck
    SchemeCheck --> CKKSVal
    SchemeCheck --> BFVVal
    SchemeCheck --> BGVVal
    CKKSVal --> CKKSChecks
    BFVVal --> BFVChecks
    BGVVal --> BGVChecks
    CKKSChecks --> CommonVal
    BFVChecks --> CommonVal
    BGVChecks --> CommonVal
    CommonVal --> Result
    Result --> ProceedGen
    Result --> ThrowError
```

**Sources:** [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L37-L189](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L37-L189)

### CKKS-Specific Validation Rules

```
// From gen-cryptocontext-params-validation.cpp:39-93
if (isCKKS(scheme)) {
    // NORESCALE not supported
    if (NORESCALE == parameters.GetScalingTechnique())
        OPENFHE_THROW("NORESCALE is not supported in CKKSRNS");
    
    // Composite scaling constraints
    if (COMPOSITESCALINGAUTO == parameters.GetScalingTechnique()) {
        if (1 != parameters.GetCompositeDegree())
            OPENFHE_THROW("Composite degree can be set for COMPOSITESCALINGMANUAL only.");
    }
    
    // Scaling modulus size bounds
    if (MAX_MODULUS_SIZE <= parameters.GetScalingModSize() || 15 > parameters.GetScalingModSize())
        OPENFHE_THROW("scalingModSize should be greater than 15 and less than " + 
                      std::to_string(MAX_MODULUS_SIZE));
    
    // First modulus must be at least as large as scaling modulus
    if (parameters.GetFirstModSize() < parameters.GetScalingModSize())
        OPENFHE_THROW("firstModSize cannot be less than scalingModSize");
}
```

**Sources:** [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L39-L93](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L39-L93)

### BGV PRE Mode Validation

BGV's Proxy Re-Encryption with noise flooding has strict parameter requirements:

```
// From gen-cryptocontext-params-validation.cpp:112-131
if (NOISE_FLOODING_HRA == parameters.GetPREMode()) {
    // Must use FIXEDMANUAL scaling
    if (FIXEDMANUAL != parameters.GetScalingTechnique())
        OPENFHE_THROW("NOISE_FLOODING_HRA is allowed for scalingTechnique == FIXEDMANUAL only");
    
    // Number of hops must be specified
    if (0 == parameters.GetPRENumHops())
        OPENFHE_THROW("PRENumHops should be set to a value > 0 for PREMode == NOISE_FLOODING_HRA");
    
    // No FHE operations allowed
    if (0 != parameters.GetMultiplicativeDepth())
        OPENFHE_THROW("multiplicativeDepth should be set to 0 for PREMode == NOISE_FLOODING_HRA");
    
    // Ring dimension must be specified manually
    if (0 == parameters.GetRingDim())
        OPENFHE_THROW("ringDim should be set to a value > 0 for PREMode == NOISE_FLOODING_HRA");
}
```

**Sources:** [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L112-L131](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L112-L131)

---

## Parameter Generation

After validation, the system automatically generates concrete cryptographic parameters using scheme-specific parameter generation algorithms. Each scheme implements the parameter generation interface with different strategies for computing ring dimensions, moduli chains, and noise estimates.

### Parameter Generation Interface

```mermaid
flowchart TD

GenInterface["Parameter Generation Interface"]
ComputeRing["computeRingDimension()Determines n based on security"]
ComputeMod["computeModuli()Generates RNS prime chain"]
ComputeNoise["computeNoiseEstimates()Calculates noise bounds"]
Security["StdLatticeParm::FindRingDim()Uses HE standards lookup"]
FirstPrime["FirstPrime()Find first suitable prime"]
NextPrev["NextPrime()/PreviousPrime()Build modulus chain"]
NoiseParams["Berr, Bkey, VnormexpansionFactorkeySwitchingNoise"]
RingDim["Ring Dimension n"]
ModuliQ["Moduli Chain Q = q0 × q1 × ... × qn"]
NoiseBudget["Noise Budget Estimates"]

    GenInterface --> ComputeRing
    GenInterface --> ComputeMod
    GenInterface --> ComputeNoise
    ComputeRing --> Security
    ComputeMod --> FirstPrime
    ComputeMod --> NextPrev
    ComputeNoise --> NoiseParams
    Security --> RingDim
    FirstPrime --> ModuliQ
    NoiseParams --> NoiseBudget
```

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L49-L284](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L49-L284)

 [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L58-L534](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L58-L534)

 [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L49-L412](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L49-L412)

### Computing Ring Dimension

The ring dimension is determined based on the security level and estimated modulus size. The function `computeRingDimension` uses the HE standards lookup table:

```
// From bgvrns-parametergeneration.cpp:49-80
uint32_t ParameterGenerationBGVRNS::computeRingDimension(
    const std::shared_ptr<CryptoParametersBase<DCRTPoly>>& cryptoParams, 
    uint32_t qBound, uint32_t cyclOrder) const {
    
    const auto cryptoParamsBGVRNS = std::dynamic_pointer_cast<CryptoParametersBGVRNS>(cryptoParams);
    
    // Determine distribution type (Gaussian vs ternary)
    DistributionType distType = (cryptoParamsBGVRNS->GetSecretKeyDist() == GAUSSIAN) 
                                ? HEStd_error : HEStd_ternary;
    
    SecurityLevel stdLevel = cryptoParamsBGVRNS->GetStdLevel();
    uint32_t ringDimension = cyclOrder / 2;
    
    if (stdLevel != HEStd_NotSet) {
        // Find minimum ring dimension for security
        auto he_std_n = StdLatticeParm::FindRingDim(distType, stdLevel, qBound);
        
        if (ringDimension == 0) {
            // Auto-select based on security standards
            ringDimension = he_std_n;
        } else if (ringDimension < he_std_n) {
            // User-provided dimension insufficient
            OPENFHE_THROW("The specified ring dimension (" + std::to_string(ringDimension) +
                          ") does not comply with HE standards recommendation (" + 
                          std::to_string(he_std_n) + ").");
        }
    }
    
    return ringDimension;
}
```

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L49-L80](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L49-L80)

### Computing Noise Estimates

Noise estimation is critical for determining the required modulus size. The system computes several noise bounds:

```
// From bgvrns-parametergeneration.cpp:82-143
BGVNoiseEstimates ParameterGenerationBGVRNS::computeNoiseEstimates(
    const std::shared_ptr<CryptoParametersBase<DCRTPoly>>& cryptoParams, 
    uint32_t ringDimension, uint32_t evalAddCount, uint32_t keySwitchCount, 
    uint32_t auxTowers, uint32_t numPrimes) const {
    
    const auto cryptoParamsBGVRNS = std::dynamic_pointer_cast<CryptoParametersBGVRNS>(cryptoParams);
    
    double sigma = cryptoParamsBGVRNS->GetDistributionParameter();
    double alpha = cryptoParamsBGVRNS->GetAssuranceMeasure();
    
    // Bound of Gaussian error polynomial
    double Berr = sigma * std::sqrt(alpha);
    
    // Bound of key polynomial (ternary or Gaussian)
    uint32_t thresholdParties = cryptoParamsBGVRNS->GetThresholdNumOfParties();
    double Bkey = (cryptoParamsBGVRNS->GetSecretKeyDist() == GAUSSIAN) 
                  ? std::sqrt(thresholdParties) * Berr 
                  : thresholdParties;
    
    // Expansion factors
    auto expansionFactor = 2.0 * std::sqrt(ringDimension);      // δ for multiplication
    auto expansionFactorMS = 4.0 * std::sqrt(ringDimension);    // δ for mod switching
    
    // Fresh encryption noise
    auto freshEncryptionNoise = Berr * (1.0 + 2.0 * expansionFactor * Bkey);
    
    // Key switching noise (depends on technique)
    double keySwitchingNoise = 0;
    if (ksTech == BV) {
        double relinBase = std::pow(2.0, digitSize);
        uint32_t numWindows = (modSizeEstimate / digitSize) + 1;
        keySwitchingNoise = numWindows * numPrimes * expansionFactor * relinBase * Berr / 2.0;
    } else {  // HYBRID
        keySwitchingNoise = numTowersPerDigit * numDigits * expansionFactor * Berr;
        keySwitchingNoise += auxTowers * (1.0 + expansionFactorMS * Bkey);
    }
    
    // Modulus switching noise
    auto modSwitchingNoise = (1.0 + expansionFactorMS * Bkey) / 2.0;
    
    // Total noise per level
    double noisePerLevel = (evalAddCount + 1.0) * freshEncryptionNoise + 
                          (keySwitchCount + 1.0) * keySwitchingNoise;
    
    return BGVNoiseEstimates(Berr, Bkey, expansionFactor, freshEncryptionNoise, 
                             keySwitchingNoise, modSwitchingNoise, noisePerLevel);
}
```

**Key Noise Parameters:**

* **Berr**: Bound on Gaussian error polynomial = σ√α
* **Bkey**: Bound on secret key (√t·Berr for Gaussian, t for ternary, where t = threshold parties)
* **expansionFactor (δ)**: 2√n for multiplication of Gaussian by random polynomial
* **expansionFactorMS**: 4√n for modulus switching
* **Vnorm**: Fresh encryption noise = Berr(1 + 2δBkey)

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L82-L143](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L82-L143)

### Computing Moduli Chain

The moduli chain Q = q₀ × q₁ × ... × qₙ is constructed using specially selected primes:

```mermaid
flowchart TD

Start["Start: Required log(Q) from noise estimates"]
CyclOrder["Compute Cyclic Orderm = 2n or m = lcm(2n, t) for FIXEDAUTO"]
FirstMod["Compute First Modulus q0Size determined by noise level"]
FirstPrime["q0 = FirstPrime(firstModSize, m)Find largest prime p ≤ 2^firstModSizesuch that p ≡ 1 (mod m)"]
ExtraMod["FLEXIBLEAUTOEXT?"]
ExtraModulus["Compute extra modulus qn+1For improved rescaling"]
BuildChain["Build Middle Moduli Chain"]
Strategy["Scaling Technique?"]
Manual["Use LastPrime/PreviousPrimeq1 = PreviousPrime(q0, m)qi = PreviousPrime(qi-1, m)"]
Flexible["Use Scaling Factor Matchingsf = (q0 × ... × qn-1)² / qnFind qi near √sf that satisfyqi ≡ 1 (mod m)"]
FlexExt["Similar to FLEXIBLEAUTObut with extra modulus"]
Verify["Verify All Primes Distinctand satisfy p ≡ 1 (mod m)"]
ComputeRoots["Compute Roots of Unityωi = RootOfUnity(m, qi)"]
Result["Return {q0, q1, ..., qn}and {ω0, ω1, ..., ωn}"]

    Start --> CyclOrder
    CyclOrder --> FirstMod
    FirstMod --> FirstPrime
    FirstPrime --> ExtraMod
    ExtraMod --> ExtraModulus
    ExtraMod --> BuildChain
    ExtraModulus --> BuildChain
    BuildChain --> Strategy
    Strategy --> Manual
    Strategy --> Flexible
    Strategy --> FlexExt
    Manual --> Verify
    Flexible --> Verify
    FlexExt --> Verify
    Verify --> ComputeRoots
    ComputeRoots --> Result
```

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L172-L284](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L172-L284)

 [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L416-L532](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L416-L532)

#### CKKS FLEXIBLEAUTO Moduli Selection

CKKS uses a special algorithm for FLEXIBLEAUTO scaling to maintain consistent scaling factors:

```
// From ckksrns-parametergeneration.cpp:448-498
// Goal: maintain scaling factor sf = qi × qi-1 close to original sf
double sf = moduliQ[numPrimes - 1].ConvertToDouble();
for (size_t i = numPrimes - 2, cnt = 0; i >= 1; --i, ++cnt) {
    // Update scaling factor: sf² / qi+1
    sf = pow(sf, 2) / moduliQ[i + 1].ConvertToDouble();
    
    // Find prime close to sf
    NativeInteger sfInt = std::llround(sf);
    NativeInteger sfRem = sfInt.Mod(cyclOrder);
    
    bool hasSameMod = true;
    if ((cnt % 2) == 0) {
        // Use PreviousPrime for even iterations
        NativeInteger qPrev = sfInt - NativeInteger(cyclOrder) - sfRem + NativeInteger(1);
        while (hasSameMod) {
            hasSameMod = false;
            qPrev = PreviousPrime(qPrev, cyclOrder);
            // Check for duplicates
            for (size_t j = i + 1; j < numPrimes; j++) {
                if (qPrev == moduliQ[j]) {
                    hasSameMod = true;
                    break;
                }
            }
        }
        moduliQ[i] = qPrev;
    } else {
        // Use NextPrime for odd iterations
        NativeInteger qNext = sfInt + NativeInteger(cyclOrder) - sfRem + NativeInteger(1);
        // Similar logic...
        moduliQ[i] = qNext;
    }
}
```

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L448-L498](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L448-L498)

### BFV-Specific Parameter Generation

BFV uses iterative approximation to find the required modulus size based on correctness constraints:

```
// From bfvrns-parametergeneration.cpp:256-289
// Main correctness constraint for multiplication
auto logqBFV = [&](uint32_t n, double logqPrev) -> double {
    if (multiplicativeDepth > 0) {
        return log2(4 * p) + (multiplicativeDepth - 1) * log2(C1(n)) +
               log2(C1(n) * Vnorm(n) + multiplicativeDepth * C2(n, logqPrev));
    }
    return log2(p * (4 * ((evalAddCount + 1) * Vnorm(n) + evalAddCount) + p));
};

// Iterative convergence
double logqPrev = 6.0 * log2(10);
logq = logqBFV(n, logqPrev);

while (std::fabs(logq - logqPrev) > log2(1.001)) {
    logqPrev = logq;
    logq = logqBFV(n, logqPrev);
}
```

Where:

* **C1(n)** = δ·δₘₛ·p·Bkey (multiplication noise growth)
* **C2(n, logq)** = δ·δₘₛ·Bkey²/2 + V_ks (key switching noise)
* **Vnorm(n)** = Fresh encryption noise

**Sources:** [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L256-L289](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L256-L289)

---

## CryptoParameters Classes

After parameter generation, concrete `CryptoParameters` objects are created to store all scheme-specific parameters and precomputed values. These objects are used throughout the lifetime of the crypto context.

### CryptoParameters Class Hierarchy

```mermaid
flowchart TD

CryptoParamsBase["CryptoParametersBase<Element>(Abstract Base)"]
CryptoParamsRLWE["CryptoParametersRLWE<Element>src/pke/include/schemebase/rlwe-cryptoparameters.h• distributionParameter• assuranceMeasure• digitSize• secretKeyDist• stdLevel• DiscreteGaussianGenerator"]
CryptoParamsRNS["CryptoParametersRNSsrc/pke/include/schemerns/rns-cryptoparameters.h• ksTechnique• scalTechnique• encTechnique• multTechnique• PrecomputeCRTTables()"]
CryptoParamsCKKS["CryptoParametersCKKSRNSsrc/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h• ConfigureCompositeDegree()• scalingFactorsReal• compositeDegree"]
CryptoParamsBFV["CryptoParametersBFVRNSsrc/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h• plaintextModulus• evalAddCount• keySwitchCount"]
CryptoParamsBGV["CryptoParametersBGVRNSsrc/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h• plaintextModulus• PRENumHops• floodingDistributionParameter"]

    CryptoParamsBase --> CryptoParamsRLWE
    CryptoParamsRLWE --> CryptoParamsRNS
    CryptoParamsRNS --> CryptoParamsCKKS
    CryptoParamsRNS --> CryptoParamsBFV
    CryptoParamsRNS --> CryptoParamsBGV
```

**Sources:** [src/pke/include/schemebase/rlwe-cryptoparameters.h L56-L428](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h#L56-L428)

 [src/pke/include/schemerns/rns-cryptoparameters.h L57-L900](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L57-L900)

 [src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h L47-L149](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h#L47-L149)

 [src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h L47-L133](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h#L47-L133)

 [src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h L47-L128](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h#L47-L128)

### CryptoParametersRLWE Base Class

The RLWE base class stores fundamental parameters common to all lattice-based schemes:

| Member Variable | Type | Description |
| --- | --- | --- |
| `m_distributionParameter` | `float` | Standard deviation σ for discrete Gaussian |
| `m_assuranceMeasure` | `float` | Assurance measure α (typically 36) |
| `m_digitSize` | `uint32_t` | Digit size for BV key switching |
| `m_secretKeyDist` | `SecretKeyDist` | GAUSSIAN, UNIFORM_TERNARY, SPARSE_TERNARY |
| `m_stdLevel` | `SecurityLevel` | HE standard security level |
| `m_dgg` | `DiscreteGaussianGenerator` | Discrete Gaussian generator with std σ |
| `m_dggFlooding` | `DiscreteGaussianGenerator` | Generator for noise flooding in PRE |
| `m_PREMode` | `ProxyReEncryptionMode` | INDCPA, NOISE_FLOODING_HRA |
| `m_multipartyMode` | `MultipartyMode` | FIXED_NOISE_MULTIPARTY, NOISE_FLOODING_MULTIPARTY |

**Sources:** [src/pke/include/schemebase/rlwe-cryptoparameters.h L67-L428](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/rlwe-cryptoparameters.h#L67-L428)

### CryptoParametersRNS and Precomputation

`CryptoParametersRNS` adds RNS-specific parameters and the critical `PrecomputeCRTTables()` method that precomputes values needed for efficient homomorphic operations:

```
// From rns-cryptoparameters.h:183-185
virtual void PrecomputeCRTTables(KeySwitchTechnique ksTech, ScalingTechnique scalTech,
                                 EncryptionTechnique encTech, MultiplicationTechnique multTech,
                                 uint32_t numPartQ, uint32_t auxBits, uint32_t extraBits) = 0;
```

#### Precomputed Tables Overview

```mermaid
flowchart TD

PreComp["PrecomputeCRTTables()"]
ParamsSetup[""]
ModSwitching[""]
KeySwitching[""]
Rescaling[""]
EncDec[""]
ILDCRTParamsQ["ILDCRTParams for QMain ciphertext modulus"]
ILDCRTParamsP["ILDCRTParams for PAuxiliary modulus (HYBRID)"]
ILDCRTParamsQP["ILDCRTParams for Q×PExtended basis"]
tInvModq["t^-1 mod qiFor BGV/BFV"]
negtInvModq["-t^-1 mod qiFor BGV ModReduce"]
PModq["P mod qiFor HYBRID"]
PInvModq["P^-1 mod qiFor basis extension"]
PHatInvModp["(P/pj)^-1 mod pjFor digit decomposition"]
QlQlInv["Ql × Ql^-1/ql mod qiFor CKKS rescaling"]
qlInvModq["qi^-1 mod qjFor level switching"]
NegQModt["-Q mod tFor BFV encryption"]
tInvModqr["t^-1 mod (qi, r)For extended encryption"]

    PreComp --> ParamsSetup
    PreComp --> ModSwitching
    PreComp --> KeySwitching
    PreComp --> Rescaling
    PreComp --> EncDec
    ParamsSetup --> ILDCRTParamsQ
    ParamsSetup --> ILDCRTParamsP
    ParamsSetup --> ILDCRTParamsQP
    ModSwitching --> tInvModq
    ModSwitching --> negtInvModq
    KeySwitching --> PModq
    KeySwitching --> PInvModq
    KeySwitching --> PHatInvModp
    Rescaling --> QlQlInv
    Rescaling --> qlInvModq
    EncDec --> NegQModt
    EncDec --> tInvModqr
```

**Sources:** [src/pke/include/schemerns/rns-cryptoparameters.h L176-L606](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L176-L606)

#### Example: BGV/BFV Modulus Switching Tables

For BGV and BFV schemes, `PrecomputeCRTTables()` computes tables for efficient modulus switching by plaintext modulus t:

```
// Precomputed values for [t]_qi and [-t^-1]_qi
const std::vector<NativeInteger>& GettModqPrecon() const {
    return m_tModqPrecon;  // NTL precomputation for [t]_qi
}

NativeInteger GetNegtInvModq(uint32_t l) const {
    return m_negtInvModq[l];  // [-t^-1]_qi at level l
}

NativeInteger GetNegtInvModqPrecon(uint32_t l) const {
    return m_negtInvModqPrecon[l];  // NTL precomputation
}
```

These tables enable fast computation of ⌊ct/t⌉ mod qi during decryption and modulus switching operations.

**Sources:** [src/pke/include/schemerns/rns-cryptoparameters.h L276-L301](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L276-L301)

#### Example: HYBRID Key Switching Tables

For HYBRID key switching, extensive precomputation is required:

```
// Auxiliary basis P and combined Q×P basis
const std::shared_ptr<ILDCRTParams<BigInteger>> GetParamsP() const {
    return m_paramsP;  // Auxiliary modulus basis {p1, ..., pk}
}

const std::shared_ptr<ILDCRTParams<BigInteger>> GetParamsQP() const {
    return m_paramsQP;  // Combined basis {q1, ..., ql, p1, ..., pk}
}

// Precomputed values for basis extension
const std::vector<NativeInteger>& GetPModq() const {
    return m_PModq;  // [P]_qi for i=1..l
}

const std::vector<NativeInteger>& GetPInvModq() const {
    return m_PInvModq;  // [P^-1]_qi for basis switching
}
```

**Sources:** [src/pke/include/schemerns/rns-cryptoparameters.h L349-L522](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L349-L522)

### Scheme-Specific CryptoParameters

#### CryptoParametersCKKSRNS

CKKS parameters include scaling factor management:

```
// Scaling factors for each level (FLEXIBLEAUTO/FLEXIBLEAUTOEXT)
double GetScalingFactorReal(uint32_t l = 0) const {
    if (m_scalTechnique == FLEXIBLEAUTO || m_scalTechnique == FLEXIBLEAUTOEXT) {
        return m_scalingFactorsReal[l];  // Different sf per level
    }
    return m_approxSF;  // Fixed sf for FIXEDMANUAL
}

// Modulus to be dropped at level l
double GetModReduceFactor(uint32_t l = 0) const {
    if (m_scalTechnique == FLEXIBLEAUTO || m_scalTechnique == FLEXIBLEAUTOEXT) {
        return m_dmoduliQ[l];  // qi value at level l
    }
    return m_approxSF;
}
```

**Sources:** [src/pke/include/schemerns/rns-cryptoparameters.h L618-L659](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L618-L659)

#### CryptoParametersBFVRNS

BFV parameters store additional information for multiplication:

```
// Parameters for HPSPOVERQLEVELED multiplication
const std::shared_ptr<ILDCRTParams<BigInteger>> GetParamsQl(uint32_t l = 0) const {
    return m_paramsQl[l];  // Ql = q0 × ... × ql-1
}

// Precomputed for ScaleAndRound operation
const std::vector<double>& GetQlQHatInvModqDivqFrac(uint32_t l) const {
    return m_QlQHatInvModqDivqFrac[l];
}
```

**Sources:** [src/pke/include/schemerns/rns-cryptoparameters.h L721-L753](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-cryptoparameters.h#L721-L753)

---

## End-to-End Parameter Flow

The complete parameter flow from user configuration to execution involves multiple stages of transformation and validation.

### Complete Parameter Lifecycle

```mermaid
flowchart TD

User["User Application"]
CreateParams["Create CCParams ObjectCCParams<CryptoContextCKKSRNS> params"]
SetParams["Set Parameters• SetMultiplicativeDepth()• SetScalingModSize()• SetSecurityLevel()• etc."]
GenContext["GenCryptoContext(params)Entry point"]
Validate["validateParametersForCryptocontext()src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp"]
ValidCheck["Valid?"]
Error["OPENFHE_THROW(error)"]
Internal["genCryptoContext*Internal()Scheme-specific generator"]
CreateCryptoParams["Create CryptoParameters* Objectwith base parameters"]
ParamGen["Call scheme->ParamsGen*()• ParamsGenCKKSRNS()• ParamsGenBFVRNS()• ParamsGenBGVRNS()"]
ComputeRingDim["computeRingDimension()Based on security and qBound"]
ComputeNoise["computeNoiseEstimates()Calculate Berr, Bkey, Vnorm"]
ComputeMod["computeModuli()Generate RNS prime chain"]
NoiseEst["Noise bounds"]
ModuliQ["Q = {q0, q1, ..., qn}"]
CreateILDCRT["Create ILDCRTParamscyclOrder = 2nmoduli = {q0, ..., qn}roots = {ω0, ..., ωn}"]
SetElementParams["cryptoParams->SetElementParams(paramsDCRT)"]
ConfigBatch["Configure Batch SizeDefault = n/2 (CKKS) or n (BFV/BGV)"]
PreComputeCRT["cryptoParams->PrecomputeCRTTables()Generate all lookup tables"]
ValidateFinal["Validate Final ParametersCheck actual logQ vs security"]
CreateCC["Create CryptoContextFactory::GetContext(params, scheme)"]
Ready["CryptoContext ReadyFor key generation and operations"]

    User --> CreateParams
    CreateParams --> SetParams
    SetParams --> GenContext
    GenContext --> Validate
    Validate --> ValidCheck
    ValidCheck --> Error
    ValidCheck --> Internal
    Internal --> CreateCryptoParams
    CreateCryptoParams --> ParamGen
    ParamGen --> ComputeRingDim
    ParamGen --> ComputeNoise
    ParamGen --> ComputeMod
    ComputeRingDim --> RingDim
    ComputeNoise --> NoiseEst
    ComputeMod --> ModuliQ
    RingDim --> CreateILDCRT
    ModuliQ --> CreateILDCRT
    CreateILDCRT --> SetElementParams
    SetElementParams --> ConfigBatch
    ConfigBatch --> PreComputeCRT
    PreComputeCRT --> ValidateFinal
    ValidateFinal --> CreateCC
    CreateCC --> Ready
```

**Sources:** [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L55-L148](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L55-L148)

 [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h L52-L106](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h#L52-L106)

 [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h L52-L112](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h#L52-L112)

### Example: CKKS Parameter Generation Flow

```
// From gen-cryptocontext-ckksrns-internal.h:55-148
template <typename ContextGeneratorType, typename Element>
typename ContextGeneratorType::ContextType genCryptoContextCKKSRNSInternal(
    const CCParams<ContextGeneratorType>& parameters) {
    
    // 1. Create EncodingParams with scaling modulus size
    EncodingParams encodingParams(
        std::make_shared<EncodingParamsImpl>(
            parameters.GetScalingModSize(), 
            parameters.GetBatchSize()));
    
    // 2. Create CryptoParametersCKKSRNS object
    auto params = std::make_shared<typename ContextGeneratorType::CryptoParams>(
        ep,  // Empty element params (filled later)
        encodingParams,
        parameters.GetStandardDeviation(),
        assuranceMeasure,  // 36.0
        parameters.GetSecurityLevel(),
        parameters.GetDigitSize(),
        parameters.GetSecretKeyDist(),
        parameters.GetMaxRelinSkDeg(),
        parameters.GetKeySwitchTechnique(),
        parameters.GetScalingTechnique(),
        parameters.GetEncryptionTechnique(),
        parameters.GetMultiplicationTechnique(),
        parameters.GetPREMode(),
        parameters.GetMultipartyMode(),
        parameters.GetExecutionMode(),
        parameters.GetDecryptionNoiseMode(),
        1,  // noiseScale
        parameters.GetStatisticalSecurity(),
        parameters.GetNumAdversarialQueries(),
        parameters.GetThresholdNumOfParties(),
        parameters.GetInteractiveBootCompressionLevel(),
        parameters.GetCompositeDegree(),
        parameters.GetRegisterWordSize(),
        parameters.GetCKKSDataType());
    
    // 3. Set additional parameters
    params->SetNoiseScale(1);
    params->SetMultiplicativeDepth(parameters.GetMultiplicativeDepth());
    
    // 4. Create scheme and generate parameters
    auto scheme = std::make_shared<typename ContextGeneratorType::PublicKeyEncryptionScheme>();
    scheme->SetKeySwitchingTechnique(parameters.GetKeySwitchTechnique());
    scheme->ParamsGenCKKSRNS(
        params,
        2 * parameters.GetRingDim(),  // cyclOrder
        parameters.GetMultiplicativeDepth() + 1,  // numPrimes
        scalingModSize,
        firstModSize,
        numLargeDigits,
        parameters.GetInteractiveBootCompressionLevel());
    
    // 5. Create and return CryptoContext
    auto cc = ContextGeneratorType::Factory::GetContext(params, scheme);
    cc->setSchemeId(SCHEME::CKKSRNS_SCHEME);
    return cc;
}
```

**Sources:** [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L55-L148](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L55-L148)

### BFV HPSPOVERQLEVELED: Dynamic Level Dropping

BFV's HPSPOVERQLEVELED technique dynamically determines how many levels to drop based on noise analysis:

```
// From bfvrns-leveledshe.cpp:96-196
uint32_t FindLevelsToDrop(uint32_t multiplicativeDepth, 
                          std::shared_ptr<CryptoParametersBase<DCRTPoly>> cryptoParams,
                          uint32_t dcrtBits, bool keySwitch) {
    
    const auto cryptoParamsBFVrns = std::dynamic_pointer_cast<CryptoParametersBFVRNS>(cryptoParams);
    
    // Get parameters
    double sigma = cryptoParamsBFVrns->GetDistributionParameter();
    double alpha = cryptoParamsBFVrns->GetAssuranceMeasure();
    double p = static_cast<double>(cryptoParamsBFVrns->GetPlaintextModulus());
    uint32_t n = cryptoParamsBFVrns->GetElementParams()->GetRingDimension();
    
    // Compute noise bounds
    double Berr = sigma * std::sqrt(alpha);
    double Bkey = (cryptoParamsBFVrns->GetSecretKeyDist() == GAUSSIAN) 
                  ? std::sqrt(thresholdParties) * Berr 
                  : thresholdParties;
    
    auto delta = [](uint32_t n) -> double { return 2.0 * std::sqrt(n); };
    auto deltaMS = [](uint32_t n) -> double { return 4.0 * std::sqrt(n); };
    
    // Main correctness constraint
    auto logqBFV = [&](uint32_t n, double logqPrev) -> double {
        if (multiplicativeDepth > 0) {
            return log(4 * p) + (multiplicativeDepth - 1) * log(C1(n)) +
                   log(C1(n) * Vnorm(n) + multiplicativeDepth * C2(n, logqPrev));
        }
        return log(p * (4 * (Vnorm(n))));
    };
    
    // Iterative approximation
    double logqPrev = 6.0 * log(10);
    double logq = logqBFV(n, logqPrev);
    while (std::fabs(logq - logqPrev) > log(1.001)) {
        logqPrev = logq;
        logq = logqBFV(n, logqPrev);
    }
    
    // Estimate error q / (4t)
    double loge = logq / log(2) - 2 - log2(p);
    double logExtra = keySwitch ? log2(noiseKS(n, logq, w)) : log2(deltaMS(n));
    
    // Compute number of levels that can be dropped
    int32_t levels = std::floor((loge - 3 * multiplicativeDepth - 16 - logExtra) / dcrtBits);
    
    size_t sizeQ = cryptoParamsBFVrns->GetElementParams()->GetParams().size();
    if (levels < 0)
        levels = 0;
    else if (levels > static_cast<int32_t>(sizeQ) - 1)
        levels = sizeQ - 1;
    
    return levels;
}
```

This function is called during `EvalMult` to determine how many RNS limbs can be dropped before multiplication, improving performance while maintaining correctness.

**Sources:** [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L96-L196](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L96-L196)

---

## Parameter Tables Summary

### Comparison of Parameter Generation Strategies

| Scheme | Ring Dim Selection | Moduli Selection | Noise Estimation | Key Features |
| --- | --- | --- | --- | --- |
| **CKKS** | Security-based with qBound estimate | FLEXIBLEAUTO: scaling factor matchingFIXEDMANUAL: uniform primes | Simple (no plaintext modulus) | Supports composite scaling |
| **BFV** | Iterative approximation with correctness constraint | Sequential: LastPrime→PreviousPrime | Complex with C1/C2 functions | HPSPOVERQLEVELED dynamic dropping |
| **BGV** | Security-based with detailed noise analysis | FIXEDMANUAL: backward selectionFLEXIBLEAUTOEXT: with extra modulus | Most detailed with per-level tracking | Supports PRE with noise flooding |

### Key Parameter Generation Functions by Scheme

| Function | CKKS | BFV | BGV | Description |
| --- | --- | --- | --- | --- |
| `computeRingDimension()` | ✓ | Via nRLWE() | ✓ | Finds minimum n for security |
| `computeModuli()` | Via SinglePrimeModuliGen | Via prime selection loop | ✓ | Generates RNS prime chain |
| `computeNoiseEstimates()` | Implicit | Inline in ParamsGen | ✓ | Calculates noise bounds |
| `FindLevelsToDrop()` | N/A | ✓ | N/A | Dynamic level dropping |
| `InitializeFloodingDgg()` | N/A | N/A | ✓ | PRE noise flooding setup |

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp)

 [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp)

 [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp)

 [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L96-L196](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L96-L196)