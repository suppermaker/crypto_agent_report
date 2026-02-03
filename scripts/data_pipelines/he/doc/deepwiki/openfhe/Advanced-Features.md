# Advanced Features

> **Relevant source files**
> * [src/core/include/math/discretegaussiangenerator.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/math/discretegaussiangenerator.h)
> * [src/pke/include/gen-cryptocontext.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/gen-cryptocontext.h)
> * [src/pke/include/scheme/scheme-utils.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/scheme-utils.h)
> * [src/pke/lib/encoding/ckkspackedencoding.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/encoding/ckkspackedencoding.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp)
> * [src/pke/lib/schemerns/rns-pke.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemerns/rns-pke.cpp)
> * [src/pke/unittest/UnitTestMultihopPRE.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultihopPRE.cpp)
> * [src/pke/unittest/utckksrns/UnitTestBootstrap.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestBootstrap.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp)

This page documents the advanced capabilities in OpenFHE that extend beyond basic encryption and decryption operations. These features enable complex applications of homomorphic encryption, including bootstrapping for unlimited computation depth, proxy re-encryption for secure key transitioning, leveled SHE operations for controlled noise management, and multiparty computation for distributed privacy-preserving computation.

For basic information about the core components of OpenFHE, refer to [Core Components](/openfheorg/openfhe-development/2-core-components). For details about specific encryption schemes, see [Encryption Schemes](/openfheorg/openfhe-development/3-encryption-schemes).

## Bootstrapping

Bootstrapping is a fundamental technique in fully homomorphic encryption (FHE) that "refreshes" ciphertexts to reduce noise accumulation, enabling unlimited computational depth. In OpenFHE, bootstrapping is primarily implemented for the CKKS scheme.

### Implementation Details

The bootstrapping process in OpenFHE's CKKS implementation consists of several phases:

**CKKS Bootstrapping Process**

```mermaid
flowchart TD

subgraph Key_Functions ["Key Functions"]
end

subgraph Bootstrapping_Process ["Bootstrapping Process"]
end

A["Input Ciphertext (Noisy)"]
B["Modulus Raising"]
C["Coefficient-to-Slot Conversion"]
D["Approximate Modular Reduction"]
E["Slot-to-Coefficient Conversion"]
F["Output Ciphertext (Refreshed)"]
Setup["EvalBootstrapSetup()- Configure parameters- Compute correction factor- Precompute transformations"]
KeyGen["EvalBootstrapKeyGen()- Generate rotation keys- Setup automorphism keys"]
Bootstrap["EvalBootstrap()- Execute bootstrapping process- Handle packing cases- Apply Chebyshev approximation"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    Setup --> B
    KeyGen --> C
    KeyGen --> E
    Bootstrap --> A
```

1. **Setup Phase (`EvalBootstrapSetup`)**:

* Configures parameters including level budget, dimensions, and slots
* Computes a correction factor based on ring dimension and number of slots
* Precomputes transformation matrices for efficient computation
2. **Key Generation (`EvalBootstrapKeyGen`)**:

* Generates automorphism keys for rotations needed during bootstrapping
* Uses a baby-step giant-step approach for efficiency
3. **Bootstrapping Operation (`EvalBootstrap`)**:

* Modulus raising: Increases the ciphertext's modulus to accommodate noise
* Coefficient-to-slot conversion: Transforms from coefficient to slot representation
* Approximate modular reduction: Core operation that reduces noise using Chebyshev approximation
* Slot-to-coefficient conversion: Transforms back to coefficient representation
4. **Iterative Bootstrapping**:

* OpenFHE supports iterative bootstrapping (1 or 2 iterations)
* The second iteration bootstraps the error from the first bootstrap to achieve lower overall error

### Configuration Parameters

| Parameter | Description |
| --- | --- |
| `levelBudget` | Controls the number of levels used for encoding and decoding operations |
| `dim1` | Controls the baby-step giant-step dimensions for efficient computation |
| `slots` | Number of slots in the ciphertext (typically M/4 where M is the cyclotomic order) |
| `correctionFactor` | Parameter affecting precision (automatically calculated if not specified) |

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp L62-L423](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-fhe.cpp#L62-L423)

 [src/pke/unittest/utckksrns/UnitTestBootstrap.cpp L51-L89](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestBootstrap.cpp#L51-L89)

## Proxy Re-Encryption

Proxy Re-Encryption (PRE) enables a third party (proxy) to transform ciphertexts encrypted under one key to encryption under another key without accessing the plaintext. OpenFHE supports multi-hop PRE with various security models.

**Multi-hop PRE Architecture**

```mermaid
flowchart TD

subgraph Multihop_PRE_Process ["Multi-hop PRE Process"]
end

A["Alice's Data"]
EncA["Encrypt with Alice's Public Key"]
CA["Ciphertext under Alice's Key"]
RE1["ReEncrypt (Proxy 1)"]
CB["Ciphertext under Bob's Key"]
RE2["ReEncrypt (Proxy 2)"]
CC["Ciphertext under Carol's Key"]
RE3["ReEncrypt (Proxy 3)"]
CD["Ciphertext under Dave's Key"]
DecD["Decrypt with Dave's Secret Key"]
RK1["ReKeyGen(Alice→Bob)"]
RK2["ReKeyGen(Bob→Carol)"]
RK3["ReKeyGen(Carol→Dave)"]

    A --> EncA
    EncA --> CA
    CA --> RE1
    RE1 --> CB
    CB --> RE2
    RE2 --> CC
    CC --> RE3
    RE3 --> CD
    CD --> DecD
    DecD --> D
    RK1 --> RE1
    RK2 --> RE2
    RK3 --> RE3
```

### Security Models

OpenFHE implements four security models for PRE:

| Security Model | Description | Implementation |
| --- | --- | --- |
| INDCPA | Basic security against chosen-plaintext attacks | Simplest and most efficient implementation |
| FIXED_NOISE_HRA | Security against honest-but-curious re-encryption attacks with fixed noise (20 bits) | Balances security and efficiency |
| NOISE_FLOODING_HRA with BV | Provable security with Brakerski-Vaikuntanathan key switching | Requires modulus reduction after re-encryption |
| NOISE_FLOODING_HRA with Hybrid | Highest security level using hybrid key switching | Requires modulus reduction after re-encryption |

### Multi-hop Implementation

The multi-hop PRE process follows these steps:

1. Each party generates a key pair using `KeyGen()`
2. For each hop, a re-encryption key is generated from the current secret key to the next public key using `ReKeyGen()`
3. The ciphertext is transformed using `ReEncrypt()` function
4. For noise flooding methods, modulus reduction (`ModReduce()`) is applied after each hop
5. The final recipient decrypts the re-encrypted ciphertext using their secret key

OpenFHE uses the `ComputeNumLargeDigitsPRE()` function to automatically select the appropriate number of digits for key switching based on the number of hops.

Sources: [src/pke/unittest/UnitTestMultihopPRE.cpp L51-L190](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultihopPRE.cpp#L51-L190)

 [src/pke/include/scheme/scheme-utils.h L45-L53](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/scheme-utils.h#L45-L53)

## Leveled SHE Operations

Leveled Somewhat Homomorphic Encryption (SHE) provides operations on encrypted data with controlled noise growth. OpenFHE implements various operations and noise management techniques to maximize computational depth.

**Noise Management in SHE Operations**

```mermaid
flowchart TD

subgraph Scaling_Techniques ["Scaling Techniques"]
end

subgraph Leveled_SHE_Operations ["Leveled SHE Operations"]
end

C1["Ciphertext 1"]
Add["EvalAdd()(Low noise growth)"]
C2["Ciphertext 2"]
CAdd["Result (Low noise)"]
C3["Ciphertext 3"]
Mult["EvalMult()(High noise growth)"]
C4["Ciphertext 4"]
CMult["Result (High noise)"]
ModRed["ModReduceInternalInPlace()(Reduces noise)"]
CRed["Result (Reduced noise)"]
Rot["EvalRotate()(Moderate noise growth)"]
CRot["Result (Moderate noise)"]
LvlRed["LevelReduceInternalInPlace()(Drops towers)"]
CFinal["Final Result(Optimized size)"]
FM["FIXEDMANUAL- User-managed scaling- Maximum control"]
FA["FIXEDAUTO- Automatic fixed scaling- Good general performance"]
FLA["FLEXIBLEAUTO- Dynamic scaling- Better precision"]
FLAE["FLEXIBLEAUTOEXT- Extended dynamic scaling- Best precision"]

    C1 --> Add
    C2 --> Add
    Add --> CAdd
    C3 --> Mult
    C4 --> Mult
    Mult --> CMult
    CMult --> ModRed
    ModRed --> CRed
    CRed --> Rot
    Rot --> CRot
    CRot --> LvlRed
    LvlRed --> CFinal
    FM --> Mult
    FA --> Mult
    FLA --> Mult
    FLAE --> Mult
```

### Core Operations

| Operation | Functions | Noise Impact |
| --- | --- | --- |
| **Addition/Subtraction** | `EvalAdd`, `EvalAddInPlace`, `EvalSub`, `EvalSubInPlace` | Minimal noise growth |
| **Multiplication** | `EvalMult`, `EvalMultInPlace` | Significant noise growth |
| **Rotation** | `EvalRotate`, `EvalFastRotation` | Moderate noise growth |
| **Scalar Operations** | `MultByInteger`, `MultByIntegerInPlace` | Variable noise growth depending on scalar size |

### Noise Management Techniques

1. **Modulus Reduction (`ModReduceInternalInPlace`)**:

* Reduces noise by switching to a smaller modulus
* Adjusts the scaling factor to maintain precision
* Essential after multiplication operations
2. **Level Reduction (`LevelReduceInternalInPlace`)**:

* Drops towers in the RNS representation for efficiency
* Manages computational complexity without affecting noise
3. **Scaling Techniques**:

* `FIXEDMANUAL`: User manually manages scaling factors
* `FIXEDAUTO`: Automatic scaling with predetermined factors
* `FLEXIBLEAUTO`: Dynamic scaling for improved precision
* `FLEXIBLEAUTOEXT`: Extended flexible scaling for complex computations
4. **Parameter Adjustment (`AdjustLevelsAndDepthInPlace`)**:

* Aligns ciphertexts to compatible levels and depths
* Enables operations between ciphertexts with different histories

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L46-L512](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L46-L512)

 [src/pke/lib/encoding/ckkspackedencoding.cpp L113-L424](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/encoding/ckkspackedencoding.cpp#L113-L424)

## Multiparty Computation

Multiparty Computation (MPC) enables multiple parties to jointly compute functions on their encrypted inputs while keeping those inputs private. OpenFHE implements threshold FHE for secure multiparty computation.

**Multiparty Computation Flow**

```mermaid
flowchart TD

subgraph Decryption_Phase ["Decryption Phase"]
end

subgraph Computation_Phase ["Computation Phase"]
end

subgraph Encryption_Phase ["Encryption Phase"]
end

subgraph Key_Generation_Phase ["Key Generation Phase"]
end

SK1["Secret Key Share 1"]
PKC1["Public Key Contribution 1"]
SK2["Secret Key Share 2"]
PKC2["Public Key Contribution 2"]
SK3["Secret Key Share 3"]
PKC3["Public Key Contribution 3"]
JointPK["Joint Public Key"]
D1["Data 1"]
E1["Encrypt"]
D2["Data 2"]
E2["Encrypt"]
D3["Data 3"]
E3["Encrypt"]
HC["Homomorphic Computation"]
CR["Encrypted Result"]
PD1["Partial Decryption 1"]
PD2["Partial Decryption 2"]
PD3["Partial Decryption 3"]
TD["Threshold Decryption"]
FR["Final Result"]

    SK1 --> PKC1
    SK2 --> PKC2
    SK3 --> PKC3
    PKC1 --> JointPK
    PKC2 --> JointPK
    PKC3 --> JointPK
    D1 --> E1
    D2 --> E2
    D3 --> E3
    JointPK --> E1
    JointPK --> E2
    JointPK --> E3
    E1 --> C1
    E2 --> C2
    E3 --> C3
    C1 --> HC
    C2 --> HC
    C3 --> HC
    HC --> CR
    CR --> PD1
    CR --> PD2
    CR --> PD3
    SK1 --> PD1
    SK2 --> PD2
    SK3 --> PD3
    PD1 --> TD
    PD2 --> TD
    PD3 --> TD
    TD --> FR
```

### Key Components

1. **Distributed Key Generation**:

* Parties generate shares of a secret key
* No single party knows the complete secret key
2. **Joint Public Key Generation**:

* A collective public key is derived from the contributed key shares
* Used for encrypting data that will be processed jointly
3. **Threshold Decryption**:

* Each party performs partial decryption using their key share
* The partial decryptions are combined to obtain the final result
* A threshold number of parties must contribute to successfully decrypt

### Security Features

* No single party can decrypt the data alone
* Security threshold determines minimum number of parties required for decryption
* Supports various threshold policies (t-out-of-n participants)
* Can be combined with other advanced features like bootstrapping

Sources: [src/pke/lib/schemerns/rns-pke.cpp L39-L223](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemerns/rns-pke.cpp#L39-L223)

## Scheme Switching

OpenFHE supports switching between different encryption schemes, particularly between CKKS (for approximate arithmetic) and FHEW/TFHE (for binary operations). This feature allows leveraging the strengths of different schemes within a single computation.

### Key Benefits

* Perform exact binary operations on data from approximate scheme
* Combine different computational paradigms in a single application
* Switch between arithmetic and boolean circuits as needed
* Leverage scheme-specific optimizations

### Implementation

Scheme switching is primarily implemented between:

* CKKS → FHEW: For performing exact boolean operations on CKKS data
* FHEW → CKKS: For returning to efficient approximate arithmetic

Sources: [src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp L48-L105](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrns.cpp#L48-L105)