# HYBRID Key Switching

> **Relevant source files**
> * [src/core/include/lattice/constants-lattice.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/constants-lattice.h)
> * [src/core/lib/lattice/constants-lattice-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/constants-lattice-impl.cpp)
> * [src/pke/include/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/README.md)
> * [src/pke/lib/keyswitch/keyswitch-bv.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp)
> * [src/pke/lib/keyswitch/keyswitch-hybrid.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp)
> * [src/pke/lib/schemebase/base-multiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp)
> * [src/pke/lib/schemebase/base-pke.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pke.cpp)
> * [src/pke/lib/schemerns/rns-multiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp)

## Purpose and Scope

This document describes the **HYBRID key switching technique** used in OpenFHE for transforming ciphertexts encrypted under one secret key to be encrypted under another secret key. HYBRID key switching is an alternative to the BV (Brakerski-Vaikuntanathan) technique and offers improved noise management through the use of an auxiliary modulus basis. This technique is fundamental to operations like relinearization after multiplication and automorphism-based rotations.

For information about the alternative BV key switching technique, see [BV Key Switching](/pfsongzw/openfhe-development/10.1-bv-key-switching). For general key switching operations and their role in the system, see [Key Switching Techniques](/pfsongzw/openfhe-development/10-key-switching-techniques).

## Overview

The HYBRID key switching technique extends the RNS (Residue Number System) modulus from basis **Q** to basis **QP** (where **P** is an auxiliary modulus), performs the key switching computation in the extended basis, then reduces back to basis **Q**. This approach minimizes noise growth compared to direct digit decomposition used in BV.

**Key advantages:**

* Lower noise growth through basis extension
* Better performance for high-security parameters
* Smoother noise budget management in multiparty settings

**Key disadvantages:**

* Requires additional auxiliary primes (P basis)
* More complex precomputation and parameter management
* Higher memory footprint for evaluation keys

The technique is detailed in the appendix of [eprint.iacr.org/2021/204](https://eprint.iacr.org/2021/204).

Sources: [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L32-L35](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L32-L35)

## HYBRID Key Switching Architecture

```mermaid
flowchart TD

subgraph Output_Switched_Ciphertext_in_basis_Q ["Output: Switched Ciphertext in basis Q"]
end

subgraph Evaluation_Key_in_basis_QP ["Evaluation Key (in basis QP)"]
end

subgraph HYBRID_Key_Switching_Flow ["HYBRID Key Switching Flow"]
end

subgraph Input_Ciphertext_in_basis_Q ["Input: Ciphertext in basis Q"]
end

subgraph Basis_Reduction_QP__Q ["Basis Reduction QP → Q"]
end

subgraph Basis_Extension_to_QP ["Basis Extension to QP"]
end

CT["Ciphertext (c0, c1)or (c0, c1, c2)"]
Extract["Extract element to switchcv[1] or cv[2]"]
Precompute["EvalKeySwitchPrecomputeCoreDigit decomposition & basis extension"]
PartQ["Partition into numPartQ partsEach part: alpha RNS limbs"]
SwitchBasis["ApproxSwitchCRTBasisQ → ComplPartQ"]
ExtendQP["Extend to full QlP basisCombine partitions"]
FastSwitch["EvalFastKeySwitchCoreExtMultiply with evaluation key"]
ModDown["ApproxModDownRemove P basis using:PInvModq, PHatInvModp"]
Combine["Add to original c0, c1KeySwitchInPlace"]
EK["EvalKeyA vector: av[numPartQ]B vector: bv[numPartQ]"]
Result["Ciphertext (c0, c1)Encrypted under new key"]

    CT --> Extract
    Extract --> Precompute
    Precompute --> PartQ
    PartQ --> SwitchBasis
    SwitchBasis --> ExtendQP
    ExtendQP --> FastSwitch
    EK --> FastSwitch
    FastSwitch --> ModDown
    ModDown --> Combine
    Combine --> Result
```

**HYBRID Key Switching Data Flow Diagram**

The HYBRID technique operates in three main phases:

1. **Basis Extension Phase**: Transform ciphertext element from basis Ql to basis QlP through digit decomposition and complementary basis switching
2. **Key Switching Phase**: Multiply extended ciphertext with evaluation key in basis QlP
3. **Basis Reduction Phase**: Approximate modulus reduction to return to basis Ql

Sources: [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L211-L227](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L211-L227)

 [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L322-L326](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L322-L326)

## Key Generation

### KeySwitchGenInternal - Single Key HE

The `KeySwitchHYBRID::KeySwitchGenInternal` method generates evaluation keys for switching from an old secret key to a new secret key.

```mermaid
flowchart TD

subgraph Output ["Output"]
end

subgraph Generate_Evaluation_Key_Parts ["Generate Evaluation Key Parts"]
end

subgraph Extend_New_Key_to_QP ["Extend New Key to QP"]
end

subgraph Input_Keys ["Input Keys"]
end

subgraph QP_Construction ["QP Construction"]
end

OldKey["oldKey: PrivateKeysOld in basis Q"]
NewKey["newKey: PrivateKeysNew in basis Q"]
OptEK["ekPrev: EvalKey (optional)For threshold FHE"]
CloneSNew["Clone sNew"]
ExtendCoeff["Set to COEFFICIENT format"]
BuildQP["Build sNewExt in basis QP"]
CopyQ["Copy Q part: indices 0..sizeQ-1"]
SwitchP["Switch modulus for P partindices sizeQ..sizeQP-1"]
ToEval["Set to EVALUATION format"]
Loop["For each part in numPartQ"]
GenA["Generate a from DUG or use ekPrev"]
GenE["Generate error e from DGG"]
ComputeB["For each RNS limb i:if i in current part:  b[i] = -asNew + PsOld + nseelse:  b[i] = -asNew + ns*e"]
StoreAB["Store av[part] and bv[part]"]
EvalKey["EvalKeyRelinA vector: av[numPartQ]B vector: bv[numPartQ]"]

    OldKey --> Loop
    NewKey --> CloneSNew
    OptEK --> GenA
    CloneSNew --> ExtendCoeff
    ExtendCoeff --> BuildQP
    BuildQP --> CopyQ
    BuildQP --> SwitchP
    CopyQ --> ToEval
    SwitchP --> ToEval
    ToEval --> ComputeB
    Loop --> GenA
    GenA --> GenE
    GenE --> ComputeB
    ComputeB --> StoreAB
    StoreAB --> EvalKey
```

**HYBRID Key Generation Process**

**Key parameters:**

* `numPartQ`: Number of partitions of basis Q (from `CryptoParametersRNS::GetNumPartQ()`)
* `numPerPartQ`: Number of RNS limbs per partition (from `CryptoParametersRNS::GetNumPerPartQ()`)
* `PModq`: Vector of P mod qi values (from `CryptoParametersRNS::GetPModq()`)

**Algorithm details:**

| Step | Operation | Purpose |
| --- | --- | --- |
| 1. Extend sNew | Switch from Q to QP basis | Allow operations in extended basis |
| 2. Partition | Divide Q into `numPartQ` parts | Enable digit decomposition |
| 3. Generate a, e | Sample uniform a, Gaussian error e | Create RLWE encryption |
| 4. Compute b | b = -a·sNew + P·sOld + ns·e (for current part) | Embed old key with auxiliary modulus |
| 5. Store vectors | Save av and bv for each part | Create evaluation key |

**The P·sOld term** is only added for RNS limbs in the current partition, which enables the digit decomposition without excessive noise growth.

Sources: [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L48-L135](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L48-L135)

### KeySwitchGenInternal - Public Key Version

For proxy re-encryption and threshold FHE scenarios, a variant using the new public key instead of private key exists:

```mermaid
flowchart TD

Input["oldKey: PrivateKeynewKey: PublicKey"]
ExtractPK["Extract newp0, newp1from public key"]
Loop["For each partition part"]
GenU["Generate u ~ DGG or TUGdepending on SecretKeyDist"]
GenErrors["Generate e0, e1 ~ DGG"]
ComputeA["a = newp1 * u + ns * e1"]
ComputeB["For each RNS limb i:if i in current part:  b[i] = newp0u + nse0 + PsOldelse:  b[i] = newp0u + ns*e0"]
Store["Store av[part], bv[part]"]
Output["EvalKeyRelin"]

    Input --> ExtractPK
    ExtractPK --> Loop
    Loop --> GenU
    GenU --> GenErrors
    GenErrors --> ComputeA
    ComputeA --> ComputeB
    ComputeB --> Store
    Store --> Output
```

**Public Key-based Key Generation**

This variant encrypts the old key information using the new public key rather than the new secret key, which is essential for scenarios where the new secret key is not available (e.g., proxy re-encryption).

Sources: [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L137-L209](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L137-L209)

## Key Switching Operation

### KeySwitchInPlace

The main entry point for key switching modifies a ciphertext in-place:

```mermaid
flowchart TD

Input["Ciphertext with elements cv"]
Check["Check ciphertext size"]
Extract["Extract element to switch:cv[1] if size==2cv[2] if size>2"]
Core["KeySwitchCore(element, ek)"]
AddC0["cv[0] += ba[0]"]
AddC1["if size > 2:  cv[1] += ba[1]else:  cv[1] = ba[1]"]
Resize["cv.resize(2)"]
Output["Modified ciphertext"]

    Input --> Check
    Check --> Extract
    Extract --> Core
    Core --> AddC0
    AddC0 --> AddC1
    AddC1 --> Resize
    Resize --> Output
```

**KeySwitchInPlace Operation**

After key switching, the ciphertext is always reduced to 2 elements (c0, c1), even if it started with 3 elements (as occurs after multiplication before relinearization).

Sources: [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L211-L227](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L211-L227)

### KeySwitchCore and Sub-operations

```mermaid
flowchart TD

subgraph EvalFastKeySwitchCoreExt ["EvalFastKeySwitchCoreExt"]
end

subgraph EvalKeySwitchPrecomputeCore ["EvalKeySwitchPrecomputeCore"]
end

subgraph KeySwitchCore ["KeySwitchCore"]
end

InputC["digits: vector of partsCtExtevalKey: with av, bv"]
Multiply["For each digit j:For each RNS limb i:cTilda0[i] += digits[j][i] * bv[j][i]cTilda1[i] += digits[j][i] * av[j][i]"]
OutputCExt["cTilda in basis QlP"]
ModDown["ApproxModDownQlP → Ql"]
OutputC["(ct0, ct1) in basis Ql"]
InputB["DCRTPoly cin basis Ql"]
ExtendBasis["c.GetExtendedCRTBasis(paramsP)Create paramsQlP"]
Partition["Digit decomposition:Partition into numPartQl partsEach part: alpha limbs"]
ApproxSwitch["For each part:ApproxSwitchCRTBasisQl → ComplPartQ"]
BuildExtended["Build partsCtExt in QlP:- ComplPartQ for non-current limbs- Original part for current limbs- ComplPartQ for P limbs"]
OutputB["vector of partsCtExtEach in basis QlP"]
InputA["DCRTPoly aEvalKey evalKey"]
Precompute["EvalKeySwitchPrecomputeCoreReturns: vector of partsCtExt"]
FastSwitch["EvalFastKeySwitchCoreReturns: (ct0, ct1)"]
OutputA["vector (ct0, ct1)"]

    InputC --> Multiply
    Multiply --> OutputCExt
    OutputCExt --> ModDown
    ModDown --> OutputC
    InputB --> ExtendBasis
    ExtendBasis --> Partition
    Partition --> ApproxSwitch
    ApproxSwitch --> BuildExtended
    BuildExtended --> OutputB
    InputA --> Precompute
    Precompute --> FastSwitch
    FastSwitch --> OutputA
```

**Core Key Switching Components**

**EvalKeySwitchPrecomputeCore** ([src/pke/lib/keyswitch/keyswitch-hybrid.cpp L328-L412](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L328-L412)

):

* Partitions the input polynomial `c` into `numPartQl` parts based on parameter `alpha = numPerPartQ`
* For each part, performs approximate basis switching from the partition basis to its complement
* Constructs extended polynomials in basis QlP by combining:
* Complementary basis elements for indices outside the current partition
* Original basis elements for indices in the current partition
* Basis-switched elements for the P component

**EvalFastKeySwitchCoreExt** ([src/pke/lib/keyswitch/keyswitch-hybrid.cpp L438-L480](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L438-L480)

):

* Multiplies each digit with corresponding evaluation key vectors
* Accumulates results in basis QlP
* Handles index mapping carefully: first `sizeQl` limbs use sequential indices, remaining limbs offset by `sizeQ`

**EvalFastKeySwitchCore** ([src/pke/lib/keyswitch/keyswitch-hybrid.cpp L414-L436](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L414-L436)

):

* Wrapper that calls `EvalFastKeySwitchCoreExt` then performs `ApproxModDown` to reduce from QlP to Ql

Sources: [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L322-L480](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L322-L480)

## Basis Extension Operations

### KeySwitchExt - Extend to QlP

```mermaid
flowchart TD

Input["Ciphertext in basis Ql"]
GetParams["paramsQl = cv[0].GetParams()paramsP = cryptoParams.GetParamsP()paramsQlP = ExtendedCRTBasis"]
Loop["For each element k in ciphertext"]
Condition["if addFirst==true or k>0"]
Multiply["cMult = cv[k] * PModq"]
SetQ["Set QlP elements [0..sizeQl-1]from cMult"]
Output["Ciphertext in basis QlP"]

    Input --> GetParams
    GetParams --> Loop
    Loop --> Condition
    Condition --> Multiply
    Multiply --> SetQ
    Condition --> SetQ
    SetQ --> Output
```

**KeySwitchExt - Basis Extension Operation**

The `KeySwitchExt` method extends a ciphertext from basis Ql to basis QlP by:

1. Multiplying by `PModq` (P mod each qi)
2. Leaving the P-basis components as zero (or not setting them if `addFirst=false`)

This is used in specialized scenarios like interactive bootstrapping.

Sources: [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L229-L254](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L229-L254)

### KeySwitchDown - Reduce from QlP to Ql

```mermaid
flowchart TD

Input["Ciphertext in basis QlP"]
ExtractParams["Extract paramsP, paramsQlPCompute paramsQl"]
ApproxMod0["ct0 = cTilda[0].ApproxModDownUse precomputed:- PInvModq, PInvModqPrecon- PHatInvModp, PHatInvModpPrecon- PHatModq, ModqBarrettMu- tInvModp, tInvModpPrecon"]
ApproxMod1["ct1 = cTilda[1].ApproxModDownSame precomputed parameters"]
Output["Ciphertext (ct0, ct1) in basis Ql"]

    Input --> ExtractParams
    ExtractParams --> ApproxMod0
    ApproxMod0 --> ApproxMod1
    ApproxMod1 --> Output
```

**KeySwitchDown - Basis Reduction Operation**

The `ApproxModDown` operation performs approximate modulus reduction using:

* **PInvModq**: P^(-1) mod qi precomputation
* **PHatInvModp**: (Q/P)^(-1) mod pj precomputation
* **PHatModq**: (Q/P) mod qi precomputation
* **tInvModp**: t^(-1) mod pj (for BGV/BFV with plaintext modulus)

This enables efficient removal of the P basis while maintaining accuracy.

A variant `KeySwitchDownFirstElement` performs the same operation but only for the first ciphertext element.

Sources: [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L256-L291](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L256-L291)

 [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L293-L320](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L293-L320)

## Code Entity Reference

### Class: KeySwitchHYBRID

Primary implementation class located in [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L46-L482](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L46-L482)

**Key Methods:**

| Method | Signature | Purpose |
| --- | --- | --- |
| `KeySwitchGenInternal` | `(oldKey, newKey) → EvalKey` | Generate key switching key (private-to-private) |
| `KeySwitchGenInternal` | `(oldKey, newKey, ekPrev) → EvalKey` | Generate key switching key for threshold FHE |
| `KeySwitchGenInternal` | `(oldKey, newPk) → EvalKey` | Generate key switching key (private-to-public) |
| `KeySwitchInPlace` | `(ciphertext, ek) → void` | Perform key switching in-place |
| `KeySwitchCore` | `(a, evalKey) → vector<DCRTPoly>` | Core key switching logic |
| `EvalKeySwitchPrecomputeCore` | `(c, cryptoParams) → vector<DCRTPoly>` | Digit decomposition and basis extension |
| `EvalFastKeySwitchCore` | `(digits, evalKey, paramsQl) → vector<DCRTPoly>` | Fast key switching with modulus reduction |
| `EvalFastKeySwitchCoreExt` | `(digits, evalKey, paramsQl) → vector<DCRTPoly>` | Fast key switching in extended basis |
| `KeySwitchExt` | `(ciphertext, addFirst) → Ciphertext` | Extend ciphertext to QlP basis |
| `KeySwitchDown` | `(ciphertext) → Ciphertext` | Reduce ciphertext from QlP to Ql |
| `KeySwitchDownFirstElement` | `(ciphertext) → DCRTPoly` | Reduce first element from QlP to Ql |

### Related Classes

**CryptoParametersRNS** - Stores HYBRID-specific parameters:

* `GetNumPartQ()`: Number of Q partitions
* `GetNumPerPartQ()`: RNS limbs per partition (alpha)
* `GetPModq()`: P mod qi precomputation
* `GetParamsP()`: Auxiliary basis P parameters
* `GetParamsQP()`: Combined basis QP parameters
* `GetParamsPartQ(part)`: Parameters for partition `part`
* `GetParamsComplPartQ(level, part)`: Complementary partition parameters
* `GetPInvModq()`, `GetPHatInvModp()`, etc.: Basis reduction precomputations

**EvalKeyRelinImpl** - Stores evaluation keys:

* `GetAVector()`: Returns vector of `av` polynomials
* `GetBVector()`: Returns vector of `bv` polynomials
* `SetAVector()`, `SetBVector()`: Set key components

Sources: [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L1-L482](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L1-L482)

## Multiparty Usage

HYBRID key switching is used extensively in multiparty/threshold FHE operations:

### MultiKeySwitchGen

```mermaid
flowchart TD

Input["oldPrivateKey, newPrivateKeyevalKey (from previous party)"]
Delegate["Delegate to scheme'sKeySwitchGen"]
HYBRIDGen["KeySwitchHYBRID::KeySwitchGenInternalwith ekPrev = evalKey"]
Output["New evaluation keyincorporating both parties"]

    Input --> Delegate
    Delegate --> HYBRIDGen
    HYBRIDGen --> Output
```

In multiparty settings, each party contributes to the evaluation key by calling `MultiKeySwitchGen`, which uses the `ekPrev` parameter to incorporate the previous party's contribution. The `av` vectors are reused from `ekPrev`, while `bv` vectors are updated with the new party's secret key.

Sources: [src/pke/lib/schemebase/base-multiparty.cpp L135-L139](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L135-L139)

### MultiMultEvalKey

The `MultiMultEvalKey` operation multiplies an existing evaluation key by a party's secret key, used in threshold decryption scenarios:

```mermaid
flowchart TD

Input["privateKey, evalKey"]
CheckTech["Check KeySwitchTechnique"]
BVPath["BV: Multiply in basis Qa = a0s + nseb = b0s + nse"]
HYBRIDPath["HYBRID: Extend s to QPa = a0sExt + nseb = b0sExt + nse"]
Output["Updated evalKey"]

    Input --> CheckTech
    CheckTech --> BVPath
    CheckTech --> HYBRIDPath
    BVPath --> Output
    HYBRIDPath --> Output
```

For HYBRID mode, the secret key must first be extended from basis Q to basis QP before multiplication with the evaluation key vectors.

Sources: [src/pke/lib/schemerns/rns-multiparty.cpp L172-L233](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L172-L233)

## Comparison: HYBRID vs BV

| Aspect | BV | HYBRID |
| --- | --- | --- |
| **Basis Used** | Q only | Q + auxiliary P |
| **Decomposition** | Digit decomposition with `digitSize` | Partition decomposition with `numPartQ` |
| **Key Size** | Smaller (Q basis only) | Larger (QP basis) |
| **Noise Growth** | Higher | Lower |
| **Performance** | Faster for low security | Faster for high security |
| **Precomputation** | Simpler | Complex (basis switching) |
| **Best For** | Low multiplicative depth | High multiplicative depth, multiparty |

**When to use HYBRID:**

* High security levels (192-bit, 256-bit)
* Deep circuit evaluations requiring many key switches
* Multiparty/threshold FHE where noise accumulates across parties
* CKKS with high precision requirements

**When to use BV:**

* Lower security levels (128-bit)
* Shallow circuits with few key switches
* Memory-constrained environments
* Applications where evaluation key size is critical

Sources: [src/pke/include/README.md L39-L41](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/README.md#L39-L41)

## Parameter Dependencies

HYBRID key switching requires specific parameter setup:

```mermaid
flowchart TD

subgraph Usage_Phase ["Usage Phase"]
end

subgraph Precomputation_Phase ["Precomputation Phase"]
end

subgraph Parameter_Generation_Phase ["Parameter Generation Phase"]
end

SetTech["Set KeySwitchTechnique = HYBRID"]
GenQ["Generate Q basis primesq0, q1, ..., qL"]
GenP["Generate P basis primesp0, p1, ..., pK"]
SetAlpha["Set numPerPartQ (alpha)Default: ceil(sizeQ/numDigits)"]
CalcParts["numPartQ = ceil(sizeQ / alpha)"]
PrecompPModq["Compute PModq[i] = P mod qi"]
PrecompInv["Compute inverses:PInvModq, PHatInvModp"]
PrecompHat["Compute hat values:PHatModq"]
PrecompBarrett["Compute Barrett mu values"]
PrecompPartitions["For each partition:Compute PartQlHatInvModqCompute PartQlHatModp"]
KeyGen["KeySwitchGenInternalUses: numPartQ, PModq"]
KeySwitch["EvalKeySwitchPrecomputeCoreUses: numPartQ, alpha, partition params"]
ModDown["ApproxModDownUses: all precomputed values"]

    SetTech --> GenQ
    GenQ --> GenP
    GenP --> SetAlpha
    SetAlpha --> CalcParts
    CalcParts --> PrecompPModq
    PrecompPModq --> PrecompInv
    PrecompInv --> PrecompHat
    PrecompHat --> PrecompBarrett
    PrecompBarrett --> PrecompPartitions
    PrecompPartitions --> KeyGen
    PrecompPartitions --> KeySwitch
    PrecompPartitions --> ModDown
```

**HYBRID Parameter Dependencies**

The choice of `numPerPartQ` (alpha) impacts the tradeoff between key size and noise:

* **Smaller alpha**: More partitions, smaller evaluation keys per partition, lower noise
* **Larger alpha**: Fewer partitions, larger evaluation keys per partition, higher noise

Typically alpha is chosen based on the number of RNS limbs and desired noise characteristics.

Sources: [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L94-L101](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L94-L101)

 [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L328-L412](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L328-L412)

## Interactive Bootstrapping Support

HYBRID key switching provides specialized support for interactive bootstrapping in multiparty CKKS:

### IntBootDecrypt and IntBootEncrypt Flow

```mermaid
flowchart TD

subgraph Key_Switching_Support ["Key Switching Support"]
end

subgraph Lead_Party_Encryption ["Lead Party Encryption"]
end

subgraph Partys_Partial_Decryption ["Party's Partial Decryption"]
end

CT1["Ciphertext in basis Ql"]
Decrypt["IntBootDecryptcs = c[1]*s + c[0]"]
Round["PolynomialRoundRound coefficients"]
CT2["Partial decryption2 RNS limbs"]
Sum["Sum partial decryptionsIntBootAdd"]
Extend["ExtendBasis2 RNS limbs → full Q"]
Encrypt["IntBootEncryptEncrypt with public key"]
CT3["Bootstrapped ciphertextFull basis Q"]
KSExt["KeySwitchExtUsed during intermediate steps"]
KSDown["KeySwitchDownUsed after key switching"]

    CT1 --> Decrypt
    Decrypt --> Round
    Round --> CT2
    CT2 --> Sum
    Sum --> Extend
    Extend --> Encrypt
    Encrypt --> CT3
    CT3 --> KSExt
    KSExt --> KSDown
```

**Interactive Bootstrapping and HYBRID Key Switching**

The interactive bootstrapping protocol uses:

* `KeySwitchExt` to extend ciphertexts to basis QlP when needed
* `KeySwitchDown` to reduce back to basis Ql after operations
* These operations ensure proper basis management during the multi-round protocol

The basis extension utilities from HYBRID key switching (particularly `ExtendBasis` and `ApproxModDown`) are critical for the interactive bootstrapping correctness.

Sources: [src/pke/lib/schemerns/rns-multiparty.cpp L373-L481](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L373-L481)