# Ciphertext Adjustment and Alignment

> **Relevant source files**
> * [src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h)
> * [src/pke/include/schemerns/rns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-leveledshe.h)
> * [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp)
> * [src/pke/lib/schemerns/rns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp)

## Purpose and Scope

This page documents the ciphertext adjustment and alignment system in OpenFHE, which automatically ensures that ciphertexts are compatible before performing homomorphic operations. When ciphertexts are at different levels (positions in the modulus chain) or depths (noise scale degrees), they must be adjusted to matching states before addition, subtraction, or multiplication can proceed correctly.

For information about the underlying modulus and level reduction operations used during adjustment, see [Modulus and Level Reduction](/pfsongzw/openfhe-development/8.1-modulus-and-level-reduction).

## Overview

Homomorphic operations require operands to be in compatible states. A ciphertext's state is characterized by:

* **Level**: The number of towers dropped from the modulus chain (higher level = fewer towers remaining)
* **Depth** (NoiseScaleDeg): The noise scaling degree, typically 1 or 2 depending on recent operations
* **Number of Towers** (sizeQl): The count of RNS components remaining in the ciphertext
* **Scaling Factor**: The multiplicative factor maintaining precision (CKKS) or tracking modular scaling (BGV)

When two ciphertexts have different levels, depths, or scaling factors, automatic adjustment algorithms bring them to compatible states through a combination of modulus reduction, level reduction, and multiplicative scaling operations.

**Sources:** [src/pke/lib/schemerns/rns-leveledshe.cpp L393-L485](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L393-L485)

 [src/pke/include/schemerns/rns-leveledshe.h L353-L357](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-leveledshe.h#L353-L357)

## Adjustment Function Hierarchy

```mermaid
flowchart TD

subgraph Core_Operations ["Core Operations"]
end

subgraph SchemeSpecific_Layer ["Scheme-Specific Layer"]
end

subgraph Base_RNS_Layer ["Base RNS Layer"]
end

AdjustLevels["AdjustLevelsInPlaceEqualizes tower counts"]
AdjustAddSub["AdjustForAddOrSubInPlacePrepares for add/sub"]
AdjustMult["AdjustForMultInPlacePrepares for multiplication"]
AdjustDepth["AdjustLevelsAndDepthInPlaceHandles levels + depths"]
AdjustToOne["AdjustLevelsAndDepthToOneInPlaceReduces both to depth 1"]
ModReduce["ModReduceInternalInPlaceRescale and drop towers"]
LevelReduce["LevelReduceInternalInPlaceDrop towers without rescaling"]
EvalMultCore["EvalMultCoreInPlaceMultiply by scalar"]

    AdjustAddSub --> AdjustLevels
    AdjustAddSub --> AdjustDepth
    AdjustMult --> AdjustLevels
    AdjustMult --> AdjustToOne
    AdjustToOne --> AdjustDepth
    AdjustToOne --> ModReduce
    AdjustDepth --> ModReduce
    AdjustDepth --> LevelReduce
    AdjustDepth --> EvalMultCore
    AdjustLevels --> LevelReduce
```

**Figure 1: Adjustment Function Hierarchy**

The adjustment system has two layers:

1. **Base RNS Layer** (`LeveledSHERNS`): Provides scheme-agnostic adjustment entry points
2. **Scheme-Specific Layer** (`LeveledSHECKKSRNS`, `LeveledSHEBGVRNS`): Implements complex depth-aware adjustment logic

**Sources:** [src/pke/lib/schemerns/rns-leveledshe.cpp L393-L485](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L393-L485)

 [src/pke/include/schemerns/rns-leveledshe.h L353-L357](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-leveledshe.h#L353-L357)

## Core Adjustment Functions

### AdjustLevelsInPlace

**Purpose:** Equalizes the number of towers between two ciphertexts by dropping towers from the ciphertext with more towers.

**Function Signature:** `void AdjustLevelsInPlace(Ciphertext<DCRTPoly>& ciphertext1, Ciphertext<DCRTPoly>& ciphertext2)`

**Implementation:**

```
if (sizeQl1 < sizeQl2)
    LevelReduceInternalInPlace(ciphertext2, sizeQl2 - sizeQl1)
if (sizeQl1 > sizeQl2)
    LevelReduceInternalInPlace(ciphertext1, sizeQl1 - sizeQl2)
```

This is the simplest adjustment: it drops towers without changing plaintext values or scaling factors. Used primarily with `FIXEDMANUAL` scaling technique.

**Sources:** [src/pke/lib/schemerns/rns-leveledshe.cpp L393-L400](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L393-L400)

### AdjustForAddOrSubInPlace

**Purpose:** Prepares two ciphertexts for homomorphic addition or subtraction by ensuring compatible levels, depths, and scaling factors.

**Function Signature:** `void AdjustForAddOrSubInPlace(Ciphertext<DCRTPoly>& ciphertext1, Ciphertext<DCRTPoly>& ciphertext2)`

**Behavior by Scaling Technique:**

| Scaling Technique | Adjustment Strategy |
| --- | --- |
| `NORESCALE` | No adjustment needed |
| `FIXEDMANUAL` | Equalizes levels, then handles plaintext depth scaling |
| `FIXEDAUTO`, `FLEXIBLE*` | Delegates to `AdjustLevelsAndDepthInPlace` |

**Special Handling for Plaintext-Ciphertext Addition (FIXEDMANUAL):**

When one operand is a plaintext (identified by `NumberCiphertextElements() == 1`), the function scales the plaintext to match the ciphertext's depth by multiplying by the scaling factor raised to the power of `(ctxtDepth - ptxtDepth)`.

**Sources:** [src/pke/lib/schemerns/rns-leveledshe.cpp L402-L477](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L402-L477)

### AdjustForMultInPlace

**Purpose:** Prepares two ciphertexts for homomorphic multiplication.

**Function Signature:** `void AdjustForMultInPlace(Ciphertext<DCRTPoly>& ciphertext1, Ciphertext<DCRTPoly>& ciphertext2)`

**Behavior by Scaling Technique:**

| Scaling Technique | Adjustment Strategy |
| --- | --- |
| `NORESCALE` | No adjustment needed |
| `FIXEDMANUAL` | Calls `AdjustLevelsInPlace` |
| Other techniques | Calls `AdjustLevelsAndDepthToOneInPlace` |

Multiplication requires more stringent alignment than addition because:

1. The result will have depth = depth1 + depth2
2. Both operands are typically reduced to depth 1 before multiplication to prevent depth explosion

**Sources:** [src/pke/lib/schemerns/rns-leveledshe.cpp L479-L485](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L479-L485)

## Depth-Aware Adjustment: AdjustLevelsAndDepthInPlace

This is the most complex adjustment function, handling nine different state combinations based on relative levels and depths of the two ciphertexts.

```mermaid
flowchart TD

Start["AdjustLevelsAndDepthInPlacec1lvl, c1depth, c2lvl, c2depth"]
CompareLevel["Compare Levels"]
C1Less["c1lvl < c2lvl"]
C1Greater["c1lvl > c2lvl"]
C1Equal["c1lvl == c2lvl"]
CompareDepth1["c1depth == 2?"]
CompareDepth2["c2depth == 2?"]
CompareDepth3["c1depth == 2?"]
CompareDepth4["c2depth == 2?"]
CompareDepthEqual["c1depth vs c2depth"]
Case1["CASE 1: Both depth 2Scale c1, ModReduce,LevelReduce if needed"]
Case2["CASE 2: c1 depth 2, c2 depth 1ModReduce c1 orScale+ModReduce+ModReduce"]
Case3["CASE 3: c1 depth 1, c2 depth 2Scale c1, LevelReduce"]
Case4["CASE 4: Both depth 1Scale c1, LevelReduce,ModReduce if needed"]
Case5["CASE 5-7: Mirror of Cases 1-3Adjust c2 instead of c1"]
Case8["CASE 8-9: Mirror of Case 4Adjust c2 instead of c1"]
Case10["CASE 10: Scale c1 by 1.0Increases depth"]
Case11["CASE 11: Scale c2 by 1.0Increases depth"]
Done["No adjustment needed"]

    Start --> CompareLevel
    CompareLevel --> C1Less
    CompareLevel --> C1Greater
    CompareLevel --> C1Equal
    C1Less --> CompareDepth1
    CompareDepth1 --> CompareDepth2
    CompareDepth1 --> CompareDepth3
    CompareDepth2 --> Case1
    CompareDepth2 --> Case2
    CompareDepth3 --> Case3
    CompareDepth3 --> Case4
    C1Greater --> CompareDepth4
    CompareDepth4 --> Case5
    CompareDepth4 --> Case8
    C1Equal --> CompareDepthEqual
    CompareDepthEqual --> Case10
    CompareDepthEqual --> Case11
    CompareDepthEqual --> Done
    Case1 --> Done
    Case2 --> Done
    Case3 --> Done
    Case4 --> Done
    Case5 --> Done
    Case8 --> Done
    Case10 --> Done
    Case11 --> Done
```

**Figure 2: AdjustLevelsAndDepthInPlace Decision Tree**

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L612-L753](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L612-L753)

 [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L83-L224](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L83-L224)

## CKKS Implementation Details

### Adjustment Operations Used

The CKKS `AdjustLevelsAndDepthInPlace` function uses three core operations to align ciphertexts:

| Operation | Purpose | Effect on State |
| --- | --- | --- |
| `ModReduceInternalInPlace` | Rescale by dropping towers | Decreases level, decreases depth, scales down scaling factor |
| `LevelReduceInternalInPlace` | Drop towers without rescaling | Decreases level, no other changes |
| `EvalMultCoreInPlace` | Multiply by scalar | Increases depth, scales up scaling factor |

### Example Adjustment Scenario (CKKS)

**Initial State:**

* Ciphertext 1: `level=0, depth=2, scalingFactor=2^40, towers=5`
* Ciphertext 2: `level=2, depth=1, scalingFactor=2^40, towers=3`

**Goal:** Make them compatible for addition

**Adjustment Steps (Case 2 from decision tree):**

1. `c1lvl(0) < c2lvl(2)` and `c1depth(2) == 2` and `c2depth(1) != 2`
2. Since `c1lvl + compositeDegree(1) == c2lvl(2)`:
* Call `ModReduceInternalInPlace(ciphertext1, 1)`
* Result: `level=1, depth=1, towers=4`
3. Not enough, so apply second ModReduce:
* Call `ModReduceInternalInPlace(ciphertext1, 1)` again
* Result: `level=2, depth=1, towers=3`
4. Set `ciphertext1->SetScalingFactor(ciphertext2->GetScalingFactor())`

**Final State:**

* Both: `level=2, depth=1, scalingFactor=2^40, towers=3` ✓

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L612-L753](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L612-L753)

### Composite Degree Consideration

For CKKS with `COMPOSITESCALING` techniques, `ModReduceInternal` drops multiple towers at once (equal to `compositeDegree`). The adjustment logic accounts for this by checking if level differences are multiples of `compositeDegree`:

```
if (c1lvl + compositeDegree < c2lvl) {
    LevelReduceInternalInPlace(ciphertext1, c2lvl - c1lvl - compositeDegree);
}
ModReduceInternalInPlace(ciphertext1, compositeDegree);
```

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L634-L657](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L634-L657)

### CKKS Scaling Factor Computation

When adjusting ciphertexts with different scaling factors, CKKS multiplies by a correction factor:

```
double scf1 = ciphertext1->GetScalingFactor();
double scf2 = ciphertext2->GetScalingFactor();
double scf = cryptoParams->GetScalingFactorReal(c1lvl);
double q1 = cryptoParams->GetModReduceFactor(sizeQl1 - 1);
for (uint32_t j = 1; j < compositeDegree; j++) {
    q1 *= cryptoParams->GetModReduceFactor(sizeQl1 - j - 1);
}
EvalMultCoreInPlace(ciphertext1, scf2 / scf1 * q1 / scf);
```

This ensures that after subsequent `ModReduce` operations, the scaling factors will match.

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L626-L633](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L626-L633)

## BGV Implementation Details

### Integer Scaling Factors

Unlike CKKS which uses floating-point scaling factors, BGV uses `NativeInteger` scaling factors with modular arithmetic:

```
const NativeInteger t(cryptoParams->GetPlaintextModulus());
NativeInteger scf1 = ciphertext1->GetScalingFactorInt();
NativeInteger scf2 = ciphertext2->GetScalingFactorInt();
NativeInteger ql1Modt = cryptoParams->GetModReduceFactorInt(sizeQl1 - 1);
NativeInteger scf1Inv = scf1.ModInverse(t);

EvalMultCoreInPlace(ciphertext1, scf2.ModMul(scf1Inv, t).ModMul(ql1Modt, t).ConvertToInt());
```

All scaling factor arithmetic is performed modulo the plaintext modulus `t`.

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L99-L104](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L99-L104)

### BGV ModReduce Operation

BGV's `ModReduceInternalInPlace` uses precomputed values for efficient modular reduction:

```
for (size_t i = sizeQl - 1; i >= sizeQl - levels; --i) {
    c.ModReduce(t, 
                cryptoParams->GettModqPrecon(),
                cryptoParams->GetNegtInvModq(i),
                cryptoParams->GetNegtInvModqPrecon(i),
                cryptoParams->GetqlInvModq(i),
                cryptoParams->GetqlInvModqPrecon(i));
}
```

For `FLEXIBLEAUTO` and `FLEXIBLEAUTOEXT` techniques, it also updates the integer scaling factor:

```
NativeInteger modReduceFactor = cryptoParams->GetModReduceFactorInt(sizeQl - 1 - i);
NativeInteger modReduceFactorInv = modReduceFactor.ModInverse(t);
ciphertext->SetScalingFactorInt(ciphertext->GetScalingFactorInt().ModMul(modReduceFactorInv, t));
```

**Sources:** [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L44-L75](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L44-L75)

## AdjustLevelsAndDepthToOneInPlace

This function ensures both ciphertexts are at depth 1 before a multiplication operation:

```
void LeveledSHECKKSRNS::AdjustLevelsAndDepthToOneInPlace(
    Ciphertext<DCRTPoly>& ciphertext1,
    Ciphertext<DCRTPoly>& ciphertext2) const {
    
    AdjustLevelsAndDepthInPlace(ciphertext1, ciphertext2);
    
    if (ciphertext1->GetNoiseScaleDeg() == 2) {
        const auto cryptoParams = std::dynamic_pointer_cast<CryptoParametersCKKSRNS>(
            ciphertext1->GetCryptoParameters());
        ModReduceInternalInPlace(ciphertext1, cryptoParams->GetCompositeDegree());
        ModReduceInternalInPlace(ciphertext2, cryptoParams->GetCompositeDegree());
    }
}
```

**Workflow:**

1. Call `AdjustLevelsAndDepthInPlace` to equalize levels and bring depths as close as possible
2. If both ciphertexts are still at depth 2, apply `ModReduceInternal` to both to bring them to depth 1
3. Result: Both ciphertexts at same level, both at depth 1

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L755-L765](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L755-L765)

 [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L226-L233](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L226-L233)

## Automatic Adjustment in Operations

```mermaid
flowchart TD

subgraph EvalSquare ["EvalSquare"]
end

subgraph EvalMult ["EvalMult"]
end

subgraph EvalAdd__EvalSub ["EvalAdd / EvalSub"]
end

SquareEntry["EvalSquare"]
CheckDepthSq["depth == 2?"]
ModReduceSq["ModReduceInternal"]
SquareCore["EvalSquareCore"]
MultEntry["EvalMult"]
CheckScaling2["ScalingTechnique?"]
MultCore["EvalMultCoreDirect multiplication"]
AdjustMult["AdjustForMultInPlace"]
AddEntry["EvalAddInPlaceEvalSubInPlace"]
CheckScaling1["ScalingTechnique?"]
AddCore["EvalAddCoreInPlaceDirect addition"]
AdjustAdd["AdjustForAddOrSubInPlace"]

    SquareEntry --> CheckDepthSq
    CheckDepthSq --> ModReduceSq
    CheckDepthSq --> SquareCore
    ModReduceSq --> SquareCore
    MultEntry --> CheckScaling2
    CheckScaling2 --> MultCore
    CheckScaling2 --> AdjustMult
    AdjustMult --> MultCore
    AddEntry --> CheckScaling1
    CheckScaling1 --> AddCore
    CheckScaling1 --> AdjustAdd
    AdjustAdd --> AddCore
```

**Figure 3: Automatic Adjustment Integration in Operations**

### Addition/Subtraction Path

```
User calls: EvalAdd(ct1, ct2)
    ↓
EvalAddInPlace(ct1, ct2)
    ↓
if (scalingTechnique != NORESCALE):
    AdjustForAddOrSubInPlace(ct1, ct2)
        ↓
        if (FIXEDMANUAL):
            AdjustLevelsInPlace(ct1, ct2)
            [Handle plaintext depth scaling if needed]
        else:
            AdjustLevelsAndDepthInPlace(ct1, ct2)
    ↓
EvalAddCoreInPlace(ct1, ct2)  // Actual addition
```

**Sources:** [src/pke/lib/schemerns/rns-leveledshe.cpp L46-L63](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L46-L63)

### Multiplication Path

```
User calls: EvalMult(ct1, ct2)
    ↓
if (scalingTechnique != NORESCALE):
    AdjustForMultInPlace(ct1, ct2)
        ↓
        if (FIXEDMANUAL):
            AdjustLevelsInPlace(ct1, ct2)
        else:
            AdjustLevelsAndDepthToOneInPlace(ct1, ct2)
                ↓
                AdjustLevelsAndDepthInPlace(ct1, ct2)
                if (depth == 2):
                    ModReduceInternal(ct1, ...)
                    ModReduceInternal(ct2, ...)
    ↓
EvalMultCore(ct1, ct2)  // Actual multiplication
```

**Sources:** [src/pke/lib/schemerns/rns-leveledshe.cpp L182-L192](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L182-L192)

## Adjustment Decision Summary Table

| Initial State | c1lvl vs c2lvl | c1depth | c2depth | Adjustment Strategy |
| --- | --- | --- | --- | --- |
| Case 1 | c1lvl < c2lvl | 2 | 2 | Scale c1 by (scf2/scf1) * q1/scf, ModReduce, LevelReduce if needed |
| Case 2 | c1lvl < c2lvl | 2 | 1 | ModReduce c1, or Scale+ModReduce+LevelReduce+ModReduce |
| Case 3 | c1lvl < c2lvl | 1 | 2 | Scale c1 by (scf2/scf1)/scf, LevelReduce |
| Case 4 | c1lvl < c2lvl | 1 | 1 | Scale c1, LevelReduce, ModReduce if c2 was at depth 2 |
| Case 5-7 | c1lvl > c2lvl | - | 2 | Mirror of Cases 1-3, adjust c2 instead |
| Case 8-9 | c1lvl > c2lvl | 2 | 1 | Mirror of Case 4, adjust c2 instead |
| Case 10 | c1lvl == c2lvl | 1 | 2 | Scale c1 by 1.0 to increase depth |
| Case 11 | c1lvl == c2lvl | 2 | 1 | Scale c2 by 1.0 to increase depth |

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L612-L753](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L612-L753)

 [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L83-L224](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L83-L224)

## Plaintext-Ciphertext Adjustment (FIXEDMANUAL)

When adding or multiplying a plaintext with a ciphertext in `FIXEDMANUAL` mode, special handling is required:

```mermaid
flowchart TD

Start["AdjustForAddOrSubInPlacewith plaintext"]
CheckPlaintext["Is one operandplaintext?NumberCiphertextElements==1"]
RegularAdjust["Regular ciphertextadjustment"]
GetDepths["Get ptxtDepth and ctxtDepth"]
CompareDepths["ptxtDepth < ctxtDepth?"]
CheckError["ptxtDepth > ctxtDepth?"]
ScalePlaintext["Scale plaintext by:scFactor^(ctxtDepth - ptxtDepth)"]
Done["Depths equal, no scaling needed"]
SetDepth["Set plaintext->SetNoiseScaleDeg(ctxtDepth)"]

    Start --> CheckPlaintext
    CheckPlaintext --> RegularAdjust
    CheckPlaintext --> GetDepths
    GetDepths --> CompareDepths
    CompareDepths --> CheckError
    CompareDepths --> ScalePlaintext
    CheckError --> Error
    CheckError --> Done
    ScalePlaintext --> SetDepth
    SetDepth --> Done
    RegularAdjust --> Done
```

**Figure 4: Plaintext-Ciphertext Adjustment Logic**

The plaintext scaling uses CRT multiplication to efficiently compute `plaintext * scalingFactor^diffDepth`:

```
DCRTPoly::Integer intSF = static_cast<NativeInteger::Integer>(scFactor + 0.5);
std::vector<DCRTPoly::Integer> crtSF(sizeQl, intSF);
auto crtPowSF = crtSF;
for (uint32_t j = 0; j < diffDepth - 1; j++) {
    crtPowSF = CKKSPackedEncoding::CRTMult(crtPowSF, crtSF, moduli);
}
```

**Sources:** [src/pke/lib/schemerns/rns-leveledshe.cpp L424-L469](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L424-L469)

## Performance Considerations

### Adjustment Overhead

* **Tower Dropping**: O(n * k) where n = ring dimension, k = number of towers to drop
* **Scalar Multiplication**: O(n * towers) for each polynomial element
* **ModReduce**: O(n * towers) with precomputed tables

### Optimization Strategies

1. **Minimize Depth Growth**: Keep ciphertexts at depth 1 when possible to reduce adjustment complexity
2. **Batch Operations**: Perform multiple operations at the same depth before reducing
3. **Mutable Operations**: Use `EvalAddMutable` and `EvalMultMutable` when input modification is acceptable to avoid cloning

**Sources:** [src/pke/lib/schemerns/rns-leveledshe.cpp L65-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L65-L74)

 [src/pke/lib/schemerns/rns-leveledshe.cpp L194-L198](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L194-L198)

## Common Adjustment Patterns

### Pattern 1: Sequential Additions

```
ct1 (level=0, depth=1) + ct2 (level=0, depth=1) = ct3 (level=0, depth=1)
ct3 + ct4 (level=0, depth=1) = ct5 (level=0, depth=1)
...
```

No adjustment needed if all ciphertexts remain at same level and depth.

### Pattern 2: Multiplication Followed by Addition

```
ct1 (level=0, depth=1) * ct2 (level=0, depth=1) = ct3 (level=0, depth=2)
[Automatic ModReduce in non-FIXEDMANUAL modes]
ct3 (level=1, depth=1) + ct4 (level=0, depth=1)
[Adjustment: LevelReduce ct4 or ModReduce ct3 further]
```

### Pattern 3: Mixed-Depth Addition

```
ct1 (level=0, depth=1) + ct2 (level=0, depth=2)
[Adjustment: EvalMultCore(ct1, 1.0) to increase depth to 2]
Result: (level=0, depth=2)
```

**Sources:** [src/pke/lib/schemerns/rns-leveledshe.cpp L46-L192](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L46-L192)

## Related Functions

The adjustment system relies on several supporting functions:

| Function | Location | Purpose |
| --- | --- | --- |
| `GetNoiseScaleDeg()` | Ciphertext | Returns current depth of ciphertext |
| `GetLevel()` | Ciphertext | Returns current level in modulus chain |
| `GetScalingFactor()` | Ciphertext | Returns current scaling factor (CKKS) |
| `GetScalingFactorInt()` | Ciphertext | Returns integer scaling factor (BGV) |
| `GetNumOfElements()` | DCRTPoly | Returns number of RNS towers |
| `GetCompositeDegree()` | CryptoParameters | Returns composite degree for multi-tower drops |
| `GetScalingFactorReal()` | CryptoParameters | Returns base scaling factor for a level |
| `GetModReduceFactor()` | CryptoParameters | Returns modulus reduction factor |

**Sources:** [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L612-L753](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L612-L753)

 [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L83-L224](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L83-L224)