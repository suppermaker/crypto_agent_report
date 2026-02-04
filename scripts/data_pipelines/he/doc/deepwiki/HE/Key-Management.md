# Key Management

> **Relevant source files**
> * [algorithms/paillier/__init__.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/__init__.py)
> * [algorithms/paillier/command_line.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py)

## Purpose and Scope

This page documents the key management system in the standalone Paillier package, specifically covering the JWK (JSON Web Key) format used for Paillier keys, the key generation process via the `genpkey` command, and public key extraction via the `extract` command.

For information about other CLI commands (encryption, decryption, homomorphic operations), see [pheutil CLI](/pfsongzw/1213/6.1-pheutil-cli). For details on the JSON formats used for encrypted numbers, see [Data Formats](/pfsongzw/1213/6.3-data-formats). For the LightPHE framework's key management (which uses a different approach), see [LightPHE Facade](/pfsongzw/1213/3.1-lightphe-facade).

---

## JWK Format Structure

The standalone Paillier package uses the JSON Web Key (JWK) format to store cryptographic keys. This format enables interoperability and standardized key exchange.

### Key Type Identifiers

Both public and private keys use the following identifiers:

| Field | Value | Description |
| --- | --- | --- |
| `kty` | `"DAJ"` | Key type identifier for Paillier keys |
| `alg` | `"PAI-GN1"` | Algorithm identifier (public keys only) |

### Public Key Structure

```mermaid
flowchart TD

subgraph Public_Key_JWK_Object ["Public Key JWK Object"]
end

PUB["Public Key JSON"]
KTY["kty: 'DAJ'"]
ALG["alg: 'PAI-GN1'"]
KEYOPS_PUB["key_ops: ['encrypt']"]
N["n: base64(public_modulus)"]
KID_PUB["kid: identifier string"]
MODULUS["Public modulus n(large integer)"]

    PUB --> KTY
    PUB --> ALG
    PUB --> N
    N --> MODULUS
```

**Diagram: Public Key JWK Structure**

The public key contains only the public modulus `n`, which is the product of two large primes. The modulus is base64-encoded for JSON serialization.

**Sources:** [algorithms/paillier/command_line.py L46-L52](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L46-L52)

### Private Key Structure

```mermaid
flowchart TD

subgraph Private_Key_JWK_Object ["Private Key JWK Object"]
end

PRIV["Private Key JSON"]
KTY_PR["kty: 'DAJ'"]
KEYOPS_PR["key_ops: ['decrypt']"]
P["p: base64(prime_p)"]
Q["q: base64(prime_q)"]
PUB_EMBED["pub: {embedded public key}"]
KID_PR["kid: identifier string"]
PRIME_P["Prime p(large prime integer)"]
PRIME_Q["Prime q(large prime integer)"]
PUBLIC_KEY["Complete public keywith n = p × q"]

    PRIV --> P
    PRIV --> Q
```

**Diagram: Private Key JWK Structure**

The private key contains the two prime factors `p` and `q`, along with an embedded copy of the corresponding public key. This structure allows the private key file to be self-contained.

**Sources:** [algorithms/paillier/command_line.py L54-L61](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L54-L61)

### Key Structure Comparison

| Component | Public Key | Private Key | Purpose |
| --- | --- | --- | --- |
| `n` (modulus) | ✓ (direct) | ✓ (in `pub` field) | Encryption operations |
| `p` (prime factor) | ✗ | ✓ | Decryption operations |
| `q` (prime factor) | ✗ | ✓ | Decryption operations |
| `key_ops` | `["encrypt"]` | `["decrypt"]` | Allowed operations |
| Embedded public key | N/A | ✓ | Self-contained structure |

---

## Key Generation Process

### Command-Line Interface

The `genpkey` command generates a new Paillier keypair:

```
pheutil genpkey OUTPUT [--keysize SIZE] [--id IDENTIFIER]
```

**Parameters:**

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `OUTPUT` | File path | Required | Output file for private key (use `-` for stdout) |
| `--keysize` | Integer | 2048 | Key size in bits |
| `--id` | String | Auto-generated | Custom key identifier |

**Sources:** [algorithms/paillier/command_line.py L24-L40](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L24-L40)

### Generation Flow

```mermaid
sequenceDiagram
  participant User
  participant CLI__cli_generate_keypair____ as "CLI["cli.generate_keypair()"]"
  participant PHE__phe_generate_paillier_keypair____ as "PHE["phe.generate_paillier_keypair()"]"
  participant UTIL__phe_util__ as "UTIL["phe.util"]"
  participant Output__Output_File__ as "Output["Output File"]"
  participant CLI
  participant PHE
  participant UTIL
  participant Output

  User->CLI: genpkey command with keysize
  CLI->PHE: generate_paillier_keypair(n_length=keysize)
  PHE-->CLI: pub, priv objects
  Note over CLI: Create JWK structures
  CLI->UTIL: Build jwk_public object
  Note over CLI: - kty: #quot;DAJ#quot;
  UTIL-->CLI: int_to_base64(pub.n)
  CLI->UTIL: base64_encoded_n
  UTIL-->CLI: Add n to jwk_public
  CLI->UTIL: Build jwk_private object
  Note over CLI: - kty: #quot;DAJ#quot;
  UTIL-->CLI: int_to_base64(priv.p)
  CLI->Output: base64_encoded_p
  CLI-->User: int_to_base64(priv.q)
```

**Diagram: Key Generation Flow**

The generation process follows these steps:

1. Generate raw Paillier keypair using `phe.generate_paillier_keypair()`
2. Encode public modulus `n` using base64
3. Encode private primes `p` and `q` using base64
4. Construct nested JWK structure with public key embedded in private key
5. Serialize to JSON and write to output file

**Sources:** [algorithms/paillier/command_line.py L40-L66](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L40-L66)

### Key Identifier Generation

If no custom identifier is provided via `--id`, the system automatically generates a timestamp-based identifier:

```
date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
kid = "Paillier private key generated by pheutil on {}".format(date)
```

This ensures each key has a unique, traceable identifier for auditing and key management purposes.

**Sources:** [algorithms/paillier/command_line.py L45-L52](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L45-L52)

---

## Public Key Extraction

### Command-Line Interface

The `extract` command extracts the public key component from a private key file:

```
pheutil extract INPUT OUTPUT
```

**Parameters:**

| Parameter | Description |
| --- | --- |
| `INPUT` | Path to private key file |
| `OUTPUT` | Output path for public key (use `-` for stdout) |

**Sources:** [algorithms/paillier/command_line.py L69-L87](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L69-L87)

### Extraction Flow

```mermaid
sequenceDiagram
  participant User
  participant CLI__cli_extract____ as "CLI["cli.extract()"]"
  participant InputFile__Private_Key_File__ as "InputFile["Private Key File"]"
  participant OutputFile__Public_Key_File__ as "OutputFile["Public Key File"]"
  participant CLI
  participant InputFile
  participant OutputFile

  User->CLI: extract command with input/output paths
  CLI->InputFile: json.load()
  InputFile-->CLI: priv (private key JSON)
  CLI->OutputFile: assert 'pub' in priv
  CLI-->User: assert priv['kty'] == 'DAJ'
  Note over CLI: Validation passed
```

**Diagram: Public Key Extraction Flow**

The extraction process is straightforward:

1. Load private key JSON from input file
2. Validate private key structure (presence of `pub` field and correct `kty`)
3. Extract embedded `pub` object
4. Write public key to output file

**Sources:** [algorithms/paillier/command_line.py L72-L87](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L72-L87)

### Validation Rules

The extraction command validates the input private key:

```
assert 'pub' in priv, "Invalid private key"
assert priv['kty'] == 'DAJ', "Invalid private key"
```

These assertions ensure:

* The file contains a valid private key with embedded public component
* The key type is correct for Paillier keys

**Sources:** [algorithms/paillier/command_line.py L82-L84](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L82-L84)

---

## Key Loading and Validation

### Public Key Loading

The `load_public_key()` function validates and constructs a `PaillierPublicKey` object from JWK data:

```mermaid
flowchart TD

subgraph Validation_Steps ["Validation Steps"]
end

JWK["JWK Public Key Data"]
V1["assert 'alg' present"]
V2["assert alg == 'PAI-GN1'"]
V3["assert kty == 'DAJ'"]
DECODE["phe.util.base64_to_int(n)"]
CONSTRUCT["PaillierPublicKey(n)"]
RESULT["PaillierPublicKey Object"]

    JWK --> V1
    V1 --> V2
    V2 --> V3
    V3 --> DECODE
    DECODE --> CONSTRUCT
    CONSTRUCT --> RESULT
```

**Diagram: Public Key Loading Process**

**Validation Criteria:**

| Field | Required Value | Error Message |
| --- | --- | --- |
| `alg` | `"PAI-GN1"` | "Invalid public key" |
| `kty` | `"DAJ"` | "Invalid public key" |
| `n` | Present | "Invalid public key" |

**Sources:** [algorithms/paillier/command_line.py L256-L264](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L256-L264)

### Private Key Loading

Private key loading involves more extensive validation and reconstruction:

```mermaid
flowchart TD

subgraph Validation ["Validation"]
end

JWK_PRIV["JWK Private Key Data"]
V1["assert 'pub' present"]
V2["assert 'key_ops' present"]
V3["assert 'decrypt' in key_ops"]
V4["assert 'p' present"]
V5["assert 'q' present"]
V6["assert kty == 'DAJ'"]
LOAD_PUB["load_public_key(data['pub'])"]
PUB_OBJ["PaillierPublicKey"]
DECODE_P["phe.util.base64_to_int(p)"]
DECODE_Q["phe.util.base64_to_int(q)"]
CONSTRUCT["PaillierPrivateKey(pub, p, q)"]
RESULT["PaillierPrivateKey Object"]

    V1 --> V2
    V2 --> V3
    V3 --> V4
    V4 --> V5
    V5 --> V6
    CONSTRUCT --> RESULT
```

**Diagram: Private Key Loading and Validation Process**

**Validation Criteria:**

| Field | Requirement | Purpose |
| --- | --- | --- |
| `pub` | Must be present | Embedded public key for operations |
| `key_ops` | Must contain `"decrypt"` | Verify key purpose |
| `p` | Must be present | Prime factor for decryption |
| `q` | Must be present | Prime factor for decryption |
| `kty` | Must equal `"DAJ"` | Verify key type |

**Sources:** [algorithms/paillier/command_line.py L145-L160](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L145-L160)

### Base64 Encoding Utilities

The `phe.util` module provides bidirectional conversion between large integers and base64 strings:

| Function | Purpose | Usage |
| --- | --- | --- |
| `int_to_base64(value)` | Encode integer to base64 | Key generation |
| `base64_to_int(string)` | Decode base64 to integer | Key loading |

These functions handle the serialization of large cryptographic integers (typically 2048+ bits) for JSON storage.

**Sources:** [algorithms/paillier/command_line.py L50-L262](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L50-L262)

---

## Key Object Construction

### Module Imports

The key management system relies on classes from the `phe` package:

```
from phe.paillier import generate_paillier_keypair
from phe.paillier import PaillierPrivateKey, PaillierPublicKey
import phe.util
```

**Sources:** [algorithms/paillier/__init__.py L3-L8](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/__init__.py#L3-L8)

### Object Types

| Class | Constructor Parameters | Description |
| --- | --- | --- |
| `PaillierPublicKey` | `n` (integer) | Public key with modulus `n` |
| `PaillierPrivateKey` | `pub` (PaillierPublicKey), `p` (integer), `q` (integer) | Private key with prime factors |

The `PaillierPrivateKey` requires a `PaillierPublicKey` instance, establishing a clear dependency relationship between the two key types.

**Sources:** [algorithms/paillier/command_line.py L160-L263](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L160-L263)

---

## Security Considerations

### Key Size Recommendations

The default key size is 2048 bits, which provides adequate security for most applications. The keysize directly affects:

* **Security Level**: Larger keys are harder to factor
* **Performance**: Larger keys result in slower encryption/decryption
* **Ciphertext Size**: Proportional to key size

### Key Storage Best Practices

1. **Private Key Protection**: Private key files should be stored with restricted file permissions
2. **Public Key Distribution**: Public keys can be freely distributed and should be extracted from private keys using the `extract` command
3. **Key Identification**: The `kid` field should be used for key rotation and auditing

### Validation Importance

All key loading operations perform strict validation to prevent:

* Malformed key files from causing runtime errors
* Incorrect key types from being used in operations
* Missing components that would make operations impossible

**Sources:** [algorithms/paillier/command_line.py L26-L260](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L26-L260)