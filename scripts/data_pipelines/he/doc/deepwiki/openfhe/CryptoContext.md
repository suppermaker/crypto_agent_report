# CryptoContext

> **Relevant source files**
> * [docs/sphinx_rsts/intro/quickstart.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/quickstart.rst)
> * [docs/sphinx_rsts/intro/using_the_library.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/using_the_library.rst)
> * [docs/sphinx_rsts/modules/binfhe.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/binfhe.rst)
> * [docs/sphinx_rsts/modules/pke/pke_keyswitch.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/pke/pke_keyswitch.rst)
> * [docs/sphinx_rsts/modules/pke/pke_scheme.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/pke/pke_scheme.rst)
> * [src/pke/examples/README.md](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md)
> * [src/pke/include/cryptocontext.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/cryptocontext.h)
> * [src/pke/include/encoding/plaintextfactory.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/encoding/plaintextfactory.h)
> * [src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h)
> * [src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h)
> * [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h)
> * [src/pke/include/schemebase/base-advancedshe.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-advancedshe.h)
> * [src/pke/include/schemebase/base-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-cryptoparameters.h)
> * [src/pke/include/schemebase/base-scheme.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-scheme.h)
> * [src/pke/include/schemebase/rlwe-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/rlwe-cryptoparameters.h)
> * [src/pke/lib/cryptocontext.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/cryptocontext.cpp)
> * [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp)
> * [src/pke/lib/schemebase/base-advancedshe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemebase/base-advancedshe.cpp)
> * [src/pke/lib/schemebase/base-scheme.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemebase/base-scheme.cpp)

CryptoContext is the primary interface through which developers interact with the OpenFHE library. It provides a comprehensive wrapper for all cryptographic operations and ensures proper management of cryptographic objects. This page documents the purpose, structure, and usage of the CryptoContext class in OpenFHE.

For information about specific cryptographic schemes and their parameters, see [Encryption Schemes](/openfheorg/openfhe-development/3-encryption-schemes) and [Parameter Generation](/openfheorg/openfhe-development/2.2-parameter-generation).

## Purpose and Role of CryptoContext

The CryptoContext serves as the central control point for all cryptographic operations in OpenFHE. It encapsulates the cryptographic parameters, scheme implementation, and provides methods for key generation, encryption/decryption, and homomorphic operations.

All objects created within a CryptoContext are bound to that context, and the library ensures that operations are only performed between compatible objects from the same context.

Sources: [src/pke/include/cryptocontext.h L72-L87](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/cryptocontext.h#L72-L87)

## CryptoContext Architecture

The following diagram illustrates how CryptoContext fits into the overall OpenFHE architecture:

```

```

Sources: [src/pke/include/cryptocontext.h L258-L264](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/cryptocontext.h#L258-L264)

 [src/pke/include/schemebase/base-scheme.h L73-L187](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-scheme.h#L73-L187)

 [src/pke/include/schemebase/base-cryptoparameters.h L53-L128](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-cryptoparameters.h#L53-L128)

 [src/pke/include/schemebase/rlwe-cryptoparameters.h L55-L497](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/rlwe-cryptoparameters.h#L55-L497)

## Creating a CryptoContext

A CryptoContext is created using the `GenCryptoContext()` function with appropriate parameters. The recommended approach is to use the `CCParams` class to configure the cryptographic parameters:

```mermaid
flowchart TD

A["CCParams Configuration"]
B["Parameter Setting"]
C1["SetPlaintextModulus()"]
C2["SetSecurityLevel()"]
C3["SetRingDim()"]
C4["SetScalingModSize()"]
C5["SetBatchSize()"]
C6["SetMultiplicativeDepth()"]
C7["...Other parameters..."]
D["CryptoContext Creation"]
E["Enable Features"]
F1["Enable(ENCRYPTION)"]
F2["Enable(KEYSWITCH)"]
F3["Enable(LEVELEDSHE)"]
F4["Enable(ADVANCEDSHE)"]
F5["Enable(MULTIPARTY)"]
F6["Enable(FHE)"]
G["Ready to use CryptoContext"]

    A --> B
    B --> C1
    B --> C2
    B --> C3
    B --> C4
    B --> C5
    B --> C6
    B --> C7
    A --> D
    D --> E
    E --> F1
    E --> F2
    E --> F3
    E --> F4
    E --> F5
    E --> F6
    D --> G
```

Sources: [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h L52-L103](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h#L52-L103)

 [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h L51-L108](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h#L51-L108)

 [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L53-L139](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L53-L139)

## CryptoContext Components and Relationships

The following diagram illustrates the main components of a CryptoContext and their relationships:

```mermaid
flowchart TD

subgraph Data_Objects ["Data Objects"]
end

subgraph Key_Objects ["Key Objects"]
end

subgraph CryptoContextImpl ["CryptoContextImpl"]
end

CC["CryptoContextImpl"]
CP["CryptoParameters"]
Scheme["SchemeBase implementation"]
KP["KeyPair"]
PubK["PublicKey"]
PrivK["PrivateKey"]
EvalK["EvalKey"]
PT["Plaintext"]
CT["Ciphertext"]

    CC --> CP
    CC --> Scheme
    KP --> PubK
    KP --> PrivK
    CC --> KP
    CC --> CT
    CC --> PT
    CC --> EvalK
    PT --> CC
    CT --> CC
```

Sources: [src/pke/include/cryptocontext.h L227-L534](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/cryptocontext.h#L227-L534)

 [src/pke/lib/cryptocontext.cpp L70-L107](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/cryptocontext.cpp#L70-L107)

## Key Operations in CryptoContext

### Key Generation and Management

CryptoContext manages various types of keys and provides methods for generating them:

1. **Basic Key Generation**:

* `KeyGen()` - Generates a key pair (public and private keys)
* `EvalMultKeyGen()` - Generates evaluation keys for multiplication operations
* `EvalAtIndexKeyGen()` - Generates evaluation keys for rotations/automorphisms
2. **Key Management**:

* Storage of evaluation keys in static maps
* Methods to clear key caches
* Validation of keys for operations

Sources: [src/pke/lib/cryptocontext.cpp L70-L129](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/cryptocontext.cpp#L70-L129)

 [src/pke/include/cryptocontext.h L702-L791](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/cryptocontext.h#L702-L791)

### Encryption and Decryption

CryptoContext provides methods for encryption and decryption:

* `Encrypt()` - Encrypts a plaintext using either a public or private key
* `Decrypt()` - Decrypts a ciphertext using a private key
* `MultipartyDecryptFusion()` - Combines partial decryptions in threshold FHE

The implementation ensures that operations are only performed between compatible objects from the same context by performing validation checks.

Sources: [src/pke/lib/cryptocontext.cpp L459-L659](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/cryptocontext.cpp#L459-L659)

 [src/pke/include/cryptocontext.h L359-L357](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/cryptocontext.h#L359-L357)

### Homomorphic Operations

CryptoContext supports various homomorphic operations through methods such as:

1. **Basic Operations**:

* `EvalAdd()` - Adds two ciphertexts or a ciphertext and plaintext
* `EvalSub()` - Subtracts two ciphertexts or a ciphertext and plaintext
* `EvalMult()` - Multiplies two ciphertexts or a ciphertext and plaintext
* `EvalRotate()` - Rotates the plaintext slots in a ciphertext
2. **Advanced Operations**:

* `EvalSum()` - Computes the sum of all slots in a ciphertext
* `EvalInnerProduct()` - Computes the inner product of two ciphertexts
* `EvalChebyshevFunction()` - Evaluates arbitrary functions using Chebyshev approximation

Sources: [src/pke/include/schemebase/base-advancedshe.h L59-L561](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-advancedshe.h#L59-L561)

 [src/pke/lib/schemebase/base-advancedshe.cpp L39-L163](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemebase/base-advancedshe.cpp#L39-L163)

## Type Safety and Validation

CryptoContext implements various validation mechanisms to ensure type safety and compatibility:

1. **Type Checking**: Validates that operations are performed between objects from the same context
2. **Key Validation**: Ensures keys belong to the current context
3. **Scheme Validation**: Checks if operations are supported by the current scheme

These validation mechanisms help prevent errors and ensure the security of cryptographic operations.

Sources: [src/pke/include/cryptocontext.h L268-L357](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/cryptocontext.h#L268-L357)

## Serialization Capabilities

CryptoContext provides methods for serializing and deserializing cryptographic objects:

1. **Key Serialization**:

* `SerializeEvalMultKey()`, `DeserializeEvalMultKey()`
* `SerializeEvalAutomorphismKey()`, `DeserializeEvalAutomorphismKey()`
2. **Context Serialization**: The context itself can be serialized and deserialized to ensure consistent parameter loading.

Sources: [src/pke/include/cryptocontext.h L626-L864](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/cryptocontext.h#L626-L864)

## Scheme-Specific Behavior

CryptoContext adapts its behavior based on the specific scheme being used (BFV, BGV, or CKKS):

1. **Parameter Validation**: Different schemes have different parameter requirements
2. **Plaintext Handling**: Schemes use different encoding methods (e.g., CKKS uses complex number encoding)
3. **Noise Management**: Different scaling techniques for different schemes

The following diagram illustrates the CryptoContext creation process for different schemes:

```mermaid
flowchart TD

CCParams["CCParams"]
RouteScheme["RouteScheme"]
GenBFV["genCryptoContextBFVRNSInternal()"]
GenBGV["genCryptoContextBGVRNSInternal()"]
GenCKKS["genCryptoContextCKKSRNSInternal()"]
BFVParams["Create BFV parameters"]
BGVParams["Create BGV parameters"]
CKKSParams["Create CKKS parameters"]
CreateContext["Create CryptoContext"]
SchemeSet["Set scheme ID"]
ReturnContext["Return CryptoContext"]

    CCParams --> RouteScheme
    RouteScheme --> GenBFV
    RouteScheme --> GenBGV
    RouteScheme --> GenCKKS
    GenBFV --> BFVParams
    GenBGV --> BGVParams
    GenCKKS --> CKKSParams
    BFVParams --> CreateContext
    BGVParams --> CreateContext
    CKKSParams --> CreateContext
    CreateContext --> SchemeSet
    SchemeSet --> ReturnContext
```

Sources: [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h L52-L103](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h#L52-L103)

 [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h L51-L108](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h#L51-L108)

 [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L53-L139](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L53-L139)

 [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L37-L145](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L37-L145)

## Parameter Validation

When creating a CryptoContext, the library performs validation of the provided parameters to ensure they are compatible with the selected scheme:

| Parameter | BFV | BGV | CKKS | Notes |
| --- | --- | --- | --- | --- |
| PlaintextModulus | Required | Required | N/A | Must be non-zero for BFV and BGV |
| ScalingTechnique | Optional | Can't be NORESCALE | Can't be NORESCALE | Different defaults per scheme |
| PREMode | Can't be NOISE_FLOODING_HRA | Restrictions for NOISE_FLOODING_HRA | Can't be NOISE_FLOODING_HRA |  |
| ScalingModSize | Optional | Restrictions with FIXEDMANUAL | Must be < MAX_MODULUS_SIZE |  |
| MultiplicativeDepth | Optional | Must be 0 for certain PRE modes | Optional | Impacts efficiency and capabilities |
| RingDimension | Optional | Required for certain PRE modes | Optional | Must be a power of 2 |

Sources: [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L37-L145](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L37-L145)

## Usage Pattern

The typical usage pattern for CryptoContext follows these steps:

1. **Create parameter object**: Configure `CCParams` with desired parameters
2. **Generate CryptoContext**: Call `GenCryptoContext()` with the parameters
3. **Enable features**: Call `Enable()` with the desired features
4. **Generate keys**: Call `KeyGen()` to generate a key pair
5. **Create plaintexts**: Use `MakePlaintext()` methods to create plaintexts
6. **Perform operations**: Encrypt, perform homomorphic operations, and decrypt

Sources: [src/pke/examples/README.md L65-L111](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md#L65-L111)

## Debug Features

CryptoContext includes debug features for development:

* `SetPrivateKey()`/`GetPrivateKey()`: Store a private key in the context for debugging (only if DEBUG_KEY is defined)

These features are not intended for production use and must be explicitly enabled during compilation.

Sources: [src/pke/include/cryptocontext.h L472-L512](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/cryptocontext.h#L472-L512)