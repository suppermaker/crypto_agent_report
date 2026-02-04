# Examples and Usage

> **Relevant source files**
> * [docs/sphinx_rsts/intro/quickstart.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/quickstart.rst)
> * [docs/sphinx_rsts/intro/using_the_library.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/using_the_library.rst)
> * [docs/sphinx_rsts/modules/binfhe.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/binfhe.rst)
> * [docs/sphinx_rsts/modules/pke/pke_keyswitch.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/pke/pke_keyswitch.rst)
> * [docs/sphinx_rsts/modules/pke/pke_scheme.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/pke/pke_scheme.rst)
> * [src/pke/examples/README.md](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md)
> * [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp)

This document provides a comprehensive guide to OpenFHE examples and demonstrates how to use the OpenFHE library for homomorphic encryption applications. It covers basic usage patterns across different encryption schemes, including code examples and parameter selection guidance.

For information about testing the library functionality, see [Testing Framework](/openfheorg/openfhe-development/5.2-testing-framework), and for general utilities available in the library, see [Utilities](/openfheorg/openfhe-development/5.3-utilities).

## Overview of OpenFHE Examples

OpenFHE includes a variety of examples that demonstrate its capabilities across different homomorphic encryption schemes. These examples are organized into several categories:

### Example Categories

```mermaid
flowchart TD

subgraph PKE_Examples ["PKE Examples"]
end

subgraph Core_Examples ["Core Examples"]
end

subgraph Boolean_FHE ["Boolean FHE"]
end

subgraph OpenFHE_Examples ["OpenFHE Examples"]
end

BooleanFHE["Boolean FHE Examples(src/binfhe/examples/)"]
CoreExamples["Core Examples(src/core/examples/)"]
PKEExamples["PKE Examples(src/pke/examples/)"]
BooleanOps["Boolean Gates- AND, OR, NOT, etc."]
BooleanBoot["Bootstrapping Methods- AP, GINX, LMKCDEY"]
BooleanSerial["Serialization- Binary & JSON"]
Parallel["Parallel Computing- OpenMP integration"]
Sampling["Gaussian Sampling- Distribution generation"]
BasicHE["Basic HE Operations- BGV, BFV schemes"]
SimpleOps["Simple Operations- Integer & Real numbers"]
AdvancedCKKS["Advanced CKKS- Bootstrapping, high-precision"]
MiscOps["Specialized Operations- Rotation, PRE, Threshold FHE"]

    BooleanFHE --> BooleanOps
    BooleanFHE --> BooleanBoot
    BooleanFHE --> BooleanSerial
    CoreExamples --> Parallel
    CoreExamples --> Sampling
    PKEExamples --> BasicHE
    PKEExamples --> SimpleOps
    PKEExamples --> AdvancedCKKS
    PKEExamples --> MiscOps
```

Sources: [docs/sphinx_rsts/intro/quickstart.rst L1-L185](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/quickstart.rst#L1-L185)

 [src/pke/examples/README.md L1-L57](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md#L1-L57)

## Using the Library: Basic Workflow

The general workflow for using OpenFHE involves these key steps:

```mermaid
flowchart TD

SchemeSelection[""]
ContextCreation[""]
EnableFeatures[""]
KeyGen[""]
Encrypt[""]
Compute[""]
Decrypt[""]

    SchemeSelection --> ContextCreation
    ContextCreation --> EnableFeatures
    EnableFeatures --> KeyGen
    KeyGen --> Encrypt
    Encrypt --> Compute
    Compute --> Decrypt
```

Sources: [docs/sphinx_rsts/intro/using_the_library.rst L1-L66](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/using_the_library.rst#L1-L66)

## Creating a CryptoContext

The CryptoContext is the central object for all operations in OpenFHE. Here's how to create one using the recommended `GenCryptoContext()` approach:

```mermaid
classDiagram
    class CCParams {
        +SetMultiplicativeDepth()
        +SetScalingModSize()
        +SetBatchSize()
        +SetSecurityLevel()
        +SetRingDim()
        +SetPlaintextModulus()
    }
    class CryptoContext {
        +Enable(ENCRYPTION)
        +Enable(KEYSWITCH)
        +Enable(LEVELEDSHE)
        +KeyGen()
        +EvalMultKeyGen()
        +Encrypt()
        +Decrypt()
        +EvalAdd()
        +EvalMult()
    }
    CCParams --> CryptoContext : GenCryptoContext()
```

The basic steps for generating a CryptoContext are:

1. Include necessary header files
2. Create a parameters object (`CCParams`)
3. Configure the parameters
4. Call `GenCryptoContext()`
5. Enable required features

Example snippet for CKKS scheme:

```
CCParams<CryptoContextCKKS> parameters;
parameters.SetMultiplicativeDepth(1);
parameters.SetScalingModSize(50);
parameters.SetBatchSize(8);
parameters.SetSecurityLevel(HEStd_NotSet);
parameters.SetRingDim(16);

auto cryptoContext = GenCryptoContext(parameters);

cryptoContext->Enable(ENCRYPTION);
cryptoContext->Enable(KEYSWITCH);
cryptoContext->Enable(LEVELEDSHE);
```

Sources: [src/pke/examples/README.md L65-L112](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md#L65-L112)

## Example Categories in Detail

### Simple Integer Operations (BGV/BFV)

These examples demonstrate basic homomorphic operations on integer vectors:

1. Key generation
2. Vector encryption
3. Homomorphic addition and multiplication
4. Homomorphic rotation
5. Decryption and verification

Available in:

* [src/pke/examples/simple-integers.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/simple-integers.cpp)

 (BFV)
* [src/pke/examples/simple-integers-bgvrns.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/simple-integers-bgvrns.cpp)

 (BGV)

Sources: [docs/sphinx_rsts/intro/quickstart.rst L100-L126](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/quickstart.rst#L100-L126)

### Simple Real Number Operations (CKKS)

These examples demonstrate approximate arithmetic on real numbers:

1. Key generation
2. Vector encryption with CKKS encoding
3. Homomorphic addition and multiplication of real numbers
4. Homomorphic rotation
5. Decryption and checking approximation error

Available in:

* [src/pke/examples/simple-real-numbers.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/simple-real-numbers.cpp)

Sources: [docs/sphinx_rsts/intro/quickstart.rst L132-L134](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/quickstart.rst#L132-L134)

### Advanced CKKS Examples

More sophisticated examples showing:

1. High-precision CKKS operations
2. Manual and automatic rescaling
3. Hybrid key-switching techniques
4. CKKS bootstrapping for extending multiplicative depth

Available in:

* [src/pke/examples/advanced-real-numbers.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/advanced-real-numbers.cpp)
* [src/pke/examples/advanced-real-numbers-128.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/advanced-real-numbers-128.cpp)

 (high-precision)
* [src/pke/examples/simple-ckks-bootstrapping.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/simple-ckks-bootstrapping.cpp)

 (full packing)
* [src/pke/examples/advanced-ckks-bootstrapping.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/advanced-ckks-bootstrapping.cpp)

 (sparse packing)

Sources: [docs/sphinx_rsts/intro/quickstart.rst L136-L155](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/quickstart.rst#L136-L155)

### Boolean FHE Examples

These examples in the BinFHE module demonstrate:

1. Boolean operations on encrypted bits
2. Different bootstrapping methods:
* AP (DM) - from FHEW
* GINX (CGGI) - from TFHE
* LMKCDEY - more efficient bootstrapping
3. Truth tables for logic gates
4. Function evaluation on encrypted data

Available in the `src/binfhe/examples/` directory.

Sources: [docs/sphinx_rsts/intro/quickstart.rst L15-L75](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/quickstart.rst#L15-L75)

 [docs/sphinx_rsts/modules/binfhe.rst L1-L75](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/binfhe.rst#L1-L75)

## Parameter Selection

Parameter selection is crucial for both security and performance. The chart below shows the key parameters for different schemes:

```mermaid
flowchart TD

subgraph CKKS_Parameters ["CKKS Parameters"]
end

subgraph BGVBFV_Parameters ["BGV/BFV Parameters"]
end

subgraph Common_Parameters ["Common Parameters"]
end

FirstModSize["First Modulus Size"]
ScalingModSize["Scaling Modulus Size"]
BatchSize["Batch Size (slots)"]
ScalingTechnique["Scaling Technique(FIXEDMANUAL, FLEXIBLEAUTO)"]
PlaintextMod["Plaintext Modulus(impacts noise growth)"]
EvalAddCount["Max Addition Count"]
MultDepth["Multiplicative Depth"]
KeySwitchCount["Key Switch Count"]
SecurityLevel["Security Level(128-bit, 192-bit, etc.)"]
RingDim["Ring Dimension(power of 2)"]
DigitSize["Digit Size(for key switching)"]
CommonParams["CommonParams"]
BGVBFVParams["BGVBFVParams"]
CKKSParams["CKKSParams"]

    CommonParams --> BGVBFVParams
    CommonParams --> CKKSParams
```

Sources: [src/pke/examples/README.md L114-L191](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md#L114-L191)

 [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L31-L145](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L31-L145)

### Parameter Restrictions and Validations

Different schemes have specific parameter requirements:

* **CKKS**:

* `NORESCALE` is not supported
* `NOISE_FLOODING_HRA` is not supported
* Scaling modulus size must be < 60 (for NATIVEINT=64)
* **BFV**:

* Plaintext modulus must be non-zero
* **BGV**:

* Plaintext modulus must be non-zero
* `NORESCALE` is not supported
* Special restrictions when using `NOISE_FLOODING_HRA`
* **All schemes**:

* Ring dimension must be a power of 2
* Multiplicative depth must be ≤ 1000

Sources: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L31-L145](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L31-L145)

## Example Walkthroughs

### Simple Integer Example (BFV scheme)

This diagram shows the flow of a simple integer example:

```mermaid
sequenceDiagram
  participant App
  participant CC
  participant KP
  participant PT
  participant CT

  App->CC: 1. Generate context with GenCryptoContext()
  App->CC: 2. Enable features (ENCRYPTION, SHE)
  App->CC: 3. KeyGen()
  CC->KP: Create key pair
  App->CC: 4. EvalMultKeyGen(keys.secretKey)
  App->CC: 5. EvalRotateKeyGen(keys.secretKey)
  App->PT: 6. Create plaintexts (vector of integers)
  App->CC: 7. Encrypt(keys.publicKey, plaintext)
  CC->CT: Create ciphertext
  App->CC: 8. EvalAdd(ciphertext1, ciphertext2)
  App->CC: 9. EvalMult(ciphertext1, ciphertext2)
  App->CC: 10. EvalRotate(ciphertext, rotation)
  App->CC: 11. Decrypt(keys.secretKey, ciphertext)
  CC->PT: Produce result plaintext
```

### Advanced CKKS Example

Below is a typical workflow for the advanced CKKS operations:

```mermaid
flowchart TD

subgraph CKKS_Example_Flow ["CKKS Example Flow"]
end

Init["Initialize Parameters- Set depth, scaling, precision- Configure security level"]
Context["Create CryptoContext- Use GenCryptoContext()- Enable features (ENCRYPTION, LEVELEDSHE)"]
Keys["Generate Keys- KeyGen()- EvalMultKeyGen()- EvalRotateKeyGen()"]
Encode["Encode & Encrypt Data- MakeCKKSPackedPlaintext()- Encrypt()"]
Compute["Perform Computations- EvalAdd/EvalMult- EvalFunc (Chebyshev approx.)- EvalRotate- EvalLinearWSum"]
Bootstrap["Bootstrap if Needed- EvalBootstrap()- Refreshes ciphertext- Restores noise level"]
Decrypt["Decrypt & Decode- Decrypt()- GetRealPackedValue()- Calculate error"]

    Init --> Context
    Context --> Keys
    Keys --> Encode
    Encode --> Compute
    Compute --> Bootstrap
    Bootstrap --> Compute
    Compute --> Decrypt
```

Sources: [src/pke/examples/README.md L22-L43](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md#L22-L43)

 [docs/sphinx_rsts/intro/quickstart.rst L136-L155](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/quickstart.rst#L136-L155)

## Creating Your Own Project with OpenFHE

After installing OpenFHE, you can create your own project by following these steps:

1. Create a new directory for your project
2. Copy `openfhe-development/CMakeLists.User.txt` to your new directory and rename it to `CMakeLists.txt`
3. Edit `CMakeLists.txt` to add your executable:
```
add_executable(myproject myproject.cpp)
```
4. Create your source file (e.g., `myproject.cpp`)
5. Build your project:
```
mkdir build
cd build
cmake ..
make
```
6. Run your executable: `./myproject`

Sources: [src/pke/examples/README.md L47-L63](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md#L47-L63)

## Common Usage Patterns

Below are common patterns used in many OpenFHE examples:

1. **Parameter Setup**:

```
CCParams<CryptoContextSCHEME> parameters;
parameters.SetMultiplicativeDepth(depth);
parameters.SetSecurityLevel(security);
// Set other parameters
```
2. **CryptoContext Creation**:

```
auto cryptoContext = GenCryptoContext(parameters);
cryptoContext->Enable(ENCRYPTION);
cryptoContext->Enable(LEVELEDSHE);
// Enable other features
```
3. **Key Generation**:

```
auto keyPair = cryptoContext->KeyGen();
cryptoContext->EvalMultKeyGen(keyPair.secretKey);
cryptoContext->EvalRotateKeyGen(keyPair.secretKey, {rotations});
```
4. **Encryption and Computation**:

```
auto plaintext = cryptoContext->MakePlaintext(data);
auto ciphertext = cryptoContext->Encrypt(keyPair.publicKey, plaintext);
auto result = cryptoContext->EvalOperation(ciphertext1, ciphertext2);
```
5. **Decryption**:

```
Plaintext resultPlaintext;
cryptoContext->Decrypt(keyPair.secretKey, result, &resultPlaintext);
// Process result
```

Sources: [src/pke/examples/README.md L1-L191](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md#L1-L191)

## Example Files Reference

Here's a list of key example files provided in the OpenFHE library:

| Category | Example File | Description |
| --- | --- | --- |
| **Integer HE** | simple-integers.cpp | Basic BFV operations on integer vectors |
|  | simple-integers-bgvrns.cpp | Basic BGV operations on integer vectors |
|  | depth-bfvrns.cpp | Demonstrates multiplicative depth in BFV |
|  | depth-bgvrns.cpp | Demonstrates multiplicative depth in BGV |
| **Approximate HE** | simple-real-numbers.cpp | Basic CKKS operations on real vectors |
|  | advanced-real-numbers.cpp | Advanced CKKS features and techniques |
|  | advanced-real-numbers-128.cpp | High-precision CKKS operations |
| **Bootstrapping** | simple-ckks-bootstrapping.cpp | CKKS bootstrapping with full packing |
|  | advanced-ckks-bootstrapping.cpp | CKKS bootstrapping with sparse packing |
|  | iterative-ckks-bootstrapping.cpp | Multiple iterations of bootstrapping |
| **Special Operations** | rotation.cpp | Rotation operations across schemes |
|  | polynomial-evaluation.cpp | Evaluation of polynomials with CKKS |
|  | function-evaluation.cpp | Evaluation of non-polynomial functions |
|  | linearwsum-evaluation.cpp | Linear weighted sum operations |
| **Advanced Features** | scheme-switching.cpp | Switching between CKKS and FHEW |
|  | threshold-fhe.cpp | Threshold FHE operations |
|  | pre-buffer.cpp | Proxy Re-Encryption operations |

Sources: [src/pke/examples/README.md L20-L46](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md#L20-L46)

 [docs/sphinx_rsts/intro/quickstart.rst L94-L184](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/quickstart.rst#L94-L184)