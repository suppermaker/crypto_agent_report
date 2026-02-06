# Example Programs

> **Relevant source files**
> * [src/binfhe/examples/boolean-truth-tables.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp)
> * [src/pke/examples/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md)

## Purpose and Scope

This page catalogs all example programs included with OpenFHE, providing a comprehensive reference for users learning the library. Each example demonstrates specific cryptographic schemes, operations, or advanced features. The examples are organized by complexity level and functionality to help users find relevant code samples for their use cases.

For information about building and linking your own applications, see [CMake Configuration](/pfsongzw/openfhe-development/16.1-cmake-configuration). For details on specific cryptographic schemes, see [CKKS Scheme](/pfsongzw/openfhe-development/4-ckks-scheme-approximate-arithmetic), [BFV Scheme](/pfsongzw/openfhe-development/5-bfv-scheme-exact-integer-arithmetic), [BGV Scheme](/pfsongzw/openfhe-development/6-bgv-scheme-exact-integers-with-pre), and [BinFHE](/pfsongzw/openfhe-development/7-binfhe-boolean-circuit-evaluation). For parameter configuration details, see [Parameter Configuration](/pfsongzw/openfhe-development/3.1-parameter-configuration).

## Example Directory Structure

All PKE (Public Key Encryption) scheme examples are located in `src/pke/examples/`, while Boolean FHE examples are in `src/binfhe/examples/`. The examples follow a common structure:

```mermaid
flowchart TD

ExamplesRoot["Examples Root"]
PKEExamples["src/pke/examples/PKE Scheme Examples"]
BinFHEExamples["src/binfhe/examples/Boolean FHE Examples"]
SimpleExamples["Simple Examplessimple-*.cpp"]
AdvancedExamples["Advanced Examplesadvanced-*.cpp"]
FeatureExamples["Feature-Specificrotation.cpp, function-evaluation.cpp"]
SerialExamples["Serialization Examples*-serial.cpp"]
BooleanExamples["Boolean Gate Examplesboolean-*.cpp"]
SchemeSwitchExamples["Scheme Switchingscheme-switching*.cpp"]
GenCryptoContext["GenCryptoContext()CCParams configuration"]
EnableFeatures["Enable() featuresPKE, KEYSWITCH, LEVELEDSHEADVANCEDSHE, MULTIPARTY, FHE"]
Operations["Cryptographic OperationsKeyGen, Encrypt, EvalAddEvalMult, Decrypt"]

    ExamplesRoot --> PKEExamples
    ExamplesRoot --> BinFHEExamples
    PKEExamples --> SimpleExamples
    PKEExamples --> AdvancedExamples
    PKEExamples --> FeatureExamples
    PKEExamples --> SerialExamples
    BinFHEExamples --> BooleanExamples
    BinFHEExamples --> SchemeSwitchExamples
    SimpleExamples --> GenCryptoContext
    AdvancedExamples --> GenCryptoContext
    FeatureExamples --> GenCryptoContext
    GenCryptoContext --> EnableFeatures
    EnableFeatures --> Operations
```

**Sources:** [src/pke/examples/README.md L10-L57](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L10-L57)

## Example Programs by Category

### Simple Introductory Examples

These examples demonstrate basic workflows for each scheme, showing parameter configuration, context creation, key generation, encryption, basic operations, and decryption.

| Example File | Scheme | Key Features Demonstrated |
| --- | --- | --- |
| `simple-real-numbers.cpp` | CKKS | Basic CKKS operations: addition, multiplication, rotation on real numbers |
| `simple-complex-numbers.cpp` | CKKS | CKKS operations on complex numbers, including bootstrapping |
| `simple-integers.cpp` | BFV | Basic BFV operations: addition, multiplication, rotation on integers |
| `simple-integers-bgvrns.cpp` | BGV | Basic BGV operations: addition, multiplication, rotation on integers |
| `simple-ckks-bootstrapping.cpp` | CKKS | CKKS bootstrapping with full packing |
| `simple-real-numbers-serial.cpp` | CKKS | Serialization/deserialization workflow for CKKS |
| `simple-integers-serial.cpp` | BFV | Serialization/deserialization workflow for BFV |
| `simple-integers-serial-bgvrns.cpp` | BGV | Serialization/deserialization workflow for BGV |

### CKKS-Specific Examples

CKKS examples showcase approximate arithmetic over real and complex numbers, with various scaling techniques and advanced features.

| Example File | Focus Area | Description |
| --- | --- | --- |
| `advanced-real-numbers.cpp` | Advanced CKKS | Multiple advanced CKKS use cases |
| `advanced-real-numbers-128.cpp` | High Precision | High-precision (128-bit) CKKS operations |
| `simple-real-numbers-composite-scaling.cpp` | Composite Scaling | CKKS with `COMPOSITESCALING` mode |
| `simple-ckks-bootstrapping-composite-scaling.cpp` | Bootstrap + Composite | Single-precision bootstrapping with composite scaling |
| `iterative-ckks-bootstrapping-composite-scaling.cpp` | Bootstrap + Composite | Double-precision bootstrapping with composite scaling |
| `advanced-ckks-bootstrapping.cpp` | Sparse Packing | CKKS bootstrapping with sparse ciphertext packing |
| `iterative-ckks-bootstrapping.cpp` | Multiple Iterations | Running multiple bootstrap iterations for precision improvement |
| `ckks-noise-flooding.cpp` | Security Mode | `NOISE_FLOODING_DECRYPT` mode for enhanced security |
| `functional-bootstrapping-ckks.cpp` | Functional Bootstrap | Discrete lookup table evaluation over RLWE ciphertexts |
| `function-evaluation.cpp` | Function Approximation | Non-polynomial function evaluation using Chebyshev approximation |
| `polynomial-evaluation.cpp` | Polynomial Evaluation | Power series evaluation in CKKS |
| `polynomial-evaluation-high-precision-composite-scaling.cpp` | High-Precision Poly | 80-bit scaling factor polynomial evaluation |
| `linearwsum-evaluation.cpp` | Linear Weighted Sum | Efficient linear weighted sum computation |
| `inner-product.cpp` | Inner Product | Inner product computation (CKKS and BFV) |

### BFV and BGV Examples

These examples demonstrate exact integer arithmetic schemes.

| Example File | Scheme | Focus Area |
| --- | --- | --- |
| `depth-bfvrns.cpp` | BFV | Basic BFV homomorphic encryption |
| `depth-bfvrns-behz.cpp` | BFV | BEHZ multiplication variant |
| `depth-bgvrns.cpp` | BGV | Basic BGV homomorphic encryption |
| `rotation.cpp` | All PKE | `EvalRotate` usage across different schemes |

### Proxy Re-Encryption (PRE) Examples

BGV's unique PRE capabilities are demonstrated in these examples.

| Example File | Description |
| --- | --- |
| `pre-buffer.cpp` | Encryption, re-encryption, and decryption of packed binary data |
| `pre-hra-secure.cpp` | HRA-secure PRE with `NOISE_FLOODING_HRA` mode in BGV |

**Sources:** [src/pke/examples/README.md L20-L56](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L20-L56)

### Multiparty and Threshold FHE Examples

These examples demonstrate collaborative computation with multiple parties.

| Example File | Parties | Key Features |
| --- | --- | --- |
| `threshold-fhe.cpp` | Multiple | Threshold FHE examples in BGV, BFV, and CKKS |
| `threshold-fhe-5p.cpp` | 5 | Five-party threshold FHE in BFV |
| `interactive-bootstrapping.cpp` | 2 | Two-party interactive bootstrapping (with and without Chebyshev interpolation) |
| `tckks-interactive-mp-bootstrapping.cpp` | n | n-party interactive bootstrapping |
| `tckks-interactive-mp-bootstrapping-Chebyshev.cpp` | n | n-party interactive bootstrapping with Chebyshev interpolation |

For detailed information on multiparty operations, see [Multiparty and Threshold FHE](/pfsongzw/openfhe-development/11-multiparty-and-threshold-fhe).

### Boolean FHE (BinFHE) Examples

BinFHE examples demonstrate evaluation of Boolean circuits on encrypted bits.

| Example File | Description |
| --- | --- |
| `boolean-truth-tables.cpp` | Truth tables for binary gates (AND, OR, XOR, NAND, NOR, XNOR, XNOR) |
| `boolean-ap.cpp` | AP bootstrapping method |
| `boolean-lmkcdey.cpp` | LMKCDEY bootstrapping method |
| `boolean-multi-input.cpp` | Multi-input Boolean gates (Majority, CMUX) |
| `boolean-serial-binary.cpp` | Binary serialization for BinFHE |
| `boolean-serial-dynamic.cpp` | Dynamic (runtime-determined) serialization |
| `boolean-serial-json.cpp` | JSON serialization for BinFHE |

The BinFHE examples are located in `src/binfhe/examples/`. For more details, see [BinFHE - Boolean Circuit Evaluation](/pfsongzw/openfhe-development/7-binfhe-boolean-circuit-evaluation).

### Scheme Switching Examples

Scheme switching enables hybrid computations combining arithmetic (CKKS) and Boolean (FHEW) operations.

| Example File | Description |
| --- | --- |
| `scheme-switching.cpp` | Multiple use cases for CKKS ↔ FHEW switching |
| `scheme-switching-serial.cpp` | Scheme switching with serialization |

For detailed information, see [Scheme Switching](/pfsongzw/openfhe-development/7.3-scheme-switching).

**Sources:** [src/pke/examples/README.md L20-L56](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L20-L56)

## Example Workflow Pattern

All examples follow a consistent workflow pattern that maps directly to OpenFHE's API:

```mermaid
flowchart TD

Start["Example Program Start"]
Include["#include 'openfhe.h'or scheme-specific headers"]
CreateParams["Create Parameter ObjectCCParams<CryptoContextCKKS> parametersCCParams<CryptoContextBFVRNS> parametersCCParams<CryptoContextBGVRNS> parameters"]
SetParams["Set ParametersSetMultiplicativeDepth()SetScalingModSize()SetBatchSize()SetSecurityLevel()"]
GenContext["Generate CryptoContextauto cc = GenCryptoContext(parameters)"]
EnableFeatures["Enable Required Featurescc->Enable(PKE)cc->Enable(KEYSWITCH)cc->Enable(LEVELEDSHE)cc->Enable(ADVANCEDSHE)"]
KeyGen["Generate Keysauto keyPair = cc->KeyGen()cc->EvalMultKeyGen(keyPair.secretKey)cc->EvalRotateKeyGen(keyPair.secretKey, indices)"]
Encode["Encode Plaintextauto ptxt = cc->MakeCKKSPackedPlaintext(vector)auto ptxt = cc->MakePackedPlaintext(vector)"]
Encrypt["Encryptauto ctxt = cc->Encrypt(keyPair.publicKey, ptxt)"]
Operations["Homomorphic Operationscc->EvalAdd(ctxt1, ctxt2)cc->EvalMult(ctxt1, ctxt2)cc->EvalRotate(ctxt, index)cc->Bootstrap(ctxt)"]
Decrypt["DecryptPlaintext resultcc->Decrypt(keyPair.secretKey, ctxt, &result)"]
Decode["Decode Resultresult->GetRealPackedValue()result->GetPackedValue()"]
End["Example Complete"]

    Start --> Include
    Include --> CreateParams
    CreateParams --> SetParams
    SetParams --> GenContext
    GenContext --> EnableFeatures
    EnableFeatures --> KeyGen
    KeyGen --> Encode
    Encode --> Encrypt
    Encrypt --> Operations
    Operations --> Decrypt
    Decrypt --> Decode
    Decode --> End
```

**Sources:** [src/pke/examples/README.md L76-L123](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L76-L123)

## Code Entity Mapping: GenCryptoContext Workflow

This diagram maps the natural language workflow to specific code entities and their relationships:

```mermaid
flowchart TD

UserCode["User Application Code"]
CCParamsObj["CCParams<CryptoContextCKKS>CCParams<CryptoContextBFVRNS>CCParams<CryptoContextBGVRNS>"]
SetMethods["Setter MethodsSetMultiplicativeDepth(uint32_t)SetScalingModSize(uint32_t)SetFirstModSize(uint32_t)SetBatchSize(uint32_t)SetSecurityLevel(SecurityLevel)SetRingDim(uint32_t)"]
GenCryptoContextFunc["GenCryptoContext(parameters)Function in gen-cryptocontext.h"]
Validation["validateParametersForCryptocontext()in gencryptocontextparamsvalidation.cpp"]
ParamCreation["Create CryptoParametersscheme-specific parameter objects"]
SchemeInst["Instantiate SchemeCKKSRNS, BFVRNS, or BGVRNS"]
ContextReturn["Return CryptoContextImpl<Element>Shared pointer to context"]
EnableCall["cc->Enable(PKESchemeFeature)PKE, KEYSWITCH, LEVELEDSHEADVANCEDSHE, MULTIPARTY, FHE"]
KeyGenCall["cc->KeyGen()Returns KeyPair<Element>"]
EvalKeyGen["cc->EvalMultKeyGen(secretKey)cc->EvalAutomorphismKeyGen(secretKey, indices)cc->EvalSumKeyGen(secretKey)"]
KeyCache["Static Key Caches_evalMultKeyMap[keyTag]s_evalAutomorphismKeyMap[keyTag]"]
Operations["Homomorphic Operationscc->EvalAdd(Ciphertext, Ciphertext)cc->EvalMult(Ciphertext, Ciphertext)cc->EvalRotate(Ciphertext, int32_t)cc->EvalSum(Ciphertext, uint32_t)"]

    UserCode --> CCParamsObj
    CCParamsObj --> SetMethods
    SetMethods --> GenCryptoContextFunc
    GenCryptoContextFunc --> Validation
    Validation --> ParamCreation
    ParamCreation --> SchemeInst
    SchemeInst --> ContextReturn
    ContextReturn --> EnableCall
    EnableCall --> KeyGenCall
    KeyGenCall --> EvalKeyGen
    EvalKeyGen --> KeyCache
    KeyCache --> Operations
```

**Sources:** [src/pke/examples/README.md L76-L123](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L76-L123)

 [src/pke/examples/README.md L125-L212](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L125-L212)

## Feature Coverage Matrix

The following table shows which examples demonstrate specific features and operations:

| Feature/Operation | Example Programs |
| --- | --- |
| **Basic Arithmetic** | `simple-real-numbers.cpp`, `simple-integers.cpp`, `simple-integers-bgvrns.cpp` |
| **Multiplication + Relinearization** | All simple examples, `depth-*.cpp` |
| **Rotation (EvalRotate)** | `rotation.cpp`, all simple examples |
| **Summation (EvalSum)** | `advanced-real-numbers.cpp` |
| **Inner Product** | `inner-product.cpp` |
| **Polynomial Evaluation** | `polynomial-evaluation.cpp`, `polynomial-evaluation-high-precision-composite-scaling.cpp` |
| **Function Approximation** | `function-evaluation.cpp` |
| **CKKS Bootstrapping** | `simple-ckks-bootstrapping.cpp`, `advanced-ckks-bootstrapping.cpp`, `iterative-ckks-bootstrapping.cpp` |
| **Functional Bootstrapping** | `functional-bootstrapping-ckks.cpp` |
| **Composite Scaling** | `simple-real-numbers-composite-scaling.cpp`, `iterative-ckks-bootstrapping-composite-scaling.cpp` |
| **Noise Flooding** | `ckks-noise-flooding.cpp`, `pre-hra-secure.cpp` |
| **BV Key Switching** | Most examples (default for many schemes) |
| **HYBRID Key Switching** | Examples with `SetKeySwitchTechnique(HYBRID)` |
| **Serialization** | `*-serial.cpp` examples |
| **Proxy Re-Encryption** | `pre-buffer.cpp`, `pre-hra-secure.cpp` |
| **Threshold FHE** | `threshold-fhe.cpp`, `threshold-fhe-5p.cpp` |
| **Interactive Bootstrapping** | `interactive-bootstrapping.cpp`, `tckks-interactive-mp-bootstrapping*.cpp` |
| **Boolean Gates** | `boolean-truth-tables.cpp`, `boolean-multi-input.cpp` |
| **Scheme Switching** | `scheme-switching.cpp`, `scheme-switching-serial.cpp` |
| **BEHZ Multiplication** | `depth-bfvrns-behz.cpp` |

**Sources:** [src/pke/examples/README.md L20-L56](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L20-L56)

## BinFHE Example Structure

BinFHE examples follow a simpler workflow focused on Boolean operations:

```mermaid
flowchart TD

Start["BinFHE Example Start"]
CreateContext["Create BinFHEContextauto cc = BinFHEContext()"]
GenBinContext["Generate Contextcc.GenerateBinFHEContext(securityLevel)STD128, STD192, STD256, TOY, MEDIUM"]
KeyGenBin["Generate Secret Keyauto sk = cc.KeyGen()"]
BTKeyGen["Generate Bootstrap Keyscc.BTKeyGen(sk)"]
EncryptBit["Encrypt Bitsauto ct1 = cc.Encrypt(sk, 1)auto ct0 = cc.Encrypt(sk, 0)"]
EvalGate["Evaluate Binary Gatescc.EvalBinGate(AND, ct1, ct2)cc.EvalBinGate(OR, ct1, ct2)cc.EvalBinGate(XOR, ct1, ct2)cc.EvalBinGate(NAND, ct1, ct2)"]
DecryptBit["Decrypt ResultLWEPlaintext resultcc.Decrypt(sk, ctResult, &result)"]
End["Example Complete"]

    Start --> CreateContext
    CreateContext --> GenBinContext
    GenBinContext --> KeyGenBin
    KeyGenBin --> BTKeyGen
    BTKeyGen --> EncryptBit
    EncryptBit --> EvalGate
    EvalGate --> DecryptBit
    DecryptBit --> End
```

**Sources:** [src/binfhe/examples/boolean-truth-tables.cpp L40-L96](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp#L40-L96)

## Learning Path: From Simple to Advanced

The examples are designed to follow a progressive learning path:

```mermaid
flowchart TD

Level1["Level 1: Basic OperationsStart Here"]
Level2["Level 2: Scheme Features"]
Level3["Level 3: Advanced Operations"]
Level4["Level 4: Specialized Features"]
Simple1["simple-real-numbers.cppsimple-integers.cppsimple-integers-bgvrns.cpp"]
Scheme1["depth-bfvrns.cppdepth-bgvrns.cpprotation.cpp"]
Advanced1["advanced-real-numbers.cpppolynomial-evaluation.cppfunction-evaluation.cppinner-product.cpp"]
Bootstrap["simple-ckks-bootstrapping.cppadvanced-ckks-bootstrapping.cppiterative-ckks-bootstrapping.cpp"]
Multiparty["threshold-fhe.cppinteractive-bootstrapping.cpptckks-interactive-mp-bootstrapping.cpp"]
PRE["pre-buffer.cpppre-hra-secure.cpp"]
SchemeSwitch["scheme-switching.cppfunctional-bootstrapping-ckks.cpp"]
Security["ckks-noise-flooding.cpp"]
BinFHEStart["BinFHE Pathboolean-truth-tables.cpp"]
BinFHEAdv["boolean-multi-input.cppboolean-ap.cppboolean-lmkcdey.cpp"]
Serial["Serialization Branchsimple-*-serial.cpp"]

    Level1 --> Simple1
    Simple1 --> Level2
    Level2 --> Scheme1
    Scheme1 --> Level3
    Level3 --> Advanced1
    Advanced1 --> Level4
    Level4 --> Bootstrap
    Level4 --> Multiparty
    Level4 --> PRE
    Level4 --> SchemeSwitch
    Level4 --> Security
    Level1 --> BinFHEStart
    BinFHEStart --> BinFHEAdv
    Level2 --> Serial
```

**Sources:** [src/pke/examples/README.md L20-L56](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L20-L56)

## Running Examples

### Building Examples

Examples are built automatically when you build OpenFHE. From the build directory:

```
mkdir build
cd build
cmake ..
make
```

All PKE examples will be in `build/bin/examples/pke/`, and BinFHE examples in `build/bin/examples/binfhe/`.

### Linking Your Own Project

To create your own application using OpenFHE:

1. Copy `CMakeLists.User.txt` to your project directory and rename it to `CMakeLists.txt`
2. Add your source files: `add_executable(myapp myapp.cpp)`
3. Build:
```
mkdir build
cd build
cmake ..
make
```

For detailed CMake configuration, see [CMake Configuration](/pfsongzw/openfhe-development/16.1-cmake-configuration).

**Sources:** [src/pke/examples/README.md L58-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L58-L74)

## Common Example Patterns

### Pattern 1: Basic CKKS Example

```
// 1. Create parameter object
CCParams<CryptoContextCKKS> parameters;
parameters.SetMultiplicativeDepth(1);
parameters.SetScalingModSize(50);
parameters.SetBatchSize(8);

// 2. Generate context
auto cc = GenCryptoContext(parameters);

// 3. Enable features
cc->Enable(PKE);
cc->Enable(KEYSWITCH);
cc->Enable(LEVELEDSHE);

// 4. Generate keys
auto keyPair = cc->KeyGen();
cc->EvalMultKeyGen(keyPair.secretKey);

// 5. Encode and encrypt
std::vector<double> x = {1.0, 2.0, 3.0, 4.0};
auto ptxt = cc->MakeCKKSPackedPlaintext(x);
auto ctxt = cc->Encrypt(keyPair.publicKey, ptxt);

// 6. Perform operations
auto result = cc->EvalMult(ctxt, ctxt);

// 7. Decrypt and decode
Plaintext ptxtResult;
cc->Decrypt(keyPair.secretKey, result, &ptxtResult);
ptxtResult->SetLength(x.size());
```

### Pattern 2: BinFHE Example

```
// 1. Create and generate context
auto cc = BinFHEContext();
cc.GenerateBinFHEContext(STD128);

// 2. Generate keys
auto sk = cc.KeyGen();
cc.BTKeyGen(sk);

// 3. Encrypt bits
auto ct1 = cc.Encrypt(sk, 1);
auto ct0 = cc.Encrypt(sk, 0);

// 4. Evaluate gates
auto ctAND = cc.EvalBinGate(AND, ct1, ct0);

// 5. Decrypt
LWEPlaintext result;
cc.Decrypt(sk, ctAND, &result);
```

### Pattern 3: Serialization Example

```
// Serialize context
if (!Serial::SerializeToFile(DATAFOLDER + "/context.txt", cc, SerType::BINARY)) {
    std::cerr << "Error serializing context" << std::endl;
}

// Serialize keys
if (!Serial::SerializeToFile(DATAFOLDER + "/key-public.txt", 
                             cc, keyPair.publicKey, SerType::BINARY)) {
    std::cerr << "Error serializing public key" << std::endl;
}

// Deserialize context
CryptoContext<DCRTPoly> ccNew;
if (!Serial::DeserializeFromFile(DATAFOLDER + "/context.txt", 
                                  ccNew, SerType::BINARY)) {
    std::cerr << "Error deserializing context" << std::endl;
}
```

**Sources:** [src/pke/examples/README.md L106-L123](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L106-L123)

## Parameter Configuration Reference

Key parameters used across examples:

| Parameter | Method | Description | Common Values |
| --- | --- | --- | --- |
| Multiplicative Depth | `SetMultiplicativeDepth(uint32_t)` | Number of multiplications before bootstrap | 1-20 |
| Scaling Modulus Size | `SetScalingModSize(uint32_t)` | Bits in scaling factor (CKKS/BGV) | 50-60 |
| First Modulus Size | `SetFirstModSize(uint32_t)` | Special first modulus (CKKS/BGV) | 60 |
| Batch Size | `SetBatchSize(uint32_t)` | Number of slots for packing | 8, 16, 4096, 8192 |
| Security Level | `SetSecurityLevel(SecurityLevel)` | HE security standard compliance | `HEStd_128_classic`, `HEStd_NotSet` |
| Ring Dimension | `SetRingDim(uint32_t)` | Ring dimension (power of 2) | 4096, 8192, 16384 |
| Key Switching | `SetKeySwitchTechnique(KeySwitchTechnique)` | BV or HYBRID | `BV`, `HYBRID` |
| Scaling Technique | `SetScalingTechnique(ScalingTechnique)` | CKKS/BGV rescaling method | `FIXEDMANUAL`, `FLEXIBLEAUTO` |
| Plaintext Modulus | `SetPlaintextModulus(uint64_t)` | Plaintext space modulus (BFV/BGV) | 65537, 1032193 |

For complete parameter descriptions, see [Parameter Configuration](/pfsongzw/openfhe-development/3.1-parameter-configuration) and the detailed reference in [src/pke/examples/README.md L125-L212](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L125-L212)

**Sources:** [src/pke/examples/README.md L125-L212](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L125-L212)

## Quick Reference: Example to Documentation Mapping

| To Learn About | Start With Example | See Documentation |
| --- | --- | --- |
| CKKS basics | `simple-real-numbers.cpp` | [CKKS Encoding and Basic Operations](/pfsongzw/openfhe-development/4.1-ckks-encoding-and-basic-operations) |
| BFV basics | `simple-integers.cpp` | [BFV Operations](/pfsongzw/openfhe-development/5.1-bfv-operations-and-multiplication-techniques) |
| BGV basics | `simple-integers-bgvrns.cpp` | [BGV Parameter Management](/pfsongzw/openfhe-development/6.1-bgv-parameter-management) |
| Bootstrapping | `simple-ckks-bootstrapping.cpp` | [CKKS Bootstrapping](/pfsongzw/openfhe-development/4.3-ckks-bootstrapping) |
| Rotations | `rotation.cpp` | [Rotations and Automorphisms](/pfsongzw/openfhe-development/9.1-rotations-and-automorphisms) |
| Polynomial evaluation | `polynomial-evaluation.cpp` | [Polynomial and Function Evaluation](/pfsongzw/openfhe-development/9.3-polynomial-and-function-evaluation) |
| Threshold FHE | `threshold-fhe.cpp` | [Multiparty and Threshold FHE](/pfsongzw/openfhe-development/11-multiparty-and-threshold-fhe) |
| Boolean gates | `boolean-truth-tables.cpp` | [BinFHE Context and Operations](/pfsongzw/openfhe-development/7.1-binfhe-context-and-operations) |
| Scheme switching | `scheme-switching.cpp` | [Scheme Switching](/pfsongzw/openfhe-development/7.3-scheme-switching) |
| Serialization | `simple-real-numbers-serial.cpp` | [Serialization and Persistence](/pfsongzw/openfhe-development/13-serialization-and-persistence) |
| Proxy re-encryption | `pre-hra-secure.cpp` | [Proxy Re-Encryption in BGV](/pfsongzw/openfhe-development/6.2-proxy-re-encryption-in-bgv) |
| Noise flooding | `ckks-noise-flooding.cpp` | [Noise Flooding Modes](/pfsongzw/openfhe-development/12.2-noise-flooding-modes) |

**Sources:** [src/pke/examples/README.md L20-L56](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L20-L56)