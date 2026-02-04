# Standalone Paillier Package

> **Relevant source files**
> * [algorithms/paillier/__about__.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/__about__.py)
> * [algorithms/paillier/__init__.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/__init__.py)
> * [algorithms/paillier/command_line.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py)

## Purpose and Scope

This document covers the standalone Paillier encryption implementation located in [algorithms/paillier/](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/)

 which provides a command-line interface (`pheutil`) for Paillier homomorphic encryption operations. This package is separate from and independent of the LightPHE framework's Paillier implementation.

For information about the Paillier cryptosystem within the LightPHE framework, see [Paillier](/pfsongzw/1213/4.4-paillier). For details on the `pheutil` CLI commands, see [pheutil CLI](/pfsongzw/1213/6.1-pheutil-cli). For key management specifics, see [Key Management](/pfsongzw/1213/6.2-key-management). For data format specifications, see [Data Formats](/pfsongzw/1213/6.3-data-formats).

---

## Package Overview

The standalone Paillier package is based on the `python-paillier` library originally developed by CSIRO's Data61. Unlike the LightPHE framework which provides a unified interface across multiple cryptosystems, this package focuses exclusively on Paillier encryption and provides command-line tools for key management and homomorphic operations.

**Key Characteristics:**

| Aspect | Description |
| --- | --- |
| **Package Name** | `phe` |
| **Version** | 1.5.0 (semantic versioning) |
| **License** | GPLv3 |
| **Primary Interface** | Command-line tool `pheutil` |
| **Key Format** | JWK (JSON Web Key) |
| **Data Format** | Custom JSON for encrypted numbers |
| **Origin** | [https://github.com/data61/python-paillier](https://github.com/data61/python-paillier) |

**Sources:** [algorithms/paillier/__about__.py L1-L19](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/__about__.py#L1-L19)

---

## Module Structure

The package is organized into several core modules that provide the Paillier implementation and command-line interface.

```mermaid
flowchart TD

subgraph Exported_Classes ["Exported Classes"]
end

subgraph phe_package_imported ["phe package (imported)"]
end

subgraph algorithmspaillier ["algorithms/paillier/"]
end

ABOUT["about.pyPackage Metadata"]
INIT["init.pyModule Exports"]
CLI["command_line.pypheutil CLI"]
PAILLIER["phe.paillierCore Implementation"]
ENCODING["phe.encodingEncodedNumber"]
UTIL["phe.utilBase64 Conversion"]
PUB["PaillierPublicKey"]
PRIV["PaillierPrivateKey"]
KEYRING["PaillierPrivateKeyring"]
ENC["EncryptedNumber"]
ENCODED["EncodedNumber"]
KEYGEN["generate_paillier_keypair"]

    INIT --> ABOUT
    INIT --> PAILLIER
    INIT --> ENCODING
    INIT --> UTIL
    INIT --> CLI
    PAILLIER --> PUB
    PAILLIER --> PRIV
    PAILLIER --> KEYRING
    PAILLIER --> ENC
    PAILLIER --> KEYGEN
    ENCODING --> ENCODED
    CLI --> PUB
    CLI --> PRIV
    CLI --> ENC
    CLI --> UTIL
```

**Sources:** [algorithms/paillier/__init__.py L1-L14](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/__init__.py#L1-L14)

---

## Core Components

### Key Classes

The standalone package provides several core classes for Paillier operations:

| Class | Purpose | Module |
| --- | --- | --- |
| `PaillierPublicKey` | Represents the public key, used for encryption | `phe.paillier` |
| `PaillierPrivateKey` | Represents the private key, used for decryption | `phe.paillier` |
| `PaillierPrivateKeyring` | Manages multiple private keys | `phe.paillier` |
| `EncryptedNumber` | Represents an encrypted value with its exponent | `phe.paillier` |
| `EncodedNumber` | Handles encoding of numbers before encryption | `phe.encoding` |

### Key Generation Function

The `generate_paillier_keypair(n_length)` function generates a Paillier keypair with the specified key size in bits. The function is used by the CLI's `genpkey` command [algorithms/paillier/command_line.py

41](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L41-L41)

**Sources:** [algorithms/paillier/__init__.py L1-L14](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/__init__.py#L1-L14)

---

## CLI Architecture

The `pheutil` command-line interface provides seven commands for interacting with Paillier encryption operations. The CLI is implemented using the Click library.

```mermaid
flowchart TD

subgraph Utility_Functions ["Utility Functions"]
end

subgraph Homomorphic_Operation_Commands ["Homomorphic Operation Commands"]
end

subgraph Encryption_Commands ["Encryption Commands"]
end

subgraph Key_Management_Commands ["Key Management Commands"]
end

subgraph pheutil_CLI_Entry_Point ["pheutil CLI Entry Point"]
end

CLI_MAIN["cli()command_line.py:16-22Main group command"]
GENPKEY["genpkeyLine 24-66Generate keypair → JWK"]
EXTRACT["extractLine 69-87Extract public key"]
ENCRYPT["encryptLine 91-117Plaintext → Ciphertext JSON"]
DECRYPT["decryptLine 134-165Ciphertext JSON → Plaintext"]
ADDENC["addencLine 168-192Add two encrypted numbers"]
ADD["addLine 195-222Add plaintext to encrypted"]
MULTIPLY["multiplyLine 225-253Multiply encrypted by plaintext"]
LOAD_PUB["load_public_key()Line 256-264Parse JWK → PaillierPublicKey"]
LOAD_ENC["load_encrypted_number()Line 267-276Parse JSON → EncryptedNumber"]
SERIALIZE["serialise_encrypted()Line 120-131EncryptedNumber → JSON"]

    GENPKEY --> SERIALIZE
    ENCRYPT --> SERIALIZE
    ADDENC --> SERIALIZE
    ADD --> SERIALIZE
    MULTIPLY --> SERIALIZE
```

**Sources:** [algorithms/paillier/command_line.py L1-L281](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L1-L281)

---

## Key Format: JWK Structure

The standalone package uses JSON Web Key (JWK) format for storing Paillier keys. This format provides standardized key serialization for interoperability with external systems.

### Private Key JWK Structure

Private keys generated by the `genpkey` command follow this structure [algorithms/paillier/command_line.py L54-L61](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L54-L61)

:

```
{
  "kty": "DAJ",
  "key_ops": ["decrypt"],
  "p": "<base64-encoded prime p>",
  "q": "<base64-encoded prime q>",
  "pub": {
    "kty": "DAJ",
    "alg": "PAI-GN1",
    "key_ops": ["encrypt"],
    "n": "<base64-encoded modulus n>",
    "kid": "Paillier public key generated by pheutil on YYYY-MM-DD HH:MM:SS"
  },
  "kid": "Paillier private key generated by pheutil on YYYY-MM-DD HH:MM:SS"
}
```

### Public Key JWK Structure

Public keys extracted by the `extract` command contain [algorithms/paillier/command_line.py L46-L52](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L46-L52)

:

```
{
  "kty": "DAJ",
  "alg": "PAI-GN1",
  "key_ops": ["encrypt"],
  "n": "<base64-encoded modulus n>",
  "kid": "Paillier public key generated by pheutil on YYYY-MM-DD HH:MM:SS"
}
```

### JWK Field Definitions

| Field | Type | Description |
| --- | --- | --- |
| `kty` | String | Key type, always "DAJ" (Data61's custom identifier) |
| `alg` | String | Algorithm, "PAI-GN1" for Paillier |
| `key_ops` | Array | Permitted operations: ["encrypt"] or ["decrypt"] |
| `n` | String | Base64-encoded public modulus (n = p × q) |
| `p` | String | Base64-encoded secret prime p |
| `q` | String | Base64-encoded secret prime q |
| `pub` | Object | Embedded public key (in private key files) |
| `kid` | String | Key identifier with generation timestamp |

**Sources:** [algorithms/paillier/command_line.py L24-L87](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L24-L87)

---

## Encrypted Number Format

Encrypted numbers use a custom JSON format with two fields: the ciphertext value and an exponent for floating-point precision.

### Format Structure

The `serialise_encrypted()` function [algorithms/paillier/command_line.py L120-L131](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L120-L131)

 produces:

```
{
  "v": "123456789012345678901234567890",
  "e": -32
}
```

| Field | Type | Description |
| --- | --- | --- |
| `v` | String | String representation of the integer ciphertext value |
| `e` | Integer | Exponent for floating-point encoding (typically -32) |

### Exponent Normalization

The serialization function attempts to normalize the exponent to -32 for consistency [algorithms/paillier/command_line.py L121-L125](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L121-L125)

:

* If `exponent > -32`, decrease to -32 using `decrease_exponent_to(-32)`
* If `exponent < -32`, log a warning and keep the existing exponent
* The exponent determines the decimal precision: value = v × 10^e

**Sources:** [algorithms/paillier/command_line.py L120-L131](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L120-L131)

---

## Data Flow Diagrams

### Key Generation and Extraction Flow

```

```

**Sources:** [algorithms/paillier/command_line.py L24-L87](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L24-L87)

### Encryption and Decryption Flow

```

```

**Sources:** [algorithms/paillier/command_line.py L91-L165](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L91-L165)

 [algorithms/paillier/command_line.py L256-L276](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L256-L276)

### Homomorphic Operations Flow

```

```

**Sources:** [algorithms/paillier/command_line.py L168-L253](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L168-L253)

---

## Utility Functions

The CLI implementation includes three key utility functions that handle data conversion between JSON formats and Python objects.

### load_public_key()

Parses a JWK public key dictionary and creates a `PaillierPublicKey` instance [algorithms/paillier/command_line.py L256-L264](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L256-L264)

**Validation performed:**

* Checks for required fields: `alg`, `kty`, `n`
* Validates `alg == "PAI-GN1"`
* Validates `kty == "DAJ"`

**Process:**

1. Parse base64-encoded modulus `n` using `phe.util.base64_to_int()`
2. Construct `PaillierPublicKey(n)`
3. Return the public key instance

### load_encrypted_number()

Parses an encrypted number JSON file and creates an `EncryptedNumber` instance [algorithms/paillier/command_line.py L267-L276](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L267-L276)

**Required fields:**

* `v`: String representation of ciphertext integer
* `e`: Exponent integer

**Process:**

1. Parse JSON and validate field presence
2. Convert `v` to integer: `int(ciphertext_data['v'])`
3. Construct `EncryptedNumber(pub, ciphertext_int, exponent=e)`
4. Return the encrypted number instance

### serialise_encrypted()

Converts an `EncryptedNumber` instance to JSON format [algorithms/paillier/command_line.py L120-L131](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L120-L131)

**Process:**

1. Check if exponent > -32
2. If true, call `enc.decrease_exponent_to(-32)` to normalize
3. If exponent < -32, log warning but proceed
4. Extract ciphertext using `enc.ciphertext()`
5. Create JSON object: `{"v": str(ciphertext), "e": exponent}`
6. Return JSON string

**Sources:** [algorithms/paillier/command_line.py L120-L131](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L120-L131)

 [algorithms/paillier/command_line.py L256-L276](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L256-L276)

---

## Logging Mechanism

The CLI uses a simple logging function to output status messages to stderr [algorithms/paillier/command_line.py L12-L13](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L12-L13)

:

```
def log(m, color='red'):
    click.echo(click.style(m, fg=color), err=True)
```

All operational messages (loading keys, encrypting, decrypting, etc.) are logged to stderr, while actual results are printed to stdout or the specified output file. This separation allows piping of output while maintaining visible progress indicators.

**Common log messages:**

* "Generating a paillier keypair with keysize of {}"
* "Keys generated"
* "Private key written to {}"
* "Loading public key"
* "Encrypting: {:+.16f}"
* "Decrypting ciphertext"
* "Adding encrypted numbers together"

**Sources:** [algorithms/paillier/command_line.py L12-L13](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L12-L13)

---

## Relationship to LightPHE

The standalone Paillier package and LightPHE's Paillier implementation are **completely independent**:

| Aspect | Standalone Package | LightPHE |
| --- | --- | --- |
| **Location** | [algorithms/paillier/](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/) | [algorithms/lightphe/cryptosystems/Paillier.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py) |
| **Interface** | Command-line (`pheutil`) | Python API (unified facade) |
| **Key Format** | JWK (JSON Web Key) | Python dictionaries |
| **Data Format** | Custom JSON with "v" and "e" | `Ciphertext` wrapper objects |
| **Integration** | Standalone tool | Part of multi-algorithm framework |
| **Dependencies** | `phe` module (python-paillier) | Custom implementation |
| **Use Case** | External tool integration, CLI operations | Programmatic encryption in Python apps |

### Architecture Comparison

```mermaid
flowchart TD

subgraph LightPHE_Framework ["LightPHE Framework"]
end

subgraph Standalone_Paillier_Package ["Standalone Paillier Package"]
end

LIGHTPHE_API["LightPHE Classinit.py"]
PAILLIER_IMPL["Paillier Cryptosystemcryptosystems/Paillier.py"]
HOMO_IF["Homomorphic Interfacemodels/Homomorphic.py"]
CIPHER_OBJ["Ciphertext Wrappermodels/Ciphertext.py"]
PHEUTIL["pheutil CLIcommand_line.py"]
PHE_MODULE["phe module(python-paillier)"]
JWK_KEYS["JWK KeysJSON files"]
JSON_CIPHER["JSON Ciphertext{v, e} format"]
```

The two implementations coexist in the repository to serve different use cases:

* **Standalone package**: For users needing CLI tools or interoperability with other systems using JWK format
* **LightPHE**: For developers building Python applications that need a unified encryption API

**Sources:** [algorithms/paillier/command_line.py L1-L281](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L1-L281)

 Repository structure analysis