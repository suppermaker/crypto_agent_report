# Multiparty Computation

> **Relevant source files**
> * [src/pke/unittest/UnitTestENCRYPT.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestENCRYPT.cpp)
> * [src/pke/unittest/UnitTestEvalMult.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestEvalMult.cpp)
> * [src/pke/unittest/UnitTestMultiparty.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultiparty.cpp)
> * [src/pke/unittest/UnitTestPRE.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestPRE.cpp)
> * [src/pke/unittest/UnitTestSHE.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestSHE.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsAdvancedSHE.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbgvrns/UnitTestBGVrnsAdvancedSHE.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrnsAutomorphism.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrnsAutomorphism.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp)

## Purpose and Scope

This page documents the Multiparty Computation (MPC) capabilities in OpenFHE, which enable multiple parties to collaboratively perform homomorphic encryption operations without exposing their individual private data. The OpenFHE library provides a comprehensive implementation of threshold fully homomorphic encryption (FHE) that allows for distributed key generation, encryption, evaluation, and decryption across multiple parties.

This document covers the architecture, key concepts, supported operations, and implementation details of the multiparty computation functionality in OpenFHE. For information about Proxy Re-Encryption, see [4.2](/openfheorg/openfhe-development/4.2-proxy-re-encryption), and for information about Scheme Switching, see [3.5](/openfheorg/openfhe-development/3.5-scheme-switching).

## Architecture Overview

Multiparty Computation in OpenFHE is implemented as an extension of the core encryption schemes (BGV, BFV, and CKKS). It provides a threshold version of these schemes where multiple parties can jointly generate keys, encrypt data, perform computations on encrypted data, and decrypt results without any single party having access to the complete secret key.

```mermaid
flowchart TD

subgraph Core_Operations ["Core Operations"]
end

subgraph FHE_Schemes ["FHE Schemes"]
end

subgraph Multiparty_Computation ["Multiparty Computation"]
end

MPKD["Multiparty Key Distribution"]
JointPK["Joint Public Key Generation"]
PartialDEC["Partial Decryption"]
ThresholdFHE["Threshold FHE"]
BGVRNS["BGV Scheme"]
BFVRNS["BFV Scheme"]
CKKSRNS["CKKS Scheme"]
KeyGen["Key Generation"]
Encrypt["Encryption"]
Evaluate["Evaluation"]
Decrypt["Decryption"]

    MPKD --> JointPK
    MPKD --> PartialDEC
    JointPK --> ThresholdFHE
    PartialDEC --> ThresholdFHE
    BGVRNS --> ThresholdFHE
    BFVRNS --> ThresholdFHE
    CKKSRNS --> ThresholdFHE
    ThresholdFHE --> KeyGen
    ThresholdFHE --> Encrypt
    ThresholdFHE --> Evaluate
    ThresholdFHE --> Decrypt
```

Sources: [src/pke/unittest/UnitTestMultiparty.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultiparty.cpp)

## Key Concepts

### Threshold FHE

Threshold FHE allows for the distribution of the secret key among multiple parties such that a minimum number of parties (the threshold) must collaborate to decrypt ciphertexts. In OpenFHE, this is implemented with these key operations:

1. **Distributed Key Generation**: Each party generates their own secret/public key pair
2. **Joint Public Key Generation**: Parties combine their public keys to form a joint public key
3. **Evaluation Key Generation**: Parties generate partial evaluation keys that are then combined
4. **Partial Decryption**: Each party performs partial decryption with their share of the secret key
5. **Threshold Decryption**: Combining partial decryptions to obtain the final result

### Multiparty Protocols

OpenFHE supports two main multiparty topologies:

1. **Standard Protocol**: All parties communicate with each other in a mesh network.
2. **Star Protocol**: One party acts as a central coordinator that communicates with all other parties.

```mermaid
flowchart TD

subgraph Star_Protocol ["Star Protocol"]
end

subgraph Standard_Protocol ["Standard Protocol"]
end

SP1["Central Party"]
SP2["Party 2"]
SP3["Party 3"]
SP4["Party 4"]

    SP1 --> SP2
    SP1 --> SP3
    SP1 --> SP4
    P1 --> P2
    P1 --> P3
    P2 --> P3
```

Sources: [src/pke/unittest/UnitTestMultiparty.cpp L120-L125](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultiparty.cpp#L120-L125)

## Supported Schemes

OpenFHE implements multiparty computation for all three of its main encryption schemes:

| Scheme | Description | Key Multiparty Features |
| --- | --- | --- |
| BGV | Integer arithmetic | Distributed key generation, joint public key, threshold decryption |
| BFV | Integer arithmetic | Distributed key generation, joint public key, threshold decryption |
| CKKS | Approximate arithmetic on real numbers | Distributed key generation, joint public key, threshold decryption |

Sources: [src/pke/unittest/UnitTestMultiparty.cpp L117-L164](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultiparty.cpp#L117-L164)

## Implementation Details

### Multiparty Key Generation Process

The multiparty key generation process in OpenFHE follows these steps:

```mermaid
sequenceDiagram
  participant P1
  participant P2
  participant P3

  Note over P1,P3: Each party generates their key pair
  P1->P2: KeyGen() -> (sk₁, pk₁)
  P1->P3: KeyGen() -> (sk₂, pk₂)
  P2->P1: KeyGen() -> (sk₃, pk₃)
  Note over P1,P3: Exchange public keys
  P2->P3: Send pk₁
  P3->P1: Send pk₁
  P3->P2: Send pk₂
  P1->P2: Send pk₂
  P1->P3: Send pk₃
  P2->P1: Send pk₃
  Note over P1,P3: Each party generates a joint public key
  P2->P3: MultipartyKeyGen(pk₁, {pk₂, pk₃}) -> jpk
  P3->P1: MultipartyKeyGen(pk₂, {pk₁, pk₃}) -> jpk
  P3->P2: MultipartyKeyGen(pk₃, {pk₁, pk₂}) -> jpk
  Note over P1,P3: Generate evaluation keys
  Note over P1,P3: Exchange evaluation keys
  Note over P1,P3: Each party generates joint evaluation key
```

Sources: [src/pke/unittest/UnitTestMultiparty.cpp L483-L550](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultiparty.cpp#L483-L550)

### Encryption and Evaluation

With the joint public key, any party can encrypt data, and with the joint evaluation key, any party can perform computations on the encrypted data:

```mermaid
flowchart TD

subgraph Encryption__Evaluation_Process ["Encryption & Evaluation Process"]
end

Plaintext["Plaintext"]
Encrypt["Encrypt(jpk, plaintext)"]
Ciphertext["Ciphertext"]
Evaluate["EvalMult/EvalAdd(jevk, ciphertext)"]
Result["Evaluated Ciphertext"]

    Plaintext --> Encrypt
    Encrypt --> Ciphertext
    Ciphertext --> Evaluate
    Evaluate --> Result
```

Sources: [src/pke/unittest/UnitTestMultiparty.cpp L561-L580](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultiparty.cpp#L561-L580)

### Multiparty Decryption

The multiparty decryption process involves each party performing a partial decryption with their share of the secret key, followed by combining the partial decryptions:

```mermaid
sequenceDiagram
  participant P1
  participant P2
  participant P3

  Note over P1,P3: Have encrypted result to decrypt
  P2->P1: MultipartyDecryptLead(sk₁, ct) -> pct₁
  P3->P1: MultipartyDecryptMain(sk₂, ct) -> pct₂
  Note over P1,P3: Exchange partial decryptions
  Note over P1: Combine partial decryptions
```

Sources: [src/pke/unittest/UnitTestMultiparty.cpp L595-L630](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultiparty.cpp#L595-L630)

## Key Classes and Methods

The multiparty computation functionality in OpenFHE is implemented through several methods in the `CryptoContext` class:

| Method | Description |
| --- | --- |
| `MultipartyKeyGen` | Generates a public key from a private key share and previous public keys |
| `MultiKeySwitchGen` | Generates a joined evaluation key from previous evaluation keys |
| `MultiAddEvalKeys` | Adds multiple evaluation keys together |
| `MultiMultEvalKey` | Generates a joined multiplication evaluation key |
| `MultiAddEvalMultKeys` | Adds multiple multiplication evaluation keys together |
| `MultiEvalSum` | Fuses partial evaluation keys |
| `MultipartyDecryptLead` | First step in distributed decryption (for lead party) |
| `MultipartyDecryptMain` | First step in distributed decryption (for other parties) |
| `MultipartyDecryptFusion` | Combines partial decryptions |

Sources: [src/pke/unittest/UnitTestMultiparty.cpp L483-L630](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultiparty.cpp#L483-L630)

## Usage Patterns

### Basic Multiparty Workflow

The typical workflow for multiparty computation in OpenFHE follows these steps:

1. **Setup**: Each party creates a `CryptoContext` with identical parameters
2. **Key Generation**:
* Each party generates their own key pair
* Parties exchange public keys
* Each party creates a joint public key
3. **Evaluation Key Generation**:
* Each party generates their evaluation keys
* Parties exchange evaluation keys
* Each party creates joint evaluation keys
4. **Encryption**: Any party can encrypt using the joint public key
5. **Computation**: Any party can perform operations on ciphertexts using joint evaluation keys
6. **Decryption**:
* Each party performs partial decryption with their secret key share
* Partial decryptions are combined to get the final result

### Example Scenario: Three-Party Computation

In a typical scenario with three parties:

```mermaid
flowchart TD

subgraph Shared_Components ["Shared Components"]
end

subgraph Party_3 ["Party 3"]
end

subgraph Party_2 ["Party 2"]
end

subgraph Party_1 ["Party 1"]
end

cc1["CryptoContext"]
sk1["SecretKey"]
pk1["PublicKey"]
cc2["CryptoContext"]
sk2["SecretKey"]
pk2["PublicKey"]
cc3["CryptoContext"]
sk3["SecretKey"]
pk3["PublicKey"]
jpk["Joint Public Key"]
jevk["Joint Evaluation Key"]
ct["Ciphertext"]
pct1["Partial Decryption 1"]
pct2["Partial Decryption 2"]
pct3["Partial Decryption 3"]
pt["Final Plaintext"]

    cc1 --> sk1
    cc1 --> pk1
    cc2 --> sk2
    cc2 --> pk2
    cc3 --> sk3
    cc3 --> pk3
    pk1 --> jpk
    pk2 --> jpk
    pk3 --> jpk
    sk1 --> jevk
    jpk --> jevk
    sk2 --> jevk
    sk3 --> jevk
    jpk --> ct
    ct --> pct1
    sk1 --> pct1
    ct --> pct2
    sk2 --> pct2
    ct --> pct3
    sk3 --> pct3
    pct1 --> pt
    pct2 --> pt
    pct3 --> pt
```

Sources: [src/pke/unittest/UnitTestMultiparty.cpp L483-L630](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultiparty.cpp#L483-L630)

## BGV, BFV, and CKKS Scheme Support

Each of the main encryption schemes in OpenFHE (BGV, BFV, CKKS) supports multiparty computation with scheme-specific optimizations:

| Feature | BGV | BFV | CKKS |
| --- | --- | --- | --- |
| Integer/Real Support | Integer arithmetic | Integer arithmetic | Approximate real number arithmetic |
| Supported Operations | Addition, multiplication, automorphism | Addition, multiplication, automorphism | Addition, multiplication, rotation, conjugation |
| Key Switching | Hybrid key switching | Hybrid key switching | Hybrid key switching |
| Batch Processing | Supported | Supported | Supported |
| Multiparty Key Generation | Yes | Yes | Yes |
| Joint Public Key | Yes | Yes | Yes |
| Threshold Decryption | Yes | Yes | Yes |

Sources: [src/pke/unittest/UnitTestMultiparty.cpp L157-L169](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultiparty.cpp#L157-L169)

## Advanced Features

### Threshold Sharing Schemes

OpenFHE supports different sharing schemes for threshold FHE:

1. **Additive Sharing**: The secret key is split additively among parties
2. **Threshold Sharing**: A t-out-of-n threshold scheme where any t parties can decrypt

```mermaid
flowchart TD

subgraph Threshold_Sharing_t2_n3 ["Threshold Sharing (t=2, n=3)"]
end

subgraph Additive_Sharing ["Additive Sharing"]
end

TS["Secret Key s"]
TS1["Share 1"]
TS2["Share 2"]
TS3["Share 3"]
note2["Any 2 shares can reconstruct s"]
AS["Secret Key s"]
AS1["s₁"]
AS2["s₂"]
AS3["s₃"]
note["s = s₁ + s₂ + s₃"]

    TS --> TS1
    TS --> TS2
    TS --> TS3
    AS --> AS1
    AS --> AS2
    AS --> AS3
```

Sources: [src/pke/unittest/UnitTestMultiparty.cpp L92-L93](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultiparty.cpp#L92-L93)

## Performance Considerations

When implementing multiparty computation with OpenFHE, consider the following performance factors:

1. **Communication Overhead**: Parties need to exchange public keys, evaluation keys, and partial decryptions
2. **Computation Complexity**: Each party performs significant computation locally
3. **Parameter Selection**: Security parameters affect both performance and security level
4. **Number of Parties**: More parties increase security but also increase communication overhead
5. **Topology Selection**: Star topology may be more efficient in certain scenarios compared to standard mesh topology

Sources: [src/pke/unittest/UnitTestMultiparty.cpp L120-L125](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultiparty.cpp#L120-L125)

## Conclusion

Multiparty Computation in OpenFHE provides a powerful mechanism for distributed secure computation across multiple parties. By supporting threshold FHE across all major encryption schemes (BGV, BFV, and CKKS), OpenFHE enables a wide range of collaborative privacy-preserving applications.

The implementation allows for flexible key generation, computation, and decryption protocols that can be adapted to different security requirements and network topologies. The code structure follows the general design principles of OpenFHE, making it easy to integrate multiparty functionality into existing applications.