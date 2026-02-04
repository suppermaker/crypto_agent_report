# pheutil CLI

> **Relevant source files**
> * [algorithms/paillier/command_line.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py)

## Purpose and Scope

The `pheutil` CLI is a command-line interface for performing Paillier homomorphic encryption operations. It provides standalone tools for key generation, encryption, decryption, and homomorphic arithmetic operations on encrypted data. This CLI is part of the standalone Paillier package located at [algorithms/paillier/](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/)

 which operates independently from the main LightPHE framework.

For information about the LightPHE framework's Paillier implementation, see [Paillier](/pfsongzw/1213/4.4-paillier). For details on JWK key format and key management concepts, see [Key Management](/pfsongzw/1213/6.2-key-management). For information about the JSON data formats used for encrypted numbers, see [Data Formats](/pfsongzw/1213/6.3-data-formats).

**Sources:** [algorithms/paillier/command_line.py L1-L280](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L1-L280)

---

## CLI Architecture

The `pheutil` CLI is implemented using the Click framework and provides seven commands for interacting with Paillier encryption operations. All commands operate on files for input/output, supporting both file paths and stdin/stdout via the `"-"` argument.

### Command Structure

```mermaid
flowchart TD

subgraph Homomorphic_Operations ["Homomorphic Operations"]
end

subgraph Basic_Operations ["Basic Operations"]
end

subgraph Key_Management ["Key Management"]
end

CLI["pheutil CLI@click.group"]
GENPKEY["genpkeyGenerate keypair"]
EXTRACT["extractExtract public key"]
ENCRYPT["encryptEncrypt plaintext"]
DECRYPT["decryptDecrypt ciphertext"]
ADDENC["addencAdd two encrypted"]
ADD["addAdd plaintext to encrypted"]
MULTIPLY["multiplyMultiply by plaintext"]
OUTPUT1["File Output"]
OUTPUT2["File Output"]
OUTPUT3["File Output"]
OUTPUT4["stdout"]
OUTPUT5["File Output"]
OUTPUT6["File Output"]
OUTPUT7["File Output"]

    CLI --> GENPKEY
    CLI --> EXTRACT
    CLI --> ENCRYPT
    CLI --> DECRYPT
    CLI --> ADDENC
    CLI --> ADD
    CLI --> MULTIPLY
    GENPKEY --> OUTPUT1
    EXTRACT --> OUTPUT2
    ENCRYPT --> OUTPUT3
    DECRYPT --> OUTPUT4
    ADDENC --> OUTPUT5
    ADD --> OUTPUT6
    MULTIPLY --> OUTPUT7
```

**Sources:** [algorithms/paillier/command_line.py L16-L280](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L16-L280)

---

## Entry Point and Logging

The CLI is defined as a Click command group at [algorithms/paillier/command_line.py L16-L22](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L16-L22)

 with version `1.0-alpha` and an optional verbose flag. All commands use a custom `log()` function for stderr output.

### CLI Entry Point Structure

| Component | Implementation | Line Reference |
| --- | --- | --- |
| Command group decorator | `@click.group("pheutil")` | [command_line.py <br> 16](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L16-L16) |
| Version option | `@click.version_option('1.0-alpha')` | [command_line.py <br> 17](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L17-L17) |
| Verbose flag | `--verbose, -v` | [command_line.py L18-L19](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L18-L19) |
| Logging function | `log(m, color='red')` | [command_line.py L12-L13](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L12-L13) |

The `log()` function at [algorithms/paillier/command_line.py L12-L13](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L12-L13)

 writes colored messages to stderr using `click.echo()`, allowing status messages to be separated from actual command output that goes to stdout.

**Sources:** [algorithms/paillier/command_line.py L12-L22](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L12-L22)

---

## Key Management Commands

### genpkey: Generate Keypair

The `generate_keypair` command at [algorithms/paillier/command_line.py L24-L66](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L24-L66)

 generates a new Paillier private key and outputs it in JWK format.

**Command signature:**

```
pheutil genpkey OUTPUT [--keysize BITS] [--id TEXT]
```

**Parameters:**

* `OUTPUT`: File path for private key (use `"-"` for stdout)
* `--keysize`: Key size in bits (default: 2048)
* `--id`: Optional identifying comment (default includes timestamp)

**Implementation Flow:**

```mermaid
sequenceDiagram
  participant User
  participant CLI__generate_keypair__ as "CLI["generate_keypair"]"
  participant PHE__phe_generate_paillier_keypair__ as "PHE["phe.generate_paillier_keypair"]"
  participant File__Output_File__ as "File["Output File"]"
  participant CLI
  participant PHE
  participant File

  User->CLI: #quot;pheutil genpkey privkey.json --keysize 2048#quot;
  CLI->PHE: #quot;generate_paillier_keypair(n_length=2048)#quot;
  PHE-->CLI: #quot;pub, priv objects#quot;
  Note over CLI: #quot;Build JWK structures#quot;
  CLI->File: #quot;Create jwk_public dict#quot;
  Note over CLI: #quot;kty: DAJ, alg: PAI-GN1
  File-->User: #quot;Create jwk_private dict#quot;
  Note over CLI: #quot;p, q: base64-encoded primes
```

**JWK Structure Generated:**

The private key JWK at [algorithms/paillier/command_line.py L54-L61](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L54-L61)

 contains:

```
{
  "kty": "DAJ",
  "key_ops": ["decrypt"],
  "p": "<base64-encoded-prime>",
  "q": "<base64-encoded-prime>",
  "pub": {
    "kty": "DAJ",
    "alg": "PAI-GN1",
    "key_ops": ["encrypt"],
    "n": "<base64-encoded-modulus>",
    "kid": "Paillier public key generated by pheutil on <timestamp>"
  },
  "kid": "Paillier private key generated by pheutil on <timestamp>"
}
```

**Sources:** [algorithms/paillier/command_line.py L24-L66](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L24-L66)

---

### extract: Extract Public Key

The `extract` command at [algorithms/paillier/command_line.py L69-L87](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L69-L87)

 extracts the public key portion from a private key file.

**Command signature:**

```
pheutil extract INPUT OUTPUT
```

**Parameters:**

* `INPUT`: Path to private key file
* `OUTPUT`: Path for extracted public key (use `"-"` for stdout)

**Implementation:** The command loads the private key JSON, validates it has a `'pub'` field and correct `'kty'` value (`'DAJ'`), then writes only the public portion to the output file at [algorithms/paillier/command_line.py L81-L86](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L81-L86)

**Sources:** [algorithms/paillier/command_line.py L69-L87](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L69-L87)

---

## Encryption Operations Commands

### encrypt: Encrypt Plaintext

The `encrypt` command at [algorithms/paillier/command_line.py L91-L117](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L91-L117)

 encrypts a floating-point number using a public key.

**Command signature:**

```
pheutil encrypt PUBLIC PLAINTEXT [--output FILE]
```

**Parameters:**

* `PUBLIC`: Path to public key file
* `PLAINTEXT`: Number to encrypt (interpreted as float)
* `--output`: Optional output file (defaults to stdout)

**Implementation Details:**

```mermaid
flowchart TD

INPUT["PLAINTEXT string"]
PARSE["float(plaintext)"]
LOAD["load_public_key()"]
PUB["phe.PaillierPublicKey"]
ENC["pub.encrypt(num)"]
ENCNUM["phe.EncryptedNumber"]
SER["serialise_encrypted()"]
OUTPUT["JSON output"]

    INPUT --> PARSE
    PARSE --> ENC
    LOAD --> PUB
    PUB --> ENC
    ENC --> ENCNUM
    ENCNUM --> SER
    SER --> OUTPUT
```

The `serialise_encrypted()` function at [algorithms/paillier/command_line.py L120-L131](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L120-L131)

 normalizes the exponent to `-32` and outputs JSON with structure:

```
{
  "v": "<ciphertext-value-as-string>",
  "e": -32
}
```

**Sources:** [algorithms/paillier/command_line.py L91-L131](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L91-L131)

---

### decrypt: Decrypt Ciphertext

The `decrypt` command at [algorithms/paillier/command_line.py L134-L165](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L134-L165)

 decrypts a ciphertext using a private key.

**Command signature:**

```
pheutil decrypt PRIVATE CIPHERTEXT [--output FILE]
```

**Parameters:**

* `PRIVATE`: Path to private key file
* `CIPHERTEXT`: Path to encrypted number JSON file
* `--output`: Optional output file (defaults to stdout)

**Implementation Flow:**

The command performs the following steps:

1. Load private key JSON and extract `'p'` and `'q'` primes at [command_line.py L157-L158](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L157-L158)
2. Load public key from embedded `'pub'` field at [command_line.py

147](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L147-L147)
3. Construct `phe.PaillierPrivateKey` object at [command_line.py

160](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L160-L160)
4. Load encrypted number using `load_encrypted_number()` at [command_line.py

163](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L163-L163)
5. Decrypt and print plaintext result at [command_line.py L164-L165](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L164-L165)

**Sources:** [algorithms/paillier/command_line.py L134-L165](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L134-L165)

---

## Homomorphic Operations Commands

### addenc: Add Two Encrypted Numbers

The `addenc` command at [algorithms/paillier/command_line.py L168-L192](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L168-L192)

 performs homomorphic addition of two encrypted numbers.

**Command signature:**

```
pheutil addenc PUBLIC ENCRYPTED_A ENCRYPTED_B [--output FILE]
```

**Operation:** Loads two encrypted numbers and performs `enc_a + enc_b` at [command_line.py

190](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L190-L190)

 exploiting Paillier's additive homomorphic property. The result is serialized back to JSON format.

**Sources:** [algorithms/paillier/command_line.py L168-L192](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L168-L192)

---

### add: Add Plaintext to Encrypted

The `add` command at [algorithms/paillier/command_line.py L195-L222](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L195-L222)

 adds an unencrypted number to an encrypted number.

**Command signature:**

```
pheutil add PUBLIC ENCRYPTED PLAINTEXT [--output FILE]
```

**Operation:** Loads one encrypted number and one plaintext float, then performs `enc + num` at [command_line.py

220](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L220-L220)

 This operation does not require decryption, as Paillier supports adding plaintext to ciphertext.

**Sources:** [algorithms/paillier/command_line.py L195-L222](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L195-L222)

---

### multiply: Multiply Encrypted by Plaintext

The `multiply` command at [algorithms/paillier/command_line.py L225-L253](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L225-L253)

 multiplies an encrypted number by a plaintext scalar.

**Command signature:**

```
pheutil multiply PUBLIC ENCRYPTED PLAINTEXT [--output FILE]
```

**Operation:** Loads one encrypted number and one plaintext float, then performs `enc * num` at [command_line.py

250](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L250-L250)

 This exploits Paillier's property that allows scalar multiplication of ciphertexts.

**Sources:** [algorithms/paillier/command_line.py L225-L253](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L225-L253)

---

## Helper Functions and Data Loading

### load_public_key

The `load_public_key()` function at [algorithms/paillier/command_line.py L256-L264](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L256-L264)

 validates and loads a public key from JWK format.

**Validation checks:**

* `'alg'` field must equal `'PAI-GN1'`
* `'kty'` field must equal `'DAJ'`
* Modulus `'n'` must be present

The function converts the base64-encoded modulus using `phe.util.base64_to_int()` at [command_line.py

262](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L262-L262)

 and constructs a `phe.PaillierPublicKey` object.

**Sources:** [algorithms/paillier/command_line.py L256-L264](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L256-L264)

---

### load_encrypted_number

The `load_encrypted_number()` function at [algorithms/paillier/command_line.py L267-L276](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L267-L276)

 loads an encrypted number from JSON format.

**Expected JSON structure:**

```
{
  "v": "<ciphertext-integer-as-string>",
  "e": <exponent-as-integer>
}
```

The function constructs a `phe.EncryptedNumber` object at [command_line.py L272-L275](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L272-L275)

 with the provided ciphertext value (converted to int) and exponent.

**Sources:** [algorithms/paillier/command_line.py L267-L276](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L267-L276)

---

## Command Flow Summary

```mermaid
flowchart TD

subgraph Homomorphic_Operation_Flow ["Homomorphic Operation Flow"]
end

subgraph Decryption_Flow ["Decryption Flow"]
end

subgraph Encryption_Flow ["Encryption Flow"]
end

subgraph Key_Generation_Flow ["Key Generation Flow"]
end

D1["pheutil addenc/add/multiply"]
D2["load_public_key"]
D3["load_encrypted_number"]
D4["Python operators:+, *, etc."]
D5["serialise_encrypted"]
D6["Output JSON"]
C1["pheutil decrypt"]
C2["load_public_key"]
C3["Construct PaillierPrivateKey"]
C4["load_encrypted_number"]
C5["private_key.decrypt"]
C6["Output plaintext"]
B1["pheutil encrypt"]
B2["load_public_key"]
B3["pub.encrypt(float)"]
B4["serialise_encrypted"]
B5["Output JSON"]
A1["pheutil genpkey"]
A2["phe.generate_paillier_keypair"]
A3["Build JWK structure"]
A4["json.dump to file"]

    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> D5
    D5 --> D6
    C1 --> C2
    C1 --> C3
    C2 --> C4
    C3 --> C5
    C4 --> C5
    C5 --> C6
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> B5
    A1 --> A2
    A2 --> A3
    A3 --> A4
```

**Sources:** [algorithms/paillier/command_line.py L1-L280](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L1-L280)

---

## Relationship to python-paillier Library

The `pheutil` CLI is a wrapper around the `python-paillier` library (imported as `phe`). All cryptographic operations delegate to this library:

| CLI Function | Library Component | Line Reference |
| --- | --- | --- |
| Key generation | `phe.generate_paillier_keypair()` | [command_line.py <br> 41](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L41-L41) |
| Public key | `phe.PaillierPublicKey` | [command_line.py <br> 263](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L263-L263) |
| Private key | `phe.PaillierPrivateKey` | [command_line.py <br> 160](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L160-L160) |
| Encrypted number | `phe.EncryptedNumber` | [command_line.py <br> 272](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L272-L272) |
| Base64 encoding | `phe.util.int_to_base64()` | [command_line.py L50-L58](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L50-L58) |
| Base64 decoding | `phe.util.base64_to_int()` | [command_line.py L157-L262](https://github.com/pfsongzw/1213/blob/c60864e0/command_line.py#L157-L262) |

The CLI's role is to provide file I/O, JSON serialization, and a command-line interface over the library's programmatic API.

**Sources:** [algorithms/paillier/command_line.py L7-L272](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L7-L272)

---

## Usage Examples

### Complete Workflow Example

```
# 1. Generate a keypair
pheutil genpkey privkey.json --keysize 2048

# 2. Extract public key
pheutil extract privkey.json pubkey.json

# 3. Encrypt two numbers
pheutil encrypt pubkey.json 42.5 --output enc_a.json
pheutil encrypt pubkey.json 10.0 --output enc_b.json

# 4. Add encrypted numbers (homomorphic)
pheutil addenc pubkey.json enc_a.json enc_b.json --output enc_sum.json

# 5. Multiply by plaintext scalar
pheutil multiply pubkey.json enc_sum.json 2.0 --output enc_result.json

# 6. Decrypt final result
pheutil decrypt privkey.json enc_result.json
# Output: 105.0  (i.e., (42.5 + 10.0) * 2.0)
```

### Stdin/Stdout Usage

All commands support `"-"` for stdin/stdout:

```
# Generate key to stdout, pipe to extract
pheutil genpkey - | pheutil extract - pubkey.json

# Encrypt and immediately decrypt
pheutil encrypt pubkey.json 123.456 | pheutil decrypt privkey.json -
```

**Sources:** [algorithms/paillier/command_line.py L25-L229](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/paillier/command_line.py#L25-L229)