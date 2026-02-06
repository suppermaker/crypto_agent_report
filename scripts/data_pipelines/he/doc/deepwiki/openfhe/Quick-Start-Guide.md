# Quick Start Guide

> **Relevant source files**
> * [src/binfhe/examples/boolean-truth-tables.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp)
> * [src/pke/examples/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md)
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

This guide provides a practical introduction to using OpenFHE for homomorphic encryption. It covers the essential steps to create a cryptographic context, generate keys, encrypt data, perform homomorphic operations, and decrypt results. This guide focuses on getting started quickly with working examples.

For detailed architectural information, see [System Architecture](/pfsongzw/openfhe-development/1.1-system-architecture). For in-depth parameter configuration, see [Parameter Configuration](/pfsongzw/openfhe-development/3.1-parameter-configuration). For scheme-specific details, refer to [CKKS Scheme](/pfsongzw/openfhe-development/4-ckks-scheme-approximate-arithmetic), [BFV Scheme](/pfsongzw/openfhe-development/5-bfv-scheme-exact-integer-arithmetic), [BGV Scheme](/pfsongzw/openfhe-development/6-bgv-scheme-exact-integers-with-pre), and [BinFHE](/pfsongzw/openfhe-development/7-binfhe-boolean-circuit-evaluation).

---

## OpenFHE Entry Points

OpenFHE provides two primary systems for homomorphic encryption, each with its own context class and workflow:

| System | Context Class | Use Case | Schemes | Example File |
| --- | --- | --- | --- | --- |
| **PKE** | `CryptoContext<Element>` | Packed vector operations over encrypted data | CKKS (approximate), BFV (exact integers), BGV (exact integers) | `simple-real-numbers.cpp`, `simple-integers.cpp` |
| **BinFHE** | `BinFHEContext` | Boolean circuit evaluation on encrypted bits | FHEW, GINX | `boolean-truth-tables.cpp` |

The remainder of this guide demonstrates the workflow for both systems.

---

## PKE Workflow: GenCryptoContext Approach

The PKE system (Public Key Encryption) supports schemes like CKKS, BFV, and BGV for operations on packed vectors of encrypted data. The standard approach uses `GenCryptoContext()` to create the cryptographic context.

### Step-by-Step Workflow

```mermaid
flowchart TD

Start["User Application"]
Params["Create CCParams<CryptoContextXXX>CCParams<CryptoContextCKKS>CCParams<CryptoContextBFV>CCParams<CryptoContextBGV>"]
SetParams["Configure ParametersSetMultiplicativeDepth()SetScalingModSize()SetBatchSize()SetSecurityLevel()"]
GenContext["GenCryptoContext(parameters)Returns: CryptoContext<DCRTPoly>"]
Enable["Enable FeaturesEnable(PKE)Enable(KEYSWITCH)Enable(LEVELEDSHE)Enable(ADVANCEDSHE)"]
KeyGen["Generate KeysKeyGen() → KeyPairEvalMultKeyGen(sk)EvalAutomorphismKeyGen(sk, indices)"]
Encode["Create and Encode PlaintextMakeCKKSPackedPlaintext()MakePackedPlaintext()"]
Encrypt["Encrypt(plaintext, publicKey)Returns: Ciphertext<DCRTPoly>"]
Ops["Homomorphic OperationsEvalAdd(ct1, ct2)EvalMult(ct1, ct2)EvalRotate(ct, index)EvalSum(ct, batchSize)"]
Decrypt["Decrypt(ciphertext, privateKey)Extract result from Plaintext"]

    Start --> Params
    Params --> SetParams
    SetParams --> GenContext
    GenContext --> Enable
    Enable --> KeyGen
    KeyGen --> Encode
    Encode --> Encrypt
    Encrypt --> Ops
    Ops --> Decrypt
```

**Diagram: PKE Workflow from Parameter Configuration to Result Extraction**

Sources: [src/pke/examples/README.md L76-L124](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L76-L124)

 [src/pke/include/cryptocontext.h L72-L84](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L72-L84)

### Minimal CKKS Example

The following example demonstrates real number encryption using CKKS:

```
#include "openfhe.h"

using namespace lbcrypto;

// Step 1: Create parameter object
CCParams<CryptoContextCKKS> parameters;
parameters.SetMultiplicativeDepth(1);
parameters.SetScalingModSize(50);
parameters.SetBatchSize(8);

// Step 2: Generate cryptocontext
auto cryptoContext = GenCryptoContext(parameters);

// Step 3: Enable required features
cryptoContext->Enable(PKE);
cryptoContext->Enable(KEYSWITCH);
cryptoContext->Enable(LEVELEDSHE);

// Step 4: Generate keys
auto keyPair = cryptoContext->KeyGen();
cryptoContext->EvalMultKeyGen(keyPair.secretKey);

// Step 5: Encode and encrypt
std::vector<double> x = {0.25, 0.5, 0.75, 1.0};
auto plaintext = cryptoContext->MakeCKKSPackedPlaintext(x);
auto ciphertext = cryptoContext->Encrypt(keyPair.publicKey, plaintext);

// Step 6: Perform operations
auto result = cryptoContext->EvalMult(ciphertext, ciphertext);  // x^2

// Step 7: Decrypt
Plaintext plaintextResult;
cryptoContext->Decrypt(keyPair.secretKey, result, &plaintextResult);
```

Sources: [src/pke/examples/README.md L106-L123](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L106-L123)

### Core PKE Classes and Methods

```mermaid
flowchart TD

subgraph Homomorphic_Operations ["Homomorphic Operations"]
end

subgraph EncryptionDecryption ["Encryption/Decryption"]
end

subgraph Plaintext_Creation ["Plaintext Creation"]
end

subgraph Key_Management ["Key Management"]
end

subgraph Context_Generation ["Context Generation"]
end

subgraph Parameter_Configuration ["Parameter Configuration"]
end

CCParams["CCParams<CryptoContextCKKS>CCParams<CryptoContextBFV>CCParams<CryptoContextBGV>"]
SetMethods["SetMultiplicativeDepth(depth)SetScalingModSize(size)SetBatchSize(size)SetSecurityLevel(level)SetRingDim(dim)"]
GenCrypto["GenCryptoContext(parameters)Returns: CryptoContext<DCRTPoly>"]
CryptoContextImpl["CryptoContextImpl<Element>Main orchestrator class"]
KeyGen["cryptoContext->KeyGen()Returns: KeyPair<Element>"]
EvalMultKeyGen["cryptoContext->EvalMultKeyGen(sk)Stores in s_evalMultKeyMap"]
EvalRotKeyGen["cryptoContext->EvalAtIndexKeyGen(sk, indices)Stores in s_evalAutomorphismKeyMap"]
MakeCKKS["MakeCKKSPackedPlaintext(vector)Returns: Plaintext"]
MakePacked["MakePackedPlaintext(vector)Returns: Plaintext"]
Encrypt["Encrypt(pk, plaintext)Returns: Ciphertext<Element>"]
Decrypt["Decrypt(sk, ciphertext, *plaintext)Returns: DecryptResult"]
EvalAdd["EvalAdd(ct1, ct2)"]
EvalMult["EvalMult(ct1, ct2)"]
EvalRotate["EvalRotate(ct, index)"]
EvalSum["EvalSum(ct, batchSize)"]

    CCParams --> SetMethods
    GenCrypto --> CryptoContextImpl
    SetMethods --> GenCrypto
    CryptoContextImpl --> KeyGen
    CryptoContextImpl --> EvalMultKeyGen
    CryptoContextImpl --> EvalRotKeyGen
    CryptoContextImpl --> MakeCKKS
    CryptoContextImpl --> MakePacked
    CryptoContextImpl --> Encrypt
    CryptoContextImpl --> Decrypt
    CryptoContextImpl --> EvalAdd
    CryptoContextImpl --> EvalMult
    CryptoContextImpl --> EvalRotate
    CryptoContextImpl --> EvalSum
```

**Diagram: PKE Core Classes Mapping Natural Language to Code Entities**

Sources: [src/pke/include/cryptocontext.h L84-L1557](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L84-L1557)

 [src/pke/examples/README.md L76-L98](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L76-L98)

### Common Parameter Settings

The following table shows typical parameter configurations for different use cases:

| Parameter | Method | CKKS Example | BFV/BGV Example | Description |
| --- | --- | --- | --- | --- |
| Multiplicative Depth | `SetMultiplicativeDepth(d)` | `1` | `2` | Max multiplication depth before bootstrapping |
| Scaling Modulus Size | `SetScalingModSize(s)` | `50` | N/A (CKKS/BGV only) | Bits in scaling modulus |
| First Modulus Size | `SetFirstModSize(f)` | `60` | `60` | Bits in first prime modulus |
| Batch Size | `SetBatchSize(n)` | `8` or `16` | `8` or `16` | Number of slots for packing |
| Security Level | `SetSecurityLevel(l)` | `HEStd_128_classic` | `HEStd_128_classic` | Security standard (128/192/256 bits) |
| Ring Dimension | `SetRingDim(n)` | Auto | Auto | Usually auto-computed from security level |
| Plaintext Modulus | `SetPlaintextModulus(t)` | N/A | `65537` | Required for BFV/BGV |

Sources: [src/pke/examples/README.md L125-L212](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L125-L212)

### Feature Flags

Before using certain operations, you must enable the corresponding feature:

```
cryptoContext->Enable(PKE);           // Basic encryption/decryption
cryptoContext->Enable(KEYSWITCH);     // Key switching operations
cryptoContext->Enable(LEVELEDSHE);    // Add, Mult, ModReduce
cryptoContext->Enable(ADVANCEDSHE);   // Rotations, EvalSum, EvalPoly
cryptoContext->Enable(MULTIPARTY);    // Threshold FHE operations
cryptoContext->Enable(FHE);           // Bootstrapping
cryptoContext->Enable(SCHEMESWITCH);  // CKKS <-> FHEW switching
```

The `Enable()` method instantiates the necessary algorithm components within the scheme. Each feature corresponds to a specific capability set.

Sources: [src/pke/include/schemebase/base-scheme.h L97-L114](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemebase/base-scheme.h#L97-L114)

 [src/pke/examples/README.md L99-L104](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L99-L104)

---

## BinFHE Workflow: Boolean Circuit Evaluation

The BinFHE system provides a separate context for evaluating Boolean circuits on encrypted bits. It uses the `BinFHEContext` class with a different API than the PKE system.

### BinFHE Step-by-Step Workflow

```mermaid
flowchart TD

Start["User Application"]
CreateContext["Create BinFHEContextauto cc = BinFHEContext()"]
GenContext["GenerateBinFHEContext(secLevel)STD128, STD192, STD256TOY, MEDIUM"]
KeyGen["Generate Keysauto sk = cc.KeyGen()"]
BTKeyGen["Generate Bootstrapping Keyscc.BTKeyGen(sk)"]
Encrypt["Encrypt Bitsauto ct1 = cc.Encrypt(sk, 1)auto ct0 = cc.Encrypt(sk, 0)"]
Gates["Evaluate Boolean Gatescc.EvalBinGate(AND, ct1, ct2)cc.EvalBinGate(OR, ct1, ct2)cc.EvalBinGate(XOR, ct1, ct2)cc.EvalBinGate(NAND, ct1, ct2)"]
Decrypt["Decrypt ResultLWEPlaintext resultcc.Decrypt(sk, ct, &result)"]

    Start --> CreateContext
    CreateContext --> GenContext
    GenContext --> KeyGen
    KeyGen --> BTKeyGen
    BTKeyGen --> Encrypt
    Encrypt --> Gates
    Gates --> Decrypt
```

**Diagram: BinFHE Workflow for Boolean Circuit Evaluation**

Sources: [src/binfhe/examples/boolean-truth-tables.cpp L40-L96](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp#L40-L96)

### Minimal BinFHE Example

The following example demonstrates Boolean gate evaluation:

```
#include "binfhecontext.h"

using namespace lbcrypto;

// Step 1: Create and generate context
auto cc = BinFHEContext();
cc.GenerateBinFHEContext(STD128);  // 128-bit security

// Step 2: Generate keys
auto sk = cc.KeyGen();
cc.BTKeyGen(sk);  // Bootstrap keys

// Step 3: Encrypt bits
auto ct1 = cc.Encrypt(sk, 1);  // TRUE
auto ct0 = cc.Encrypt(sk, 0);  // FALSE

// Step 4: Evaluate gates
auto ctAND = cc.EvalBinGate(AND, ct1, ct0);
auto ctOR  = cc.EvalBinGate(OR, ct1, ct0);
auto ctXOR = cc.EvalBinGate(XOR, ct1, ct1);

// Step 5: Decrypt
LWEPlaintext result;
cc.Decrypt(sk, ctAND, &result);
// result = 0 (since 1 AND 0 = 0)
```

Sources: [src/binfhe/examples/boolean-truth-tables.cpp L40-L96](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp#L40-L96)

### BinFHE Core Components

```mermaid
flowchart TD

subgraph Decryption ["Decryption"]
end

subgraph Boolean_Gates ["Boolean Gates"]
end

subgraph Encryption ["Encryption"]
end

subgraph Key_Generation ["Key Generation"]
end

subgraph Context_Management ["Context Management"]
end

BinFHEContext["BinFHEContextMain orchestrator for Boolean FHE"]
GenBinFHE["GenerateBinFHEContext(secLevel)Initializes parameters"]
KeyGenMethod["KeyGen()Returns: LWEPrivateKey"]
BTKeyGenMethod["BTKeyGen(sk)Generates bootstrapping keys"]
EncryptMethod["Encrypt(sk, bit)Returns: LWECiphertext"]
EvalBinGate["EvalBinGate(gate, ct1, ct2)Gates: AND, OR, XOR, NANDNOR, XNOR, MAJORITY"]
EvalNOT["EvalNOT(ct)Unary NOT operation"]
DecryptMethod["Decrypt(sk, ct, *result)result: LWEPlaintext (0 or 1)"]

    BinFHEContext --> GenBinFHE
    BinFHEContext --> KeyGenMethod
    BinFHEContext --> BTKeyGenMethod
    BinFHEContext --> EncryptMethod
    BinFHEContext --> EvalBinGate
    BinFHEContext --> EvalNOT
    BinFHEContext --> DecryptMethod
```

**Diagram: BinFHE Classes Mapping to Code Entities**

Sources: [src/binfhe/examples/boolean-truth-tables.cpp L36-L194](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp#L36-L194)

### BinFHE Security Levels

BinFHE provides predefined parameter sets for different security levels:

| Security Level | Description | Use Case |
| --- | --- | --- |
| `TOY` | Minimal security, fast | Testing and development only |
| `MEDIUM` | >100 bits security | General prototyping |
| `STD128` | 128 bits security | Standard production use |
| `STD192` | 192 bits security | High security requirements |
| `STD256` | 256 bits security | Maximum security |

Each security level has multiple parameter set variants optimized for different trade-offs between performance and noise management.

Sources: [src/binfhe/examples/boolean-truth-tables.cpp L46-L50](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp#L46-L50)

---

## Comparison: PKE vs BinFHE

| Aspect | PKE (CKKS/BFV/BGV) | BinFHE |
| --- | --- | --- |
| **Context Class** | `CryptoContext<DCRTPoly>` | `BinFHEContext` |
| **Data Type** | Packed vectors (integers or reals) | Single bits |
| **Operations** | Arithmetic (add, multiply, rotate) | Boolean gates (AND, OR, XOR) |
| **Key Types** | `KeyPair<Element>` (public/private), `EvalKey<Element>` | `LWEPrivateKey` |
| **Ciphertext Type** | `Ciphertext<Element>` | `LWECiphertext` |
| **Setup Complexity** | Parameter configuration required | Simple security level selection |
| **Primary Use Case** | Statistical/ML computations on vectors | Binary circuit evaluation, comparisons |
| **Bootstrapping** | Optional, for depth > multiplicativeDepth | Automatic per gate (fast bootstrapping) |

---

## Key Takeaways

1. **PKE Approach**: Use `GenCryptoContext()` with `CCParams<CryptoContextXXX>` for CKKS/BFV/BGV schemes. Configure parameters, enable features, generate keys, then operate on packed vectors.
2. **BinFHE Approach**: Use `BinFHEContext` for Boolean operations. Generate context with security level, generate keys including bootstrap keys, then evaluate gates directly.
3. **Feature Enablement**: PKE requires explicit feature enablement (`Enable(PKE)`, `Enable(LEVELEDSHE)`, etc.) before operations can be performed.
4. **Key Generation**: PKE requires multiple key generation steps (basic keys + evaluation keys). BinFHE requires basic key generation plus bootstrapping key generation.
5. **Example Files**: See `simple-real-numbers.cpp` for CKKS, `simple-integers.cpp` for BFV/BGV, and `boolean-truth-tables.cpp` for BinFHE complete working examples.

For detailed examples and advanced usage patterns, examine the example programs in [src/pke/examples/](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/)

 and [src/binfhe/examples/](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/)

 For comprehensive parameter tuning, consult [Parameter Configuration](/pfsongzw/openfhe-development/3.1-parameter-configuration).

Sources: [src/pke/examples/README.md L1-L212](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L1-L212)

 [src/binfhe/examples/boolean-truth-tables.cpp L1-L194](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp#L1-L194)

 [src/pke/include/cryptocontext.h L72-L585](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/cryptocontext.h#L72-L585)