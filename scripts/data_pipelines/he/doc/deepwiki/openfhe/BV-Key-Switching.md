# BV Key Switching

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

This page documents the **Brakerski-Vaikuntanathan (BV) key switching** technique in OpenFHE, which is one of two key switching methods available (the other being HYBRID, documented in [10.2](/pfsongzw/openfhe-development/10.2-hybrid-key-switching)). BV key switching is used to transform ciphertexts encrypted under one key to be decryptable under a different key, which is essential for operations like relinearization after multiplication, rotation/automorphism operations, and multiparty computations.

For information about key generation and management in general, see [Key Generation and Management](/pfsongzw/openfhe-development/2.2-key-generation-and-management). For details on how key switching is used in multiparty protocols, see [Multiparty and Threshold FHE](/pfsongzw/openfhe-development/11-multiparty-and-threshold-fhe).

---

## Overview

BV key switching is based on the scheme from Brakerski and Vaikuntanathan's paper "Fully Homomorphic Encryption from Ring-LWE and Security for Key Dependent Messages". The technique uses **digit decomposition** to break down large ciphertext components into smaller "digits" for efficient key switching with controlled noise growth.

The key characteristics of BV key switching are:

* **Digit Decomposition**: Uses a configurable `digitSize` parameter to decompose ciphertext elements
* **Single Modulus Chain**: Operates entirely within the base modulus Q (unlike HYBRID which uses auxiliary modulus P)
* **Noise Growth**: Noise growth depends on the digit size - smaller digits mean more evaluation key components but less noise
* **Flexibility**: Supports both single-key and threshold/multiparty homomorphic encryption

**Sources**: [src/pke/lib/keyswitch/keyswitch-bv.cpp L1-L337](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L1-L337)

 [src/pke/include/README.md L39-L41](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/README.md#L39-L41)

---

## Key Switching Process Flow

```mermaid
flowchart TD

subgraph Key_Switching_Application_Phase ["Key Switching Application Phase"]
end

subgraph Key_Switching_Generation_Phase ["Key Switching Generation Phase"]
end

OldKey["Old Secret Key(PrivateKey oldKey)"]
NewKey["New Secret Key(PrivateKey newKey)"]
DecomposeOld["Digit DecompositionPowersOfBase(digitSize)"]
CreateParts["Create WindowsnWindows elements"]
GenAB["For each window:Generate (a_i, b_i)"]
GenA["a_i = DUG.sample()"]
GenB["b_i = filtered_i - (a_i * sNew + ns * e_i)where filtered_i is decomposed sOld"]
EvalKey["EvalKeyRelinav = [a_0, a_1, ..., a_n]bv = [b_0, b_1, ..., b_n]"]
Ciphertext["Ciphertext (ct_0, ct_1, ct_2)"]
SelectElement["Select element to switch(usually ct_1 or ct_2)"]
PreCompute["EvalKeySwitchPrecomputeCoreCRTDecompose(element, digitSize)"]
Digits["Decomposed digits[d_0, d_1, ..., d_n]"]
FastSwitch["EvalFastKeySwitchCore"]
Compute0["ct'_0 = Σ(b_i * d_i)"]
Compute1["ct'_1 = Σ(a_i * d_i)"]
Result["Result Ciphertext(ct_0 + ct'_0, ct_1 + ct'_1)"]

    OldKey --> DecomposeOld
    DecomposeOld --> CreateParts
    CreateParts --> GenAB
    NewKey --> GenAB
    GenAB --> GenA
    GenAB --> GenB
    GenA --> EvalKey
    GenB --> EvalKey
    Ciphertext --> SelectElement
    SelectElement --> PreCompute
    PreCompute --> Digits
    EvalKey --> FastSwitch
    Digits --> FastSwitch
    FastSwitch --> Compute0
    FastSwitch --> Compute1
    Compute0 --> Result
    Compute1 --> Result
```

**Sources**: [src/pke/lib/keyswitch/keyswitch-bv.cpp L51-L122](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L51-L122)

 [src/pke/lib/keyswitch/keyswitch-bv.cpp L279-L296](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L279-L296)

---

## Key Switching Key Generation

### Single-Key Generation

The `KeySwitchBV::KeySwitchGenInternal` method generates an evaluation key that enables switching from an old secret key to a new secret key. The process involves:

1. **Digit Decomposition Setup**: Determine the number of windows based on `digitSize`
2. **Window Calculation**: For each RNS limb in the old key, calculate how many digit windows are needed
3. **Evaluation Key Creation**: For each window, generate a pair (a_i, b_i) where:
* `a_i` is sampled uniformly at random
* `b_i = filtered_i - (a_i * sNew + ns * e_i)` where `filtered_i` contains the i-th digit of the old key

| Step | Operation | Purpose |
| --- | --- | --- |
| 1 | Calculate `nWindows` from `digitSize` and old key size | Determine evaluation key size |
| 2 | For each RNS limb, compute `PowersOfBase(digitSize)` | Decompose old key into digits |
| 3 | Generate uniform random `a_i` via DUG | Create public randomness |
| 4 | Generate Gaussian noise `e_i` via DGG | Add security noise |
| 5 | Compute `b_i = filtered_i - (a_i * sNew + ns * e_i)` | Create key switching component |

**Implementation Details**:

```
KeySwitchGenInternal(oldKey, newKey):
    digitSize = cryptoParams->GetDigitSize()
    sOld = oldKey->GetPrivateElement()
    sNew = newKey->GetPrivateElement()
    
    // Calculate number of windows
    for each RNS limb i in sOld:
        sOldMSB = modulus bit length
        curWindows = ceil(sOldMSB / digitSize)
        nWindows += curWindows
    
    // Generate evaluation key components
    for each window k:
        sOldDecomposed = PowersOfBase(digitSize)
        filtered = place decomposed element in correct position
        a = DUG.sample()
        e = DGG.sample()
        b = filtered - (a * sNew + ns * e)
```

**Sources**: [src/pke/lib/keyswitch/keyswitch-bv.cpp L51-L122](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L51-L122)

 [src/pke/lib/keyswitch/keyswitch-bv.cpp L66-L84](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L66-L84)

---

### Multiparty/Threshold Key Generation

For threshold homomorphic encryption, BV key switching supports collaborative key generation where multiple parties contribute to the evaluation key. The signature `KeySwitchGenInternal(oldKey, newKey, ek)` accepts a prior evaluation key `ek` that contains the `a_i` vectors from previous parties.

```mermaid
flowchart TD

subgraph Aggregation ["Aggregation"]
end

subgraph Party_2 ["Party 2"]
end

subgraph Party_1 ["Party 1"]
end

SK1["Secret Key s_1"]
Gen1["KeySwitchGenek = nullptr"]
EK1["EvalKeyav = [a_0, ..., a_n]bv = [b_0^1, ..., b_n^1]"]
SK2["Secret Key s_2"]
Gen2["KeySwitchGenek = EK1"]
EK2["EvalKeyav = [a_0, ..., a_n]bv = [b_0^2, ..., b_n^2]"]
Add["MultiAddEvalKeys"]
EKFinal["Joint EvalKeyav = [a_0, ..., a_n]bv = [b_0^1+b_0^2, ..., b_n^1+b_n^2]"]

    SK1 --> Gen1
    Gen1 --> EK1
    EK1 --> Gen2
    SK2 --> Gen2
    Gen2 --> EK2
    EK1 --> Add
    EK2 --> Add
    Add --> EKFinal
```

Key differences in multiparty mode:

* When `ek == nullptr`: Generate new random `a_i` vectors (single-key mode)
* When `ek != nullptr`: Reuse `a_i` vectors from prior key: `av[k] = ek->GetAVector()[k]`
* Each party computes their own `b_i` values using their secret key
* Final evaluation key combines all parties' contributions via `MultiAddEvalKeys`

**Sources**: [src/pke/lib/keyswitch/keyswitch-bv.cpp L124-L207](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L124-L207)

 [src/pke/lib/schemebase/base-multiparty.cpp L135-L139](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L135-L139)

---

### Public Key Variant

The method `KeySwitchGenInternal(oldSk, newPk)` generates a key switching key using the old secret key and new public key. This is used in proxy re-encryption scenarios.

The generation process:

1. Extract public key elements `(newp0, newp1)` from `newPk`
2. Sample randomness `u` (Gaussian or ternary depending on `SecretKeyDist`)
3. Sample noise elements `e0` and `e1`
4. For each decomposed digit of `oldSk`:
* `a_i = newp1 * u + ns * e1`
* `b_i = newp0 * u + ns * e0 + filtered_i`

**Sources**: [src/pke/lib/keyswitch/keyswitch-bv.cpp L209-L277](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L209-L277)

---

## Key Switching Application

### In-Place Key Switching

The `KeySwitchInPlace` method modifies a ciphertext in place to switch its encryption key. This is the primary interface used by higher-level operations.

```mermaid
flowchart TD

Input["Input Ciphertext(ct_0, ct_1) or (ct_0, ct_1, ct_2)"]
CheckSize["Ciphertext size?"]
Switch2["KeySwitchCore(ct_1, evalKey)"]
Switch3["KeySwitchCore(ct_2, evalKey)"]
Result2["(ba_0, ba_1)"]
Result3["(ba_0, ba_1)"]
Update["ct_0 += ba_0ct_1 = ba_1resize to (ct_0, ct_1)"]
Output["Output Ciphertext(ct_0', ct_1')"]

    Input --> CheckSize
    CheckSize --> Switch2
    CheckSize --> Switch3
    Switch2 --> Result2
    Switch3 --> Result3
    Result2 --> Update
    Result3 --> Update
    Update --> Output
```

The process:

1. Select the element to switch (typically `ct_1` for 2-element ciphertexts, `ct_2` for 3-element)
2. Apply `KeySwitchCore` to produce new components `(ba_0, ba_1)`
3. Add `ba_0` to `ct_0` and replace remaining elements with `ba_1`
4. Resize result to 2 elements

**Sources**: [src/pke/lib/keyswitch/keyswitch-bv.cpp L279-L296](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L279-L296)

---

### Core Key Switching Algorithm

The `KeySwitchCore` method orchestrates the two-phase key switching process:

**Phase 1: Precomputation** (`EvalKeySwitchPrecomputeCore`)

* Decomposes the input element into digits using `CRTDecompose(digitSize)`
* Returns a vector of `DCRTPoly` elements representing the decomposition

**Phase 2: Fast Key Switching** (`EvalFastKeySwitchCore`)

* Multiplies each digit with corresponding evaluation key components
* Accumulates results to produce output ciphertext pair

```
EvalKeySwitchPrecomputeCore(c, cryptoParams):
    return c.CRTDecompose(cryptoParams->GetDigitSize())

EvalFastKeySwitchCore(digits, evalKey, paramsQl):
    av = evalKey->GetAVector()
    bv = evalKey->GetBVector()
    
    // Drop towers if needed to match ciphertext level
    for each key component:
        drop last (sizeQ - sizeQl) elements
    
    // Compute inner products
    ct0 = bv[0] * digits[0]
    ct1 = av[0] * digits[0]
    for i = 1 to digits.size():
        ct0 += bv[i] * digits[i]
        ct1 += av[i] * digits[i]
    
    return (ct0, ct1)
```

**Sources**: [src/pke/lib/keyswitch/keyswitch-bv.cpp L298-L334](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L298-L334)

---

## Digit Decomposition

Digit decomposition is central to BV key switching. It breaks down a large polynomial into smaller "digits" with respect to a base determined by `digitSize`.

### How Digit Decomposition Works

For a polynomial element `p` with modulus `q` and digit size `d`:

1. Express `p` in base `2^d`: `p = p_0 + p_1 * 2^d + p_2 * 2^(2d) + ...`
2. Each `p_i` is a "digit" with coefficients in range `<FileRef file-url="https://github.com/pfsongzw/openfhe-development/blob/d8676598/0, 2^d)`\n3. Number of digits = `ceil(log_2(q) / d)`\n\n| Digit Size | Number of Digits | Noise Growth | Evaluation Key Size |\n|------------|------------------|--------------|---------------------|\n| Small (e.g., 16) | More | Lower | Larger |\n| Large (e.g., 60) | Fewer | Higher | Smaller |\n| 0 (special) | = #RNS limbs | Highest | Minimal |\n\n**Special Case#LNaN-LNaN" NaN  file-path="0, 2^d)`\n3. Number of digits =`ceil(log_2(q) / d)`\n\n| Digit Size | Number of Digits | Noise Growth | Evaluation Key Size |\n|------------|------------------|--------------|---------------------|\n| Small (e.g., 16) | More | Lower | Larger |\n| Large (e.g., 60) | Fewer | Higher | Smaller |\n| 0 (special) | = #RNS limbs | Highest | Minimal |\n\n**Special Case">Hii [src/pke/lib/keyswitch/keyswitch-bv.cpp L89-L116](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L89-L116)

---

## Integration with Scheme Operations

BV key switching is used throughout OpenFHE for various operations:

```mermaid
flowchart TD

subgraph PRE_Operations ["PRE Operations"]
end

subgraph Multiparty_Operations ["Multiparty Operations"]
end

subgraph Rotation_Operations ["Rotation Operations"]
end

subgraph Multiplication_Operations ["Multiplication Operations"]
end

PRE["ReEncrypt"]
ReKey["ReKeyGen createskey switching key"]
KS3["KeySwitchBVswitch to proxy key"]
Reencrypted["Re-encrypted ciphertext"]
MPKeyGen["MultipartyKeyGen"]
GenPartial["Each party:KeySwitchGenInternal(sk_i, sk_joint, ek_prev)"]
Aggregate["MultiAddEvalKeys"]
JointKey["Joint evaluation key"]
Rotate["EvalRotate / EvalAtIndex"]
Auto["Automorphismtransform ciphertext"]
KS2["KeySwitchBVswitch using EvalAutomorphismKey"]
RotResult["Rotated ciphertext"]
Mult["EvalMultproduces 3-element ciphertext"]
Relin["Relinearization"]
KS1["KeySwitchBVswitch ct_2 using EvalMultKey"]
Mult2["2-element result"]

    PRE --> ReKey
    ReKey --> KS3
    KS3 --> Reencrypted
    MPKeyGen --> GenPartial
    GenPartial --> Aggregate
    Aggregate --> JointKey
    Rotate --> Auto
    Auto --> KS2
    KS2 --> RotResult
    Mult --> Relin
    Relin --> KS1
    KS1 --> Mult2
```

**Sources**: [src/pke/lib/schemebase/base-multiparty.cpp L135-L175](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L135-L175)

---

## Comparison with HYBRID Key Switching

| Aspect | BV | HYBRID |
| --- | --- | --- |
| **Modulus Structure** | Single chain Q | Extended chain Q×P |
| **Decomposition** | CRT decomposition | Digit decomposition with RNS extension |
| **Noise Growth** | Depends on digit size | Better noise management via P |
| **Key Size** | Depends on digit size | Depends on numPartQ partitions |
| **Performance** | Faster for small digit sizes | Faster for larger parameters |
| **Implementation** | `KeySwitchBV` class | `KeySwitchHYBRID` class |
| **Primary Use** | Default for most schemes | CKKS with large parameters |

The choice between BV and HYBRID is configured via `CCParams` using `SetKeySwitchTechnique(BV)` or `SetKeySwitchTechnique(HYBRID)`.

**Sources**: [src/pke/lib/keyswitch/keyswitch-bv.cpp L1-L337](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L1-L337)

 [src/pke/lib/keyswitch/keyswitch-hybrid.cpp L1-L482](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp#L1-L482)

---

## Configuration and Parameters

### Setting Key Switch Technique

```
CCParams<CryptoContextBFVRNS> parameters;
parameters.SetKeySwitchTechnique(BV);  // Use BV key switching
parameters.SetDigitSize(16);            // Set digit size for decomposition
```

### Digit Size Selection

The `digitSize` parameter controls the trade-off between noise and key size:

* **digitSize = 0**: Minimal key size, maximum noise (one digit per RNS limb)
* **digitSize = 16-20**: Balanced approach for most applications
* **digitSize = 30-60**: Lower noise but larger keys
* **No digitSize set**: Library selects appropriate default based on security level

### Impact on Noise Growth

The noise after key switching grows approximately by a factor of:

* `noise_growth ≈ sqrt(nWindows) * 2^(digitSize/2)`

where `nWindows` is the total number of decomposed digits across all RNS limbs.

**Sources**: [src/pke/lib/keyswitch/keyswitch-bv.cpp L65-L84](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L65-L84)

---

## Implementation Classes and Methods

### KeySwitchBV Class

The primary class implementing BV key switching:

**Key Methods:**

| Method | Signature | Purpose |
| --- | --- | --- |
| `KeySwitchGenInternal` | `(PrivateKey, PrivateKey) → EvalKey` | Generate single-key switching key |
| `KeySwitchGenInternal` | `(PrivateKey, PrivateKey, EvalKey) → EvalKey` | Generate multiparty switching key |
| `KeySwitchGenInternal` | `(PrivateKey, PublicKey) → EvalKey` | Generate PRE switching key |
| `KeySwitchInPlace` | `(Ciphertext&, EvalKey)` | Apply key switching in place |
| `KeySwitchCore` | `(DCRTPoly, EvalKey) → vector<DCRTPoly>` | Core switching logic |
| `EvalKeySwitchPrecomputeCore` | `(DCRTPoly, CryptoParams) → vector<DCRTPoly>` | Digit decomposition |
| `EvalFastKeySwitchCore` | `(vector<DCRTPoly>, EvalKey) → vector<DCRTPoly>` | Fast inner product computation |

**Sources**: [src/pke/lib/keyswitch/keyswitch-bv.cpp L49-L336](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L49-L336)

---

## Code Example: Using BV Key Switching

While users typically don't call key switching methods directly, understanding the flow is useful:

```
// 1. Generate keys
auto keyPair = cryptoContext->KeyGen();

// 2. Generate evaluation keys (uses KeySwitchBV internally)
cryptoContext->EvalMultKeyGen(keyPair.secretKey);
cryptoContext->EvalAutomorphismKeyGen(keyPair.secretKey, {1, 2, 3, 5});

// 3. Encrypt
auto ciphertext1 = cryptoContext->Encrypt(keyPair.publicKey, plaintext1);
auto ciphertext2 = cryptoContext->Encrypt(keyPair.publicKey, plaintext2);

// 4. Multiply (produces 3-element ciphertext)
auto result = cryptoContext->EvalMult(ciphertext1, ciphertext2);
// KeySwitchBV::KeySwitchInPlace is called internally to relinearize

// 5. Rotate (uses automorphism key switching)
auto rotated = cryptoContext->EvalRotate(result, 1);
// KeySwitchBV::KeySwitchInPlace is called internally
```

**Sources**: [src/pke/lib/keyswitch/keyswitch-bv.cpp L279-L296](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L279-L296)

---

## Performance Considerations

### Memory Usage

Evaluation key memory usage for BV:

* Each digit requires 2 DCRTPoly elements (a_i, b_i)
* Total memory ≈ `2 × nWindows × sizeQ × N × sizeof(NativeInteger)`
* Where N is ring dimension and sizeQ is number of RNS limbs

### Computational Cost

Key switching computational complexity:

1. **Precomputation**: O(nWindows × sizeQ × N) for CRT decomposition
2. **Inner products**: O(nWindows × sizeQ × N) for multiplications and additions
3. **Total**: O(nWindows × sizeQ × N × log(N)) including NTTs

### Optimization Tips

1. **Choose appropriate digitSize**: Balance between key size and noise
2. **Reuse evaluation keys**: Generate once and store for multiple operations
3. **Consider HYBRID**: For large parameters, HYBRID may be more efficient
4. **RNS optimization**: Library automatically uses RNS representation for efficient modular arithmetic

**Sources**: [src/pke/lib/keyswitch/keyswitch-bv.cpp L298-L334](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L298-L334)

---

## Noise Analysis

### Noise Growth in Key Switching

The noise growth in BV key switching can be analyzed as follows:

**Initial Noise**: Ciphertext element `c` has noise `e_c`

**After Decomposition**: Each digit `d_i` has noise ≈ `e_c / 2^(i×digitSize)`

**Key Switching Noise**: Each evaluation key pair `(a_i, b_i)` has fresh noise `e_i`

**Final Noise**:

```
e_final ≈ e_c + Σ(d_i × e_i) 
       ≈ e_c + sqrt(nWindows) × max(e_i) × max(d_i)
       ≈ e_c + sqrt(nWindows) × σ × 2^digitSize
```

where σ is the standard deviation of the discrete Gaussian distribution.

### Noise Budget Tracking

OpenFHE tracks noise scale degree through operations:

* Fresh ciphertext: `noiseScaleDeg = 1`
* After key switching: `noiseScaleDeg` increases based on operation
* Modulus reduction: Refreshes noise budget

**Sources**: [src/pke/lib/keyswitch/keyswitch-bv.cpp L51-L122](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L51-L122)

---

## Multiparty BV Key Switching Details

### Joint Key Generation Flow

```mermaid
flowchart TD

subgraph Aggregation ["Aggregation"]
end

subgraph Round_n_Last_Party ["Round n: Last Party"]
end

subgraph Round_2_Second_Party ["Round 2: Second Party"]
end

subgraph Round_1_First_Party ["Round 1: First Party"]
end

subgraph Setup_Phase ["Setup Phase"]
end

P1["Party 1Secret Key s_1"]
P2["Party 2Secret Key s_2"]
Pn["Party nSecret Key s_n"]
Gen1["KeySwitchGenInternal(oldSK, newSK_1, nullptr)"]
EK1["EvalKey_1av = randombv = computed"]
Gen2["KeySwitchGenInternal(oldSK, newSK_2, EvalKey_1)"]
EK2["EvalKey_2av = from EK1bv = computed"]
Genn["KeySwitchGenInternal(oldSK, newSK_n, EvalKey_n-1)"]
EKn["EvalKey_n"]
Agg["MultiAddEvalKeys"]
Final["Joint EvalKeyΣ(bv_i) for shared secret"]

    P1 --> Gen1
    Gen1 --> EK1
    EK1 --> Gen2
    P2 --> Gen2
    Gen2 --> EK2
    EK2 --> Genn
    Pn --> Genn
    Genn --> EKn
    EK1 --> Agg
    EK2 --> Agg
    EKn --> Agg
    Agg --> Final
```

**Key Property**: All parties use the same `av` vectors (established by first party), but each computes their own `bv` based on their secret share. The aggregated evaluation key enables key switching for the joint secret key `s = s_1 + s_2 + ... + s_n`.

**Sources**: [src/pke/lib/keyswitch/keyswitch-bv.cpp L172-L178](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L172-L178)

 [src/pke/lib/schemebase/base-multiparty.cpp L135-L175](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L135-L175)

---

## Error Handling and Edge Cases

### Level Management

BV key switching automatically handles level mismatches:

* Evaluation keys are generated at maximum level (full Q)
* During key switching, towers are dropped to match ciphertext level: `DropLastElements(sizeQ - sizeQl)`
* This ensures correct modulus alignment

### Security Considerations

1. **Fresh Noise**: Each evaluation key includes fresh Gaussian noise for security
2. **NoiseScale**: Applied to error terms via `ns * e` where `ns` is the noise scale parameter
3. **Key Distribution**: Supports various secret key distributions (GAUSSIAN, UNIFORM_TERNARY, SPARSE_TERNARY)

### Validation

The implementation assumes:

* Ciphertext has 2 or 3 elements (validated by caller)
* Evaluation key matches the target secret key
* Sufficient noise budget remains for operation

**Sources**: [src/pke/lib/keyswitch/keyswitch-bv.cpp L316-L323](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L316-L323)

 [src/pke/lib/keyswitch/keyswitch-bv.cpp L96-L102](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp#L96-L102)