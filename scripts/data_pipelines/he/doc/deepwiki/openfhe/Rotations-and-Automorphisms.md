# Rotations and Automorphisms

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

This document describes the **rotation and automorphism operations** in OpenFHE, which enable cyclic permutations of plaintext slots within encrypted ciphertexts. These operations are fundamental building blocks for advanced homomorphic computations such as summations, inner products, and matrix operations. For general homomorphic operations, see [Basic Operations](/pfsongzw/openfhe-development/2.3-basic-operations). For polynomial evaluation techniques, see [Polynomial and Function Evaluation](/pfsongzw/openfhe-development/9.3-polynomial-and-function-evaluation).

**Automorphisms** are ring transformations of the form X → X^i (mod Φ_m(X)) that permute plaintext slots according to the Galois group of the cyclotomic polynomial. **Rotations** are cyclic shifts of plaintext slots, implemented via specific automorphisms. These operations require **evaluation keys** (automorphism keys) that must be generated before use.

---

## Automorphism Fundamentals

### Ring Automorphisms and Slot Permutations

In schemes like CKKS, BFV, and BGV, plaintexts are encoded as vectors in multiple "slots" using the Chinese Remainder Theorem or canonical embedding. An automorphism X → X^i induces a permutation of these slots. The specific permutation depends on:

* **Cyclotomic order m**: Determines the ring structure
* **Index i**: The automorphism parameter (must be coprime to m)
* **Encoding type**: CKKS uses complex slots; BFV/BGV use integer slots

For **power-of-2 cyclotomics** (m = 2^k), rotations by r positions correspond to automorphism index i computed via `FindAutomorphismIndex(r, m)`. For **arbitrary cyclotomics**, the generator g must be specified in encoding parameters.

```mermaid
flowchart TD

subgraph Index_Computation ["Index Computation"]
end

subgraph Automorphism_Mapping ["Automorphism Mapping"]
end

subgraph Ciphertext_Space ["Ciphertext Space"]
end

CT["Ciphertext ct"]
EvalAuto["EvalAutomorphism(ct, i, key)"]
AutoKey["EvalAutomorphismKey[i]"]
RotCT["Rotated Ciphertext"]
Plaintext["Plaintext Vector[p0, p1, p2, ..., pn-1]"]
Rotated["Rotated Vector[p_σ(0), p_σ(1), ..., p_σ(n-1)]"]
RotIndex["Rotation Index r"]
CycOrder["Cyclotomic Order m"]
FindIndex["FindAutomorphismIndex(r, m)"]
AutoIndex["Automorphism Index i"]

    Plaintext --> Auto
    Auto --> Rotated
    RotIndex --> FindIndex
    CycOrder --> FindIndex
    FindIndex --> AutoIndex
    AutoIndex --> Auto
    CT --> EvalAuto
    AutoKey --> EvalAuto
    EvalAuto --> RotCT
```

**Sources:**

* [src/pke/lib/schemebase/base-leveledshe.cpp L389-L429](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L389-L429)
* [src/pke/lib/schemebase/base-leveledshe.cpp L473-L488](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L473-L488)

---

## Automorphism Key Generation

### EvalAutomorphismKeyGen

Automorphism keys enable key-switching after applying automorphisms to ciphertexts. For each automorphism index i, a key is generated that transforms ct(s(X^i)) to ct(s(X)).

**Interface in LeveledSHEBase:**

```
std::shared_ptr<std::map<uint32_t, EvalKey<Element>>> 
EvalAutomorphismKeyGen(const PrivateKey<Element> privateKey, 
                       const std::vector<uint32_t>& indexList)
```

**Key Generation Process:**

1. **Permute secret key**: For each index i, compute s' = s(X^i) using `AutomorphismTransform`
2. **Precompute mapping**: Call `PrecomputeAutoMap(N, i, &vec)` to generate permutation vector
3. **Generate key-switch key**: Call `KeySwitchGen(privateKey, privateKeyPermuted)`
4. **Cache keys**: Store in `s_evalAutomorphismKeyMap` indexed by keyTag and automorphism index

**Parallel Generation:**

The implementation uses OpenMP parallelization to generate multiple keys simultaneously:

```
#pragma omp parallel for
for (size_t i = 0; i < sz; ++i) {
    uint32_t index = NativeInteger(indexList[i]).ModInverse(M).ConvertToInt();
    std::vector<uint32_t> vec(N);
    PrecomputeAutoMap(N, index, &vec);
    privateKeyPermuted->SetPrivateElement(s.AutomorphismTransform(index, vec));
    (*evalKeys)[indexList[i]] = cc->GetScheme()->KeySwitchGen(privateKey, privateKeyPermuted);
}
```

**Sources:**

* [src/pke/lib/schemebase/base-leveledshe.cpp L348-L386](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L348-L386)
* [src/pke/lib/cryptocontext.cpp L258-L269](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L258-L269)

---

## Rotation Operations

### EvalAtIndex - Cyclic Rotation by Index

`EvalAtIndex` performs cyclic rotation of plaintext slots by a specified index. It converts the rotation index to an automorphism index and applies `EvalAutomorphism`.

```mermaid
flowchart TD

subgraph Special_Cases ["Special Cases"]
end

subgraph Internal_Processing ["Internal Processing"]
end

subgraph User_API ["User API"]
end

UserCT["Ciphertext ct"]
RotIdx["Rotation Index r(+/- integer)"]
EvalAtIdx["EvalAtIndex(ct, r)"]
Result["Rotated Ciphertext"]
GetM["Get Cyclotomic Order mfrom CryptoParameters"]
FindAuto["FindAutomorphismIndex(r, m)→ autoIndex i"]
GetKeyMap["GetEvalAutomorphismKeyMap(keyTag)"]
FindKey["Find evalKeyMap[i]"]
CallAuto["EvalAutomorphism(ct, i, evalKey)"]
CheckZero["r == 0?"]
Clone["Clone and Return"]

    UserCT --> EvalAtIdx
    RotIdx --> EvalAtIdx
    EvalAtIdx --> Result
    EvalAtIdx --> GetM
    GetM --> FindAuto
    EvalAtIdx --> GetKeyMap
    FindAuto --> FindKey
    GetKeyMap --> FindKey
    FindKey --> CallAuto
    CallAuto --> Result
    EvalAtIdx --> CheckZero
    CheckZero --> Clone
    CheckZero --> GetM
    Clone --> Result
```

**CryptoContext Wrapper (src/pke/lib/cryptocontext.cpp):**

```
Ciphertext<Element> EvalAtIndex(ConstCiphertext<Element>& ciphertext, int32_t index) {
    if (0 == index)
        return ciphertext->Clone();
    auto&& evalAutomorphismKeys = GetEvalAutomorphismKeyMap(ciphertext->GetKeyTag());
    return GetScheme()->EvalAtIndex(ciphertext, index, evalAutomorphismKeys);
}
```

**Sources:**

* [src/pke/lib/cryptocontext.cpp L390-L398](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L390-L398)
* [src/pke/lib/schemebase/base-leveledshe.cpp L484-L488](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L484-L488)

### EvalAutomorphism - Direct Automorphism Application

`EvalAutomorphism` applies a specific automorphism index to a ciphertext. This is the core operation underlying all rotations.

**Key Steps:**

1. **Verify ciphertext size**: Must be 2 elements (c0, c1) - relinearization required
2. **Retrieve evaluation key**: Look up `evalKeyMap[i]` for automorphism index i
3. **Apply key-switch**: Transform c1 using the evaluation key
4. **Apply automorphism**: Transform both c0 and c1 using `AutomorphismTransform(i, vec)`

**Implementation (src/pke/lib/schemebase/base-leveledshe.cpp):**

```
Ciphertext<Element> EvalAutomorphism(ConstCiphertext<Element>& ciphertext, uint32_t i,
                                     const std::map<uint32_t, EvalKey<Element>>& evalKeyMap) {
    if (ciphertext->NumberCiphertextElements() != 2)
        OPENFHE_THROW("Ciphertext should be relinearized before.");
    
    auto evalKeyIterator = evalKeyMap.find(i);
    if (evalKeyIterator == evalKeyMap.end())
        OPENFHE_THROW("EvalKey for index [" + std::to_string(i) + "] is not found.");
    
    uint32_t N = ciphertext->GetElements()[0].GetRingDimension();
    
    auto result = ciphertext->Clone();
    ciphertext->GetCryptoContext()->GetScheme()->KeySwitchInPlace(result, evalKeyIterator->second);
    
    std::vector<uint32_t> vec(N);
    PrecomputeAutoMap(N, i, &vec);
    
    auto& rcv = result->GetElements();
    rcv[0] = rcv[0].AutomorphismTransform(i, vec);
    rcv[1] = rcv[1].AutomorphismTransform(i, vec);
    return result;
}
```

**Sources:**

* [src/pke/lib/schemebase/base-leveledshe.cpp L389-L429](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L389-L429)

---

## Fast Rotation with Precomputation

For scenarios where multiple rotations are performed on the same ciphertext, OpenFHE provides an optimized **fast rotation** mechanism using precomputation.

### EvalFastRotationPrecompute

Precomputes digit decomposition of c1 for key-switching, which can be reused across multiple rotations.

**API:**

```
std::shared_ptr<std::vector<Element>> 
EvalFastRotationPrecompute(ConstCiphertext<Element>& ciphertext)
```

Returns precomputed digits that can be passed to `EvalFastRotation`.

### EvalFastRotation

Performs rotation using precomputed digits, avoiding redundant digit decomposition.

```mermaid
flowchart TD

subgraph Performance_Benefit ["Performance Benefit"]
end

subgraph Fast_Rotation_with_Precomputation ["Fast Rotation with Precomputation"]
end

subgraph Standard_Rotation ["Standard Rotation"]
end

CT1["Ciphertext ct"]
KeySwitch1["Key-Switch(digit decomposition)"]
Auto1["Apply Automorphism"]
Result1["Rotated ct"]
CT2["Ciphertext ct"]
Precomp["EvalFastRotationPrecompute→ digits"]
Rot1["EvalFastRotation(ct, r1, m, digits)"]
Rot2["EvalFastRotation(ct, r2, m, digits)"]
Rot3["EvalFastRotation(ct, r3, m, digits)"]
FastKS1["Fast Key-Switch(reuse digits)"]
FastKS2["Fast Key-Switch(reuse digits)"]
FastKS3["Fast Key-Switch(reuse digits)"]
Auto2["Apply Automorphism"]
Auto3["Apply Automorphism"]
Auto4["Apply Automorphism"]
Result2["Rotated ct (r1)"]
Result3["Rotated ct (r2)"]
Result4["Rotated ct (r3)"]
Cost1["Cost: N × (digit decomp + key-switch + auto)"]
Cost2["Cost: 1 × digit decomp + N × (key-switch + auto)"]

    CT1 --> KeySwitch1
    KeySwitch1 --> Auto1
    Auto1 --> Result1
    CT2 --> Precomp
    Precomp --> Rot1
    Precomp --> Rot2
    Precomp --> Rot3
    Rot1 --> FastKS1
    Rot2 --> FastKS2
    Rot3 --> FastKS3
    FastKS1 --> Auto2
    FastKS2 --> Auto3
    FastKS3 --> Auto4
    Auto2 --> Result2
    Auto3 --> Result3
    Auto4 --> Result4
    Result1 --> Cost1
    Result4 --> Cost2
```

**Implementation (src/pke/lib/schemebase/base-leveledshe.cpp):**

```
Ciphertext<Element> EvalFastRotation(ConstCiphertext<Element>& ciphertext, 
                                     const uint32_t index, const uint32_t m,
                                     const std::shared_ptr<std::vector<Element>> digits) {
    if (index == 0)
        return ciphertext->Clone();
    
    uint32_t autoIndex = FindAutomorphismIndex(index, m);
    const auto cc = ciphertext->GetCryptoContext();
    auto evalKeyMap = cc->GetEvalAutomorphismKeyMap(ciphertext->GetKeyTag());
    auto evalKey = evalKeyMap.find(autoIndex)->second;
    
    const auto& cv = ciphertext->GetElements();
    
    auto ba = cc->GetScheme()->EvalFastKeySwitchCore(digits, evalKey, cv[0].GetParams());
    (*ba)[0] += cv[0];
    (*ba)[0] = (*ba)[0].AutomorphismTransform(autoIndex, vec);
    (*ba)[1] = (*ba)[1].AutomorphismTransform(autoIndex, vec);
    
    auto result = ciphertext->Clone();
    result->SetElements({std::move((*ba)[0]), std::move((*ba)[1])});
    return result;
}
```

**Sources:**

* [src/pke/lib/schemebase/base-leveledshe.cpp L432-L470](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L432-L470)

---

## Baby-Step Giant-Step Strategy

For certain operations requiring multiple rotations (e.g., matrix multiplication, EvalSum), OpenFHE uses the **baby-step giant-step (BSGS)** optimization to reduce the number of required automorphism keys.

### Concept

Instead of generating keys for all possible rotation indices {1, 2, ..., n-1}, BSGS generates keys for:

* **Baby steps**: {1, 2, ..., √n}
* **Giant steps**: {√n, 2√n, 3√n, ...}

Any rotation r can be decomposed as: r = giant_step + baby_step, requiring only O(√n) keys instead of O(n).

### Index Generation for EvalSum

Different cyclotomic orders use different index generation strategies:

**Power-of-2 Cyclotomics (m = 2^k):**

For CKKS with complex packing:

```
std::set<uint32_t> GenerateIndices2nComplex(usint batchSize, usint m) {
    auto isize = static_cast<size_t>(std::ceil(std::log2(batchSize)));
    std::set<uint32_t> indices;
    uint32_t g = 5;
    for (size_t i = 0; i < isize; ++i) {
        indices.insert(g);
        g = (g * g) % m;
    }
    return indices;
}
```

This generates indices {5, 5^2, 5^4, 5^8, ...} mod m, which correspond to rotations by {1, 2, 4, 8, ...} positions, enabling logarithmic-depth summation.

**Arbitrary Cyclotomics:**

Uses the plaintext generator g from encoding parameters:

```
usint g = encodingParams->GetPlaintextGenerator();
for (int i = 0; i < floor(log2(batchSize)); i++) {
    indices.insert(g);
    g = (g * g) % m;
}
```

**Sources:**

* [src/pke/lib/schemebase/base-advancedshe.cpp L434-L445](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-advancedshe.cpp#L434-L445)
* [src/pke/lib/schemebase/base-advancedshe.cpp L415-L431](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-advancedshe.cpp#L415-L431)

---

## EvalSum - Summation via Rotations

`EvalSum` computes the sum of all plaintext slots in logarithmic depth using a tree of rotations and additions.

### Logarithmic-Depth Summation Tree

For batchSize = 8, the tree structure is:

```
[a0, a1, a2, a3, a4, a5, a6, a7]
    ↓ rotate by 4 and add
[a0+a4, a1+a5, a2+a6, a3+a7, a4+a0, a5+a1, a6+a2, a7+a3]
    ↓ rotate by 2 and add
[a0+a4+a2+a6, a1+a5+a3+a7, ...]
    ↓ rotate by 1 and add
[sum, sum, sum, sum, ...]
```

```mermaid
flowchart TD

subgraph EvalSum_Execution ["EvalSum Execution"]
end

subgraph Key_Generation ["Key Generation"]
end

subgraph EvalSum_Tree_Structure_batchSize8 ["EvalSum Tree Structure (batchSize=8)"]
end

Input["[a0, a1, a2, a3, a4, a5, a6, a7]"]
Rot4["Rotate by 4"]
Add1["Add"]
Level1["[a0+a4, a1+a5, a2+a6, a3+a7, ...]"]
Rot2["Rotate by 2"]
Add2["Add"]
Level2["[a0+a2+a4+a6, a1+a3+a5+a7, ...]"]
Rot1["Rotate by 1"]
Add3["Add"]
Result["[sum, sum, sum, ...]"]
EvalSumKeyGen["EvalSumKeyGen(privateKey)"]
GenIndices["GenerateIndexListForEvalSum→ {5, 25, 625, ...}"]
AutoKeyGen["EvalAutomorphismKeyGen(indices)"]
KeyMap["Map: index → EvalKey"]
CT["Ciphertext ct"]
GetKeys["Get EvalSumKeyMap"]
CheckCyclo["Power-of-2cyclotomic?"]
Sum2n["EvalSum_2n(for BFV/BGV)"]
Sum2nComplex["EvalSum2nComplex(for CKKS)"]
SumArb["Arbitrary CyclotomicSum Loop"]

    Input --> Rot4
    Rot4 --> Add1
    Add1 --> Level1
    Level1 --> Rot2
    Rot2 --> Add2
    Add2 --> Level2
    Level2 --> Rot1
    Rot1 --> Add3
    Add3 --> Result
    EvalSumKeyGen --> GenIndices
    GenIndices --> AutoKeyGen
    AutoKeyGen --> KeyMap
    CT --> GetKeys
    GetKeys --> CheckCyclo
    CheckCyclo --> Sum2n
    CheckCyclo --> Sum2nComplex
    CheckCyclo --> SumArb
    Sum2n --> Result
    Sum2nComplex --> Result
    SumArb --> Result
    KeyMap --> Sum2n
    KeyMap --> Sum2nComplex
    KeyMap --> SumArb
```

**Implementation (src/pke/lib/schemebase/base-advancedshe.cpp):**

```
Ciphertext<Element> EvalSum(ConstCiphertext<Element> ciphertext, usint batchSize,
                            const std::map<usint, EvalKey<Element>>& evalKeyMap) {
    usint m = cryptoParams->GetElementParams()->GetCyclotomicOrder();
    Ciphertext<Element> newCiphertext = ciphertext->Clone();
    
    if (IsPowerOfTwo(m)) {
        if (ciphertext->GetEncodingType() == CKKS_PACKED_ENCODING)
            newCiphertext = EvalSum2nComplex(newCiphertext, batchSize, m, evalKeyMap);
        else
            newCiphertext = EvalSum_2n(newCiphertext, batchSize, m, evalKeyMap);
    }
    else {  // Arbitrary cyclotomics
        usint g = encodingParams->GetPlaintextGenerator();
        for (int i = 0; i < floor(log2(batchSize)); i++) {
            auto ea = algo->EvalAutomorphism(newCiphertext, g, evalKeyMap);
            newCiphertext = algo->EvalAdd(newCiphertext, ea);
            g = (g * g) % m;
        }
    }
    return newCiphertext;
}
```

**Depth Complexity:** O(log₂(batchSize))

**Key Requirement:** O(log₂(batchSize)) automorphism keys

**Sources:**

* [src/pke/lib/schemebase/base-advancedshe.cpp L241-L281](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-advancedshe.cpp#L241-L281)
* [src/pke/lib/cryptocontext.cpp L365-L370](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L365-L370)

---

## EvalSumRows and EvalSumCols - Matrix Summations

### EvalSumRows - Row-wise Summation

Sums elements within each row of a matrix encoded in CKKS slots. For a matrix with `numRows` rows and implicit column count `colSize = m/(4*numRows)`, this operation sums across columns within each row.

**Key Generation:**

```
std::shared_ptr<std::map<usint, EvalKey<Element>>> EvalSumRowsKeyGen(
    const PrivateKey<Element> privateKey, usint rowSize, usint subringDim) {
    
    uint32_t colSize = m / (4 * rowSize);
    auto isize = static_cast<size_t>(std::ceil(std::log2(colSize)));
    
    std::set<uint32_t> indices;
    uint32_t g = (NativeInteger(5).ModExp(rowSize, m)).ConvertToInt<uint32_t>();
    for (size_t i = 0; i < isize; ++i) {
        indices.insert(g);
        g = (g * g) % m;
    }
    return algo->EvalAutomorphismKeyGen(privateKey, indices);
}
```

The generator is `g = 5^rowSize mod m`, which rotates within rows without mixing rows.

**Sources:**

* [src/pke/lib/schemebase/base-advancedshe.cpp L193-L212](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-advancedshe.cpp#L193-L212)
* [src/pke/lib/schemebase/base-advancedshe.cpp L448-L460](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-advancedshe.cpp#L448-L460)

### EvalSumCols - Column-wise Summation

Sums elements within each column of a matrix. This is more complex, requiring two stages:

1. **Intra-column summation**: Sum within each column using row-stride rotations
2. **Masking**: Multiply by a mask that keeps only the first element of each column
3. **Compaction**: Use `EvalSum2nComplexCols` to compact results

```mermaid
flowchart TD

subgraph Key_Requirements ["Key Requirements"]
end

subgraph EvalSumCols_Process ["EvalSumCols Process"]
end

Input["Matrix in CKKS slots[r0c0, r0c1, ..., r1c0, r1c1, ...]"]
IntraSum["EvalSum2nComplex(sum within columns)"]
Temp1["[sum_c0, sum_c0, ..., sum_c1, sum_c1, ...]"]
Mask["Multiply by Mask[1, 0, 0, ..., 1, 0, 0, ...]"]
Temp2["[sum_c0, 0, 0, ..., sum_c1, 0, 0, ...]"]
Compact["EvalSum2nComplexCols(compact non-zero elements)"]
Result["[sum_c0, sum_c1, sum_c2, ...]"]
KeyGen1["EvalSumColsKeyGen"]
GenIndices1["Generate EvalSum indices"]
GenIndices2["Generate EvalSumCols indices(column-stride rotations)"]
MergeKeys["Merge index sets"]

    Input --> IntraSum
    IntraSum --> Temp1
    Temp1 --> Mask
    Mask --> Temp2
    Temp2 --> Compact
    Compact --> Result
    KeyGen1 --> GenIndices1
    KeyGen1 --> GenIndices2
    GenIndices1 --> MergeKeys
    GenIndices2 --> MergeKeys
    MergeKeys --> IntraSum
    MergeKeys --> Compact
```

**Sources:**

* [src/pke/lib/schemebase/base-advancedshe.cpp L304-L344](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-advancedshe.cpp#L304-L344)
* [src/pke/lib/schemebase/base-advancedshe.cpp L215-L238](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-advancedshe.cpp#L215-L238)

---

## Key Management and Caching

### Static Global Key Cache

Automorphism keys are stored in a static global map for reuse across multiple operations:

```
// In CryptoContextImpl
static std::map<std::string, std::shared_ptr<std::map<uint32_t, EvalKey<Element>>>> 
    s_evalAutomorphismKeyMap;
```

**Structure:**

* **Outer key**: keyTag (string) - identifies the secret key
* **Inner key**: automorphism index (uint32_t) - the specific rotation
* **Value**: EvalKey - the evaluation key for that rotation

### Key Insertion and Retrieval

**Insertion** (during key generation):

```
void InsertEvalAutomorphismKey(
    const std::shared_ptr<std::map<uint32_t, EvalKey<Element>>> mapToInsert,
    const std::string& keyTag) {
    
    if (mapToInsert->empty()) return;
    
    std::set<uint32_t> existingIndices = GetExistingEvalAutomorphismKeyIndices(keyTag);
    if (existingIndices.empty()) {
        s_evalAutomorphismKeyMap[keyTag] = mapToInsert;
    } else {
        std::set<uint32_t> indicesToInsert = GetUniqueValues(existingIndices, newIndices);
        auto& keyMap = *(s_evalAutomorphismKeyMap.find(keyTag)->second);
        for (uint32_t indx : indicesToInsert) {
            keyMap[indx] = (*mapToInsert)[indx];
        }
    }
}
```

**Retrieval** (during evaluation):

```
std::shared_ptr<std::map<uint32_t, EvalKey<Element>>> 
GetEvalAutomorphismKeyMapPtr(const std::string& keyTag) {
    auto ekv = s_evalAutomorphismKeyMap.find(keyTag);
    if (ekv == s_evalAutomorphismKeyMap.end()) {
        OPENFHE_THROW("EvalAutomorphismKeys are not generated for ID [" + keyTag + "].");
    }
    return ekv->second;
}
```

**Sources:**

* [src/pke/include/cryptocontext.h L259-L261](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L259-L261)
* [src/pke/lib/cryptocontext.cpp L332-L362](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L332-L362)
* [src/pke/lib/cryptocontext.cpp L195-L202](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L195-L202)

### Partial Key Maps

For memory efficiency, OpenFHE supports generating and serializing only a subset of automorphism keys:

```
std::shared_ptr<std::map<uint32_t, EvalKey<Element>>> 
GetPartialEvalAutomorphismKeyMapPtr(const std::string& keyTag, 
                                   const std::vector<uint32_t>& indexList) {
    auto keyMap = GetEvalAutomorphismKeyMapPtr(keyTag);
    std::map<uint32_t, EvalKey<Element>> retMap;
    for (uint32_t indx : indexList) {
        const auto it = keyMap->find(indx);
        if (it == keyMap->end()) {
            OPENFHE_THROW("Key is not generated for index [" + std::to_string(indx) + "]");
        }
        retMap.emplace(indx, it->second);
    }
    return std::make_shared<std::map<uint32_t, EvalKey<Element>>>(retMap);
}
```

**Sources:**

* [src/pke/lib/cryptocontext.cpp L205-L223](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L205-L223)
* [src/pke/include/cryptocontext.h L255-L256](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L255-L256)

---

## Automorphism Index Computation

### FindAutomorphismIndex

Converts a rotation index to the corresponding automorphism index for the cyclotomic ring.

**For Power-of-2 Cyclotomics:**

Rotation by r positions corresponds to automorphism X → X^i where i = 5^r mod m for CKKS complex packing.

**Interface:**

```
uint32_t FindAutomorphismIndex(int32_t index, uint32_t m)
```

* **index**: Rotation amount (positive = left, negative = right)
* **m**: Cyclotomic order
* **Returns**: Automorphism index i (coprime to m)

**For Arbitrary Cyclotomics:**

Uses the plaintext generator g specified in encoding parameters.

### PrecomputeAutoMap

Generates the permutation vector for efficient automorphism evaluation:

```
void PrecomputeAutoMap(uint32_t N, uint32_t i, std::vector<uint32_t>* vec)
```

This precomputes the mapping j → (i*j) mod m for all j in [0, N), enabling fast coefficient permutation during `AutomorphismTransform`.\n\n**Sources](https://github.com/pfsongzw/openfhe-development/blob/d8676598/0, N), enabling fast coefficient permutation during `AutomorphismTransform`.\n\n**Sources#LNaN-LNaN)

* [src/pke/lib/schemebase/base-leveledshe.cpp L389-L429](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L389-L429)

---

## Complete Workflow Example

```mermaid
flowchart TD

subgraph subGraph4 ["subGraph4"]
end

subgraph subGraph3 ["subGraph3"]
end

subgraph subGraph2 ["subGraph2"]
end

subgraph subGraph1 ["subGraph1"]
end

subgraph subGraph0 ["subGraph0"]
end

GenCC["Generate CryptoContext"]
GenKeys["KeyGen → KeyPair"]
GenMult["EvalMultKeyGen"]
DefineRot["Define Rotation Indices{-5, -1, 1, 5, 10}"]
CallAtIdx["EvalAtIndexKeyGen(sk, indices)"]
ComputeAuto["Compute Automorphism Indicesvia FindAutomorphismIndex"]
CallAutoGen["EvalAutomorphismKeyGen(sk, autoIndices)"]
CacheKeys["Store in s_evalAutomorphismKeyMap[keyTag]"]
Data["Plaintext Data[d0, d1, d2, ..., dn]"]
Encode["MakeCKKSPackedPlaintext"]
Encrypt["Encrypt"]
CT["Ciphertext"]
Rot1["EvalAtIndex(ct, 5)"]
Rot2["EvalAtIndex(ct, -1)"]
Sum["EvalSum(ct, batchSize)"]
GetKeys1["Get evalKeyMap[autoIndex(5)]"]
GetKeys2["Get evalKeyMap[autoIndex(-1)]"]
GetKeys3["Get evalKeyMap (sum indices)"]
Result1["Rotated ct (left by 5)"]
Result2["Rotated ct (right by 1)"]
Result3["Summed ct"]
Decrypt["Decrypt"]
PlainResult["Plaintext Results"]

    GenCC --> GenKeys
    GenKeys --> GenMult
    GenMult --> DefineRot
    DefineRot --> CallAtIdx
    CallAtIdx --> ComputeAuto
    ComputeAuto --> CallAutoGen
    CallAutoGen --> CacheKeys
    Data --> Encode
    Encode --> Encrypt
    GenKeys --> Encrypt
    Encrypt --> CT
    CT --> Rot1
    CT --> Rot2
    CT --> Sum
    CacheKeys --> GetKeys1
    CacheKeys --> GetKeys2
    CacheKeys --> GetKeys3
    GetKeys1 --> Rot1
    GetKeys2 --> Rot2
    GetKeys3 --> Sum
    Rot1 --> Result1
    Rot2 --> Result2
    Sum --> Result3
    Result1 --> Decrypt
    Result2 --> Decrypt
    Result3 --> Decrypt
    GenKeys --> Decrypt
    Decrypt --> PlainResult
```

**Sources:**

* [src/pke/lib/cryptocontext.cpp L130-L139](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L130-L139)
* [src/pke/lib/cryptocontext.cpp L258-L269](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L258-L269)
* [src/pke/lib/cryptocontext.cpp L365-L370](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L365-L370)
* [src/pke/lib/cryptocontext.cpp L390-L398](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp#L390-L398)

---

## Summary of Key Classes and Functions

| Component | Location | Purpose |
| --- | --- | --- |
| `EvalAutomorphismKeyGen` | [src/pke/lib/schemebase/base-leveledshe.cpp L348-L386](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L348-L386) | Generate automorphism keys for specified indices |
| `EvalAutomorphism` | [src/pke/lib/schemebase/base-leveledshe.cpp L389-L429](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L389-L429) | Apply automorphism to ciphertext using evaluation key |
| `EvalAtIndex` | [src/pke/lib/schemebase/base-leveledshe.cpp L484-L488](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L484-L488) | Rotate plaintext slots by specified index |
| `EvalFastRotation` | [src/pke/lib/schemebase/base-leveledshe.cpp L440-L470](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L440-L470) | Optimized rotation with precomputed digits |
| `EvalSum` | [src/pke/lib/schemebase/base-advancedshe.cpp L241-L281](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-advancedshe.cpp#L241-L281) | Sum all slots in logarithmic depth |
| `EvalSumRows` | [src/pke/lib/schemebase/base-advancedshe.cpp L284-L301](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-advancedshe.cpp#L284-L301) | Row-wise matrix summation |
| `EvalSumCols` | [src/pke/lib/schemebase/base-advancedshe.cpp L304-L344](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-advancedshe.cpp#L304-L344) | Column-wise matrix summation |
| `s_evalAutomorphismKeyMap` | [src/pke/include/cryptocontext.h <br> 261](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L261-L261) | Static global cache for automorphism keys |
| `FindAutomorphismIndex` | [src/pke/lib/schemebase/base-leveledshe.cpp L484-L488](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L484-L488) | Convert rotation index to automorphism index |
| `PrecomputeAutoMap` | [src/pke/lib/schemebase/base-leveledshe.cpp L379-L423](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp#L379-L423) | Precompute permutation vector for automorphism |

**Sources:**

* [src/pke/include/schemebase/base-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-leveledshe.h)
* [src/pke/lib/schemebase/base-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-leveledshe.cpp)
* [src/pke/include/schemebase/base-advancedshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-advancedshe.h)
* [src/pke/lib/schemebase/base-advancedshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-advancedshe.cpp)
* [src/pke/include/cryptocontext.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h)
* [src/pke/lib/cryptocontext.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/cryptocontext.cpp)