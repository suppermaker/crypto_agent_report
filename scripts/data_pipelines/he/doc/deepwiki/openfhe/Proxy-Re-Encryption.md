# Proxy Re-Encryption

> **Relevant source files**
> * [src/core/include/math/discretegaussiangenerator.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/math/discretegaussiangenerator.h)
> * [src/pke/include/gen-cryptocontext.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/gen-cryptocontext.h)
> * [src/pke/include/scheme/scheme-utils.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/scheme-utils.h)
> * [src/pke/lib/schemerns/rns-pke.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemerns/rns-pke.cpp)
> * [src/pke/unittest/UnitTestMultihopPRE.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultihopPRE.cpp)

## Overview

Proxy Re-Encryption (PRE) is an advanced capability within OpenFHE that enables a third party (proxy) to convert ciphertexts encrypted under one public key into ciphertexts decryptable by another private key, without the proxy being able to read the underlying plaintext. OpenFHE implements PRE with multiple security levels and supports multi-hop functionality, allowing ciphertexts to be re-encrypted multiple times across different keys.

For information about the underlying encryption schemes that PRE operates on, see [Encryption Schemes](/openfheorg/openfhe-development/3-encryption-schemes).

## Core Concepts

Proxy Re-Encryption in OpenFHE allows:

1. **Single-hop re-encryption**: Convert ciphertexts from Alice's key to Bob's key
2. **Multi-hop re-encryption**: Convert ciphertexts across multiple users (Alice → Bob → Charlie → ...)
3. **Different security models**: From basic CPA security to full HRA security with noise flooding
4. **Integration with various encryption schemes**: Works with BGV, BFV, and CKKS schemes

```mermaid
flowchart TD

subgraph PRE_System_Architecture ["PRE System Architecture"]
end

ReKeyGen["ReKeyGen(sk_A, pk_B)"]
ReKey["Re-Encryption Key"]
ReEncrypt["ReEncrypt(ct_A, reKey)"]
ct_B["Ciphertext for B"]
ct_A["Ciphertext for A"]
Decrypt["Decrypt(ct_B, sk_B)"]
m["Message m"]

    ReKeyGen --> ReKey
    ReKey --> ReEncrypt
    Decrypt --> m
```

Sources: [src/pke/unittest/UnitTestMultihopPRE.cpp L46-L190](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultihopPRE.cpp#L46-L190)

## Security Models

OpenFHE implements three distinct security models for Proxy Re-Encryption:

| Security Model | Description | Implementation | Use Case |
| --- | --- | --- | --- |
| INDCPA | Basic IND-CPA security | Simple key switching | Basic applications with no security against chosen-ciphertext attacks |
| FIXED_NOISE_HRA | Fixed noise (HRA) security | Adds fixed amount of noise during re-encryption | Applications requiring some security against honest-but-curious proxies |
| NOISE_FLOODING_HRA | Provable HRA security with noise flooding | Adds statistical noise and performs mod reduction | Applications requiring provable security against active adversaries |

Each security model provides different trade-offs between security, performance, and ciphertext expansion.

```mermaid
flowchart TD

subgraph Implementation_Techniques ["Implementation Techniques"]
end

subgraph PRE_Security_Models ["PRE Security Models"]
end

INDCPA["INDCPA Mode"]
FIXED["FIXED_NOISE_HRA Mode"]
NOISE["NOISE_FLOODING_HRA Mode"]
Security["Security/Performance Spectrum"]
BV["BV Key Switching"]
HYBRID["Hybrid Key Switching"]

    INDCPA --> Security
    FIXED --> Security
    NOISE --> Security
    NOISE --> BV
    NOISE --> HYBRID
    INDCPA --> BV
    FIXED --> BV
```

Sources: [src/pke/unittest/UnitTestMultihopPRE.cpp L58-L89](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultihopPRE.cpp#L58-L89)

## Multi-Hop Functionality

Multi-hop PRE allows a ciphertext to be re-encrypted multiple times across different users. OpenFHE's implementation optimizes parameter selection based on the number of expected hops to maintain security and efficiency.

```mermaid
sequenceDiagram
  participant A
  participant P1
  participant P2
  participant P3
  participant B

  A->P1: Generate keyPair_A
  P1->P2: Generate reKey_A→B1
  P2->P3: Generate reKey_B1→B2
  P3->B: Generate reKey_B2→B3
  A->P1: Generate reKey_B3→B
  P1->P2: ct_A = Encrypt(m, pk_A)
  P2->P3: Send ct_A
  P3->B: ct_B1 = ReEncrypt(ct_A, reKey_A→B1)
```

Sources: [src/pke/unittest/UnitTestMultihopPRE.cpp L147-L177](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultihopPRE.cpp#L147-L177)

 [src/pke/include/scheme/scheme-utils.h L45-L53](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/scheme-utils.h#L45-L53)

## Implementation Details

### Parameter Selection

The PRE implementation dynamically selects parameters based on the security model and number of expected hops:

```
// For INDCPA security
parameters.SetPREMode(INDCPA);
parameters.SetKeySwitchTechnique(BV);

// For FIXED_NOISE_HRA security
parameters.SetPREMode(FIXED_NOISE_HRA);
parameters.SetKeySwitchTechnique(BV);

// For NOISE_FLOODING_HRA security
parameters.SetPREMode(NOISE_FLOODING_HRA);
parameters.SetKeySwitchTechnique(BV or HYBRID);
parameters.SetPRENumHops(numHops);
parameters.SetStatisticalSecurity(40);
parameters.SetNumAdversarialQueries(1048576);
```

The number of large digits for PRE is determined based on the number of hops:

```mermaid
flowchart TD

NumHops["Number of Hops"]
Decision["How many hops?"]
LargeDigits3["3 large digits"]
LargeDigits2["2 large digits"]
LargeDigits1["1 large digit"]
KeyGen["Re-encryption key generation"]

    NumHops --> Decision
    Decision --> LargeDigits3
    Decision --> LargeDigits2
    Decision --> LargeDigits1
    LargeDigits1 --> KeyGen
    LargeDigits2 --> KeyGen
    LargeDigits3 --> KeyGen
```

Sources: [src/pke/include/scheme/scheme-utils.h L45-L53](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/scheme-utils.h#L45-L53)

 [src/pke/unittest/UnitTestMultihopPRE.cpp L58-L89](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultihopPRE.cpp#L58-L89)

### Re-Encryption Process

The re-encryption process in OpenFHE consists of the following steps:

1. **Re-encryption key generation**: Generate a special key that allows converting ciphertexts from one key to another
2. **Re-encryption**: Use the re-encryption key to transform the ciphertext
3. **Optional mod reduction**: For noise flooding security models, a modular reduction step is performed after re-encryption

```mermaid
flowchart TD

subgraph ReEncryption_Process ["Re-Encryption Process"]
end

ReKeyGen["ReKeyGen(sk_A, pk_B)"]
ReKey["Re-Encryption Key"]
ReEncrypt["ReEncrypt(ct_A, reKey, pk_A)"]
ModReduce["ModReduce(ct)"]
FinalCT["Final Ciphertext"]

    ReKeyGen --> ReKey
    ReKey --> ReEncrypt
    ReEncrypt --> ModReduce
    ReEncrypt --> FinalCT
    ModReduce --> FinalCT
```

Sources: [src/pke/unittest/UnitTestMultihopPRE.cpp L152-L172](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultihopPRE.cpp#L152-L172)

## Usage Example

The following example demonstrates how to use the multi-hop PRE functionality in OpenFHE:

1. **Initialize the CryptoContext with PRE enabled**

```
CCParams<CryptoContextBGVRNS> parameters;
parameters.SetPREMode(NOISE_FLOODING_HRA);
parameters.SetKeySwitchTechnique(BV);
parameters.SetPRENumHops(numHops);
parameters.SetStatisticalSecurity(40);
// Other parameter settings...

auto cc = GenCryptoContext(parameters);
cc->Enable(PKE);
cc->Enable(KEYSWITCH);
cc->Enable(LEVELEDSHE);
cc->Enable(PRE);
```

1. **Generate keys and re-encryption keys**

```
auto keyPair1 = cc->KeyGen();
auto keyPair2 = cc->KeyGen();
auto reencryptionKey = cc->ReKeyGen(keyPair1.secretKey, keyPair2.publicKey);
```

1. **Encrypt, re-encrypt, and decrypt**

```
auto plaintext = cc->MakeCoefPackedPlaintext(vectorOfInts);
auto ciphertext1 = cc->Encrypt(keyPair1.publicKey, plaintext);
auto reEncryptedCT = cc->ReEncrypt(ciphertext1, reencryptionKey, keyPair1.publicKey);

// For NOISE_FLOODING_HRA, you may need a modular reduction
if (preMode == NOISE_FLOODING_HRA)
    reEncryptedCT = cc->ModReduce(reEncryptedCT);

Plaintext plaintextDec;
cc->Decrypt(keyPair2.secretKey, reEncryptedCT, &plaintextDec);
```

Sources: [src/pke/unittest/UnitTestMultihopPRE.cpp L101-L186](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultihopPRE.cpp#L101-L186)

## Integration with OpenFHE Architecture

PRE in OpenFHE is tightly integrated with the core library components and encryption schemes:

```mermaid
flowchart TD

subgraph Schemes ["Schemes"]
end

subgraph PRE_System ["PRE System"]
end

subgraph OpenFHE_Core ["OpenFHE Core"]
end

PKE["Public Key Encryption"]
KeySwitch["Key Switching"]
LeveledSHE["Leveled SHE"]
PRE["Proxy Re-Encryption"]
PRE_INDCPA["INDCPA Mode"]
PRE_FIXED["FIXED_NOISE_HRA Mode"]
PRE_NOISE["NOISE_FLOODING_HRA Mode"]
MULTI_HOP["Multi-Hop PRE"]
BGV["BGV Scheme"]
BFV["BFV Scheme"]
CKKS["CKKS Scheme"]
BV["BV Key Switching"]
HYBRID["Hybrid Key Switching"]

    PKE --> PRE
    KeySwitch --> PRE
    PRE --> PRE
    PRE --> BGV
    PRE --> BFV
    PRE --> CKKS
```

Sources: [src/pke/unittest/UnitTestMultihopPRE.cpp L101-L106](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultihopPRE.cpp#L101-L106)

 [src/pke/include/gen-cryptocontext.h L40-L76](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/gen-cryptocontext.h#L40-L76)

## Performance and Security Considerations

When using PRE in OpenFHE, consider the following:

1. **Security model selection**: Choose based on your security requirements

* INDCPA for best performance but lower security
* FIXED_NOISE_HRA for better security with reasonable performance
* NOISE_FLOODING_HRA for provable security but lower performance
2. **Number of hops**: More hops require:

* Larger parameters
* More computational resources
* More noise management (especially with noise flooding)
3. **Parameter settings**: Critical parameters include:

* Ring dimension
* Statistical security level
* Number of adversarial queries
* Key switching technique (BV vs. HYBRID)
4. **Ciphertext expansion**: Multi-hop PRE may lead to ciphertext expansion, especially with noise flooding security models

Sources: [src/pke/unittest/UnitTestMultihopPRE.cpp L58-L89](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/UnitTestMultihopPRE.cpp#L58-L89)

 [src/pke/include/scheme/scheme-utils.h L45-L53](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/scheme-utils.h#L45-L53)