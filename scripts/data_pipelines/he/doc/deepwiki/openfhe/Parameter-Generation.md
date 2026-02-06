# Parameter Generation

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

## Purpose and Scope

This document explains the **parameter generation subsystem** in OpenFHE, which automatically computes cryptographic parameters that satisfy security requirements and correctness constraints. Parameter generation occurs after parameter configuration ([3.1](/pfsongzw/openfhe-development/3.1-parameter-configuration)) and produces the fundamental values needed for homomorphic encryption: ring dimension, noise bounds, and the RNS modulus chain.

The generation process takes user-specified requirements (security level, multiplicative depth, scaling technique) and outputs concrete parameters (ring dimension `n`, prime moduli `Q = q₀ × q₁ × ... × qₙ`) that guarantee both security and computational correctness. For information about the resulting RNS structure, see [RNS Representation and ILDCRTParams](/pfsongzw/openfhe-development/3.3-rns-representation-and-ildcrtparams). For security level definitions, see [Security Levels and Standards](/pfsongzw/openfhe-development/3.4-security-levels-and-standards).

---

## Parameter Generation Flow

The parameter generation process follows a three-stage pipeline: ring dimension computation, noise estimation, and moduli generation. Each scheme (BGV, CKKS, BFV) implements this pipeline with scheme-specific constraints.

**Diagram: Parameter Generation Pipeline**

```mermaid
flowchart TD

Input["User ParametersmultiplicativeDepthsecurityLevelscalingTechnique"]
Estimate["Estimate logQ BoundBased on depth and operations"]
RingDim["computeRingDimension()StdLatticeParm::FindRingDim()"]
Security["SecurityCompliant?"]
Increase["Increase nDouble ring dimension"]
Noise["computeNoiseEstimates()Berr, Bkey, expansion factors"]
Moduli["computeModuli()Generate prime chain Q"]
Validate["Validate actual logQ(P)against security requirements"]
Valid["Valid?"]
Error["OPENFHE_THROW()"]
Output["ILDCRTParamsRing dimension nModuli QRoots of unity"]

    Input --> Estimate
    Estimate --> RingDim
    RingDim --> Security
    Security --> Increase
    Increase --> RingDim
    Security --> Noise
    Noise --> Moduli
    Moduli --> Validate
    Validate --> Valid
    Valid --> Error
    Valid --> Output
```

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L363-L653](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L363-L653)
* [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L58-L209](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L58-L209)
* [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L49-L412](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L49-L412)

---

## Ring Dimension Computation

The `computeRingDimension()` function determines the ring dimension `n` (where cyclotomic order = `2n`) based on security requirements. It uses the `StdLatticeParm` lookup tables to ensure compliance with the Homomorphic Encryption Standard.

**Diagram: Ring Dimension Selection Process**

```mermaid
flowchart TD

Start["computeRingDimension()cryptoParams, qBound, cyclOrder"]
GetDist["Determine DistributionTypeGAUSSIAN → HEStd_errorUNIFORM_TERNARY → HEStd_ternary"]
GetLevel["Get SecurityLevelHEStd_128_classicHEStd_192_classicHEStd_256_classicHEStd_*_quantum"]
CalcN["Initial n = cyclOrder / 2"]
CheckLevel["SecurityLevel== HEStd_NotSet?"]
CheckManual["Manual nspecified?"]
Error1["OPENFHE_THROW:Specify ring dimensionor security level"]
Return["Return n"]
Lookup["StdLatticeParm::FindRingDim()distType, stdLevel, qBound"]
GetStdN["he_std_n = recommendedring dimension"]
CompareN["n specified?"]
UseStd["n = he_std_n"]
Validate["n >= he_std_n?"]
Error2["OPENFHE_THROW:Ring dimension too small"]

    Start --> GetDist
    GetDist --> GetLevel
    GetLevel --> CalcN
    CalcN --> CheckLevel
    CheckLevel --> CheckManual
    CheckManual --> Error1
    CheckManual --> Return
    CheckLevel --> Lookup
    Lookup --> GetStdN
    GetStdN --> CompareN
    CompareN --> UseStd
    CompareN --> Validate
    Validate --> Error2
    Validate --> Return
    UseStd --> Return
```

**Key Code Entities:**

| Function/Class | Location | Purpose |
| --- | --- | --- |
| `ParameterGenerationBGVRNS::computeRingDimension()` | [bgvrns-parametergeneration.cpp L49-L80](https://github.com/pfsongzw/openfhe-development/blob/d8676598/bgvrns-parametergeneration.cpp#L49-L80) | BGV ring dimension computation |
| `StdLatticeParm::FindRingDim()` | [stdlatticeparms.h L129-L144](https://github.com/pfsongzw/openfhe-development/blob/d8676598/stdlatticeparms.h#L129-L144) | Security standard lookup |
| `StdLatticeParm::byLogQ` | [stdlatticeparms.h <br> 100](https://github.com/pfsongzw/openfhe-development/blob/d8676598/stdlatticeparms.h#L100-L100) | Static lookup table by log(Q) |
| `DistributionType` | [stdlatticeparms.h L62-L66](https://github.com/pfsongzw/openfhe-development/blob/d8676598/stdlatticeparms.h#L62-L66) | Secret key distribution enum |

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L49-L80](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L49-L80)
* [src/core/include/lattice/stdlatticeparms.h L129-L144](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h#L129-L144)
* [src/core/lib/lattice/stdlatticeparms.cpp L116-L144](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp#L116-L144)

---

## Noise Estimation

Noise estimation computes bounds on error growth during homomorphic operations. The `computeNoiseEstimates()` function calculates critical noise parameters used to determine minimum modulus sizes.

### Noise Parameters

**Table: Noise Estimation Components**

| Parameter | Symbol | Formula | Purpose |
| --- | --- | --- | --- |
| Error bound | `Berr` | `σ × √α` | Bound on Gaussian error polynomial |
| Key bound | `Bkey` | `√thresholdParties × Berr` (GAUSSIAN)`thresholdParties` (ternary) | Bound on secret key coefficients |
| Expansion factor | `δ` | `2√n` | Multiplication expansion factor |
| Modulus switching expansion | `δ_MS` | `4√n` | Modulus switching expansion |
| Fresh encryption noise | `Vnorm` | `Berr(1 + 2δBkey)` | Initial ciphertext noise |
| Key switching noise | `V_KS` | Depends on technique (BV/HYBRID) | Noise from relinearization/rotation |
| Modulus switching noise | `V_MS` | `(1 + δ_MS × Bkey) / 2` | Noise from level reduction |
| Noise per level | `V_c` | Operation-dependent | Total noise after operations |

**Diagram: BGV Noise Estimation Flow**

```mermaid
flowchart TD

Start["computeNoiseEstimates()cryptoParams, ringDimension,evalAddCount, keySwitchCount"]
GetParams["Extract parameters:σ (distributionParameter)α (assuranceMeasure)digitSizekeySwitchTechnique"]
CalcBerr["Berr = σ × √αGaussian error bound"]
CalcBkey["Bkey calculation:GAUSSIAN: √thresholdParties × BerrUNIFORM_TERNARY: thresholdParties"]
CalcExp["Expansion factors:δ = 2√nδ_MS = 4√n"]
CalcVnorm["Vnorm = Berr(1 + 2δBkey)Fresh encryption noise"]
CheckKS["Key SwitchTechnique?"]
CalcBV["numWindows = ⌈modSize/digitSize⌉ + 1V_KS = numWindows × numPrimes × δ × relinBase × Berr/2"]
CalcHybrid["V_KS = numTowersPerDigit × numDigits × δ × Berr     + auxTowers × (1 + δ_MS × Bkey)"]
CalcVMS["V_MS = (1 + δ_MS × Bkey) / 2"]
CheckScale["ScalingTechnique?"]
FlexAuto["V_c = 1 + δ_MS × Bkey"]
Standard["V_c = (evalAddCount + 1) × Vnorm   + (keySwitchCount + 1) × V_KS"]
Return["Return BGVNoiseEstimatesBerr, Bkey, δ,Vnorm, V_KS, V_MS, V_c"]

    Start --> GetParams
    GetParams --> CalcBerr
    CalcBerr --> CalcBkey
    CalcBkey --> CalcExp
    CalcExp --> CalcVnorm
    CalcVnorm --> CheckKS
    CheckKS --> CalcBV
    CheckKS --> CalcHybrid
    CalcBV --> CalcVMS
    CalcHybrid --> CalcVMS
    CalcVMS --> CheckScale
    CheckScale --> FlexAuto
    CheckScale --> Standard
    FlexAuto --> Return
    Standard --> Return
```

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L82-L143](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L82-L143)
* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L96-L196](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L96-L196)

---

## Moduli Chain Generation

The `computeModuli()` function generates the RNS prime modulus chain `Q = q₀ × q₁ × ... × qₙ`. Each prime must satisfy:

1. Bit size constraints (typically 30-60 bits per prime)
2. Congruence requirements: `qᵢ ≡ 1 (mod 2n)` for NTT compatibility
3. Uniqueness: no duplicate primes
4. Noise bounds: sufficient total modulus for correctness

### Prime Generation Process

**Diagram: Moduli Chain Generation**

```mermaid
flowchart TD

Start["computeModuli()cryptoParams, ringDimension,evalAddCount, keySwitchCount,auxTowers, numPrimes"]
GetNoise["Call computeNoiseEstimates()Get Vnorm, V_KS, V_c"]
GetCyclic["getCyclicOrder()cyclOrder = 2nHandle FIXEDAUTO plaintext constraint"]
CheckScaling["ScalingTechnique?"]
CalcFirst1["firstModLowerBound =2 × ptm × Vnorm - ptm"]
CalcFirst2["firstModLowerBound =2 × ptm × V_c - ptm"]
FirstSize["firstModSize = ⌈log₂(bound)⌉Check < MAX_SIZE (60 bits)"]
GenFirst["moduliQ[0] = FirstPrime(firstModSize, cyclOrder)"]
CheckFlex["FLEXIBLEAUTOEXT?"]
GenExtra["Compute extraModSizemoduliQ[numPrimes] = FirstPrime(extraModSize, cyclOrder)Avoid duplicates with q₀, ptm"]
CheckNum["numPrimes > 1?"]
Done["Return moduli vectorand total bit size"]
CalcBound["Calculate modLowerBoundbased on noise constraints"]
ModSize["modSize = ⌈log₂(modLowerBound)⌉"]
GenMod1["moduliQ[1] = FirstPrime(modSize, cyclOrder)"]
Loop["For i = 2 to numPrimes-1:moduliQ[i] = NextPrime(moduliQ[i-1], cyclOrder)"]
Avoid["Avoid duplicates:Skip if moduliQ[i] == q₀Skip if moduliQ[i] == ptmSkip if moduliQ[i] == extraMod"]
Composite["Compute composite = ∏moduliQ[i]Return (moduliQ, composite.MSB)"]

    Start --> GetNoise
    GetNoise --> GetCyclic
    GetCyclic --> CheckScaling
    CheckScaling --> CalcFirst1
    CheckScaling --> CalcFirst2
    CalcFirst1 --> FirstSize
    CalcFirst2 --> FirstSize
    FirstSize --> GenFirst
    GenFirst --> CheckFlex
    CheckFlex --> GenExtra
    CheckFlex --> CheckNum
    GenExtra --> CheckNum
    CheckNum --> Done
    CheckNum --> CalcBound
    CalcBound --> ModSize
    ModSize --> GenMod1
    GenMod1 --> Loop
    Loop --> Avoid
    Avoid --> Composite
    Composite --> Done
```

**Prime Utility Functions:**

| Function | Location | Purpose |
| --- | --- | --- |
| `FirstPrime<NativeInteger>(bitSize, m)` | Math utilities | Find first prime ≥ 2^bitSize with p ≡ 1 (mod m) |
| `LastPrime<NativeInteger>(bitSize, m)` | Math utilities | Find largest prime < 2^bitSize with p ≡ 1 (mod m) |
| `NextPrime<NativeInteger>(p, m)` | Math utilities | Find next prime > p with p ≡ 1 (mod m) |
| `PreviousPrime<NativeInteger>(p, m)` | Math utilities | Find previous prime < p with p ≡ 1 (mod m) |
| `RootOfUnity<NativeInteger>(m, q)` | Math utilities | Compute m-th root of unity modulo q |

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L172-L284](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L172-L284)
* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L145-L170](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L145-L170)

---

## Scheme-Specific Parameter Generation

### BGV Parameter Generation

BGV implements `ParamsGenBGVRNSInternal()` which orchestrates the complete parameter generation process. It supports multiple scaling techniques (FIXEDMANUAL, FIXEDAUTO, FLEXIBLEAUTO, FLEXIBLEAUTOEXT) and proxy re-encryption modes.

**Key BGV-Specific Features:**

| Feature | Implementation | Location |
| --- | --- | --- |
| NOISE_FLOODING_HRA | Specialized moduli sizing for HRA-secure PRE | [bgvrns-parametergeneration.cpp L389-L446](https://github.com/pfsongzw/openfhe-development/blob/d8676598/bgvrns-parametergeneration.cpp#L389-L446) |
| InitializeFloodingDgg | Compute flooding distribution parameter | [bgvrns-parametergeneration.cpp L286-L361](https://github.com/pfsongzw/openfhe-development/blob/d8676598/bgvrns-parametergeneration.cpp#L286-L361) |
| FIXEDAUTO cyclic order | LCM of cyclOrder and plaintext modulus | [bgvrns-parametergeneration.cpp L145-L170](https://github.com/pfsongzw/openfhe-development/blob/d8676598/bgvrns-parametergeneration.cpp#L145-L170) |
| Multiparty flooding | Additional moduli for threshold FHE | [bgvrns-parametergeneration.cpp L547-L567](https://github.com/pfsongzw/openfhe-development/blob/d8676598/bgvrns-parametergeneration.cpp#L547-L567) |
| Batch size computation | GCD-based batch size if not specified | [bgvrns-parametergeneration.cpp L581-L625](https://github.com/pfsongzw/openfhe-development/blob/d8676598/bgvrns-parametergeneration.cpp#L581-L625) |

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L363-L653](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L363-L653)

### CKKS Parameter Generation

CKKS has two distinct moduli generation paths: `SinglePrimeModuliGen()` for standard scaling and `CompositePrimeModuliGen()` for composite scaling techniques.

**Diagram: CKKS Moduli Generation Strategies**

```mermaid
flowchart TD

Start["ParamsGenCKKSRNSInternal()"]
CheckScale["ScalingTechnique?"]
Composite["CompositePrimeModuliGen()Each level uses compositeDegree primes"]
Single["SinglePrimeModuliGen()One prime per level"]
CompLogic["For each level:1. Compute target scaling factor2. Sample compositeDegree primes3. Ensure product ≈ target SF"]
SingleLogic["Generate primes:1. Start with FirstPrime(dcrtBits)2. Alternate PreviousPrime/NextPrime3. Special logic for FLEXIBLEAUTO"]
CompDetails["Use sqrt of scaling factorSample around sfIntAdjust with Next/PreviousPrimeFit within registerWordSize"]
FlexDetails["FLEXIBLEAUTO:Maintain SF close to originalSF_i = SF_{i-1}² / q_{i+1}Avoid duplicates"]
FirstMod["First modulus:dcrtBits == firstModSize?  NextPrime(maxPrime)Else:  LastPrime(firstModSize)"]
ExtraMod["FLEXIBLEAUTOEXT?"]
AddExtra["Add extra modulusfor extended precisionmoduliQ[numPrimes]"]
Done["Return moduliQ, rootsQ"]

    Start --> CheckScale
    CheckScale --> Composite
    CheckScale --> Single
    Composite --> CompLogic
    Single --> SingleLogic
    CompLogic --> CompDetails
    SingleLogic --> FlexDetails
    CompDetails --> FirstMod
    FlexDetails --> FirstMod
    FirstMod --> ExtraMod
    ExtraMod --> AddExtra
    ExtraMod --> Done
    AddExtra --> Done
```

**CKKS-Specific Implementation Details:**

```
CompositePrimeModuliGen workflow (lines 211-414):
1. Generate last compositeDegree primes (highest precision level)
2. For each subsequent level (iterating backwards):
   - Compute scaling factor = (previous SF)^2 / (product of current level)
   - Take compositeDegree-th root to get target per-prime size
   - Sample primes around this target
   - Adjust to maintain product close to scaling factor
3. Generate first compositeDegree primes (lowest precision level)

SinglePrimeModuliGen workflow (lines 416-532):
1. Generate last prime: FirstPrime(dcrtBits, cyclOrder)
2. For intermediate primes:
   - FLEXIBLEAUTO: maintain SF by computing SF^2/q_{i+1}, sample near this
   - Other techniques: alternate PreviousPrime/NextPrime for balance
3. Generate first prime: LastPrime(firstModSize) or NextPrime(maxPrime)
4. If FLEXIBLEAUTOEXT: add extra modulus for extended precision
```

**Sources:**

* [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L58-L209](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L58-L209)
* [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L211-L414](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L211-L414)
* [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L416-L532](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L416-L532)

### BFV Parameter Generation

BFV uses a different approach based on iterative correctness constraints. Instead of computing noise bounds first, BFV derives `log(Q)` from correctness inequalities, then computes the ring dimension.

**BFV Correctness Constraints:**

```
Case 1: Only encryption + additions (mult depth = 0, key switches = 0):
  log(Q) = log₂(p × (4((evalAddCount+1) × Vnorm + evalAddCount) + p))

Case 2: Only automorphisms (mult depth = 0, key switches > 0, additions = 0):
  log(Q) = log₂(p × (4(Vnorm + keySwitchCount × V_KS) + p))
  Iterative: solve until |log(Q) - log(Q_prev)| < log₂(1.001)

Case 3: Only multiplications (mult depth > 0, additions = 0, key switches = 0):
  C1(n) = δ × δ_MS × p × Bkey
  C2(n, logQ) = δ × δ_MS × Bkey² / 2 + V_KS(n, logQ)
  log(Q) = log₂(4p) + (d-1)log₂(C1) + log₂(C1 × Vnorm + d × C2)
  where d = multiplicativeDepth
```

**Diagram: BFV Parameter Generation Loop**

```

```

**Sources:**

* [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L49-L412](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L49-L412)
* [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L174-L306](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L174-L306)

---

## Security Compliance Validation

All parameter generation functions perform final validation to ensure the actual `log(Q×P)` meets security requirements. This catches cases where estimated bounds were too optimistic.

**Validation Process:**

```mermaid
flowchart TD

GenComplete["Parameter generation completeILDCRTParams created"]
GetActual["Compute actual logQ:HYBRID: logQP = paramsQP.GetModulus().MSB()BV: logQ = elementParams.GetModulus().MSB()"]
Lookup["StdLatticeParm::FindRingDim(  distType,  securityLevel,  logActual)"]
GetRequired["nActual = requiredring dimension"]
Compare["n >= nActual?"]
Throw["OPENFHE_THROW:'Ring dimension found usingestimated logQ(P) does not meetsecurity requirements.Report to OpenFHE developers.'"]
Success["Validation passedParameters are secure"]

    GenComplete --> GetActual
    GetActual --> Lookup
    Lookup --> GetRequired
    GetRequired --> Compare
    Compare --> Throw
    Compare --> Success
```

**Validation Code Locations:**

| Scheme | Validation Code | Line Reference |
| --- | --- | --- |
| BGV | Check `n < nActual` | [bgvrns-parametergeneration.cpp L629-L650](https://github.com/pfsongzw/openfhe-development/blob/d8676598/bgvrns-parametergeneration.cpp#L629-L650) |
| CKKS | Check `n < nActual` | [ckksrns-parametergeneration.cpp L196-L206](https://github.com/pfsongzw/openfhe-development/blob/d8676598/ckksrns-parametergeneration.cpp#L196-L206) |
| BFV | Check `n < nActual` | [bfvrns-parametergeneration.cpp L390-L409](https://github.com/pfsongzw/openfhe-development/blob/d8676598/bfvrns-parametergeneration.cpp#L390-L409) |

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L629-L650](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L629-L650)
* [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L196-L206](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L196-L206)
* [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L390-L409](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L390-L409)

---

## Parameter Generation Result

The final output of parameter generation is an `ILDCRTParams<BigInteger>` object containing:

**Table: ILDCRTParams Components**

| Component | Type | Description |
| --- | --- | --- |
| Cyclotomic order | `uint32_t` | `m = 2n` where `n` is ring dimension |
| Moduli | `std::vector<NativeInteger>` | RNS prime chain `[q₀, q₁, ..., qₖ]` |
| Roots of unity | `std::vector<NativeInteger>` | `ω` such that `ωᵐ ≡ 1 (mod qᵢ)` for each `qᵢ` |

This object is then used to:

1. Set `cryptoParams->SetElementParams(paramsDCRT)`
2. Precompute CRT tables via `PrecomputeCRTTables()`
3. Initialize NTT transform via `ChineseRemainderTransformFTT::PreCompute()`

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L568-L572](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L568-L572)
* [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp L181-L183](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp#L181-L183)
* [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L364-L368](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L364-L368)