# Security Levels and Standards

> **Relevant source files**
> * [src/core/include/lattice/stdlatticeparms.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h)
> * [src/core/lib/lattice/stdlatticeparms.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp)
> * [src/core/lib/math/dftransform.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/math/dftransform.cpp)
> * [src/pke/include/constants.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h)
> * [src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h)
> * [src/pke/include/scheme/scheme-swch-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-swch-params.h)
> * [src/pke/lib/constants-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp)
> * [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp)
> * [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp)
> * [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp)

This document describes OpenFHE's security level system and adherence to homomorphic encryption standards as defined by the Homomorphic Encryption Standard (homomorphicencryption.org). It covers the `SecurityLevel` enumeration, distribution types for secret key sampling, the `StdLatticeParm` lookup system, and how these elements integrate into parameter generation across all schemes (CKKS, BFV, BGV).

For information about actual parameter generation algorithms, see [Parameter Generation](/pfsongzw/openfhe-development/3.2-parameter-generation). For details on secret key distributions and their security implications, see [Secret Key Distributions](/pfsongzw/openfhe-development/12.3-secret-key-distributions).

---

## Security Level Enumeration

The `SecurityLevel` enum defines the target security levels for homomorphic encryption schemes, supporting both classical and quantum security models at three bit-security levels (128, 192, 256 bits).

**Diagram: Security Level Taxonomy**

```mermaid
flowchart TD

SecurityLevel["SecurityLevel Enum"]
Classic["Classical Security"]
Quantum["Quantum Security"]
NotSet["HEStd_NotSet"]
C128["HEStd_128_classic128-bit classical security"]
C192["HEStd_192_classic192-bit classical security"]
C256["HEStd_256_classic256-bit classical security"]
Q128["HEStd_128_quantum128-bit quantum security"]
Q192["HEStd_192_quantum192-bit quantum security"]
Q256["HEStd_256_quantum256-bit quantum security"]
NoCheck["No security validationManual parameter selection"]

    SecurityLevel --> Classic
    SecurityLevel --> Quantum
    SecurityLevel --> NotSet
    Classic --> C128
    Classic --> C192
    Classic --> C256
    Quantum --> Q128
    Quantum --> Q192
    Quantum --> Q256
    NotSet --> NoCheck
```

The enumeration is defined in [src/core/include/lattice/stdlatticeparms.h L68-L76](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h#L68-L76)

:

| Security Level | Value | Description |
| --- | --- | --- |
| `HEStd_128_classic` | 0 | 128-bit security against classical attacks |
| `HEStd_192_classic` | 1 | 192-bit security against classical attacks |
| `HEStd_256_classic` | 2 | 256-bit security against classical attacks |
| `HEStd_128_quantum` | 3 | 128-bit security against quantum attacks |
| `HEStd_192_quantum` | 4 | 192-bit security against quantum attacks |
| `HEStd_256_quantum` | 5 | 256-bit security against quantum attacks |
| `HEStd_NotSet` | 6 | No security level enforcement |

Quantum security levels require larger parameters than classical security levels because quantum computers can solve lattice problems more efficiently using algorithms like Grover's algorithm and variants of Shor's algorithm.

Conversion utilities are provided in [src/core/lib/lattice/stdlatticeparms.cpp L48-L84](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp#L48-L84)

 for string and numeric conversions.

**Sources:** [src/core/include/lattice/stdlatticeparms.h L68-L76](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h#L68-L76)

 [src/core/lib/lattice/stdlatticeparms.cpp L48-L114](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp#L48-L114)

---

## Distribution Types for Secret Key Sampling

The `DistributionType` enum specifies how secret keys are sampled, which directly affects security assumptions and parameter selection. Different distributions provide different security/efficiency tradeoffs.

```mermaid
flowchart TD

DistType["DistributionType"]
Uniform["HEStd_uniformUniform distributionHigher security assumptions"]
Error["HEStd_errorDiscrete Gaussian (error)Standard assumption"]
Ternary["HEStd_ternaryTernary {-1, 0, 1}Most efficient"]
UniUse["Used for conservativesecurity estimates"]
ErrUse["Used with GAUSSIANsecret key distribution"]
TerUse["Used with UNIFORM_TERNARYsecret key distribution"]

    DistType --> Uniform
    DistType --> Error
    DistType --> Ternary
    Uniform --> UniUse
    Error --> ErrUse
    Ternary --> TerUse
```

The three distribution types are defined in [src/core/include/lattice/stdlatticeparms.h L62-L66](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h#L62-L66)

:

* **`HEStd_uniform`**: Assumes secret keys sampled uniformly. Requires more conservative parameters.
* **`HEStd_error`**: Assumes secret keys follow a discrete Gaussian (error) distribution. Standard assumption.
* **`HEStd_ternary`**: Assumes secret keys are ternary (elements in {-1, 0, 1}). Most efficient parameters.

The distribution type selection is determined by the secret key distribution parameter in crypto parameters:

```
DistributionType distType = (cryptoParams->GetSecretKeyDist() == GAUSSIAN) ? HEStd_error : HEStd_ternary;
```

This pattern appears across all schemes in parameter generation:

* BGV: [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp

54](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L54-L54)
* CKKS: [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp

125](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L125-L125)
* BFV: [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L94-L102](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L94-L102)

**Sources:** [src/core/include/lattice/stdlatticeparms.h L62-L66](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h#L62-L66)

 [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp

54](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L54-L54)

 [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp

125](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L125-L125)

 [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L89-L102](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L89-L102)

---

## Standard Lattice Parameters System

The `StdLatticeParm` class provides a lookup system for standard parameter sets compliant with homomorphic encryption standards. It maps combinations of distribution type, security level, and ring dimension to maximum supported ciphertext modulus sizes (logQ).

**Diagram: StdLatticeParm Lookup Architecture**

```mermaid
flowchart TD

User["Parameter Generation"]
Query1["FindRingDim(distType, secLevel, qBound)Returns minimum ring dimension"]
Query2["FindMaxQ(distType, secLevel, ringDim)Returns maximum logQ"]
LookupQ["byLogQ Lookup Tables"]
LookupN["byRing Lookup Tables"]
Tables["3D Lookup Structure:[DistributionType][SecurityLevel][logQ]"]
Sets["StandardLatticeParmSetsPredefined parameter combinations"]
Example1["(HEStd_ternary, 1024, HEStd_128_classic, 27)"]
Example2["(HEStd_error, 2048, HEStd_192_quantum, 37)"]
Example3["(HEStd_uniform, 16384, HEStd_256_classic, 239)"]
More["... 90+ predefined sets"]

    User --> Query1
    User --> Query2
    Query1 --> LookupQ
    Query2 --> LookupN
    LookupQ --> Tables
    LookupN --> Tables
    Tables --> Sets
    Sets --> Example1
    Sets --> Example2
    Sets --> Example3
    Sets --> More
```

The class is defined in [src/core/include/lattice/stdlatticeparms.h L82-L158](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h#L82-L158)

 with key components:

### Data Structure

The class maintains two 3-dimensional lookup maps indexed by `[DistributionType][SecurityLevel]`:

* **`byRing`**: Maps ring dimension → `StdLatticeParm*` (find maxLogQ for given ring dimension)
* **`byLogQ`**: Maps logQ → `StdLatticeParm*` (find ring dimension for given modulus size)

These are declared at [src/core/include/lattice/stdlatticeparms.h L99-L100](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h#L99-L100)

:

```
static std::map<usint, StdLatticeParm*> byRing[3][6];
static std::map<usint, StdLatticeParm*> byLogQ[3][6];
```

The array dimensions [3][6] correspond to:

* First index [3]: Three `DistributionType` values (0=uniform, 1=error, 2=ternary)
* Second index [6]: Six `SecurityLevel` values (0-5 for the six security levels, excluding NotSet)

### Predefined Parameter Sets

The `StandardLatticeParmSets` vector contains 93 predefined parameter sets covering all combinations of:

* Distribution types: uniform, error, ternary
* Security levels: 128/192/256 bits, classical/quantum
* Ring dimensions: 1024, 2048, 4096, 8192, 16384, 32768, 65536, 131072

Initialized at [src/core/lib/lattice/stdlatticeparms.cpp L124-L262](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp#L124-L262)

**Example Parameter Sets:**

| Distribution | Ring Dim | Security Level | Max logQ |
| --- | --- | --- | --- |
| HEStd_ternary | 1024 | HEStd_128_classic | 27 |
| HEStd_ternary | 2048 | HEStd_128_classic | 54 |
| HEStd_ternary | 4096 | HEStd_128_classic | 109 |
| HEStd_ternary | 16384 | HEStd_256_quantum | 220 |
| HEStd_error | 32768 | HEStd_192_classic | 613 |
| HEStd_uniform | 8192 | HEStd_128_quantum | 206 |

### Lookup Methods

**`FindRingDim(DistributionType distType, SecurityLevel minSecLev, usint curLogQ)`**

Finds the minimum ring dimension required for a given ciphertext modulus size (logQ) to meet the specified security level. Implemented at [src/core/include/lattice/stdlatticeparms.h L129-L144](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h#L129-L144)

Algorithm:

1. Iterate through `byLogQ[distType][minSecLev]` in ascending order
2. Find the entry where `curLogQ <= entry.maxLogQ` and `curLogQ > previous.maxLogQ`
3. Return the ring dimension from that entry
4. If no entry found, return `2 * largest_ring_dimension` (conservative estimate)

**`FindMaxQ(DistributionType distType, SecurityLevel minSecLev, usint ringDim)`**

Returns the maximum supported logQ for a given ring dimension and security level. Implemented at [src/core/include/lattice/stdlatticeparms.h L118-L127](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h#L118-L127)

Returns 0 if the ring dimension is not found in the lookup table.

**Sources:** [src/core/include/lattice/stdlatticeparms.h L82-L158](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h#L82-L158)

 [src/core/lib/lattice/stdlatticeparms.cpp L116-L262](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp#L116-L262)

---

## Integration with Parameter Generation

All schemes (BGV, CKKS, BFV) integrate security level validation into their parameter generation processes. The general flow follows a consistent pattern across schemes.

**Diagram: Security-Driven Parameter Generation Flow**

```

```

### BGV Parameter Generation Example

In [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L49-L80](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L49-L80)

 the `computeRingDimension` method:

1. Determines distribution type based on secret key distribution:

```
DistributionType distType = (cryptoParamsBGVRNS->GetSecretKeyDist() == GAUSSIAN) ? HEStd_error : HEStd_ternary;
```
2. Retrieves the security level:

```
SecurityLevel stdLevel = cryptoParamsBGVRNS->GetStdLevel();
```
3. If `stdLevel != HEStd_NotSet`, calls `StdLatticeParm::FindRingDim()`:

```
auto he_std_n = StdLatticeParm::FindRingDim(distType, stdLevel, qBound);
```
4. Validates user-specified ring dimension if provided:

```
if (ringDimension < he_std_n) {
    OPENFHE_THROW("The specified ring dimension (" + std::to_string(ringDimension) +
                  ") does not comply with HE standards recommendation (" + std::to_string(he_std_n) + ").");
}
```

### CKKS Parameter Generation Example

CKKS follows a similar pattern in [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L116-L156](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L116-L156)

:

1. Determines distribution type (line 125)
2. Estimates qBound including HYBRID key switching overhead (lines 127-137)
3. Calls `StdLatticeParm::FindRingDim()` (line 139)
4. If no ring dimension specified, uses the computed value (lines 141-145)
5. Validates user-specified ring dimension (lines 147-151)

### BFV Parameter Generation Example

BFV uses a lambda function approach in [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L122-L144](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L122-L144)

:

The `nRLWE` lambda function encapsulates the security check:

```
auto nRLWE = [&](double logq) -> double {
    if (stdLevel == HEStd_NotSet) {
        return 0;
    }
    else {
        // adds logP in the case of HYBRID key switching
        if (ksTech == HYBRID) {
            // estimate and add logP to logq
        }
        return static_cast<double>(
            StdLatticeParm::FindRingDim(distType, stdLevel, static_cast<uint32_t>(std::ceil(logq))));
    }
};
```

This function is called iteratively during correctness constraint satisfaction to ensure the ring dimension grows appropriately as the required modulus size increases.

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L49-L80](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L49-L80)

 [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L116-L156](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L116-L156)

 [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L122-L144](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L122-L144)

---

## qBound Calculation and Adjustment

The `qBound` parameter represents an upper bound estimate on the ciphertext modulus size (in bits). This value is used to query `StdLatticeParm::FindRingDim()` to determine the required ring dimension.

**Diagram: qBound Calculation Components**

```mermaid
flowchart TD

Start["qBound Calculation"]
BaseQ["Base Modulus Size:firstModSize + (numPrimes - 1) * dcrtBits"]
ExtraCheck["FLEXIBLEAUTOEXT?"]
AddExtra["Add extraModSize"]
CheckHybrid["KeySwitchTechnique== HYBRID?"]
EstimateP["Estimate logP:CryptoParametersRNS::EstimateLogP()Based on numPartQ, moduli sizes"]
CheckMultiparty["MultipartyMode ==NOISE_FLOODING?"]
AddP["Add logP to qBound"]
AddMulti["Add multiparty flooding:EstimateMultipartyFloodingLogQ()"]
AdjustAlt["Alternatingmoduli selection?"]
AddOne["+1 bit for alternating logic"]
AddOneBGV["+1 bit for special logic"]
FinalBound["Final qBound"]

    Start --> BaseQ
    BaseQ --> ExtraCheck
    ExtraCheck --> AddExtra
    ExtraCheck --> CheckHybrid
    AddExtra --> CheckHybrid
    CheckHybrid --> EstimateP
    CheckHybrid --> CheckMultiparty
    EstimateP --> AddP
    AddP --> CheckMultiparty
    CheckMultiparty --> AddMulti
    CheckMultiparty --> AdjustAlt
    AddMulti --> AdjustAlt
    AdjustAlt --> AddOne
    AdjustAlt --> AddOneBGV
    AdjustAlt --> FinalBound
    AddOne --> FinalBound
    AddOneBGV --> FinalBound
```

### Base Calculation

The base formula is consistent across schemes:

```
qBound = firstModSize + (numPrimes - 1) * dcrtBits + extraModSize
```

Where:

* `firstModSize`: Size of the first (largest) modulus
* `numPrimes`: Number of RNS primes
* `dcrtBits`: Size of each subsequent modulus
* `extraModSize`: Additional modulus for FLEXIBLEAUTOEXT (typically 60 bits or 0)

### HYBRID Key Switching Adjustment

When using HYBRID key switching, an auxiliary modulus P is used. The qBound must account for this:

```
if (ksTech == HYBRID) {
    auto hybridKSInfo = CryptoParametersRNS::EstimateLogP(numPartQ, firstModSize, dcrtBits,
                                                          extraModSize, numPrimes, auxBits, scalTech, true);
    qBound += std::get<0>(hybridKSInfo);
}
```

Example from CKKS [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L135-L137](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L135-L137)

### Multiparty Noise Flooding Adjustment

For threshold FHE with noise flooding, additional moduli are required:

```
if (multipartyMode == NOISE_FLOODING_MULTIPARTY)
    qBound += cryptoParamsBGVRNS->EstimateMultipartyFloodingLogQ();
```

Example from BGV [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L457-L458](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L457-L458)

### Alternating Moduli Selection Adjustment

CKKS and BGV use alternating selection of primes (calling `NextPrime` and `PreviousPrime` alternately). This can cause the actual modulus to be slightly larger than estimated, so a +1 bit adjustment is added:

```
// CKKS: we add an extra bit to account for the alternating logic
if (qBound != auxBits)
    ++qBound;
```

From [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L131-L132](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L131-L132)

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L453-L472](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L453-L472)

 [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L127-L137](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L127-L137)

 [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L127-L142](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L127-L142)

---

## Final Validation Against Actual Parameters

After generating the moduli chain and creating the crypto parameters, a final validation step checks that the actual ciphertext modulus size meets security requirements for the chosen ring dimension. This catch catches cases where estimation errors might have resulted in parameters that don't meet the security target.

**Validation Flow:**

```mermaid
flowchart TD

Start["CryptoParameters Createdwith Moduli Chain"]
Check["stdLevel != HEStd_NotSet?"]
Skip["Skip validation"]
GetActual["Get actual logQ(P):GetElementParams()->GetModulus().GetMSB()or GetParamsQP()->GetModulus().GetMSB()"]
CallFind["nActual = StdLatticeParm::FindRingDim()(distType, stdLevel, logActualQ)"]
Compare["n < nActual?"]
Error["OPENFHE_THROW:'Ring dimension does not meetsecurity requirements.Report to developers.'"]
Success["Validation Passed"]

    Start --> Check
    Check --> Skip
    Check --> GetActual
    GetActual --> CallFind
    CallFind --> Compare
    Compare --> Error
    Compare --> Success
    Skip --> Success
```

### BGV Implementation

From [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L628-L650](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L628-L650)

:

```
if (stdLevel != HEStd_NotSet) {
    uint32_t logActualQ = 0;
    if (ksTech == HYBRID) {
        logActualQ = cryptoParamsBGVRNS->GetParamsQP()->GetModulus().GetMSB();
    }
    else {
        logActualQ = cryptoParamsBGVRNS->GetElementParams()->GetModulus().GetMSB();
    }

    DistributionType distType = (cryptoParamsBGVRNS->GetSecretKeyDist() == GAUSSIAN) ? HEStd_error : HEStd_ternary;
    uint32_t nActual          = StdLatticeParm::FindRingDim(distType, stdLevel, logActualQ);

    if (n < nActual) {
        std::string errMsg("The ring dimension found using estimated logQ(P) [");
        errMsg += std::to_string(n) + "] does does not meet security requirements. ";
        errMsg += "Report this problem to OpenFHE developers and set the ring dimension manually to ";
        errMsg += std::to_string(nActual) + ".";
        OPENFHE_THROW(errMsg);
    }
}
```

### CKKS Implementation

From [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L195-L206](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L195-L206)

:

```
if (stdLevel != HEStd_NotSet) {
    uint32_t logActualQ = (ksTech == HYBRID) ? cryptoParamsCKKSRNS->GetParamsQP()->GetModulus().GetMSB() :
                                               cryptoParamsCKKSRNS->GetElementParams()->GetModulus().GetMSB();

    uint32_t nActual = StdLatticeParm::FindRingDim(distType, stdLevel, logActualQ);
    if (n < nActual) {
        std::string errMsg("The ring dimension [");
        errMsg += std::to_string(n) + "] does not meet security requirements. ";
        OPENFHE_THROW(errMsg);
    }
}
```

### BFV Implementation

From [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L391-L409](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L391-L409)

:

```
if (stdLevel != HEStd_NotSet) {
    uint32_t logActualQ = 0;
    if (ksTech == HYBRID) {
        logActualQ = cryptoParamsBFVRNS->GetParamsQP()->GetModulus().GetMSB();
    }
    else {
        logActualQ = cryptoParamsBFVRNS->GetElementParams()->GetModulus().GetMSB();
    }

    uint32_t nActual = StdLatticeParm::FindRingDim(distType, stdLevel, logActualQ);
    if (n < nActual) {
        std::string errMsg("The ring dimension found using estimated logQ(P) [");
        errMsg += std::to_string(n) + "] does does not meet security requirements. ";
        errMsg += "Report this problem to OpenFHE developers and set the ring dimension manually to ";
        errMsg += std::to_string(nActual) + ".";
        OPENFHE_THROW(errMsg);
    }
}
```

### Why Final Validation is Necessary

The final validation is critical because:

1. **Estimation Errors**: The `qBound` calculation is an estimate based on various heuristics (alternating prime selection, HYBRID overhead estimation, etc.). The actual modulus size after selecting concrete primes may differ.
2. **Iterative Refinement**: Some schemes (especially BFV and BGV in auto modes) use iterative algorithms to determine parameters. The final selection may differ from the initial estimate.
3. **Multiparty Adjustments**: Multiparty modes with noise flooding add extra moduli that may not be perfectly accounted for in the initial qBound.
4. **Conservative Safety**: This provides a final safety check to ensure that no combination of parameter choices results in insecure parameters.

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L628-L650](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L628-L650)

 [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L195-L206](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L195-L206)

 [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L391-L409](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L391-L409)

---

## Security Level Usage Summary

The following table summarizes where and how security levels are used throughout the parameter generation process:

| Stage | Usage | Key Classes/Functions |
| --- | --- | --- |
| **User Configuration** | User sets `SecurityLevel` in `CCParams` | `CCParamsBGVRNS::SetSecurityLevel()`, etc. |
| **Distribution Selection** | `GAUSSIAN` → `HEStd_error`, otherwise → `HEStd_ternary` | All param generation `computeRingDimension()` |
| **Initial Ring Dimension** | `StdLatticeParm::FindRingDim(distType, stdLevel, qBound)` | BGV/CKKS/BFV parameter generation |
| **User Override Validation** | Check if user-specified n meets security | All param generation after `FindRingDim()` |
| **Final Validation** | Validate actual logQ(P) against security | All param generation after moduli creation |
| **Scheme Switching** | `securityLevelCKKS` for CKKS context | `SchSwchParams::GetSecurityLevelCKKS()` |

### Code Entities for Security Level Checking

Key function calls across schemes:

**BGV:**

* `ParameterGenerationBGVRNS::computeRingDimension()` [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L49-L80](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L49-L80)
* `ParamsGenBGVRNSInternal()` validation [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L628-L650](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L628-L650)

**CKKS:**

* Distribution type selection [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp

125](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L125-L125)
* Ring dimension determination [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L139-L152](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L139-L152)
* Final validation [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L195-L206](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L195-L206)

**BFV:**

* `nRLWE` lambda function [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L123-L144](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L123-L144)
* Iterative security checking [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L183-L245](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L183-L245)
* Final validation [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L391-L409](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L391-L409)

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L49-L80](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L49-L80)

 [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L628-L650](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L628-L650)

 [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L116-L206](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L116-L206)

 [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L122-L409](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L122-L409)

 [src/pke/include/scheme/scheme-swch-params.h L45-L48](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-swch-params.h#L45-L48)