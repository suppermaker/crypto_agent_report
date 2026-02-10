# BFV Operations and Multiplication Techniques

> **Relevant source files**
> * [src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h)
> * [src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h)
> * [src/pke/include/schemerns/rns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-leveledshe.h)
> * [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp)
> * [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp)
> * [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp)
> * [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp)
> * [src/pke/lib/schemerns/rns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp)

## Purpose and Scope

This document covers the **BFV (Brakerski-Fan-Vercauteren)** scheme implementation in OpenFHE, focusing on homomorphic operations and the four multiplication techniques available. BFV enables exact integer arithmetic on encrypted data with a plaintext modulus `t`. The scheme uses RNS (Residue Number System) representation for efficient operations.

For BFV parameter generation and noise estimation, see [Parameter System](/pfsongzw/openfhe-development/3-parameter-system). For key switching techniques (BV vs HYBRID), see [Key Switching Techniques](/pfsongzw/openfhe-development/10-key-switching-techniques). For general leveled operations across all schemes, see [Leveled Homomorphic Operations](/pfsongzw/openfhe-development/8-leveled-homomorphic-operations).

**Key Topics Covered:**

* Four multiplication techniques: HPS, BEHZ, HPSPOVERQ, HPSPOVERQLEVELED
* Dynamic level dropping with `FindLevelsToDrop` function
* Addition/subtraction with plaintext modulus handling
* Fast rotation and automorphism operations
* Basis extension and CRT operations

---

## BFV Scheme Architecture

```mermaid
flowchart TD

subgraph Supporting_Functions ["Supporting Functions"]
end

subgraph Multiplication_Techniques ["Multiplication Techniques"]
end

subgraph Core_Operations ["Core Operations"]
end

subgraph BFV_Scheme_Components ["BFV Scheme Components"]
end

LeveledSHEBFVRNS["LeveledSHEBFVRNSMain Operations Class"]
CryptoParamsBFV["CryptoParametersBFVRNSParameters & Precomputations"]
ParamGenBFV["ParameterGenerationBFVRNSParameter Generation"]
EvalAdd["EvalAddInPlacePlaintext Addition"]
EvalSub["EvalSubInPlacePlaintext Subtraction"]
EvalMult["EvalMultCiphertext Multiplication"]
EvalSquare["EvalSquareCiphertext Squaring"]
HPS["HPSHybrid Prime SamplingExpandCRTBasis to Rl"]
BEHZ["BEHZFastBaseConvqToBskMontgomery"]
HPSPOVERQ["HPSPOVERQExpand Q to PQFastExpandCRTBasisPloverQ"]
HPSPOVERQLEVELED["HPSPOVERQLEVELEDDynamic Level DroppingFindLevelsToDrop"]
FindLevels["FindLevelsToDropNoise-based level calculation"]
TimesQovert["TimesQovertScale by Q/t"]
AutoIndex["FindAutomorphismIndexRotation index computation"]

    LeveledSHEBFVRNS --> CryptoParamsBFV
    LeveledSHEBFVRNS --> EvalAdd
    LeveledSHEBFVRNS --> EvalSub
    LeveledSHEBFVRNS --> EvalMult
    LeveledSHEBFVRNS --> EvalSquare
    EvalMult --> HPS
    EvalMult --> BEHZ
    EvalMult --> HPSPOVERQ
    EvalMult --> HPSPOVERQLEVELED
    HPSPOVERQLEVELED --> FindLevels
    EvalAdd --> TimesQovert
    EvalSub --> TimesQovert
    ParamGenBFV --> CryptoParamsBFV
```

**Sources:**

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L1-L50](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L1-L50)
* [src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h L1-L172](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h#L1-L172)
* [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L1-L50](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L1-L50)

---

## Plaintext Addition and Subtraction Operations

BFV requires special handling when adding or subtracting plaintexts from ciphertexts. The plaintext must be scaled by `Q/t` to match the ciphertext's modulus space.

### Addition Implementation

```mermaid
flowchart TD

Start["EvalAddInPlace(ciphertext, plaintext)"]
GetPt["pt = plaintext.GetElement<DCRTPoly>()"]
SetCoeff["pt.SetFormat(COEFFICIENT)"]
GetSizes["sizeQ = Q moduli countsizeP = plaintext moduli countlevel = sizeQ - sizeP"]
GetParams["NegQModt = cryptoParams.GetNegQModt(level)tInvModq = cryptoParams.GettInvModq()t = plaintext modulus"]
Scale["pt.TimesQovert()Scale by Q/t"]
SetEval["pt.SetFormat(EVALUATION)"]
Add["ciphertext[0] += pt"]

    Start --> GetPt
    GetPt --> SetCoeff
    SetCoeff --> GetSizes
    GetSizes --> GetParams
    GetParams --> Scale
    Scale --> SetEval
    SetEval --> Add
```

**Key Function: `TimesQovert`**

The `TimesQovert` function scales a plaintext polynomial by `Q/t`, where:

* `Q` is the ciphertext modulus
* `t` is the plaintext modulus
* Scaling ensures the plaintext operates in the same modulus space as the ciphertext

**Parameters Used:**

* **`NegQModt`**: Precomputed `-Q mod t` values for each level
* **`NegQModtPrecon`**: Precomputed values for Barrett reduction
* **`tInvModq`**: Precomputed `t^-1 mod qi` for each RNS limb
* **`t`**: The plaintext modulus

**Sources:**

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L54-L73](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L54-L73)
* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L75-L94](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L75-L94)

---

## Multiplication Techniques

BFV provides four multiplication techniques, each with different performance and noise characteristics. The technique is specified via `MultiplicationTechnique` enum in crypto parameters.

### Technique Comparison Table

| Technique | Method | Auxiliary Basis | Level Dropping | Use Case |
| --- | --- | --- | --- | --- |
| **HPS** | Expand to auxiliary basis Rl | Rl (separate) | No | General multiplication |
| **BEHZ** | Montgomery conversion to Bsk | Bsk ∪ {mtilde} | No | Fast multiplication |
| **HPSPOVERQ** | Expand Q to PQ | P (shared with Q) | No | Memory efficient |
| **HPSPOVERQLEVELED** | Adaptive level drop | P (shared with Q) | Yes (dynamic) | Deep circuits |

**Sources:**

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L198-L439](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L198-L439)

---

### HPS (Hybrid Prime Sampling)

**Overview:** HPS expands ciphertexts from basis Q to auxiliary basis Rl, performs multiplication in the extended basis, scales by `t/Q`, and switches back to basis Q.

```mermaid
flowchart TD

Input["Input: ct1, ct2 in basis Q"]
Expand1["Expand ct1 to Q ∪ RlExpandCRTBasis()"]
Expand2["Expand ct2 to Q ∪ RlExpandCRTBasis()"]
Mult["Multiply in Q ∪ RlcvMult[i+j] = cv1[i] * cv2[j]"]
ToCoeff["SetFormat(COEFFICIENT)"]
Scale["ScaleAndRound(ParamsRl, ...)Scale by t/QResult in basis Rl"]
Switch["SwitchCRTBasis()Convert Rl → Q"]
Output["Output: result in basis Q"]

    Input --> Expand1
    Input --> Expand2
    Expand1 --> Mult
    Expand2 --> Mult
    Mult --> ToCoeff
    ToCoeff --> Scale
    Scale --> Switch
    Switch --> Output
```

**Key Functions:**

* **`ExpandCRTBasis`**: Extends polynomial from Q to Q ∪ Rl using CRT operations
* **`ScaleAndRound`**: Scales by `t/Q` and rounds, producing result in Rl
* **`SwitchCRTBasis`**: Converts from Rl back to Q using basis conversion

**Precomputed Parameters (from `CryptoParametersBFVRNS`):**

* `ParamsQlRl`: Combined Q ∪ Rl parameters
* `ParamsRl`: Auxiliary basis Rl parameters
* `QlHatInvModq`, `QlHatInvModqPrecon`: CRT basis extension values
* `tRSHatInvModsDivsModr`: Scaling factors for `t/Q` operation
* `RlHatInvModr`, `RlHatModq`: Basis switching values

**Sources:**

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L222-L383](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L222-L383)

---

### BEHZ Technique

**Overview:** BEHZ uses Montgomery conversion to an auxiliary basis Bsk ∪ {mtilde}, performs multiplication, scales by `t/Q`, and converts back to Q using fast base conversion.

```mermaid
flowchart TD

Input["Input: ct1, ct2 in basis Q"]
Conv1["FastBaseConvqToBskMontgomery(ct1)Q → Bsk ∪ {mtilde}"]
Conv2["FastBaseConvqToBskMontgomery(ct2)Q → Bsk ∪ {mtilde}"]
SetEval["SetFormat(EVALUATION)"]
Mult["Multiply in Bsk ∪ {mtilde}cvMult[i+j] = cv1[i] * cv2[j]"]
ToCoeff["SetFormat(COEFFICIENT)"]
Floor["FastRNSFloorq()Scale by t/QResult in Bsk"]
Switch["FastBaseConvSK()Bsk → Q"]
Output["Output: result in basis Q"]

    Input --> Conv1
    Input --> Conv2
    Conv1 --> SetEval
    Conv2 --> SetEval
    SetEval --> Mult
    Mult --> ToCoeff
    ToCoeff --> Floor
    Floor --> Switch
    Switch --> Output
```

**Key Functions:**

* **`FastBaseConvqToBskMontgomery`**: Fast Montgomery conversion from Q to Bsk ∪ {mtilde}
* **`FastRNSFloorq`**: Computes `⌊ct * t / Q⌋` in basis Bsk
* **`FastBaseConvSK`**: Fast basis conversion from Bsk back to Q

**Precomputed Parameters:**

* `ParamsQBsk`: Combined Q ∪ Bsk parameters
* `ModuliQ`, `ModuliBsk`: Individual moduli for Q and Bsk
* `mtildeQHatInvModq`: CRT values for conversion to Bsk
* `tQHatInvModq`, `tQInvModbsk`: Scaling parameters for `t/Q`
* `BHatInvModb`, `BHatModq`: Basis conversion parameters

**Sources:**

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L303-L433](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L303-L433)

---

### HPSPOVERQ Technique

**Overview:** HPSPOVERQ expands from basis Q to P×Q, where P and Q share moduli (unlike HPS where Rl is separate). One ciphertext stays in Q while expanding to PQ, the other switches from Q to P then to PQ.

```mermaid
flowchart TD

Input["Input: ct1, ct2 in basis Q(or Ql if compressed)"]
Expand1["ct1: ExpandCRTBasis()Q(l) → P(l) × Q(l)"]
GetParams["Create basisPQCRTBasisExtensionPrecomputations"]
Conv2["ct2.SetFormat(COEFFICIENT)FastExpandCRTBasisPloverQ(basisPQ)Q(l) → P(l) → P(l) × Q(l)"]
SetEval["ct2.SetFormat(EVALUATION)"]
Mult["Multiply in P(l) × Q(l)cvMult[i+j] = cv1[i] * cv2[j]"]
ToCoeff["SetFormat(COEFFICIENT)"]
Scale["ScaleAndRound(ParamsQl, ...)Scale by t/P(l)Result in Q(l)"]
Output["Output: result in basis Q(l)"]

    Input --> Expand1
    Input --> GetParams
    GetParams --> Conv2
    Conv2 --> SetEval
    Expand1 --> Mult
    SetEval --> Mult
    Mult --> ToCoeff
    ToCoeff --> Scale
    Scale --> Output
```

**Key Difference from HPS:**

* **P and Q share moduli**: More memory efficient than HPS
* **Asymmetric expansion**: ct1 expands Q→PQ, ct2 switches Q→P→PQ
* **`FastExpandCRTBasisPloverQ`**: Specialized fast expansion when P and Q are related

**Precomputed Parameters:**

* `ParamsQlRl(sizeQ-1)`: Parameters for Ql ∪ Pl at given level
* `mNegRlQlHatInvModq`: Precomputed values for basis extension
* `tQlSlHatInvModsDivsModq`: Scaling factors for `t/P`

**Sources:**

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L237-L396](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L237-L396)

---

### HPSPOVERQLEVELED Technique

**Overview:** The most sophisticated technique, dynamically drops levels based on noise estimates before multiplication to improve efficiency for deep circuits.

```mermaid
flowchart TD

Input["Input: ct1, ct2 in basis Qwith noise degrees c1depth, c2depth"]
GetDepth["levels = max(c1depth, c2depth) - 1dcrtBits = modulus bit size"]
FindLevels["FindLevelsToDrop(levels, params, dcrtBits)→ levelsDropped"]
CalcL["l = sizeQ - 1 - levelsDropped"]
DropCt1["ct1.SetFormat(COEFFICIENT)if l < sizeQ-1:  ScaleAndRound to Ql"]
ExpandCt1["ct1: ExpandCRTBasis()Ql → Pl × Ql"]
GetBasis["Create basisPQ for level l"]
DropCt2["ct2: FastExpandCRTBasisPloverQQ → Pl → Pl × Ql"]
Mult["Multiply in Pl × Ql"]
Scale["ScaleAndRound by t/PlResult in Ql"]
ExpandBack["if l < sizeQ-1:  ExpandCRTBasisQlHat to Q"]
Output["Output: result in Q"]

    Input --> GetDepth
    GetDepth --> FindLevels
    FindLevels --> CalcL
    CalcL --> DropCt1
    DropCt1 --> ExpandCt1
    ExpandCt1 --> GetBasis
    GetBasis --> DropCt2
    ExpandCt1 --> Mult
    DropCt2 --> Mult
    Mult --> Scale
    Scale --> ExpandBack
    ExpandBack --> Output
```

**Key Features:**

1. **Dynamic Level Dropping**: Calls `FindLevelsToDrop` to determine optimal level reduction
2. **Level-Dependent Operations**: Uses different parameters for each level `l`
3. **Optional Expansion Back**: If levels were dropped, expands back to full Q after multiplication

**Sources:**

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L263-L411](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L263-L411)

---

## FindLevelsToDrop Function

The `FindLevelsToDrop` function is critical for HPSPOVERQLEVELED, computing how many RNS towers to drop based on noise analysis.

### Algorithm Overview

```mermaid
flowchart TD

Input["Input:multiplicativeDepthcryptoParamsdcrtBitskeySwitch flag"]
ExtractParams["Extract parameters:σ = distribution parameterα = assurance measurep = plaintext modulusn = ring dimensionrelinWindow = digit sizethresholdParties"]
CalcNoise["Calculate noise bounds:Berr = σ√αBkey = √(parties)·Berr or partiesδ = 2√n (expansion factor)δMS = 4√n (mod switch factor)Vnorm = fresh encryption noise"]
CalcKSNoise["Calculate key switching noise:if HYBRID: k·(numPartQ·δ·Berr + δMS·Bkey + 1)if BV: δ·numDigits·towers·w·Berr/2"]
CorrectnessConstraint["Correctness constraint:if depth > 0:  log(4p) + (depth-1)·log(C1(n)) +  log(C1(n)·Vnorm + depth·C2(n, logq))where:  C1(n) = δ·δMS·p·Bkey  C2(n, logq) = δ·δMS·Bkey²/2 + noiseKS"]
Iterate["Iterate until logq converges:logqPrev = logqlogq = constraint(n, logqPrev)while |logq - logqPrev| > log(1.001)"]
CalcError["Calculate error estimate:loge = logq/log(2) - 2 - log2(p)logExtra = keySwitch ? log2(noiseKS) : log2(δMS)"]
CalcLevels["Calculate levels to drop:levels = floor((loge - 3·depth - 16 - logExtra) / dcrtBits)Clamp: 0 ≤ levels ≤ sizeQ-1"]
Output["Output: levels to drop"]

    Input --> ExtractParams
    ExtractParams --> CalcNoise
    CalcNoise --> CalcKSNoise
    CalcKSNoise --> CorrectnessConstraint
    CorrectnessConstraint --> Iterate
    Iterate --> CalcError
    CalcError --> CalcLevels
    CalcLevels --> Output
```

### Noise Estimation Formulas

**Key Noise Bounds:**

| Symbol | Formula | Description |
| --- | --- | --- |
| `Berr` | `σ√α` | Gaussian error polynomial bound |
| `Bkey` | `√(parties)·Berr` (Gaussian) or `parties` (ternary) | Secret key polynomial bound |
| `δ` | `2√n` | Expansion factor for random polynomial multiplication |
| `δMS` | `4√n` | Expansion factor for modulus switching |
| `Vnorm` | `Berr(1 + 2δBkey)` (standard)`(1 + δMS·Bkey)/2` (EXTENDED) | Fresh ciphertext noise |

**Key Switching Noise:**

* **HYBRID**: `k·(numPartQ·δ·Berr + δMS·Bkey + 1)` with optional 2× reduction if `WITH_REDUCED_NOISE`
* **BV**: `δ·numDigitsPerTower·⌊logq/dcrtBits⌋·w·Berr/2`

**Correctness Constraint** (from [EPRINT 2021/204](https://eprint.iacr.org/2021/204)):

For multiplicative depth > 0:

```
log Q ≥ log(4p) + (L-1)·log(C1) + log(C1·Vnorm + L·C2)
```

Where:

* `C1(n) = δ·δMS·p·Bkey`
* `C2(n, logq) = δ·δMS·Bkey²/2 + noiseKS(n, logq, w)`
* `L` = multiplicative depth

**Cushion Parameter:**
The function adds a cushion of `3·multiplicativeDepth + 16` bits to account for practical noise accumulation. The 16-bit cushion was empirically adjusted for threshold scenarios.

**Sources:**

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L96-L196](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L96-L196)
* [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L82-L162](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L82-L162)

---

## Ciphertext Multiplication Flow

### EvalMult Implementation

```mermaid
flowchart TD

Start["EvalMult(ct1, ct2)"]
ValidateCrypto["Validate crypto parameters match"]
GetElements["cv1 = ct1.GetElements()cv2 = ct2.GetElements()"]
GetTechnique["multTech = params.GetMultiplicationTechnique()"]
DecideFlow["multTech?"]
HPS_Flow["HPS Flow:ExpandCRTBasis both to Q∪Rl"]
BEHZ_Flow["BEHZ Flow:FastBaseConvqToBskMontgomery both"]
HPSQ_Flow["HPSPOVERQ Flow:Expand ct1 to PQFastExpandCRTBasisPloverQ ct2"]
HPSQL_Flow["HPSPOVERQLEVELED Flow:FindLevelsToDropDrop levels if neededExpand to Pl×Ql"]
Multiply["Polynomial multiplication:cvMult[i+j] = cv1[i] * cv2[j]for all i,j pairs"]
ScaleDecide["multTech?"]
HPS_Scale["ScaleAndRound(ParamsRl)Scale by t/Q → RlSwitchCRTBasis Rl→Q"]
BEHZ_Scale["FastRNSFloorqScale by t/Q → BskFastBaseConvSK Bsk→Q"]
HPSQ_Scale["ScaleAndRound(ParamsQl)Scale by t/P → Ql"]
HPSQL_Scale["ScaleAndRound(ParamsQl(l))Scale by t/Pl → Qlif l<sizeQ-1: ExpandBack"]
SetNoise["Set noise scale degree:max(ct1.depth, ct2.depth) + 1"]
Output["Return result ciphertext"]

    Start --> ValidateCrypto
    ValidateCrypto --> GetElements
    GetElements --> GetTechnique
    GetTechnique --> DecideFlow
    Multiply --> ScaleDecide
    SetNoise --> Output
```

**Polynomial Multiplication Methods:**

The code uses conditional Karatsuba optimization when `USE_KARATSUBA` is defined and both ciphertexts have exactly 2 elements:

**Karatsuba Method** (for 2-element ciphertexts):

```
cvMult[0] = cv1[0] * cv2[0]        // a
cvMult[2] = cv1[1] * cv2[1]        // b
cvMult[1] = (cv1[0] + cv1[1]) * (cv2[0] + cv2[1]) - cvMult[0] - cvMult[2]
```

**Standard Method** (general case):

```
for i in 0..cv1Size:
    for j in 0..cv2Size:
        cvMult[i+j] += cv1[i] * cv2[j]
```

**Sources:**

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L198-L439](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L198-L439)

---

## Squaring Operation

BFV provides an optimized `EvalSquare` operation that is more efficient than `EvalMult(ct, ct)`.

### EvalSquare Implementation Details

**Key Optimizations:**

1. **Single Expansion**: Only one ciphertext needs basis expansion (not two)
2. **Karatsuba for 2-element**: Uses modified Karatsuba when ciphertext has 2 elements
3. **Symmetric Products**: Exploits `cv[i]*cv[j] = cv[j]*cv[i]` to reduce operations

**Karatsuba Squaring** (2-element ciphertexts):

```
cvSquare[0] = cv[0] * cv[0]           // a²
cvSquare[2] = cv[1] * cv[1]           // b²
cvSquare[1] = 2 * cv[0] * cv[1]       // 2ab
```

**General Squaring**:

```
for i in 0..cvSize:
    cvSquare[2*i] = cv[i] * cv[i]     // diagonal terms
    for j in i+1..cvSize:
        cvSquare[i+j] += 2 * cv[i] * cv[j]  // symmetric off-diagonal
```

**Sources:**

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L441-L638](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L441-L638)

---

## Automorphism and Fast Rotation

BFV supports fast rotation using the Galois automorphism approach with precomputed digits.

### Fast Rotation Architecture

```mermaid
flowchart TD

PrecomputeCall["EvalFastRotationPrecompute(ct)"]
ExtractElements["Extract ct elements and parameters"]
PrecomputeDigits["For each element:Precompute base-conversion digitsdepending on key switching technique"]
StoreDigits["Store precomputed digitsin std::vector<DCRTPoly>"]
ReturnDigits["Return shared_ptr to digit vector"]
RotateCall["EvalFastRotation(ct, index, digits)"]
FindAuto["FindAutomorphismIndex(index, m)Compute automorphism index for rotation"]
ApplyAuto["Apply automorphism using precomputed digits:KeySwitchDigits using EvalAutomorphismKeyGen"]
Result["Return rotated ciphertext"]

    PrecomputeCall --> ExtractElements
    ExtractElements --> PrecomputeDigits
    PrecomputeDigits --> StoreDigits
    StoreDigits --> ReturnDigits
    RotateCall --> FindAuto
    FindAuto --> ApplyAuto
    ApplyAuto --> Result
```

### FindAutomorphismIndex for BFV

BFV uses the `FindAutomorphismIndex2nComplex` method for computing rotation indices in power-of-2 cyclotomic rings.

**Formula:**
For rotation by `k` positions in a ring of order `m = 2n`:

```
automorphism_index = GeneratorInverse^k mod m
```

Where `GeneratorInverse` is the multiplicative inverse of the generator in the multiplicative group Z*_m.

**Sources:**

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L640-L812](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L640-L812)
* [src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h L132-L144](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h#L132-L144)

---

## Compression Operation

The `Compress` function allows dropping RNS towers to reduce ciphertext size, useful when intermediate results don't need full precision.

### Compression Flow

```mermaid
flowchart TD

Input["Input: ciphertext, towersLeft, noiseScaleDeg"]
GetCurrentSize["sizeQl = current number of towers"]
CalcDrop["towersToDrop = sizeQl - towersLeft"]
Validate["Validate:noiseScaleDeg = 1towersToDrop ≥ 1towersToDrop < sizeQl"]
Clone["result = ciphertext.Clone()"]
ModReduce["ModReduceInternal(result, towersToDrop)Does NOT rescale - just drops towers"]
SetNoise["result.SetNoiseScaleDeg(noiseScaleDeg)"]
Output["Return compressed ciphertext"]

    Input --> GetCurrentSize
    GetCurrentSize --> CalcDrop
    CalcDrop --> Validate
    Validate --> Clone
    Clone --> ModReduce
    ModReduce --> SetNoise
    SetNoise --> Output
```

**Key Difference from ModReduce:**

* **ModReduce**: Drops towers AND rescales ciphertext (divides by dropped moduli)
* **Compress**: Only drops towers, no rescaling, used to reduce size for storage/transmission

**Restrictions:**

1. Only works when `noiseScaleDeg = 1` (fresh encryption noise level)
2. Must leave at least 1 tower
3. Cannot drop all towers

**Sources:**

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L814-L845](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L814-L845)

---

## Parameter Generation for BFV

BFV parameter generation computes ring dimension `n` and modulus chain `Q` to satisfy correctness and security constraints.

### Parameter Selection Strategy

```mermaid
flowchart TD

Start["ParamsGenBFVRNSInternal"]
ExtractParams["Extract parameters:dcrtBits (modulus size)evalAddCountmultiplicativeDepthkeySwitchCount"]
InitNoise["Initialize noise bounds:Berr = σ√αBkey = √(parties)·Berr or partiesδ(n) = 2√nδMS(n) = 4√n"]
DecideCase["Which operations?"]
Case1["Case 1: Only EvalAddlogq = log(p(4((evalAddCount+1)Vnorm + evalAddCount) + p))Iterate: while nRLWE(logq) > n, n *= 2"]
Case2["Case 2: Only Automorphismlogq = log(p(4(Vnorm + keySwitchCount·noiseKS) + p))Converge logq iteratively"]
Case3["Case 3: Only EvalMultlogq = log(4p) + (L-1)log(C1) + log(C1·Vnorm + L·C2)Converge logq iteratively"]
DiscretizeQ["Discretize to RNS moduli:k = ceil(logq / dcrtBits)logqCeil = k * dcrtBitsVerify security: nRLWE(logqCeil) ≤ n"]
GenModuli["Generate RNS moduli:moduliQ[0] = LastPrime(dcrtBits, 2n)For multiparty: add flooding modulimoduliQ[i] = PreviousPrime(moduliQ[i-1], 2n)"]
CreateParams["Create ILDCRTParams(2n, moduliQ, rootsQ)"]
Precompute["PrecomputeCRTTables for:- Key switching (BV or HYBRID)- Multiplication technique- Encryption technique"]
ValidateFinal["Validate actual logQ(P) meets security:If HYBRID: check ParamsQPElse: check ElementParams"]
Output["Return true (success)"]

    Start --> ExtractParams
    ExtractParams --> InitNoise
    InitNoise --> DecideCase
    DecideCase --> Case1
    DecideCase --> Case2
    DecideCase --> Case3
    Case1 --> DiscretizeQ
    Case2 --> DiscretizeQ
    Case3 --> DiscretizeQ
    DiscretizeQ --> GenModuli
    GenModuli --> CreateParams
    CreateParams --> Precompute
    Precompute --> ValidateFinal
    ValidateFinal --> Output
```

### Security Constraint Function

**`nRLWE(logq)` Function:**

```
If stdLevel = HEStd_NotSet:
    return 0 (no security check)
Else:
    logq_adjusted = logq
    If multipartyMode = NOISE_FLOODING_MULTIPARTY:
        logq_adjusted += EstimateMultipartyFloodingLogQ()
    If ksTech = HYBRID:
        logq_adjusted += EstimateLogP(numPartQ, dcrtBits, ...)
    return StdLatticeParm::FindRingDim(distType, stdLevel, ceil(logq_adjusted))
```

The function finds the minimum ring dimension that satisfies HE security standards for the given ciphertext modulus size.

**Moduli Generation:**

1. **First modulus**: `LastPrime(dcrtBits, 2n)` - largest prime ≤ 2^dcrtBits that is 1 (mod 2n)
2. **Subsequent moduli**: `PreviousPrime` in descending order
3. **Multiparty flooding**: Adds extra moduli for threshold FHE noise flooding

**Sources:**

* [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L49-L412](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L49-L412)

---

## Code Entity Reference

### Key Classes

| Class | File | Purpose |
| --- | --- | --- |
| `LeveledSHEBFVRNS` | [src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h L48-L169](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h#L48-L169) | Main BFV operations class |
| `CryptoParametersBFVRNS` | Referenced in cpp files | BFV-specific crypto parameters |
| `ParameterGenerationBFVRNS` | [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp <br> 49](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L49-L49) | Parameter generation logic |

### Key Functions

| Function | File Location | Purpose |
| --- | --- | --- |
| `EvalAddInPlace` | [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L54-L73](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L54-L73) | Add plaintext to ciphertext |
| `EvalSubInPlace` | [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L75-L94](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L75-L94) | Subtract plaintext from ciphertext |
| `EvalMult` | [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L198-L439](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L198-L439) | Multiply two ciphertexts |
| `EvalSquare` | [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L441-L638](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L441-L638) | Square a ciphertext |
| `FindLevelsToDrop` | [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L96-L196](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L96-L196) | Compute levels to drop for HPSPOVERQLEVELED |
| `FindAutomorphismIndex` | Referenced in header | Compute rotation automorphism index |
| `Compress` | [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L814-L845](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L814-L845) | Drop RNS towers without rescaling |
| `ParamsGenBFVRNSInternal` | [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L49-L412](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L49-L412) | Generate BFV parameters |

### Key Enumerations

| Enum | Values | File Reference |
| --- | --- | --- |
| `MultiplicationTechnique` | HPS, BEHZ, HPSPOVERQ, HPSPOVERQLEVELED | Referenced in leveledshe files |
| `KeySwitchTechnique` | BV, HYBRID | Used in parameter generation |
| `EncryptionTechnique` | STANDARD, EXTENDED | Affects noise calculations |

**Sources:**

* [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp L1-L1200](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp#L1-L1200)
* [src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h L1-L172](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h#L1-L172)
* [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp L1-L415](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp#L1-L415)