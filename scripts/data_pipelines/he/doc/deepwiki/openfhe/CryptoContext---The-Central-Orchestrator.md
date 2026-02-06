# CryptoContext - The Central Orchestrator

> **Relevant source files**
> * [src/pke/include/cryptocontext.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h)
> * [src/pke/include/schemebase/base-advancedshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-advancedshe.h)
> * [src/pke/include/schemebase/base-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-leveledshe.h)
> * [src/pke/include/schemebase/base-scheme.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h)
> * [src/pke/lib/cryptocontext.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp)
> * [src/pke/lib/schemebase/base-advancedshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-advancedshe.cpp)
> * [src/pke/lib/schemebase/base-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp)
> * [src/pke/lib/schemebase/base-scheme.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-scheme.cpp)

## Purpose and Scope

`CryptoContextImpl` is the primary entry point and orchestrator for all cryptographic operations in OpenFHE. It serves as a facade that unifies parameter management, scheme selection, key storage, and operation execution under a single, type-safe interface. This document explains the architecture, lifecycle, and responsibilities of CryptoContext.

For information about:

* Creating CryptoContext instances from parameters, see [Context Creation and Configuration](/pfsongzw/openfhe-development/2.1-context-creation-and-configuration)
* Key generation and the global key cache system, see [Key Generation and Management](/pfsongzw/openfhe-development/2.2-key-generation-and-management)
* Basic homomorphic operations, see [Basic Operations](/pfsongzw/openfhe-development/2.3-basic-operations)
* Specific scheme implementations (CKKS, BFV, BGV), see sections [4](/pfsongzw/openfhe-development/4-ckks-scheme-approximate-arithmetic), [5](/pfsongzw/openfhe-development/5-bfv-scheme-exact-integer-arithmetic), [6](/pfsongzw/openfhe-development/6-bgv-scheme-exact-integers-with-pre)
* Parameter configuration and validation, see [Parameter System](/pfsongzw/openfhe-development/3-parameter-system)

---

## Architecture Overview

```mermaid
flowchart TD

subgraph Concrete_Schemes ["Concrete Schemes"]
end

subgraph Scheme_Layer ["Scheme Layer"]
end

subgraph Static_Key_Storage ["Static Key Storage"]
end

subgraph CryptoContext_Layer ["CryptoContext Layer"]
end

subgraph User_Layer ["User Layer"]
end

App["Application Code"]
CCParams["CCParams<CKKS/BFV/BGV>"]
GenContext["GenCryptoContext()"]
CryptoContext["CryptoContextImpl<Element>"]
m_params["m_paramsCryptoParametersBase"]
m_scheme["m_schemeSchemeBase"]
m_schemeId["m_schemeIdSCHEME enum"]
m_keyGenLevel["m_keyGenLeveluint32_t"]
s_evalMultKeyMap["s_evalMultKeyMapmap<keyTag, vector<EvalKey>>"]
s_evalAutomorphismKeyMap["s_evalAutomorphismKeyMapmap<keyTag, map<index, EvalKey>>"]
SchemeBase["SchemeBase<Element>"]
m_PKE["m_PKE"]
m_KeySwitch["m_KeySwitch"]
m_LeveledSHE["m_LeveledSHE"]
m_AdvancedSHE["m_AdvancedSHE"]
m_Multiparty["m_Multiparty"]
m_FHE["m_FHE"]
CKKSRNS["SchemeCKKSRNS"]
BFVRNS["SchemeBFVRNS"]
BGVRNS["SchemeBGVRNS"]

    App --> CCParams
    CCParams --> GenContext
    GenContext --> CryptoContext
    SchemeBase --> CKKSRNS
    SchemeBase --> BFVRNS
    SchemeBase --> BGVRNS
```

**CryptoContextImpl Structure and Responsibilities**

The `CryptoContextImpl` template class manages three primary responsibilities:

1. **Parameter Management**: Stores and provides access to `m_params` containing cryptographic parameters
2. **Scheme Coordination**: Delegates operations to the appropriate `m_scheme` implementation
3. **Key Management**: Maintains static global caches for evaluation keys indexed by `keyTag`

**Sources:**

* [src/pke/include/cryptocontext.h L84-L552](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L84-L552)
* [src/pke/include/schemebase/base-scheme.h L72-L164](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h#L72-L164)

---

## Core Data Members

```mermaid
flowchart TD

subgraph Static_Key_Maps ["Static Key Maps"]
end

subgraph CryptoContextImpl_Private_Members ["CryptoContextImpl Private Members"]
end

m_params["m_paramsshared_ptr<CryptoParametersBase>Line 265"]
m_scheme["m_schemeshared_ptr<SchemeBase>Line 267"]
m_schemeId["m_schemeIdSCHEME enumLine 269"]
m_keyGenLevel["m_keyGenLeveluint32_tLine 271"]
s_evalMultKeyMap["s_evalMultKeyMapmap<string, vector<EvalKey>>Line 259"]
s_evalAutomorphismKeyMap["s_evalAutomorphismKeyMapmap<string, shared_ptr<map<uint32_t, EvalKey>>>Line 261"]
ParamsContent["• Element parameters• Encoding parameters• Scaling factors• Security level"]
SchemeContent["• PKE operations• KeySwitch operations• LeveledSHE operations• AdvancedSHE operations• Multiparty operations"]
MultKeyStructure["keyTag → [EvalKey0, EvalKey1, ...]Used for relinearization"]
AutoKeyStructure["keyTag → {index → EvalKey}Used for rotations/automorphisms"]
```

**Member Descriptions**

| Member | Type | Purpose |
| --- | --- | --- |
| `m_params` | `shared_ptr<CryptoParametersBase<Element>>` | Stores RNS parameters, moduli chain, encoding parameters, and security settings |
| `m_scheme` | `shared_ptr<SchemeBase<Element>>` | Polymorphic scheme implementation (CKKS/BFV/BGV) that executes operations |
| `m_schemeId` | `SCHEME` | Enum identifier (CKKS_SCHEME, BFV_SCHEME, BGV_SCHEME) for runtime checks |
| `m_keyGenLevel` | `uint32_t` | Level at which keys were generated, used for key switching operations |
| `s_evalMultKeyMap` | `static map<string, vector<EvalKey<Element>>>` | Global cache mapping keyTag to relinearization keys |
| `s_evalAutomorphismKeyMap` | `static map<string, shared_ptr<map<uint32_t, EvalKey<Element>>>>` | Global cache mapping keyTag to rotation/automorphism keys by index |

**Sources:**

* [src/pke/include/cryptocontext.h L259-L271](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L259-L271)
* [src/pke/lib/cryptocontext.cpp L45-L49](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L45-L49)

---

## Context Creation Workflow

```mermaid
flowchart TD

User["User Application"]
CreateParams["Create CCParams<Scheme>Set parameters"]
GenCrypto["Call GenCryptoContext(params)"]
Validate["validateParametersForCryptocontext()Check constraints"]
CheckRingDim["Ring dimensionpower of 2?"]
CheckDepth["Multiplicative depthfeasible?"]
CheckSecurity["Security levelvalid?"]
CreateCryptoParams["Create CryptoParametersRNS/RLWE parameters"]
ThrowError["OPENFHE_THROWerror"]
InstantiateScheme["Instantiate SchemeBaseCKKS/BFV/BGV"]
Constructor["CryptoContextImpl constructorLines 531-552"]
SetMembers["Set m_params, m_scheme,m_schemeId, m_keyGenLevel"]
RegisterContext["Register inCryptoContextFactory"]
ReturnContext["Return CryptoContext"]
EnableFeatures["User calls Enable()PKE | KEYSWITCH | LEVELEDSHE | ..."]
ReadyContext["CryptoContext Ready"]

    User --> CreateParams
    CreateParams --> GenCrypto
    GenCrypto --> Validate
    Validate --> CheckRingDim
    Validate --> CheckDepth
    Validate --> CheckSecurity
    CheckRingDim --> CreateCryptoParams
    CheckDepth --> CreateCryptoParams
    CheckSecurity --> CreateCryptoParams
    CheckRingDim --> ThrowError
    CheckDepth --> ThrowError
    CheckSecurity --> ThrowError
    CreateCryptoParams --> InstantiateScheme
    InstantiateScheme --> Constructor
    Constructor --> SetMembers
    SetMembers --> RegisterContext
    RegisterContext --> ReturnContext
    ReturnContext --> EnableFeatures
    EnableFeatures --> ReadyContext
```

**Constructor Signatures**

```
// From raw pointers
CryptoContextImpl(CryptoParametersBase<Element>* params = nullptr, 
                  SchemeBase<Element>* scheme = nullptr,
                  SCHEME schemeId = SCHEME::INVALID_SCHEME)

// From shared pointers  
CryptoContextImpl(std::shared_ptr<CryptoParametersBase<Element>> params,
                  std::shared_ptr<SchemeBase<Element>> scheme, 
                  SCHEME schemeId = SCHEME::INVALID_SCHEME)
```

The constructors initialize `m_params`, `m_scheme`, and `m_schemeId`, and set `m_keyGenLevel` to 0. The actual context is typically created via `GenCryptoContext()` helper functions, not by direct constructor invocation.

**Sources:**

* [src/pke/include/cryptocontext.h L531-L563](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L531-L563)
* Diagram references validation flow mentioned in high-level overview

---

## Static Key Cache System

```mermaid
flowchart TD

subgraph Key_Cache_Management ["Key Cache Management"]
end

subgraph Key_Retrieval_Flow ["Key Retrieval Flow"]
end

subgraph Key_Generation_Flow ["Key Generation Flow"]
end

ClearOps["Clear Operations"]
ClearAllMult["ClearEvalMultKeys()"]
ClearTagMult["ClearEvalMultKeys(keyTag)"]
ClearContextMult["ClearEvalMultKeys(cc)"]
ClearAllAuto["ClearEvalAutomorphismKeys()"]
ClearTagAuto["ClearEvalAutomorphismKeys(keyTag)"]
ClearContextAuto["ClearEvalAutomorphismKeys(cc)"]
Operation["EvalMult/EvalRotate/EvalSum"]
GetTag["Extract ciphertext->GetKeyTag()"]
LookupMultKey["GetEvalMultKeyVector(keyTag)"]
LookupAutoKey["GetEvalAutomorphismKeyMap(keyTag)"]
CheckMultExists["Key exists?"]
ReturnMultKey["Return vector"]
ThrowMultError["OPENFHE_THROW"]
CheckAutoExists["Key exists?"]
ReturnAutoKey["Return map"]
ThrowAutoError["OPENFHE_THROW"]
PrivateKey["PrivateKeywith keyTag"]
EvalMultKeyGen["EvalMultKeyGen(privateKey)"]
EvalAutomorphismKeyGen["EvalAutomorphismKeyGen(privateKey, indices)"]
CheckMultCache["Key exists ins_evalMultKeyMap?"]
GenMultKey["Generate new keyvia m_scheme"]
SkipMultGen["Skip generation"]
InsertMult["s_evalMultKeyMap[keyTag] = keys"]
GenAutoKeys["Generate keys for indicesvia m_scheme"]
InsertAuto["s_evalAutomorphismKeyMap[keyTag] = keyMap"]

    ClearOps --> ClearAllMult
    ClearOps --> ClearTagMult
    ClearOps --> ClearContextMult
    ClearOps --> ClearAllAuto
    ClearOps --> ClearTagAuto
    ClearOps --> ClearContextAuto
    Operation --> GetTag
    GetTag --> LookupMultKey
    GetTag --> LookupAutoKey
    LookupMultKey --> CheckMultExists
    CheckMultExists --> ReturnMultKey
    CheckMultExists --> ThrowMultError
    LookupAutoKey --> CheckAutoExists
    CheckAutoExists --> ReturnAutoKey
    CheckAutoExists --> ThrowAutoError
    PrivateKey --> EvalMultKeyGen
    PrivateKey --> EvalAutomorphismKeyGen
    EvalMultKeyGen --> CheckMultCache
    CheckMultCache --> GenMultKey
    CheckMultCache --> SkipMultGen
    GenMultKey --> InsertMult
    EvalAutomorphismKeyGen --> GenAutoKeys
    GenAutoKeys --> InsertAuto
```

**Key Cache Operations Reference**

| Operation | Method | Purpose |
| --- | --- | --- |
| **Generate Mult Key** | `EvalMultKeyGen(privateKey)` | Creates relinearization key and stores in `s_evalMultKeyMap[keyTag]` |
| **Generate Auto Keys** | `EvalAtIndexKeyGen(privateKey, indexList)` | Creates rotation keys for specified indices |
| **Retrieve Mult Key** | `GetEvalMultKeyVector(keyTag)` | Returns vector of relinearization keys or throws if not found |
| **Retrieve Auto Keys** | `GetEvalAutomorphismKeyMap(keyTag)` | Returns map of rotation keys or throws if not found |
| **Insert Mult Key** | `InsertEvalMultKey(keyVec, keyTag)` | Manually adds keys to cache (for deserialization) |
| **Insert Auto Keys** | `InsertEvalAutomorphismKey(keyMap, keyTag)` | Manually adds keys to cache (for deserialization) |
| **Clear All** | `ClearEvalMultKeys()` / `ClearEvalAutomorphismKeys()` | Removes all keys from cache |
| **Clear by Tag** | `ClearEvalMultKeys(keyTag)` | Removes keys for specific keyTag |
| **Clear by Context** | `ClearEvalMultKeys(cc)` | Removes all keys belonging to a specific context |

**Key Cache Implementation Details**

The static maps are defined at class scope and instantiated in the implementation file:

```
// From cryptocontext.cpp
template <typename Element>
std::map<std::string, std::vector<EvalKey<Element>>> 
    CryptoContextImpl<Element>::s_evalMultKeyMap{};

template <typename Element>
std::map<std::string, std::shared_ptr<std::map<uint32_t, EvalKey<Element>>>>
    CryptoContextImpl<Element>::s_evalAutomorphismKeyMap{};
```

Keys are indexed by `keyTag`, which is a string identifier associated with the secret key. This allows multiple contexts to share keys if they use the same `keyTag`, or to isolate keys by using different tags.

**Sources:**

* [src/pke/include/cryptocontext.h L259-L261](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L259-L261)
* [src/pke/lib/cryptocontext.cpp L45-L362](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L45-L362)

---

## Operation Delegation Pattern

```mermaid
flowchart TD

subgraph Implementation_Layer ["Implementation Layer"]
end

subgraph SchemeBase_Layer ["SchemeBase Layer"]
end

subgraph CryptoContext_Facade ["CryptoContext Facade"]
end

subgraph User_Level ["User Level"]
end

UserCode["User Code"]
CallEncrypt["cc->Encrypt(plaintext, publicKey)"]
CallEvalAdd["cc->EvalAdd(ct1, ct2)"]
CallEvalMult["cc->EvalMult(ct1, ct2, evalKey)"]
CallEvalRotate["cc->EvalAtIndex(ct, index)"]
CryptoContext["CryptoContextImpl"]
CCEncrypt["Encrypt()"]
CCEvalAdd["EvalAdd()"]
CCEvalMult["EvalMult()"]
CCEvalAtIndex["EvalAtIndex()"]
ValidateEncrypt["ValidateKey()Type checking"]
ValidateCT["ValidateCiphertext()TypeCheck()"]
GetScheme1["GetScheme()"]
GetScheme2["GetScheme()"]
DelegateEncrypt["m_scheme->Encrypt()"]
DelegateAdd["m_scheme->EvalAdd()"]
DelegateMult["m_scheme->EvalMult()"]
DelegateRotate["m_scheme->EvalAutomorphism()"]
SchemeBase["SchemeBase<Element>"]
VerifyPKE["VerifyPKEEnabled()"]
VerifyLeveledSHE["VerifyLeveledSHEEnabled()"]
CallPKE["m_PKE->Encrypt()"]
CallLeveled["m_LeveledSHE->EvalAdd()m_LeveledSHE->EvalMult()"]
CallLeveled2["m_LeveledSHE->EvalAutomorphism()"]
PKEImpl["PKEBase implementationCKKS/BFV/BGV specific"]
LeveledImpl["LeveledSHEBase implementationCKKS/BFV/BGV specific"]

    UserCode --> CallEncrypt
    UserCode --> CallEvalAdd
    UserCode --> CallEvalMult
    UserCode --> CallEvalRotate
    CallEncrypt --> CCEncrypt
    CallEvalAdd --> CCEvalAdd
    CallEvalMult --> CCEvalMult
    CallEvalRotate --> CCEvalAtIndex
    CCEncrypt --> ValidateEncrypt
    CCEvalAdd --> ValidateCT
    CCEvalMult --> ValidateCT
    CCEvalAtIndex --> ValidateCT
    ValidateEncrypt --> GetScheme1
    ValidateCT --> GetScheme2
    GetScheme1 --> DelegateEncrypt
    GetScheme2 --> DelegateAdd
    GetScheme2 --> DelegateMult
    GetScheme2 --> DelegateRotate
    DelegateEncrypt --> VerifyPKE
    DelegateAdd --> VerifyLeveledSHE
    DelegateMult --> VerifyLeveledSHE
    DelegateRotate --> VerifyLeveledSHE
    VerifyPKE --> CallPKE
    VerifyLeveledSHE --> CallLeveled
    VerifyLeveledSHE --> CallLeveled2
    CallPKE --> PKEImpl
    CallLeveled --> LeveledImpl
    CallLeveled2 --> LeveledImpl
```

**Delegation Flow Pattern**

All operations in CryptoContext follow this pattern:

1. **User calls CryptoContext method**: e.g., `cc->EvalMult(ct1, ct2, evalKey)`
2. **CryptoContext validates inputs**: Using `TypeCheck()`, `ValidateKey()`, `ValidateCiphertext()`
3. **CryptoContext delegates to scheme**: Via `GetScheme()->OperationName()`
4. **SchemeBase verifies feature enabled**: Using `VerifyLeveledSHEEnabled()` etc.
5. **SchemeBase delegates to component**: Via `m_LeveledSHE->OperationName()`
6. **Component implementation executes**: Scheme-specific (CKKS/BFV/BGV) logic runs

**Example: EvalMult Delegation**

```
// CryptoContext wrapper (cryptocontext.h:1289-1293)
template <typename Element>
Ciphertext<Element> CryptoContextImpl<Element>::EvalMult(
    ConstCiphertext<Element>& ct1, ConstCiphertext<Element>& ct2, 
    const EvalKey<Element> ek) const {
    TypeCheck(ct1, ct2);  // Validate compatibility
    ValidateKey(ek);      // Validate evaluation key
    return GetScheme()->EvalMult(ct1, ct2, ek);  // Delegate
}

// SchemeBase wrapper (base-scheme.h:517-521)
virtual Ciphertext<Element> EvalMult(
    ConstCiphertext<Element>& ct1, ConstCiphertext<Element>& ct2,
    const EvalKey<Element> evalKey) const {
    VerifyLeveledSHEEnabled(__func__);  // Check feature enabled
    return m_LeveledSHE->EvalMult(ct1, ct2, evalKey);  // Delegate
}

// LeveledSHEBase implementation (base-leveledshe.cpp:182-199)
Ciphertext<Element> LeveledSHEBase<Element>::EvalMult(
    ConstCiphertext<Element>& ct1, ConstCiphertext<Element>& ct2,
    const EvalKey<Element> evalKey) const {
    auto ciphertext = EvalMult(ct1, ct2);  // Tensor product
    // Key switching to reduce back to 2 elements
    auto ab = ciphertext->GetCryptoContext()->GetScheme()->KeySwitchCore(cv[2], evalKey);
    cv[0] += (*ab)[0];
    cv[1] += (*ab)[1];
    cv.resize(2);
    return ciphertext;
}
```

**Sources:**

* [src/pke/include/cryptocontext.h L1289-L1295](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L1289-L1295)
* [src/pke/include/schemebase/base-scheme.h L517-L521](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h#L517-L521)
* [src/pke/lib/schemebase/base-leveledshe.cpp L182-L199](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L182-L199)

---

## Type Safety and Validation

```mermaid
flowchart TD

subgraph ValidateKey_Checks ["ValidateKey Checks"]
end

subgraph TypeCheck_Ciphertext_Pair ["TypeCheck Ciphertext Pair"]
end

subgraph Validation_Methods ["Validation Methods"]
end

TypeCheckCT["TypeCheck(ct1, ct2)"]
TypeCheckPT["TypeCheck(ct, plaintext)"]
ValidateKey["ValidateKey(key)"]
ValidateCT["ValidateCiphertext(ct)"]
VerifyCKKS["VerifyCKKSScheme(func)"]
CheckNull1["ct == nullptr?"]
ThrowNull["OPENFHE_THROW'Null Ciphertext'"]
CheckContext1["ct1->GetCryptoContext()== this?"]
ThrowContext["OPENFHE_THROW'Wrong CryptoContext'"]
CheckMatch["ct1->GetCryptoContext()== ct2->GetCryptoContext()?"]
ThrowMismatch["OPENFHE_THROW'Different contexts'"]
CheckKeyTag["ct1->GetKeyTag()== ct2->GetKeyTag()?"]
ThrowKeyTag["OPENFHE_THROW'Different keys'"]
CheckEncoding["ct1->GetEncodingType()== ct2->GetEncodingType()?"]
ThrowEncoding["OPENFHE_THROW'Encoding mismatch'"]
ValidationPass["Validation Passed"]
KeyNull["key == nullptr?"]
ThrowKeyNull["OPENFHE_THROW'Key is nullptr'"]
KeyContext["key->GetCryptoContext()!= this?"]
ThrowKeyContext["OPENFHE_THROW'Wrong crypto context'"]
KeyValid["Key Valid"]

    TypeCheckCT --> CheckNull1
    CheckNull1 --> ThrowNull
    CheckNull1 --> CheckContext1
    CheckContext1 --> ThrowContext
    CheckContext1 --> CheckMatch
    CheckMatch --> ThrowMismatch
    CheckMatch --> CheckKeyTag
    CheckKeyTag --> ThrowKeyTag
    CheckKeyTag --> CheckEncoding
    CheckEncoding --> ThrowEncoding
    CheckEncoding --> ValidationPass
    ValidateKey --> KeyNull
    KeyNull --> ThrowKeyNull
    KeyNull --> KeyContext
    KeyContext --> ThrowKeyContext
    KeyContext --> KeyValid
```

**Validation Method Implementations**

| Method | Location | Purpose | Checks Performed |
| --- | --- | --- | --- |
| `TypeCheck(ct1, ct2)` | [cryptocontext.h L279-L304](https://github.com/pfsongzw/openfhe-development/blob/d8676598/cryptocontext.h#L279-L304) | Validates two ciphertexts are compatible | Non-null, same context, same keyTag, same encoding |
| `TypeCheck(ct, pt)` | [cryptocontext.h L312-L333](https://github.com/pfsongzw/openfhe-development/blob/d8676598/cryptocontext.h#L312-L333) | Validates ciphertext and plaintext compatibility | Non-null, correct context, matching encoding |
| `ValidateKey(key)` | [cryptocontext.h L340-L349](https://github.com/pfsongzw/openfhe-development/blob/d8676598/cryptocontext.h#L340-L349) | Validates key belongs to this context | Non-null, correct context |
| `ValidateCiphertext(ct)` | [cryptocontext.h L351-L361](https://github.com/pfsongzw/openfhe-development/blob/d8676598/cryptocontext.h#L351-L361) | Validates single ciphertext | Non-null, correct context |
| `VerifyCKKSScheme(func)` | [cryptocontext.h L94-L102](https://github.com/pfsongzw/openfhe-development/blob/d8676598/cryptocontext.h#L94-L102) | Ensures scheme is CKKS | Checks `m_schemeId` is CKKS_SCHEME |

**Example Type Check Flow**

```
// From cryptocontext.h:279-304
void TypeCheck(ConstCiphertext<Element>& a, ConstCiphertext<Element>& b, 
               CALLER_INFO_ARGS_HDR) const {
    if (a == nullptr || b == nullptr) {
        std::string errorMsg(std::string("Null Ciphertext") + CALLER_INFO);
        OPENFHE_THROW(errorMsg);
    }
    if (a->GetCryptoContext().get() != this) {
        std::string errorMsg(std::string("Ciphertext was not created in this CryptoContext") 
                             + CALLER_INFO);
        OPENFHE_THROW(errorMsg);
    }
    if (a->GetCryptoContext() != b->GetCryptoContext()) {
        std::string errorMsg(std::string("Ciphertexts were not created in the same CryptoContext") 
                             + CALLER_INFO);
        OPENFHE_THROW(errorMsg);
    }
    if (a->GetKeyTag() != b->GetKeyTag()) {
        std::string errorMsg(std::string("Ciphertexts were not encrypted with same keys") 
                             + CALLER_INFO);
        OPENFHE_THROW(errorMsg);
    }
    if (a->GetEncodingType() != b->GetEncodingType()) {
        std::stringstream ss;
        ss << "Ciphertext encoding types " << a->GetEncodingType();
        ss << " and " << b->GetEncodingType();
        ss << " do not match" << CALLER_INFO;
        OPENFHE_THROW(ss.str());
    }
}
```

These validation methods ensure type safety at runtime and provide clear error messages when operations are attempted on incompatible objects.

**Sources:**

* [src/pke/include/cryptocontext.h L279-L361](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L279-L361)

---

## Feature Enablement System

```mermaid
flowchart TD

subgraph Feature_Verification ["Feature Verification"]
end

subgraph Feature_Flag_System ["Feature Flag System"]
end

subgraph SchemeBase_Feature_Components ["SchemeBase Feature Components"]
end

Operation["Operation Called"]
Verify["VerifyXXXEnabled(func)"]
CheckPtr["m_XXX != nullptr?"]
ThrowNotEnabled["OPENFHE_THROW'Feature not enabled'"]
ProceedOp["Proceed with operation"]
EnableMask["Enable(uint32_t mask)"]
CheckPKE["mask & PKE?"]
CheckKS["mask & KEYSWITCH?"]
CheckLS["mask & LEVELEDSHE?"]
CheckAS["mask & ADVANCEDSHE?"]
CheckMP["mask & MULTIPARTY?"]
CheckFHE["mask & FHE?"]
EnablePKE["Enable(PKE)Instantiate m_PKE"]
EnableKS["Enable(KEYSWITCH)Instantiate m_KeySwitch"]
EnableLS["Enable(LEVELEDSHE)Instantiate m_LeveledSHE"]
EnableAS["Enable(ADVANCEDSHE)Instantiate m_AdvancedSHE"]
EnableMP["Enable(MULTIPARTY)Instantiate m_Multiparty"]
EnableFHE["Enable(FHE)Instantiate m_FHE"]
SchemeBase["SchemeBase<Element>"]
m_PKE["m_PKEshared_ptr<PKEBase>"]
m_KeySwitch["m_KeySwitchshared_ptr<KeySwitchBase>"]
m_LeveledSHE["m_LeveledSHEshared_ptr<LeveledSHEBase>"]
m_AdvancedSHE["m_AdvancedSHEshared_ptr<AdvancedSHEBase>"]
m_Multiparty["m_Multipartyshared_ptr<MultipartyBase>"]
m_PRE["m_PREshared_ptr<PREBase>"]
m_FHE["m_FHEshared_ptr<FHEBase>"]
m_SchemeSwitch["m_SchemeSwitchshared_ptr<SchemeSwitchBase>"]

    Operation --> Verify
    Verify --> CheckPtr
    CheckPtr --> ThrowNotEnabled
    CheckPtr --> ProceedOp
    EnableMask --> CheckPKE
    EnableMask --> CheckKS
    EnableMask --> CheckLS
    EnableMask --> CheckAS
    EnableMask --> CheckMP
    EnableMask --> CheckFHE
    CheckPKE --> EnablePKE
    CheckKS --> EnableKS
    CheckLS --> EnableLS
    CheckAS --> EnableAS
    CheckMP --> EnableMP
    CheckFHE --> EnableFHE
```

**PKESchemeFeature Enumeration**

```
// Feature flags (constants.h)
enum PKESchemeFeature {
    PKE          = 0x01,  // Basic encryption/decryption
    KEYSWITCH    = 0x02,  // Key switching operations
    LEVELEDSHE   = 0x04,  // Add/Mult/ModReduce
    ADVANCEDSHE  = 0x08,  // Rotations/Sum/InnerProduct
    PRE          = 0x10,  // Proxy re-encryption
    MULTIPARTY   = 0x20,  // Threshold/multiparty operations
    FHE          = 0x40,  // Bootstrapping
    SCHEMESWITCH = 0x80   // CKKS ↔ FHEW switching
};
```

**Enable Implementation Pattern**

The `Enable()` method in SchemeBase checks feature flags and calls scheme-specific `Enable(PKESchemeFeature)` methods:

```
// From base-scheme.h:97-114
void Enable(uint32_t mask) {
    if (mask & PKE)
        Enable(PKE);
    if (mask & KEYSWITCH)
        Enable(KEYSWITCH);
    if (mask & LEVELEDSHE)
        Enable(LEVELEDSHE);
    if (mask & ADVANCEDSHE)
        Enable(ADVANCEDSHE);
    if (mask & PRE)
        Enable(PRE);
    if (mask & MULTIPARTY)
        Enable(MULTIPARTY);
    if (mask & FHE)
        Enable(FHE);
    if (mask & SCHEMESWITCH)
        Enable(SCHEMESWITCH);
}
```

Each feature has a corresponding verification method that checks if the component is initialized:

```
// From base-scheme.h:137-158
bool IsFeatureEnabled(PKESchemeFeature feature) {
    switch (feature) {
        case PKE:
            return (m_PKE != nullptr);
        case KEYSWITCH:
            return (m_KeySwitch != nullptr);
        case LEVELEDSHE:
            return (m_LeveledSHE != nullptr);
        case ADVANCEDSHE:
            return (m_AdvancedSHE != nullptr);
        // ... etc
    }
}
```

**Common Feature Combinations**

| Use Case | Features to Enable | Typical Operations |
| --- | --- | --- |
| Basic arithmetic | `PKE \| KEYSWITCH \| LEVELEDSHE` | Encrypt, Decrypt, EvalAdd, EvalMult with relinearization |
| Advanced operations | `PKE \| KEYSWITCH \| LEVELEDSHE \| ADVANCEDSHE` | Above + EvalRotate, EvalSum, EvalInnerProduct |
| Multiparty computation | `PKE \| KEYSWITCH \| LEVELEDSHE \| MULTIPARTY` | MultipartyKeyGen, MultipartyDecryptFusion |
| Bootstrapping | `PKE \| KEYSWITCH \| LEVELEDSHE \| ADVANCEDSHE \| FHE` | EvalBootstrap (CKKS only) |
| Scheme switching | `PKE \| KEYSWITCH \| LEVELEDSHE \| ADVANCEDSHE \| SCHEMESWITCH` | CKKS ↔ FHEW conversion |

**Sources:**

* [src/pke/include/schemebase/base-scheme.h L97-L158](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h#L97-L158)

---

## Advanced Operations with Key Retrieval

```mermaid
flowchart TD

subgraph EvalInnerProduct_Operation ["EvalInnerProduct Operation"]
end

subgraph EvalAtIndex_Operation ["EvalAtIndex Operation"]
end

subgraph EvalSum_Operation ["EvalSum Operation"]
end

UserCallIP["cc->EvalInnerProduct(ct1, ct2, batchSize)"]
ValidateCT3["ValidateCiphertext(ct1, ct2)"]
GetKeys["GetEvalAutomorphismKeyMap(keyTag)GetEvalMultKeyVector(keyTag)"]
DelegateMult["GetScheme()->EvalMult(ct1, ct2, evalMultKey)"]
DelegateSum2["GetScheme()->EvalSum(result, batchSize, evalSumKeys)"]
UserCallRotate["cc->EvalAtIndex(ciphertext, index)"]
ValidateCT2["ValidateCiphertext(ciphertext)"]
CheckZero["index == 0?"]
ReturnClone["Return ciphertext->Clone()"]
GetKeyTag2["keyTag = ciphertext->GetKeyTag()"]
GetAutoMap2["GetEvalAutomorphismKeyMap(keyTag)"]
FindAutoIndex["FindAutomorphismIndex(index, M)"]
LookupKey["evalKeys.find(autoIndex)"]
ThrowNoKeys2["OPENFHE_THROW'Key for index not found'"]
DelegateRotate["GetScheme()->EvalAtIndex(ct, index, evalKeys)"]
UserCallSum["cc->EvalSum(ciphertext, batchSize)"]
ValidateCT1["ValidateCiphertext(ciphertext)"]
GetKeyTag1["keyTag = ciphertext->GetKeyTag()"]
GetAutoMap["GetEvalAutomorphismKeyMap(keyTag)"]
CheckAutoKeys["Keys found?"]
ThrowNoKeys1["OPENFHE_THROW'Keys not generated'"]
DelegateSum["GetScheme()->EvalSum(ct, batchSize, evalKeys)"]
LogDepthSum["Logarithmic depth rotations+ additions"]

    UserCallIP --> ValidateCT3
    ValidateCT3 --> GetKeys
    GetKeys --> DelegateMult
    DelegateMult --> DelegateSum2
    UserCallRotate --> ValidateCT2
    ValidateCT2 --> CheckZero
    CheckZero --> ReturnClone
    CheckZero --> GetKeyTag2
    GetKeyTag2 --> GetAutoMap2
    GetAutoMap2 --> FindAutoIndex
    FindAutoIndex --> LookupKey
    LookupKey --> ThrowNoKeys2
    LookupKey --> DelegateRotate
    UserCallSum --> ValidateCT1
    ValidateCT1 --> GetKeyTag1
    GetKeyTag1 --> GetAutoMap
    GetAutoMap --> CheckAutoKeys
    CheckAutoKeys --> ThrowNoKeys1
    CheckAutoKeys --> DelegateSum
    DelegateSum --> LogDepthSum
```

**Key Retrieval Pattern**

All advanced operations that require evaluation keys follow this pattern:

1. Validate input ciphertext(s)
2. Extract `keyTag` from ciphertext
3. Retrieve appropriate keys from static cache using keyTag
4. Verify keys exist (throw if not)
5. Delegate to scheme with keys as parameters

**Example: EvalSum Implementation**

```
// From cryptocontext.cpp:365-370
template <typename Element>
Ciphertext<Element> CryptoContextImpl<Element>::EvalSum(
    ConstCiphertext<Element>& ciphertext, uint32_t batchSize) const {
    ValidateCiphertext(ciphertext);
    // Retrieve automorphism keys from static cache using keyTag
    auto&& evalSumKeys = CryptoContextImpl<Element>::GetEvalAutomorphismKeyMap(
        ciphertext->GetKeyTag());
    // Delegate to scheme implementation
    return GetScheme()->EvalSum(ciphertext, batchSize, evalSumKeys);
}

// From cryptocontext.cpp:390-398
template <typename Element>
Ciphertext<Element> CryptoContextImpl<Element>::EvalAtIndex(
    ConstCiphertext<Element>& ciphertext, int32_t index) const {
    ValidateCiphertext(ciphertext);
    // Short-circuit for zero rotation
    if (0 == index)
        return ciphertext->Clone();
    // Retrieve automorphism keys
    auto&& evalAutomorphismKeys = CryptoContextImpl<Element>::GetEvalAutomorphismKeyMap(
        ciphertext->GetKeyTag());
    return GetScheme()->EvalAtIndex(ciphertext, index, evalAutomorphismKeys);
}
```

**Sources:**

* [src/pke/lib/cryptocontext.cpp L365-L430](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L365-L430)

---

## Serialization Support

```mermaid
flowchart TD

subgraph Serialization_Types ["Serialization Types"]
end

subgraph Deserialization_Operations ["Deserialization Operations"]
end

subgraph Serialization_Operations ["Serialization Operations"]
end

SerType["SerType enum"]
JSON["SerType::JSONHuman-readable"]
Binary["SerType::BINARYCompact binary"]
DeserContext["Deserialize CryptoContext"]
CreateContext["Create/retrieve contextfrom CryptoContextFactory"]
DeserMultKey["DeserializeEvalMultKey"]
DeserMultMap["Deserialize mapof mult keys"]
InsertMult["InsertEvalMultKeyinto s_evalMultKeyMap"]
DeserAutoKey["DeserializeEvalAutomorphismKey"]
DeserAutoMap["Deserialize mapof auto keys"]
InsertAuto["InsertEvalAutomorphismKeyinto s_evalAutomorphismKeyMap"]
SerializeContext["Serialize CryptoContext"]
SerContextAll["Serialize all contextsor by keyTag"]
SerializeMultKey["SerializeEvalMultKey"]
CheckKeyTag1["keyTag empty?"]
SerAllMult["Serialize all mult keysfrom s_evalMultKeyMap"]
SerTagMult["Serialize keys for keyTag"]
SerializeAutoKey["SerializeEvalAutomorphismKey"]
CheckKeyTag2["keyTag empty?"]
SerAllAuto["Serialize all auto keysfrom s_evalAutomorphismKeyMap"]
SerTagAuto["Serialize keys for keyTag"]

    SerType --> JSON
    SerType --> Binary
    DeserContext --> CreateContext
    DeserMultKey --> DeserMultMap
    DeserMultMap --> InsertMult
    DeserAutoKey --> DeserAutoMap
    DeserAutoMap --> InsertAuto
    SerializeContext --> SerContextAll
    SerializeMultKey --> CheckKeyTag1
    CheckKeyTag1 --> SerAllMult
    CheckKeyTag1 --> SerTagMult
    SerializeAutoKey --> CheckKeyTag2
    CheckKeyTag2 --> SerAllAuto
    CheckKeyTag2 --> SerTagAuto
```

**Serialization Method Signatures**

| Method | Template Parameter | Purpose |
| --- | --- | --- |
| `SerializeEvalMultKey<ST>(ostream, sertype, keyTag)` | `ST = SerType` | Serialize relinearization keys for keyTag (or all if empty) |
| `DeserializeEvalMultKey<ST>(istream, sertype)` | `ST = SerType` | Deserialize and insert relinearization keys into cache |
| `SerializeEvalAutomorphismKey<ST>(ostream, sertype, keyTag)` | `ST = SerType` | Serialize rotation keys for keyTag (or all if empty) |
| `DeserializeEvalAutomorphismKey<ST>(istream, sertype)` | `ST = SerType` | Deserialize and insert rotation keys into cache |

**Context-Specific Serialization**

You can also serialize keys for a specific CryptoContext instance:

```
// Serialize all mult keys belonging to a context
template <typename ST>
static bool SerializeEvalMultKey(std::ostream& ser, const ST& sertype, 
                                 const CryptoContext<Element> cc) {
    std::map<std::string, std::vector<EvalKey<Element>>> omap;
    for (const auto& [key, vec] : GetAllEvalMultKeys()) {
        if (vec[0]->GetCryptoContext() == cc) {
            omap[key] = vec;
        }
    }
    if (omap.size() == 0)
        return false;
    Serial::Serialize(omap, ser, sertype);
    return true;
}
```

**Serialization Workflow**

1. **Before serialization**: Generate all necessary keys (mult keys, rotation keys)
2. **Serialize context**: Save CryptoContext configuration
3. **Serialize keys**: Save evaluation keys by keyTag
4. **On deserialization**: CryptoContext is recreated or retrieved from factory
5. **Deserialize keys**: Keys are automatically inserted into static caches

**Sources:**

* [src/pke/include/cryptocontext.h L642-L899](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L642-L899)

---

## Summary

`CryptoContextImpl` serves as the unified interface for OpenFHE's homomorphic encryption operations. Key characteristics:

* **Facade Pattern**: Provides single entry point hiding scheme complexity
* **Static Key Management**: Global key caches indexed by keyTag enable key reuse
* **Type Safety**: Runtime validation ensures operations are performed on compatible objects
* **Feature-Based Architecture**: Components are enabled on-demand (PKE, LEVELEDSHE, ADVANCEDSHE, etc.)
* **Delegation Model**: All operations validated at context level, then delegated to scheme implementations
* **Scheme Agnostic**: Same API works for CKKS, BFV, and BGV with scheme-specific optimizations

The context lifecycle follows: Parameter creation → Validation → CryptoParameters instantiation → Scheme instantiation → Feature enablement → Key generation → Ready for operations.

For deeper exploration:

* Context creation details: [Context Creation and Configuration](/pfsongzw/openfhe-development/2.1-context-creation-and-configuration)
* Key generation specifics: [Key Generation and Management](/pfsongzw/openfhe-development/2.2-key-generation-and-management)
* Operation implementations: [Basic Operations](/pfsongzw/openfhe-development/2.3-basic-operations)
* Scheme-specific behavior: CKKS [#4](/pfsongzw/openfhe-development/4-ckks-scheme-approximate-arithmetic), BFV [#5](/pfsongzw/openfhe-development/5-bfv-scheme-exact-integer-arithmetic), BGV [#6](/pfsongzw/openfhe-development/6-bgv-scheme-exact-integers-with-pre)