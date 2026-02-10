# Noise Estimation and Growth

> **Relevant source files**
> * [src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h)
> * [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp)
> * [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp)
> * [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp)

## Purpose and Scope

This page documents OpenFHE's noise estimation and growth tracking mechanisms across all RNS-based schemes (BGV, BFV, CKKS). Noise estimation is critical for determining secure and correct cryptographic parameters—insufficient noise budgets lead to decryption errors, while excessive budgets result in unnecessarily large parameters and poor performance.

The page covers:

* Fundamental noise bounds (`Berr`, `Bkey`, expansion factors)
* Noise accumulation through homomorphic operations (addition, multiplication, key switching, modulus switching)
* Scheme-specific noise estimation functions (`computeNoiseEstimates`, `FindLevelsToDrop`)
* The relationship between noise estimates and parameter generation

For information about parameter selection based on noise estimates, see [Parameter Generation](/pfsongzw/openfhe-development/3.2-parameter-generation). For noise flooding security modes, see [Noise Flooding Modes](/pfsongzw/openfhe-development/12.2-noise-flooding-modes). For secret key distributions that affect noise bounds, see [Secret Key Distributions](/pfsongzw/openfhe-development/12.3-secret-key-distributions).

---

## Fundamental Noise Parameters

All noise estimation in OpenFHE builds upon several fundamental bounds that quantify the magnitude of error polynomials at different stages of computation.

### Core Noise Bounds

| Parameter | Symbol | Definition | Typical Value |
| --- | --- | --- | --- |
| **Distribution Parameter** | `sigma` | Standard deviation of Gaussian error | 3.2 (default) |
| **Assurance Measure** | `alpha` | Statistical security parameter | α ≥ 1 (typically 9-36) |
| **Error Bound** | `Berr` | Bound on Gaussian error polynomial | `sigma * sqrt(alpha)` |
| **Key Bound** | `Bkey` | Bound on secret key polynomial | GAUSSIAN: `sqrt(t) * Berr`TERNARY: `t` |
| **Expansion Factor** | `delta(n)` | Growth from Gaussian × random | `2 * sqrt(n)` |
| **Modulus Switching Factor** | `deltaMS(n)` | Growth from modulus switching | `4 * sqrt(n)` |

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L82-L107](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L82-L107)

 [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L76-L112](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L76-L112)

### Threshold Key Bound Adjustment

The key bound `Bkey` is adjusted for threshold/multiparty scenarios where multiple parties contribute to the secret key:

```
// For GAUSSIAN secret key distribution
Bkey = sqrt(thresholdParties) * Berr

// For UNIFORM_TERNARY distribution (ternary coefficients)
Bkey = thresholdParties
```

This accounts for the increased key norm when multiple secret key shares are aggregated. The `thresholdParties` parameter defaults to 1 for single-party scenarios.

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L97-L101](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L97-L101)

 [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L91-L102](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L91-L102)

---

## Noise Estimation Architecture

```mermaid
flowchart TD

subgraph Parameter_Generation ["Parameter Generation"]
end

subgraph OperationSpecific_Noise ["Operation-Specific Noise"]
end

subgraph Fundamental_Bounds_Computation ["Fundamental Bounds Computation"]
end

subgraph Input_Parameters ["Input Parameters"]
end

CP["CryptoParameters"]
sigma["sigma(distribution parameter)"]
alpha["alpha(assurance measure)"]
skDist["secretKeyDist(GAUSSIAN/UNIFORM_TERNARY)"]
threshold["thresholdNumOfParties"]
n["ringDimension"]
Berr["Berr = sigma * sqrt(alpha)"]
BkeyCalc["Secret KeyDistribution?"]
BkeyGauss["Bkey = sqrt(threshold) * Berr"]
BkeyTern["Bkey = threshold"]
delta["delta(n) = 2*sqrt(n)"]
deltaMS["deltaMS(n) = 4*sqrt(n)"]
FreshNoise["freshEncryptionNoiseVnorm = Berr * (1 + 2deltaBkey)"]
KSNoise["Key Switching Noise"]
MSNoise["Modulus Switching Noise"]
PerLevel["noisePerLevel"]
ModuliCalc["computeModuli()"]
Q["Modulus Chain Q"]

    CP --> sigma
    CP --> alpha
    CP --> skDist
    CP --> threshold
    CP --> n
    sigma --> Berr
    skDist --> BkeyCalc
    BkeyCalc --> BkeyGauss
    BkeyCalc --> BkeyTern
    threshold --> BkeyGauss
    threshold --> BkeyTern
    n --> delta
    n --> deltaMS
    Berr --> FreshNoise
    BkeyGauss --> FreshNoise
    BkeyTern --> FreshNoise
    delta --> FreshNoise
    FreshNoise --> KSNoise
    delta --> KSNoise
    deltaMS --> MSNoise
    BkeyGauss --> MSNoise
    BkeyTern --> MSNoise
    KSNoise --> PerLevel
    MSNoise --> PerLevel
    FreshNoise --> PerLevel
    PerLevel --> ModuliCalc
    ModuliCalc --> Q
```

**Noise Estimation Flow**: This diagram shows how fundamental parameters (sigma, alpha, ring dimension) are combined to compute noise bounds, which then determine operation-specific noise estimates used in parameter generation.

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L82-L143](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L82-L143)

 [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L104-L162](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L104-L162)

---

## BGV Noise Estimation

BGV implements comprehensive noise tracking through the `computeNoiseEstimates` function, which returns a `BGVNoiseEstimates` structure containing all relevant noise bounds for a given parameter configuration.

### BGVNoiseEstimates Structure

The `computeNoiseEstimates` function in `ParameterGenerationBGVRNS` computes noise estimates based on:

* Ring dimension
* Number of additions per level (`evalAddCount`)
* Number of key switches per level (`keySwitchCount`)
* Key switching technique (BV or HYBRID)
* Scaling technique (FIXEDAUTO, FLEXIBLEAUTOEXT, etc.)
* Number of auxiliary towers and total primes

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L82-L143](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L82-L143)

### Key Switching Noise in BGV

Key switching noise varies significantly based on the technique used:

**BV Key Switching:**

```
numWindows = (modSizeEstimate / digitSize) + 1
keySwitchingNoise = numWindows * numPrimes * expansionFactor * relinBase * Berr / 2.0
where relinBase = 2^digitSize
```

**HYBRID Key Switching:**

```
keySwitchingNoise = numTowersPerDigit * numDigits * expansionFactor * Berr
                  + auxTowers * (1 + expansionFactorMS * Bkey)
```

With reduced noise optimization (when `WITH_REDUCED_NOISE` is defined), HYBRID noise is divided by 2.

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L109-L127](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L109-L127)

### Modulus Switching Noise

The noise added during modulus switching (rescaling) in BGV:

```
modSwitchingNoise = (1 + expansionFactorMS * Bkey) / 2
                  = (1 + 4*sqrt(n) * Bkey) / 2
```

This represents the rounding error introduced when dropping a modulus from the RNS tower.

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp

130](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L130-L130)

### Per-Level Noise Budget

The total noise budget required per multiplication level depends on the scaling technique:

**FLEXIBLEAUTOEXT:**

```
noisePerLevel = 1 + expansionFactorMS * Bkey
```

**Other Scaling Techniques:**

```
noisePerLevel = (evalAddCount + 1) * freshEncryptionNoise 
              + (keySwitchCount + 1) * keySwitchingNoise
```

This per-level budget is used to determine the size of RNS moduli in the chain.

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L133-L139](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L133-L139)

---

## BFV Noise Estimation and Level Dropping

BFV uses a different approach to noise management, particularly in the `HPSPOVERQLEVELED` multiplication technique, which dynamically drops RNS levels during computation to stay within the noise budget.

### FindLevelsToDrop Function

The `FindLevelsToDrop` function calculates how many RNS levels can be safely dropped before an operation while maintaining correctness:

```mermaid
flowchart TD

Input["Input:multiplicativeDepthcryptoParamsdcrtBitskeySwitch (bool)"]
Extract["Extract Parameters:sigma, alpha, p, nrelinWindow, ksTechencTech, numPartQ"]
ComputeBounds["Compute Noise Bounds:Berr = sigma * sqrt(alpha)Bkey (GAUSSIAN or TERNARY)w = 2^relinWindow"]
DefineFuncs["Define Noise Functions"]
Vnorm["Vnorm(n):Fresh ciphertext noise"]
noiseKS["noiseKS(n, logqPrev, w):Key switching noise"]
C1["C1(n):delta * deltaMS * p * Bkey"]
C2["C2(n, logqPrev):deltadeltaMSBkey^2/2 + noiseKS"]
logqBFV["logqBFV(n, logqPrev):Main correctness constraint"]
Iterate["Iterate until|logq - logqPrev| < log(1.001)"]
EstimateError["loge = logq/log(2) - 2 - log2(p)"]
AddCushion["logExtra = keySwitch ?log2(noiseKS) : log2(deltaMS)"]
CalcLevels["levels = floor((loge - 3*depth - 16 - logExtra) / dcrtBits)"]
Clamp["Clamp levels:0 <= levels < sizeQ"]
Return["Return: levels to drop"]

    Input --> Extract
    Extract --> ComputeBounds
    ComputeBounds --> DefineFuncs
    DefineFuncs --> Vnorm
    DefineFuncs --> noiseKS
    DefineFuncs --> C1
    DefineFuncs --> C2
    Vnorm --> logqBFV
    noiseKS --> logqBFV
    C1 --> logqBFV
    C2 --> logqBFV
    logqBFV --> Iterate
    Iterate --> EstimateError
    EstimateError --> AddCushion
    AddCushion --> CalcLevels
    CalcLevels --> Clamp
    Clamp --> Return
```

**FindLevelsToDrop Algorithm**: This function determines the optimal number of RNS levels to drop before multiplication or key switching to minimize parameter size while maintaining correctness.

**Sources:** [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L96-L196](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L96-L196)

### BFV Noise Functions

The key noise estimation functions used in BFV parameter generation:

**Fresh Encryption Noise (Vnorm):**

```
auto Vnorm = [&](uint32_t n) -> double {
    if (encTech == EXTENDED)
        return (1. + deltaMS(n) * Bkey) / 2.;
    else
        return Berr * (1. + 2. * delta(n) * Bkey);
};
```

The EXTENDED encryption technique reduces fresh noise to modulus switching noise.

**Key Switching Noise:**

```
auto noiseKS = [&](uint32_t n, double logqPrev, double w) -> double {
    if (scalTechnique == HYBRID)
        return k * (numPartQ * delta(n) * Berr + deltaMS(n) * Bkey + 1.0);
    else {
        double numDigitsPerTower = (relinWindow == 0) ? 1 : ((dcrtBits / relinWindow) + 1);
        return delta(n) * numDigitsPerTower * (floor(logqPrev / (log(2) * dcrtBits)) + 1) * w * Berr / 2.0;
    }
};
```

**Multiplication Constraint Functions (C1, C2):**

```
auto C1 = [&](uint32_t n) -> double {
    return delta(n) * deltaMS(n) * p * Bkey;
};

auto C2 = [&](uint32_t n, double logqPrev) -> double {
    return delta(n) * deltaMS(n) * Bkey * Bkey / 2.0 + noiseKS(n, logqPrev, w);
};
```

**Sources:** [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L115-L159](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L115-L159)

### Main BFV Correctness Constraint

The core constraint that relates noise to required modulus size:

```
auto logqBFV = [&](uint32_t n, double logqPrev) -> double {
    if (multiplicativeDepth > 0) {
        return log(4 * p) + (multiplicativeDepth - 1) * log(C1(n)) +
               log(C1(n) * Vnorm(n) + multiplicativeDepth * C2(n, logqPrev));
    }
    return log(p * (4 * (Vnorm(n))));
};
```

This constraint ensures that after all operations (depth multiplications with key switches), the accumulated noise remains below the modulus, allowing correct decryption.

**Sources:** [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L162-L168](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L162-L168)

---

## Noise Growth Through Operations

Different homomorphic operations contribute differently to noise accumulation:

```mermaid
flowchart TD

subgraph Noise_Budget_Depletion ["Noise Budget Depletion"]
end

subgraph After_Rotation ["After Rotation"]
end

subgraph After_Multiplication ["After Multiplication"]
end

subgraph After_Addition ["After Addition"]
end

subgraph Fresh_Ciphertext ["Fresh Ciphertext"]
end

Fresh["Noise = Vnorm= Berr*(1 + 2deltaBkey)"]
Add["Noise ≈ 2*Vnorm(minimal growth)"]
AddChain["Noise = (k+1)*Vnormfor k additions"]
Mult["Noise significantlyincreased"]
MS[""]
KS[""]
Rot[""]
Budget["Remaining budget:Q/noise ratio decreases"]
Error["Decryption error"]
Success["Correct decryption"]

    Fresh --> Add
    Add --> AddChain
    Fresh --> Mult
    Mult --> MS
    MS --> KS
    Fresh --> Rot
    KS --> Budget
    Rot --> Budget
    AddChain --> Budget
    Budget --> Error
    Budget --> Success
```

**Noise Accumulation Through Operations**: This diagram illustrates how different homomorphic operations affect the noise budget, with multiplication and key switching being the primary contributors.

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L106-L142](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L106-L142)

### Operation-Specific Noise Growth

| Operation | Noise Contribution | Notes |
| --- | --- | --- |
| **Fresh Encryption** | `Berr * (1 + 2*delta*Bkey)` | Initial noise |
| **Addition** | Minimal (≈ max of inputs) | Noise grows linearly with number of additions |
| **Multiplication** | `delta * deltaMS * plaintext * Bkey` + rescaling + key switching | Dominant noise source |
| **Key Switching** | BV: `O(numWindows * numPrimes * delta * 2^digitSize * Berr)`HYBRID: `O(numDigits * delta * Berr)` | Depends on technique |
| **Modulus Switching** | `(1 + deltaMS*Bkey) / 2` | Rounding error from dropping tower |
| **Rotation/Automorphism** | Key switching noise | Similar to relinearization |

---

## Noise Flooding in BGV

BGV supports noise flooding for proxy re-encryption (PRE) security through the `InitializeFloodingDgg` function. This adds significant noise to ciphertexts to achieve security against honest-but-curious re-encryption parties.

### Flooding Parameter Calculation

```mermaid
flowchart TD

Input["Input: PREMode, numPrimes,ringDimension, ksTech"]
Mode["PREMode"]
Fixed["noise_param =NoiseFlooding::PRE_SD(fixed constant)"]
Compute["Compute flooding bound"]
Base["Base noise:freshEncryptionNoise= Berr*(1 + 2deltaBkey)"]
Tech["Key SwitchTechnique"]
BV["noise_param = sqrt(12num_queries) 2^(stat_sec/2-1)* (2freshNoise + numPrimes (auxBits/r+1) * delta * (2^r-1) * Berr)"]
Hybrid["noise_param = sqrt(12num_queries) 2^(stat_sec/2)* (2freshNoise + numPrimesdeltaBerr/2+ numPrimes(1+deltaMS*Bkey)/2)"]
Set["SetStd(noise_param)on dggFlooding"]
Store["Store inFloodingDistributionParameter"]

    Input --> Mode
    Mode --> Fixed
    Mode --> Compute
    Compute --> Base
    Base --> Tech
    Tech --> BV
    Tech --> Hybrid
    BV --> Set
    Hybrid --> Set
    Fixed --> Set
    Set --> Store
```

**Noise Flooding Parameter Selection**: Shows how the flooding noise standard deviation is calculated based on security requirements and key switching technique.

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L286-L361](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L286-L361)

### Statistical Security Parameters

The flooding noise is calibrated to achieve statistical security against honest-but-curious adversaries:

```
double stat_sec_half = cryptoParamsBGVRNS->GetStatisticalSecurity() / 2;
double num_queries   = cryptoParamsBGVRNS->GetNumAdversarialQueries();

// Security factor: sqrt(12*num_queries) * 2^(stat_sec_half)
double securityFactor = std::sqrt(12 * num_queries) * std::pow(2, stat_sec_half);

noise_param = securityFactor * (baseNoise + keySwitchNoise);
```

The statistical security parameter (typically 40-80 bits) determines how unlikely it is for an adversary to distinguish re-encrypted ciphertexts from fresh encryptions.

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L309-L350](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L309-L350)

---

## Noise-Based Moduli Selection

The noise estimates directly determine the sizes of RNS moduli in the ciphertext modulus chain Q.

### First Modulus Size (BGV)

The first (largest) modulus in the chain must accommodate the initial noise:

```
double firstModLowerBound = 0;
if (scalTech == FLEXIBLEAUTOEXT)
    firstModLowerBound = 2.0 * plainModulus * noiseEstimates.freshEncryptionNoise - plainModulus;
else
    firstModLowerBound = 2.0 * plainModulus * noiseEstimates.noisePerLevel - plainModulus;

uint32_t firstModSize = std::ceil(std::log2(firstModLowerBound));
```

This ensures sufficient space for the initial plaintext encoding and noise.

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L192-L197](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L192-L197)

### Intermediate Moduli Sizes (BGV)

For subsequent levels, the modulus size depends on the noise budget:

```
double modLowerBound = 0;
if (scalTech == FLEXIBLEAUTOEXT) {
    modLowerBound = 2 * noiseEstimates.noisePerLevel + 2 + std::sqrt(ringDimension) / 2.0 / noiseEstimates.noisePerLevel;
    modLowerBound *= noiseEstimates.expansionFactor * plainModulus * (evalAddCount + 1) / 2.0;
    modLowerBound += (keySwitchCount + 1) * noiseEstimates.keySwitchingNoise / noiseEstimates.noisePerLevel;
    modLowerBound *= 2;
} else {
    double modLowerBoundNumerator = 2 * noiseEstimates.noisePerLevel * noiseEstimates.noisePerLevel +
                                    2 * noiseEstimates.noisePerLevel + std::sqrt(ringDimension) / 2.0;
    modLowerBoundNumerator *= noiseEstimates.expansionFactor * plainModulus / 2. * (evalAddCount + 1);
    modLowerBoundNumerator += (keySwitchCount + 1) * noiseEstimates.keySwitchingNoise;
    double modLowerBoundDenom = noiseEstimates.noisePerLevel - noiseEstimates.modSwitchingNoise;
    modLowerBound = modLowerBoundNumerator / modLowerBoundDenom;
}

uint32_t modSize = std::ceil(std::log2(modLowerBound));
```

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L227-L242](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L227-L242)

---

## Code Entities for Noise Estimation

The following table maps high-level concepts to specific code entities:

| Concept | Class/Function | File Path |
| --- | --- | --- |
| BGV Noise Estimation | `ParameterGenerationBGVRNS::computeNoiseEstimates` | [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L82-L143](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L82-L143) |
| BGV Noise Structure | `BGVNoiseEstimates` | (returned by computeNoiseEstimates) |
| BFV Level Dropping | `FindLevelsToDrop` | [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L96-L196](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L96-L196) |
| BFV Parameter Generation | `ParameterGenerationBFVRNS::ParamsGenBFVRNSInternal` | [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L49-L412](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L49-L412) |
| Noise Flooding Setup | `ParameterGenerationBGVRNS::InitializeFloodingDgg` | [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L286-L361](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L286-L361) |
| Distribution Parameter | `CryptoParameters::GetDistributionParameter()` | Returns sigma |
| Assurance Measure | `CryptoParameters::GetAssuranceMeasure()` | Returns alpha |
| Secret Key Distribution | `CryptoParameters::GetSecretKeyDist()` | Returns GAUSSIAN or UNIFORM_TERNARY |
| Threshold Parties | `CryptoParameters::GetThresholdNumOfParties()` | For multiparty scenarios |

---

## Practical Implications

### Parameter Selection Guidelines

When selecting parameters, noise estimates determine:

1. **Ring Dimension**: Must be large enough that `log(Q) / log(n)` stays within security bounds
2. **Number of RNS Levels**: Each level consumes part of the noise budget
3. **Multiplication Depth**: Limited by total noise budget
4. **Key Switching Technique**: HYBRID reduces noise compared to BV but requires auxiliary modulus P

### Debugging Decryption Failures

If decryption produces incorrect results, the cause is usually insufficient noise budget:

1. Check if `multiplicativeDepth` parameter matches actual computation depth
2. Verify `evalAddCount` and `keySwitchCount` are set appropriately
3. For BFV HPSPOVERQLEVELED, ensure `FindLevelsToDrop` has sufficient cushion (16-bit default)
4. Increase `firstModSize` or add more RNS primes if errors persist
5. Consider switching from BV to HYBRID key switching to reduce noise

**Sources:** [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L184-L187](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L184-L187)

---

## Relationship to Security

Noise estimation is intimately connected to security:

* **Lattice Security**: The ratio `log(Q) / log(n)` must stay within bounds determined by `SecurityLevel` (see [Security Levels and Standards](/pfsongzw/openfhe-development/3.4-security-levels-and-standards))
* **Noise Flooding**: Additional noise masks sensitive information in PRE (see [Noise Flooding Modes](/pfsongzw/openfhe-development/12.2-noise-flooding-modes))
* **Statistical Security**: Flooding parameters use `sqrt(12*num_queries) * 2^(stat_sec/2)` factor

The `StdLatticeParm::FindRingDim` function validates that chosen ring dimension `n` meets security requirements for the computed modulus size `log(Q)`.

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L49-L80](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L49-L80)

 [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L123-L143](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L123-L143)