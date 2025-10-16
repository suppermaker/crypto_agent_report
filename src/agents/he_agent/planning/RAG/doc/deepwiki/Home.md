# Home

> **Relevant source files**
> * [README.md](https://github.com/pfsongzw/py-he/blob/2c89dd3c/README.md)

## Purpose and Scope

This document provides an introduction to the **py-he** repository, a collection of three independent homomorphic encryption implementations in Python. The repository contains implementations of NTRU, Paillier, and TFHE cryptographic systems, each with different capabilities and use cases. This page serves as the entry point to understanding the overall structure, purpose, and capabilities of these implementations.

For detailed information about each specific system, see:

* **NTRU Cryptosystem**: [NTRU Cryptosystem](/pfsongzw/py-he/2-ntru-cryptosystem)
* **Paillier Cryptosystem**: [Paillier Cryptosystem](/pfsongzw/py-he/3-paillier-cryptosystem)
* **TFHE Cryptosystem**: [TFHE Cryptosystem](/pfsongzw/py-he/4-tfhe-cryptosystem)

For guidance on selecting the appropriate system for your use case, see [Comparison and Selection Guide](/pfsongzw/py-he/5-comparison-and-selection-guide).

**Sources:** README.md, high-level system architecture diagrams

---

## What is py-he?

The **py-he** repository implements three distinct homomorphic encryption schemes, each representing a different point on the spectrum of cryptographic capabilities:

| System | Type | Homomorphic Operations | Primary Use Case |
| --- | --- | --- | --- |
| **NTRU** | Public-key lattice-based | None (encryption/decryption only) | Secure communication |
| **Paillier** | Partially homomorphic | Addition, scalar multiplication | Secure computation on numbers |
| **TFHE** | Fully homomorphic | Arbitrary boolean circuits | General-purpose encrypted computation |

Each implementation is self-contained within its own directory under `algorithms/`, allowing them to be used independently without dependencies on the other systems.

**Sources:** High-level system architecture diagrams, Diagram 2 (Encryption System Capabilities Comparison)

---

## Repository Structure

The following diagram shows the organization of the codebase and the actual file structure:

```mermaid
flowchart TD

TFHE_INIT["init.py"]
ROOT["algorithms/"]
NTRU_INIT["init.py"]
PAIL_INIT["init.py"]
TFHE_KEYS["keys.py"]
TFHE_GATES["boot_gates.py"]
TFHE_LWE["lwe.py"]
TFHE_BOOT["lwe_bootstrapping.py"]
TFHE_POLY["polynomials.py"]
TFHE_NUM["numeric_functions.py"]
PAIL_ABOUT["about.py"]
PAIL_UTIL["util.py"]
PAIL_ENC["encoding.py"]
PAIL_CORE["paillier.py"]
PAIL_CLI["command_line.py"]
NTRU_UTIL["NTRUutil.py"]
NTRU_ENC["NTRUencrypt.py"]
NTRU_DEC["NTRUdecrypt.py"]
subgraph pyhe_Repository ["py-he Repository"]
    ROOT
end

subgraph algorithmstfhe ["algorithms/tfhe/"]
    TFHE_INIT
    TFHE_KEYS
    TFHE_GATES
    TFHE_LWE
    TFHE_BOOT
    TFHE_POLY
    TFHE_NUM
end

subgraph algorithmspaillier ["algorithms/paillier/"]
    PAIL_INIT
    PAIL_ABOUT
    PAIL_UTIL
    PAIL_ENC
    PAIL_CORE
    PAIL_CLI
end

subgraph algorithmsntru ["algorithms/ntru/"]
    NTRU_INIT
    NTRU_UTIL
    NTRU_ENC
    NTRU_DEC
end
```

**Module Count by System:**

* **NTRU**: 3 modules (utilities, encryption, decryption)
* **Paillier**: 6 modules (core, encoding, utilities, CLI, metadata, init)
* **TFHE**: 7 modules (keys, gates, LWE primitives, bootstrapping, polynomials, numeric functions, init)

The increasing complexity from NTRU to TFHE reflects the sophistication of their cryptographic capabilities.

**Sources:** Diagram 1 (Repository Structure and Cryptographic Systems)

---

## System Capabilities Overview

### NTRU: Lattice-Based Public-Key Encryption

**Key Modules:**

* `NTRUdecrypt.py`: Key generation (`genPubPriv`), decryption operations
* `NTRUencrypt.py`: Encryption operations (`encryptString`, `encryptNum`)
* `NTRUutil.py`: Polynomial utilities, random generation, data conversion

**Capabilities:**

* Public-key encryption and decryption of strings
* Polynomial ring operations modulo X^N - 1
* File-based key storage (.pub and .priv files)

**Limitations:** No homomorphic operations supported

For detailed documentation, see [NTRU Cryptosystem](/pfsongzw/py-he/2-ntru-cryptosystem).

**Sources:** Diagram 1, Diagram 2, cluster summaries for NTRU

---

### Paillier: Partially Homomorphic Encryption

**Key Modules:**

* `paillier.py`: Core classes (`PaillierPublicKey`, `PaillierPrivateKey`, `EncryptedNumber`)
* `encoding.py`: Number encoding system (`EncodedNumber`)
* `util.py`: Mathematical utilities with optional GMP optimization
* `command_line.py`: CLI tool (`pheutil`)

**Capabilities:**

* Homomorphic addition of encrypted numbers
* Scalar multiplication of encrypted numbers
* Fixed-precision floating-point support
* Command-line interface for key generation, encryption, decryption, and operations

**Example Operations:**

```
enc(a) + enc(b) = enc(a + b)
enc(a) * k = enc(a * k)
```

For detailed documentation, see [Paillier Cryptosystem](/pfsongzw/py-he/3-paillier-cryptosystem).

**Sources:** Diagram 1, Diagram 2, cluster summaries for Paillier

---

### TFHE: Fully Homomorphic Encryption

**Key Modules:**

* `keys.py`: Key generation (`tfhe_key_pair`), encryption, decryption
* `boot_gates.py`: Boolean gates (`bootAND`, `bootOR`, `bootNAND`, `bootXOR`, `bootMUX`, etc.)
* `lwe.py`: LWE primitives (`LweSample`, `lweSymEncrypt`, `lweKeySwitch`)
* `lwe_bootstrapping.py`: Bootstrapping operations for noise refresh
* `polynomials.py`: FFT-optimized polynomial operations
* `numeric_functions.py`: Torus32 arithmetic and modular switching

**Capabilities:**

* Complete set of boolean logic gates (AND, OR, XOR, NAND, NOR, XNOR, NOT, MUX)
* Bootstrapping to refresh noise and enable unlimited operations
* Arbitrary boolean circuit evaluation
* 128-bit security parameters

**Architecture:**

```mermaid
flowchart TD

PLAINTEXT["Boolean Array"]
ENCRYPT["lweSymEncrypt"]
CIPHERTEXT["LWESampleArray"]
GATES["Boolean GatesbootAND, bootOR, etc."]
BOOTSTRAP["tfhe_bootstrap"]
RESULT["LWESampleArray"]
DECRYPT["lweSymDecrypt"]
PLAINTEXT_OUT["Boolean Array"]

    PLAINTEXT --> ENCRYPT
    ENCRYPT --> CIPHERTEXT
    CIPHERTEXT --> GATES
    GATES --> BOOTSTRAP
    BOOTSTRAP --> RESULT
    RESULT --> DECRYPT
    DECRYPT --> PLAINTEXT
```

For detailed documentation, see [TFHE Cryptosystem](/pfsongzw/py-he/4-tfhe-cryptosystem).

**Sources:** Diagram 1, Diagram 2, Diagram 3, cluster summaries for TFHE

---

## Data Flow Comparison

The following diagram illustrates how data flows through each system from plaintext to ciphertext and back:

```mermaid
flowchart TD

T1["Boolean Array Input"]
T2["mod_switch_to_torus32"]
T3["lweSymEncrypt"]
T4["LWESampleArray"]
T5["bootAND, bootOR, etc."]
T6["tfhe_bootstrap"]
T7["lweSymDecrypt"]
T8["Boolean Array Output"]
P1["int/float Input"]
P2["EncodedNumber"]
P3["encrypt"]
P4["EncryptedNumber"]
P5["Homomorphic Opsadd, mul"]
P6["decrypt"]
P7["decode"]
P8["int/float Output"]
N1["String Input"]
N2["str2bit"]
N3["Block Splitting"]
N4["encryptNum per block"]
N5["Ciphertext Blocks"]
N6["decryptNum per block"]
N7["bit2str"]
N8["String Output"]

    T4 --> T7
    P4 --> P6
subgraph TFHE_Boolean_Processing ["TFHE: Boolean Processing"]
end

subgraph Paillier_Numeric_Processing ["Paillier: Numeric Processing"]
    T7
    T8
    P6
    P7
    P8
    T7 --> T8
    P6 --> P7
    P7 --> P8
end

subgraph NTRU_String_Processing ["NTRU: String Processing"]
    T1
    T2
    T3
    T4
    T5
    T6
    P1
    P2
    P3
    P4
    P5
    N1
    N2
    N3
    N4
    N5
    N6
    N7
    N8
    T1 --> T2
    T2 --> T3
    T3 --> T4
    T4 --> T5
    T5 --> T6
    T6 --> T4
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> P4
    N1 --> N2
    N2 --> N3
    N3 --> N4
    N4 --> N5
    N5 --> N6
    N6 --> N7
    N7 --> N8
end
```

**Key Differences:**

* **NTRU**: Operates on strings, converts to binary blocks, encrypts each block independently
* **Paillier**: Operates on numbers, maintains precision through `EncodedNumber` with exponent tracking
* **TFHE**: Operates on boolean arrays, uses Torus32 encoding (±1/8 for True/False)

**Sources:** Diagram 5 (Data Transformation Pipelines)

---

## Key Management Systems

Each system implements a different approach to key generation and management:

```mermaid
flowchart TD

TK1["tfhe_key_pair"]
TK4["TFHEParameters128-bit security"]
TK2["TFHESecretKeyLWEKey + TGSWKey"]
TK3["TFHECloudKeyBootstrapping Key FFT"]
PK1["generate_paillier_keypair"]
PK2["PaillierPrivateKey: p, q"]
PK3["PaillierPublicKey: n = p*q"]
PK4["PaillierPrivateKeyring"]
NK1["genPubPriv"]
NK2["Private: f, fp, fq, g"]
NK3["Public: h = pfqg mod X^N-1"]
NK4["File I/O: .pub/.priv"]
subgraph TFHE_Key_System ["TFHE Key System"]
end

subgraph Paillier_Key_System ["Paillier Key System"]
end

subgraph NTRU_Key_System ["NTRU Key System"]
    TK1
    TK4
    TK2
    TK3
    PK1
    PK2
    PK3
    PK4
    NK1
    NK2
    NK3
    NK4
    TK4 --> TK1
    TK1 --> TK2
    TK1 --> TK3
    PK1 --> PK2
    PK1 --> PK3
    PK2 --> PK4
    NK1 --> NK2
    NK1 --> NK3
    NK2 --> NK4
    NK3 --> NK4
end
```

**Key Features:**

* **NTRU**: Polynomial-based keys with file persistence
* **Paillier**: RSA-style prime-based keys with keyring support for multiple keys
* **TFHE**: Separate secret and cloud keys enabling server-side computation

**Sources:** Diagram 4 (Key Management and Lifecycle)

---

## Dependencies and Tools

### Core Dependencies

All three systems depend on **numpy** for efficient array operations. Additional dependencies vary by system:

| System | Required | Optional | CLI Tool |
| --- | --- | --- | --- |
| **NTRU** | numpy, sympy | None | No |
| **Paillier** | numpy | gmpy2, PyCrypto | **pheutil** |
| **TFHE** | numpy | None | No |

### Paillier Command-Line Tool

Paillier is the only system providing a command-line interface through the `pheutil` tool:

**Available Commands:**

* `pheutil genpkey`: Generate key pairs
* `pheutil encrypt`: Encrypt numbers
* `pheutil decrypt`: Decrypt numbers
* `pheutil add`: Homomorphic addition
* `pheutil multiply`: Scalar multiplication

For detailed CLI documentation, see [Paillier Command-Line Interface](/pfsongzw/py-he/3.4-paillier-command-line-interface).

**Sources:** Diagram 6 (External Dependencies and Tool Ecosystem)

---

## Selecting the Right System

| If You Need... | Use System | See Page |
| --- | --- | --- |
| Basic public-key encryption of text | NTRU | [NTRU Cryptosystem](/pfsongzw/py-he/2-ntru-cryptosystem) |
| Encrypted arithmetic (addition only) | Paillier | [Paillier Cryptosystem](/pfsongzw/py-he/3-paillier-cryptosystem) |
| General-purpose encrypted computation | TFHE | [TFHE Cryptosystem](/pfsongzw/py-he/4-tfhe-cryptosystem) |
| Command-line encryption tool | Paillier | [Paillier CLI](/pfsongzw/py-he/3.4-paillier-command-line-interface) |
| Boolean circuit evaluation | TFHE | [TFHE Gates](/pfsongzw/py-he/4.4-tfhe-homomorphic-gates) |

For a comprehensive comparison across security, performance, and use cases, see [Comparison and Selection Guide](/pfsongzw/py-he/5-comparison-and-selection-guide).

**Sources:** Diagram 2 (Encryption System Capabilities Comparison), all cluster summaries

---

## Getting Started

### Basic Usage Pattern

Each system follows a similar pattern:

1. **Generate or load keys**
2. **Encrypt data**
3. **Perform operations (if supported)**
4. **Decrypt results**

### Example Module Imports

**NTRU:**

```
from algorithms.ntru.NTRUdecrypt import genPubPriv, decryptString
from algorithms.ntru.NTRUencrypt import encryptString
```

**Paillier:**

```
from algorithms.paillier.paillier import generate_paillier_keypair
from algorithms.paillier.paillier import EncryptedNumber
```

**TFHE:**

```
from algorithms.tfhe.keys import tfhe_key_pair, TFHEParameters
from algorithms.tfhe.boot_gates import bootAND, bootOR
```

### Next Steps

* For NTRU encryption details, see [NTRU Encryption](/pfsongzw/py-he/2.2-ntru-encryption) and [NTRU Key Generation](/pfsongzw/py-he/2.1-ntru-key-generation-and-decryption)
* For Paillier homomorphic operations, see [Paillier Core Cryptography](/pfsongzw/py-he/3.1-paillier-core-cryptography)
* For TFHE boolean gates, see [TFHE Homomorphic Gates](/pfsongzw/py-he/4.4-tfhe-homomorphic-gates)

**Sources:** High-level system architecture diagrams, all cluster summaries