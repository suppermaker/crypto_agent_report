# Paillier Command-Line Interface

> **Relevant source files**
> * [algorithms/paillier/command_line.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py)
> * [algorithms/paillier/encoding.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py)
> * [algorithms/paillier/paillier.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py)

This document describes the `pheutil` command-line interface tool for the Paillier cryptosystem. The CLI provides user-friendly access to key generation, encryption, decryption, and homomorphic operations without requiring Python programming knowledge. For details about the underlying cryptographic operations, see [Paillier Core Cryptography](/pfsongzw/py-he/3.1-paillier-core-cryptography). For information about the number encoding system used by the CLI, see [Paillier Number Encoding](/pfsongzw/py-he/3.2-paillier-number-encoding).

**Sources:** [algorithms/paillier/command_line.py L1-L281](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L1-L281)

## Overview

The `pheutil` CLI tool is implemented in [algorithms/paillier/command_line.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py)

 and provides seven commands for interacting with the Paillier cryptosystem. The tool uses JSON Web Key (JWK) format for key storage and JSON format for encrypted values, making it interoperable with other systems.

### CLI Command Structure

```mermaid
flowchart TD

CLI["pheutil CLI(command_line.py)"]
GENPKEY["genpkeyGenerate keypair"]
EXTRACT["extractExtract public key"]
ENCRYPT["encryptEncrypt number"]
DECRYPT["decryptDecrypt ciphertext"]
ADDENC["addencAdd two encrypted"]
ADD["addAdd plaintext to encrypted"]
MULTIPLY["multiplyMultiply encrypted by plaintext"]
JWKPRIV["JWK Private Key JSON"]
JWKPUB["JWK Public Key JSON"]
ENCJSON["Encrypted Number JSON"]
PLAINTEXT["Plaintext Number"]

    CLI --> GENPKEY
    CLI --> EXTRACT
    CLI --> ENCRYPT
    CLI --> DECRYPT
    CLI --> ADDENC
    CLI --> ADD
    CLI --> MULTIPLY
    GENPKEY --> JWKPRIV
    EXTRACT --> JWKPUB
    ENCRYPT --> ENCJSON
    DECRYPT --> PLAINTEXT
    ADDENC --> ENCJSON
    ADD --> ENCJSON
    MULTIPLY --> ENCJSON
subgraph Homomorphic_Operations ["Homomorphic Operations"]
    ADDENC
    ADD
    MULTIPLY
end

subgraph Basic_Operations ["Basic Operations"]
    ENCRYPT
    DECRYPT
end

subgraph Key_Management ["Key Management"]
    GENPKEY
    EXTRACT
end
```

**Sources:** [algorithms/paillier/command_line.py L16-L280](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L16-L280)

## JWK Key Format

The CLI uses a custom JSON Web Key (JWK) format for storing Paillier keys. This format includes key type identifiers and operation permissions.

### Private Key Structure

The private key JWK contains both the private key components and the embedded public key:

| Field | Value | Description |
| --- | --- | --- |
| `kty` | `"DAJ"` | Key type identifier |
| `key_ops` | `["decrypt"]` | Permitted operations |
| `p` | Base64-encoded integer | First prime factor |
| `q` | Base64-encoded integer | Second prime factor |
| `pub` | Object | Embedded public key JWK |
| `kid` | String | Key identifier with timestamp |

**Sources:** [algorithms/paillier/command_line.py L54-L61](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L54-L61)

### Public Key Structure

The public key JWK contains only the public components:

| Field | Value | Description |
| --- | --- | --- |
| `kty` | `"DAJ"` | Key type identifier |
| `alg` | `"PAI-GN1"` | Algorithm identifier |
| `key_ops` | `["encrypt"]` | Permitted operations |
| `n` | Base64-encoded integer | Public modulus |
| `kid` | String | Key identifier with timestamp |

**Sources:** [algorithms/paillier/command_line.py L46-L52](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L46-L52)

### Key Loading Process

```mermaid
flowchart TD

JWKFILE["JWK File(JSON)"]
LOAD["json.load()"]
VALIDATE["Validate Fieldskty, alg, key_ops"]
PUBDATA["public_key_data"]
DECODE_N["base64_to_int(n)"]
PUBKEY["PaillierPublicKey(n)"]
PRIVDATA["private_key_data"]
DECODE_P["base64_to_int(p)"]
DECODE_Q["base64_to_int(q)"]
PRIVKEY["PaillierPrivateKey(pub, p, q)"]

    JWKFILE --> LOAD
    LOAD --> VALIDATE

    VALIDATE --> PUBDATA
    VALIDATE --> PRIVDATA
    PRIVDATA --> PUBKEY
    PUBKEY --> PRIVKEY
subgraph Private_Key_Loading ["Private Key Loading"]
    PRIVDATA
    DECODE_P
    DECODE_Q
    PRIVKEY
end

subgraph Public_Key_Loading ["Public Key Loading"]
    PUBDATA
    DECODE_N
    PUBKEY
end
```

**Sources:** [algorithms/paillier/command_line.py L256-L265](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L256-L265)

 [algorithms/paillier/command_line.py L145-L161](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L145-L161)

## Key Management Commands

### genpkey: Generate Keypair

The `genpkey` command generates a new Paillier keypair and outputs the private key in JWK format.

**Command Signature:**

```
pheutil genpkey [OPTIONS] OUTPUT
```

**Parameters:**

* `OUTPUT`: File path for the private key (use `-` for stdout)
* `--keysize`: Key size in bits (default: 2048)
* `--id`: Optional key identifier comment

**Implementation:**
The command calls `phe.generate_paillier_keypair()` from [algorithms/paillier/paillier.py L37-L68](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L37-L68)

 then serializes the keys using `phe.util.int_to_base64()` for the prime factors and public modulus.

**Sources:** [algorithms/paillier/command_line.py L24-L67](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L24-L67)

### extract: Extract Public Key

The `extract` command extracts the public key portion from a private key file.

**Command Signature:**

```
pheutil extract INPUT OUTPUT
```

**Parameters:**

* `INPUT`: Private key JWK file
* `OUTPUT`: File path for the public key (use `-` for stdout)

**Implementation:**
The command loads the private key JSON, validates the `'pub'` field exists, and extracts it to a new file. This enables distributing the public key while keeping the private key secure.

**Sources:** [algorithms/paillier/command_line.py L69-L88](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L69-L88)

## Encryption and Decryption

### encrypt: Encrypt a Number

The `encrypt` command encrypts a floating-point number using a public key.

**Command Signature:**

```
pheutil encrypt [OPTIONS] PUBLIC PLAINTEXT
```

**Parameters:**

* `PUBLIC`: Public key JWK file
* `PLAINTEXT`: Number to encrypt (interpreted as float)
* `--output`: Optional output file (default: stdout)

**Note:** For negative numbers, use `--` separator: `pheutil encrypt pubkey.json -- -42.5`

**Output Format:**
The encrypted number is serialized as JSON with two fields:

```
{
  "v": "ciphertext_as_string",
  "e": exponent_as_integer
}
```

The exponent is normalized to `-32` when possible using `decrease_exponent_to()`, ensuring consistent precision across encrypted values.

**Sources:** [algorithms/paillier/command_line.py L91-L118](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L91-L118)

 [algorithms/paillier/command_line.py L120-L131](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L120-L131)

### Encryption Data Flow

```mermaid
flowchart TD

INPUT["Plaintextfloat(plaintext)"]
LOAD["load_public_key()PaillierPublicKey"]
ENC["pub.encrypt(num)EncryptedNumber"]
NORM["decrease_exponent_to(-32)"]
SER["serialise_encrypted(){'v': str, 'e': int}"]
OUTPUT["JSON Output"]

    INPUT --> ENC
    LOAD --> ENC
    ENC --> NORM
    NORM --> SER
    SER --> OUTPUT
```

**Sources:** [algorithms/paillier/command_line.py L108-L117](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L108-L117)

### decrypt: Decrypt Ciphertext

The `decrypt` command decrypts an encrypted number using a private key.

**Command Signature:**

```
pheutil decrypt [OPTIONS] PRIVATE CIPHERTEXT
```

**Parameters:**

* `PRIVATE`: Private key JWK file
* `CIPHERTEXT`: Encrypted number JSON file
* `--output`: Optional output file (default: stdout)

**Implementation:**

1. Load private key JWK and extract `p`, `q` using `phe.util.base64_to_int()`
2. Reconstruct `PaillierPublicKey` from embedded `'pub'` field
3. Create `PaillierPrivateKey(pub, p, q)`
4. Load encrypted number from JSON using `load_encrypted_number()`
5. Decrypt using `private_key.decrypt()`

**Sources:** [algorithms/paillier/command_line.py L134-L166](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L134-L166)

### Encrypted Number Loading

```mermaid
flowchart TD

JSONFILE["Ciphertext JSON{'v': str, 'e': int}"]
PARSE["json.load()"]
VALIDATE["Validate 'v' and 'e' fields"]
CONVERT["int(ciphertext_data['v'])"]
CREATE["EncryptedNumber(pub, ciphertext, exponent)"]

    JSONFILE --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> CONVERT
    CONVERT --> CREATE
```

**Sources:** [algorithms/paillier/command_line.py L267-L276](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L267-L276)

## Homomorphic Operations

The CLI provides three commands for performing homomorphic operations on encrypted data without decrypting it.

### addenc: Add Two Encrypted Numbers

The `addenc` command adds two encrypted numbers together homomorphically.

**Command Signature:**

```
pheutil addenc [OPTIONS] PUBLIC ENCRYPTED_A ENCRYPTED_B
```

**Parameters:**

* `PUBLIC`: Public key JWK file
* `ENCRYPTED_A`: First encrypted number JSON
* `ENCRYPTED_B`: Second encrypted number JSON
* `--output`: Optional output file (default: stdout)

**Implementation:**

1. Load public key from JWK
2. Load both encrypted numbers using `load_encrypted_number()`
3. Perform addition: `enc_result = enc_a + enc_b`
4. Serialize result with `serialise_encrypted()`

The addition operation is implemented by the `EncryptedNumber.__add__()` method in [algorithms/paillier/paillier.py L490-L503](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L490-L503)

 which handles exponent matching and ciphertext multiplication modulo n².

**Sources:** [algorithms/paillier/command_line.py L168-L193](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L168-L193)

### add: Add Plaintext to Encrypted Number

The `add` command adds an unencrypted number to an encrypted number.

**Command Signature:**

```
pheutil add [OPTIONS] PUBLIC ENCRYPTED PLAINTEXT
```

**Parameters:**

* `PUBLIC`: Public key JWK file
* `ENCRYPTED`: Encrypted number JSON
* `PLAINTEXT`: Unencrypted number to add (float)
* `--output`: Optional output file (default: stdout)

**Implementation:**
The plaintext is automatically encoded and encrypted internally, then added to the encrypted number. This operation uses the `EncryptedNumber._add_scalar()` method from [algorithms/paillier/paillier.py L626-L643](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L626-L643)

**Sources:** [algorithms/paillier/command_line.py L195-L223](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L195-L223)

### multiply: Multiply Encrypted by Plaintext

The `multiply` command multiplies an encrypted number by a plaintext scalar.

**Command Signature:**

```
pheutil multiply [OPTIONS] PUBLIC ENCRYPTED PLAINTEXT
```

**Parameters:**

* `PUBLIC`: Public key JWK file
* `ENCRYPTED`: Encrypted number JSON
* `PLAINTEXT`: Unencrypted scalar multiplier (float)
* `--output`: Optional output file (default: stdout)

**Implementation:**
The plaintext scalar is encoded and used to multiply the encrypted value. This operation uses the `EncryptedNumber.__mul__()` method from [algorithms/paillier/paillier.py L505-L517](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L505-L517)

 which performs modular exponentiation of the ciphertext.

**Note:** Multiplying two encrypted numbers is not supported (raises `NotImplementedError`).

**Sources:** [algorithms/paillier/command_line.py L225-L254](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L225-L254)

### Homomorphic Operation Workflow

```mermaid
flowchart TD

M_ENC["Load encrypted"]
M_OP["encrypted * plaintextmul()"]
M_PLAIN["float(plaintext)"]
M_OUT["E(a * b)"]
A_ENC["Load encrypted"]
A_OP["encrypted + plaintext_add_scalar()"]
A_PLAIN["float(plaintext)"]
A_OUT["E(a + b)"]
AE_A["Load enc_a"]
AE_OP["enc_a + enc_b_add_encrypted()"]
AE_B["Load enc_b"]
AE_OUT["E(a + b)"]
subgraph multiply_Ea__b ["multiply: E(a) * b"]
end

subgraph add_Ea__b ["add: E(a) + b"]
end

subgraph addenc_Ea__Eb ["addenc: E(a) + E(b)"]
    M_ENC
    M_OP
    M_PLAIN
    M_OUT
    A_ENC
    A_OP
    A_PLAIN
    A_OUT
    AE_A
    AE_OP
    AE_B
    AE_OUT
end
```

**Sources:** [algorithms/paillier/command_line.py L168-L254](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L168-L254)

## Serialization Details

### Exponent Normalization

The `serialise_encrypted()` function normalizes the exponent to `-32` to ensure consistent precision across all encrypted values. This prevents information leakage about the precision of the original plaintext.

**Process:**

1. Check if `enc.exponent > -32`
2. If true, call `enc.decrease_exponent_to(-32)`
3. Verify normalization: `assert enc.exponent == -32`
4. If exponent is already less than `-32`, log a warning

This normalization uses the `decrease_exponent_to()` method from `EncryptedNumber` [algorithms/paillier/paillier.py L570-L601](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L570-L601)

 which multiplies the encoded value by appropriate powers of `BASE` (16) while keeping the decoded value unchanged.

**Sources:** [algorithms/paillier/command_line.py L120-L131](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L120-L131)

### Complete Serialization Format

```mermaid
flowchart TD

ENC["EncryptedNumberciphertext + exponent"]
NORM["Normalize to -32"]
EXTRACT["Extract ciphertext()"]
JSON["JSON Object{'v': str(ct), 'e': -32}"]

    ENC --> NORM
    NORM --> EXTRACT
    EXTRACT --> JSON
```

The `v` field stores the ciphertext as a string (not an integer) because Paillier ciphertexts can be very large (thousands of bits). The `e` field stores the exponent as an integer, which is never encrypted.

**Sources:** [algorithms/paillier/command_line.py L127-L131](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L127-L131)

## Logging and Output

The CLI uses a `log()` function for diagnostic messages that are written to stderr with red coloring (via `click.style`). This separates diagnostic output from the actual command results, which go to stdout or specified output files.

**Logging Function:**

```
def log(m, color='red'):
    click.echo(click.style(m, fg=color), err=True)
```

All commands use this function to report progress:

* "Generating a paillier keypair..."
* "Loading public key"
* "Encrypting: +42.000000..."
* "Decrypting ciphertext"
* etc.

**Sources:** [algorithms/paillier/command_line.py L12-L13](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L12-L13)

## Entry Point

The CLI is invoked using the `cli()` function decorated with `@click.group("pheutil")`. When run as a script, the entry point is:

```
if __name__ == "__main__":
    cli()
```

The CLI supports a `--verbose/-v` flag and includes version information (`1.0-alpha`).

**Sources:** [algorithms/paillier/command_line.py L16-L23](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L16-L23)

 [algorithms/paillier/command_line.py L279-L280](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L279-L280)

## Dependencies

The command-line interface imports and uses:

* `click`: CLI framework for command definition and argument parsing
* `json`: JSON serialization for keys and encrypted values
* `datetime`: Timestamp generation for key identifiers
* `phe`: The main Paillier library module * `phe.generate_paillier_keypair()` * `phe.PaillierPublicKey` * `phe.PaillierPrivateKey` * `phe.EncryptedNumber` * `phe.util.int_to_base64()` * `phe.util.base64_to_int()`

**Sources:** [algorithms/paillier/command_line.py L1-L8](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L1-L8)