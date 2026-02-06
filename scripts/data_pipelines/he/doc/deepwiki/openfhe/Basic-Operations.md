# Basic Operations

> **Relevant source files**
> * [src/pke/include/cryptocontext.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h)
> * [src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h)
> * [src/pke/include/schemebase/base-advancedshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-advancedshe.h)
> * [src/pke/include/schemebase/base-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-leveledshe.h)
> * [src/pke/include/schemebase/base-scheme.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h)
> * [src/pke/include/schemerns/rns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-leveledshe.h)
> * [src/pke/lib/cryptocontext.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp)
> * [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp)
> * [src/pke/lib/schemebase/base-advancedshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-advancedshe.cpp)
> * [src/pke/lib/schemebase/base-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp)
> * [src/pke/lib/schemebase/base-scheme.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-scheme.cpp)
> * [src/pke/lib/schemerns/rns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp)

## Purpose and Scope

This document describes the fundamental homomorphic operations available in OpenFHE for working with encrypted data: **encryption**, **decryption**, and basic homomorphic arithmetic (**EvalAdd**, **EvalSub**, **EvalMult**). These operations form the core functionality for performing computations on ciphertexts without decrypting them.

Basic operations are accessed through the `CryptoContextImpl` interface, which validates inputs and delegates to underlying scheme implementations (CKKS, BFV, BGV). The context ensures type safety by verifying that all operands were created in the same context and encrypted with compatible keys.

**Related Pages:**

* For key generation (KeyGen, EvalMultKeyGen, etc.), see [Key Generation and Management](/pfsongzw/openfhe-development/2.2-key-generation-and-management)
* For advanced operations (rotations, summations, polynomial evaluation), see [Advanced Homomorphic Operations](/pfsongzw/openfhe-development/9-advanced-homomorphic-operations)
* For level/depth management and rescaling, see [Leveled Homomorphic Operations](/pfsongzw/openfhe-development/8-leveled-homomorphic-operations)

---

## Encryption

Encryption transforms a `Plaintext` into a `Ciphertext` using either a `PublicKey` or a `PrivateKey`. The `CryptoContextImpl` delegates to the scheme's PKE implementation.

### Encryption Methods

| Method | Parameters | Description |
| --- | --- | --- |
| `Encrypt(plaintext, publicKey)` | Public key encryption | Standard encryption using public key |
| `Encrypt(plaintext, privateKey)` | Private key encryption | Encryption using private key (faster) |

### Encryption Flow

```mermaid
flowchart TD

User["User Code"]
EncryptCall["cc->Encrypt(plaintext, key)"]
Validate["ValidateKey(key)"]
GetScheme["GetScheme()"]
SchemeBase["SchemeBase::Encrypt()"]
VerifyPKE["VerifyPKEEnabled(func)"]
PKEEncrypt["m_PKE->Encrypt()"]
EncryptCore["Scheme-Specific Encrypt"]
CKKS_Enc["CKKSRNS::Encrypt"]
BFV_Enc["BFVRNS::Encrypt"]
BGV_Enc["BGVRNS::Encrypt"]
Ciphertext["Ciphertext"]
SetMetadata["Set keyTag, encodingType, level"]
Return["Return ciphertext"]

    User --> EncryptCall
    EncryptCall --> Validate
    Validate --> GetScheme
    GetScheme --> SchemeBase
    SchemeBase --> VerifyPKE
    VerifyPKE --> PKEEncrypt
    PKEEncrypt --> EncryptCore
    Ciphertext --> SetMetadata
    SetMetadata --> Return
```

**Sources:** [src/pke/include/schemebase/base-scheme.h L205-L213](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h#L205-L213)

 [src/pke/include/cryptocontext.h L279-L304](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L279-L304)

---

## Decryption

Decryption recovers a `Plaintext` from a `Ciphertext` using a `PrivateKey`. The process involves decrypting the polynomial elements and then decoding them back to the original data format.

### Decryption Workflow

```mermaid
flowchart TD

UserCall["cc->Decrypt(ciphertext, privateKey, &plaintext)"]
ValidateCT["Validate ciphertext != nullptr"]
ValidateKey["Validate privateKey != nullptr"]
GetPlaintext["GetPlaintextForDecrypt()"]
CheckEncoding["encodingType?"]
CKKSPlain["Create CKKSPackedEncodingwith Poly element"]
OtherPlain["Create plaintextwith NativePoly element"]
SchemeDecrypt["GetScheme()->Decrypt()"]
DecryptCore["Decrypt polynomialplaintext = Sum(ci * s^i)"]
DecryptResult["DecryptResult{isValid, scalingFactorInt}"]
SetScaling["plaintext->SetScalingFactorInt()"]
CheckCKKS["CKKS?"]
CKKSDecode["Set noiseScaleDeg, level, scalingFactorDecode with FFT inverse"]
OtherDecode["plaintext->Decode()"]
ReturnResult["Return DecryptResult"]

    UserCall --> ValidateCT
    ValidateCT --> ValidateKey
    ValidateKey --> GetPlaintext
    GetPlaintext --> CheckEncoding
    CheckEncoding --> CKKSPlain
    CheckEncoding --> OtherPlain
    CKKSPlain --> SchemeDecrypt
    OtherPlain --> SchemeDecrypt
    SchemeDecrypt --> DecryptCore
    DecryptCore --> DecryptResult
    DecryptResult --> SetScaling
    SetScaling --> CheckCKKS
    CheckCKKS --> CKKSDecode
    CheckCKKS --> OtherDecode
    CKKSDecode --> ReturnResult
    OtherDecode --> ReturnResult
```

### Implementation Details

The decryption process differs based on the encoding type:

**For CKKS (CKKS_PACKED_ENCODING):**

* Uses `Poly` or `NativePoly` depending on the number of RNS towers
* Applies inverse FFT to recover real/complex values
* Handles scaling factor and noise scale degree

**For BFV/BGV:**

* Uses `NativePoly` for the decrypted element
* Simple decoding without FFT

**Sources:** [src/pke/lib/cryptocontext.cpp L442-L490](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L442-L490)

 [src/pke/lib/cryptocontext.cpp L548-L596](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L548-L596)

---

## Homomorphic Addition (EvalAdd)

`EvalAdd` performs homomorphic addition on encrypted data. It supports three operation variants:

| Variant | Signature | Description |
| --- | --- | --- |
| Ciphertext + Ciphertext | `EvalAdd(ct1, ct2)` | Add two ciphertexts |
| Ciphertext + Plaintext | `EvalAdd(ct, pt)` | Add plaintext to ciphertext |
| Ciphertext + Constant | `EvalAdd(ct, double)` | Add constant to ciphertext (CKKS only) |

### EvalAdd Operation Flow

```mermaid
flowchart TD

subgraph Core_Implementation ["Core Implementation"]
end

subgraph SchemeSpecific_Layer ["Scheme-Specific Layer"]
end

subgraph SchemeBase_Layer ["SchemeBase Layer"]
end

subgraph CryptoContext_Layer ["CryptoContext Layer"]
end

EvalAddCall["cc->EvalAdd(ct1, ct2)"]
TypeCheck["TypeCheck(ct1, ct2)"]
CheckContext["Verify same CryptoContext"]
CheckKeys["Verify same keyTag"]
CheckEncoding["Verify same encodingType"]
SchemeEvalAdd["GetScheme()->EvalAdd()"]
VerifyLeveled["VerifyLeveledSHEEnabled()"]
DelegateAdd["m_LeveledSHE->EvalAdd()"]
CheckScheme["Scheme Type?"]
RNSAdd["LeveledSHERNS::EvalAdd()"]
BaseAdd["LeveledSHEBase::EvalAdd()"]
CheckScaling["ScalingTechnique?"]
DirectAdd["EvalAddCoreInPlace(ct1, ct2)"]
AdjustAdd["AdjustForAddOrSubInPlace(ct1, ct2)then EvalAddCoreInPlace()"]
AddElements["cv1[i] += cv2[i]for all elements"]
Result["Return result ciphertext"]

    EvalAddCall --> TypeCheck
    TypeCheck --> CheckContext
    CheckContext --> CheckKeys
    CheckKeys --> CheckEncoding
    CheckEncoding --> SchemeEvalAdd
    SchemeEvalAdd --> VerifyLeveled
    VerifyLeveled --> DelegateAdd
    DelegateAdd --> CheckScheme
    CheckScheme --> RNSAdd
    CheckScheme --> BaseAdd
    RNSAdd --> CheckScaling
    CheckScaling --> DirectAdd
    CheckScaling --> AdjustAdd
    DirectAdd --> AddElements
    AdjustAdd --> AddElements
    AddElements --> Result
```

### Level and Depth Adjustment

For RNS-based schemes (CKKS, BFV, BGV) with rescaling, ciphertexts may need adjustment before addition:

**AdjustForAddOrSubInPlace:**

* Matches the number of RNS towers (levels)
* Aligns scaling factors
* Ensures both ciphertexts have compatible depths

```mermaid
flowchart TD

Input["ct1: level=2, depth=1ct2: level=0, depth=2"]
Adjust["AdjustForAddOrSubInPlace()"]
Aligned["ct1: level=2, depth=1ct2: level=2, depth=1"]
Add["EvalAddCoreInPlace()"]
Output["result: level=2, depth=1"]

    Input --> Adjust
    Adjust --> Aligned
    Aligned --> Add
    Add --> Output
```

**Sources:** [src/pke/lib/schemebase/base-leveledshe.cpp L67-L95](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L67-L95)

 [src/pke/lib/schemerns/rns-leveledshe.cpp L46-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L46-L74)

 [src/pke/include/cryptocontext.h L279-L304](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L279-L304)

---

## Homomorphic Subtraction (EvalSub)

`EvalSub` performs homomorphic subtraction with the same variants as addition:

| Variant | Signature | Description |
| --- | --- | --- |
| Ciphertext - Ciphertext | `EvalSub(ct1, ct2)` | Subtract ct2 from ct1 |
| Ciphertext - Plaintext | `EvalSub(ct, pt)` | Subtract plaintext from ciphertext |
| Ciphertext - Constant | `EvalSub(ct, double)` | Subtract constant from ciphertext (CKKS only) |

### Implementation

Subtraction follows the same delegation pattern as addition, but uses `EvalSubCoreInPlace` which performs element-wise subtraction:

```
// Core subtraction operation
void EvalSubCoreInPlace(Ciphertext& ct1, ConstCiphertext& ct2) {
    auto& cv1 = ct1->GetElements();
    const auto& cv2 = ct2->GetElements();
    for (size_t i = 0; i < cv1.size(); i++) {
        cv1[i] -= cv2[i];
    }
}
```

**Sources:** [src/pke/lib/schemebase/base-leveledshe.cpp L102-L129](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L102-L129)

 [src/pke/lib/schemerns/rns-leveledshe.cpp L114-L176](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L114-L176)

---

## Homomorphic Multiplication (EvalMult)

`EvalMult` performs homomorphic multiplication, which is more complex than addition/subtraction as it increases the ciphertext size and noise. Multiplication requires **evaluation keys** (relinearization keys) to reduce the ciphertext back to 2 elements.

### Multiplication Variants

| Variant | Signature | Relinearization |
| --- | --- | --- |
| Ciphertext × Ciphertext | `EvalMult(ct1, ct2)` | Automatic (uses cached key) |
| Ciphertext × Ciphertext with Key | `EvalMult(ct1, ct2, evalKey)` | Explicit |
| Ciphertext × Plaintext | `EvalMult(ct, pt)` | Not needed |
| Ciphertext × Constant | `EvalMult(ct, double)` | Not needed |

### Multiplication Workflow

```mermaid
flowchart TD

subgraph Relinearization ["Relinearization"]
end

subgraph Multiplication_Core ["Multiplication Core"]
end

subgraph Adjustment_Phase ["Adjustment Phase"]
end

MultCall["cc->EvalMult(ct1, ct2)"]
CheckScheme["Scheme?"]
DirectMult["EvalMultCore(ct1, ct2)"]
AdjustMult["AdjustForMultInPlace(ct1, ct2)"]
CheckDepth["depth == 2?"]
ModReduce["ModReduceInternalInPlace()Drop tower and rescale"]
NoModReduce["No adjustment needed"]
AlignLevels["Align levels if different"]
MultCore["EvalMultCore()"]
TensorProd["Compute tensor productresult has 3 elements"]
Result3["Ciphertext withdepth = 2"]
GetEvalKey["Get EvalMultKey from cache"]
KeySwitch["KeySwitchCore(cv[2], evalKey)"]
Combine["cv[0] += ab[0]cv[1] += ab[1]"]
Resize["cv.resize(2)"]
Result2["Ciphertext withdepth = 1"]
UpdateScaling["Update scaling factor(for CKKS/BGV)"]

    MultCall --> CheckScheme
    CheckScheme --> DirectMult
    CheckScheme --> AdjustMult
    AdjustMult --> CheckDepth
    CheckDepth --> ModReduce
    CheckDepth --> NoModReduce
    ModReduce --> AlignLevels
    NoModReduce --> AlignLevels
    AlignLevels --> MultCore
    DirectMult --> MultCore
    MultCore --> TensorProd
    TensorProd --> Result3
    Result3 --> GetEvalKey
    GetEvalKey --> KeySwitch
    KeySwitch --> Combine
    Combine --> Resize
    Resize --> Result2
    Result2 --> UpdateScaling
```

### Multiplication Without Explicit Key

When calling `EvalMult(ct1, ct2)` without an explicit evaluation key, the implementation:

1. Retrieves the `EvalMultKey` from the static cache using the ciphertext's `keyTag`
2. Performs the multiplication
3. Automatically relinearizes using the cached key

**Sources:** [src/pke/lib/schemebase/base-leveledshe.cpp L166-L199](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L166-L199)

 [src/pke/lib/schemerns/rns-leveledshe.cpp L182-L224](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L182-L224)

---

## Operation Delegation Architecture

All basic operations follow a consistent delegation pattern from the user-facing `CryptoContext` down to scheme-specific implementations.

### Class Hierarchy for Operations

```mermaid
flowchart TD

subgraph SchemeSpecific_Implementations ["Scheme-Specific Implementations"]
end

subgraph Base_Implementations ["Base Implementations"]
end

subgraph Scheme_Facade ["Scheme Facade"]
end

subgraph User_Interface ["User Interface"]
end

CC["CryptoContextImpl"]
SB["SchemeBase"]
MPKE["m_PKE (BasePKE)"]
MKS["m_KeySwitch (KeySwitchBase)"]
MLSHE["m_LeveledSHE (LeveledSHEBase)"]
MASHE["m_AdvancedSHE (AdvancedSHEBase)"]
LSHE_Base["LeveledSHEBase• EvalNegate• EvalAdd• EvalSub• EvalMult• EvalMultKeyGen"]
LSHE_RNS["LeveledSHERNS• AdjustForAddOrSubInPlace• AdjustForMultInPlace• ModReduceInternalInPlace"]
CKKS_LSHE["LeveledSHECKKSRNS• EvalAdd(ct, double)• EvalMult(ct, double)• GetElementForEvalAddOrSub"]
BFV_LSHE["LeveledSHEBFVRNS• Scheme-specific mult"]
BGV_LSHE["LeveledSHEBGVRNS• ModReduceInternalInPlace• AdjustLevelsAndDepthInPlace"]

    SB --> MPKE
    SB --> MKS
    SB --> MLSHE
    SB --> MASHE
    CC --> SB
```

### Method Resolution Flow

```mermaid
flowchart TD

User["User: cc->EvalMult(ct1, ct2)"]
CTX["CryptoContextImpl::EvalMult"]
Type["TypeCheck(ct1, ct2)"]
Scheme["GetScheme()->EvalMult()"]
Verify["VerifyLeveledSHEEnabled()"]
Delegate["m_LeveledSHE->EvalMult()"]
RNS["LeveledSHERNS::EvalMult()"]
Adjust["AdjustForMultInPlace()"]
Core["EvalMultCore()"]
Result["Return Ciphertext"]

    User --> CTX
    CTX --> Type
    Type --> Scheme
    Scheme --> Verify
    Verify --> Delegate
    Delegate --> RNS
    RNS --> Adjust
    Adjust --> Core
    Core --> Result
```

**Sources:** [src/pke/include/schemebase/base-scheme.h L486-L623](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h#L486-L623)

 [src/pke/include/schemebase/base-leveledshe.h L59-L400](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-leveledshe.h#L59-L400)

---

## Type Checking and Validation

The `CryptoContextImpl` performs extensive validation before delegating operations to ensure correctness and prevent errors.

### TypeCheck for Ciphertext Operations

```
void TypeCheck(ConstCiphertext<Element>& a, ConstCiphertext<Element>& b) const {
    // Null checks
    if (a == nullptr || b == nullptr)
        throw "Null Ciphertext";
    
    // Context verification
    if (a->GetCryptoContext().get() != this)
        throw "Ciphertext was not created in this CryptoContext";
    
    // Same context check
    if (a->GetCryptoContext() != b->GetCryptoContext())
        throw "Ciphertexts were not created in the same CryptoContext";
    
    // Key compatibility
    if (a->GetKeyTag() != b->GetKeyTag())
        throw "Ciphertexts were not encrypted with same keys";
    
    // Encoding compatibility
    if (a->GetEncodingType() != b->GetEncodingType())
        throw "Ciphertext encoding types do not match";
}
```

### ValidateKey

```
template <typename T>
void ValidateKey(const T& key) const {
    if (key == nullptr)
        throw "Key is nullptr";
    if (Mismatched(key->GetCryptoContext()))
        throw "Key was not generated with the same crypto context";
}
```

**Sources:** [src/pke/include/cryptocontext.h L279-L361](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L279-L361)

---

## Operation Variants Summary

### EvalAdd Variants

| Method | First Operand | Second Operand | Return Type | Scheme Support |
| --- | --- | --- | --- | --- |
| `EvalAdd` | `ConstCiphertext<Element>&` | `ConstCiphertext<Element>&` | `Ciphertext<Element>` | All |
| `EvalAddInPlace` | `Ciphertext<Element>&` | `ConstCiphertext<Element>&` | `void` | All |
| `EvalAdd` | `ConstCiphertext<Element>&` | `ConstPlaintext&` | `Ciphertext<Element>` | All |
| `EvalAddInPlace` | `Ciphertext<Element>&` | `ConstPlaintext&` | `void` | All |
| `EvalAdd` | `ConstCiphertext<Element>&` | `double` | `Ciphertext<Element>` | CKKS |
| `EvalAddInPlace` | `Ciphertext<Element>&` | `double` | `void` | CKKS |
| `EvalAdd` | `ConstCiphertext<Element>&` | `std::complex<double>` | `Ciphertext<Element>` | CKKS |
| `EvalAddInPlace` | `Ciphertext<Element>&` | `std::complex<double>` | `void` | CKKS |
| `EvalAddInPlace` | `Ciphertext<Element>&` | `NativeInteger` | `void` | BFV/BGV |

### EvalMult Variants

| Method | First Operand | Second Operand | Third Operand | Return Type |
| --- | --- | --- | --- | --- |
| `EvalMult` | `ConstCiphertext<Element>&` | `ConstCiphertext<Element>&` | - | `Ciphertext<Element>` |
| `EvalMult` | `ConstCiphertext<Element>&` | `ConstCiphertext<Element>&` | `EvalKey<Element>` | `Ciphertext<Element>` |
| `EvalMultInPlace` | `Ciphertext<Element>&` | `ConstCiphertext<Element>&` | `EvalKey<Element>` | `void` |
| `EvalMult` | `ConstCiphertext<Element>&` | `ConstPlaintext&` | - | `Ciphertext<Element>` |
| `EvalMultInPlace` | `Ciphertext<Element>&` | `ConstPlaintext&` | - | `void` |
| `EvalMult` | `ConstCiphertext<Element>&` | `double` | - | `Ciphertext<Element>` |
| `EvalMultInPlace` | `Ciphertext<Element>&` | `double` | - | `void` |
| `MultByInteger` | `ConstCiphertext<Element>&` | `uint64_t` | - | `Ciphertext<Element>` |

**Note:** The constant/scalar variants (`double`, `std::complex<double>`, `uint64_t`) are optimized operations that don't increase ciphertext depth or require relinearization.

**Sources:** [src/pke/include/schemebase/base-scheme.h L360-L623](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h#L360-L623)

 [src/pke/include/schemebase/base-leveledshe.h L95-L400](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-leveledshe.h#L95-L400)

---

## Mutable vs. Immutable Operations

OpenFHE provides both immutable and mutable variants of operations:

### Immutable Operations

* **Methods:** `EvalAdd`, `EvalSub`, `EvalMult`
* **Behavior:** Input ciphertexts are not modified; returns a new result
* **Use case:** When you need to preserve original ciphertexts

### In-Place Operations

* **Methods:** `EvalAddInPlace`, `EvalSubInPlace`, `EvalMultInPlace`
* **Behavior:** First operand is modified in-place
* **Use case:** Memory efficiency when input can be discarded

### Mutable Operations

* **Methods:** `EvalAddMutable`, `EvalSubMutable`, `EvalMultMutable`
* **Behavior:** Both inputs may be modified (level adjustments, rescaling)
* **Use case:** Automatic parameter alignment for RNS schemes

**Example Use Cases:**

```
// Immutable: preserves ct1 and ct2
auto result1 = cc->EvalAdd(ct1, ct2);

// In-place: modifies ct1
cc->EvalAddInPlace(ct1, ct2);  // ct1 now contains result

// Mutable: may modify both ct1 and ct2 (adjusting levels)
auto result3 = cc->EvalAddMutable(ct1, ct2);
```

**Sources:** [src/pke/lib/schemerns/rns-leveledshe.cpp L46-L176](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L46-L176)

 [src/pke/include/schemebase/base-leveledshe.h L116-L280](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-leveledshe.h#L116-L280)

---

## Performance Considerations

### Operation Complexity

| Operation | Ciphertext Size | Noise Growth | Requires Keys | Typical Cost |
| --- | --- | --- | --- | --- |
| `EvalAdd` | Unchanged | Minimal | No | O(n) polynomial ops |
| `EvalSub` | Unchanged | Minimal | No | O(n) polynomial ops |
| `EvalMult` (ciphertext) | 2→3→2 (with relin) | Significant | Yes (EvalMultKey) | O(n log n) + key switching |
| `EvalMult` (plaintext) | Unchanged | Moderate | No | O(n log n) |
| `EvalMult` (constant) | Unchanged | None | No | O(n) scalar multiplication |

### Optimization Tips

1. **Use Constant Multiplication:** When multiplying by known values, use `EvalMult(ct, constant)` instead of encrypting the constant first
2. **Batch Operations:** Use `EvalAddMany` for summing multiple ciphertexts (see [Advanced Operations](/pfsongzw/openfhe-development/9.2-summations-and-aggregations))
3. **Prefer In-Place:** Use `EvalAddInPlace` when the input can be modified
4. **Pre-generate Keys:** Generate all `EvalMultKey` during setup, not during computation

**Sources:** [src/pke/lib/schemebase/base-leveledshe.cpp L135-L199](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L135-L199)

 [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L116-L145](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L116-L145)