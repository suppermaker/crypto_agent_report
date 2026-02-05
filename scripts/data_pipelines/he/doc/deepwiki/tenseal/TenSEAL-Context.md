# TenSEAL Context

> **Relevant source files**
> * [Tutorial 0 - Getting Started.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb)
> * [Tutorial 3 - Benchmarks.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb)

## Purpose and Scope

The `TenSEALContext` is the central configuration object in TenSEAL that manages all cryptographic parameters, encryption keys, and operational settings required for homomorphic encryption operations. This page documents the context's lifecycle, key management, state transitions, serialization capabilities, and automatic optimization features.

For detailed information about the homomorphic encryption schemes themselves (BFV and CKKS), see [Encryption Schemes](/pfsongzw/TenSEAL/3.3-encryption-schemes). For parameter selection and performance tuning, see [Understanding HE Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters) and [Security vs Performance Tradeoffs](/pfsongzw/TenSEAL/5.3-security-vs-performance-tradeoffs).

**Sources:** [Tutorial 0 - Getting Started.ipynb

57-60](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L57-L60)

---

## Context Architecture Overview

```mermaid
flowchart TD

subgraph Encrypted_Objects ["Encrypted Objects"]
end

subgraph TenSEALContext ["TenSEALContext"]
end

subgraph User_Layer ["User Layer"]
end

subgraph Serialization ["Serialization"]
end

subgraph State__Features ["State & Features"]
end

subgraph Key_Management ["Key Management"]
end

subgraph Parameters ["Parameters"]
end

USER["User Code"]
CTX["ts.context()"]
SCHEME["scheme: SCHEME_TYPEBFV | CKKS"]
POLY["poly_modulus_degree2048 | 4096 | 8192 | ..."]
COEFF["coeff_mod_bit_sizesList of bit sizes"]
PLAIN["plain_modulus(BFV only)"]
SCALE["global_scale(CKKS only)"]
SECRET["secret_key()"]
PUBLIC["public_key (implicit)"]
GALOIS["generate_galois_keys()"]
RELIN["generate_relin_keys()"]
STATE["is_private()is_public()"]
AUTO["auto_relinauto_rescaleauto_mod_switch"]
VEC["BFVVectorCKKSVectorCKKSTensor"]

    USER --> CTX
    CTX --> SCHEME
    CTX --> POLY
    CTX --> COEFF
    CTX --> PLAIN
    CTX --> SCALE
    CTX --> SECRET
    CTX --> PUBLIC
    CTX --> GALOIS
    CTX --> RELIN
    CTX --> STATE
    CTX --> AUTO
    CTX --> SER
    CTX --> VEC
```

The `TenSEALContext` serves as the single point of configuration for all homomorphic encryption operations. Every encrypted vector or tensor requires an associated context that defines its encryption parameters and available keys.

**Sources:** [Tutorial 0 - Getting Started.ipynb

57-92](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L57-L92)

 [Tutorial 3 - Benchmarks.ipynb

130-138](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L130-L138)

---

## Context Creation

### Basic Context Creation

```mermaid
flowchart TD

subgraph CKKS_Context_Creation ["CKKS Context Creation"]
end

subgraph BFV_Context_Creation ["BFV Context Creation"]
end

CKKS_PARAMS["ts.context(scheme=ts.SCHEME_TYPE.CKKS,poly_modulus_degree=8192,coeff_mod_bit_sizes=[40,20,40])"]
CKKS_CTX["CKKS ContextApproximate arithmetic"]
BFV_PARAMS["ts.context(scheme=ts.SCHEME_TYPE.BFV,poly_modulus_degree=4096,plain_modulus=1032193,coeff_mod_bit_sizes=[...])"]
BFV_CTX["BFV ContextInteger arithmetic"]
```

### Context Creation Parameters

| Parameter | Type | Required | Description | Applies To |
| --- | --- | --- | --- | --- |
| `scheme` | `ts.SCHEME_TYPE` | Yes | `BFV` or `CKKS` | Both |
| `poly_modulus_degree` | `int` | Yes | Power of 2: 2048, 4096, 8192, 16384, 32768 | Both |
| `coeff_mod_bit_sizes` | `List[int]` | Yes | Bit sizes for coefficient modulus primes | Both |
| `plain_modulus` | `int` | BFV only | Modulus for plaintext space | BFV |
| `encryption_type` | `ts.ENCRYPTION_TYPE` | No | `SYMMETRIC` or `ASYMMETRIC` (default) | Both |

### Example Context Creation

```
# BFV context for integer operations
context = ts.context(
    ts.SCHEME_TYPE.BFV, 
    poly_modulus_degree=4096, 
    plain_modulus=1032193
)

# CKKS context for approximate arithmetic
context = ts.context(
    scheme=ts.SCHEME_TYPE.CKKS,
    poly_modulus_degree=8192,
    coeff_mod_bit_sizes=[40, 21, 21, 21, 21, 21, 21, 40]
)
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

78-83](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L78-L83)

 [Tutorial 3 - Benchmarks.ipynb

468-473](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L468-L473)

---

## Key Management System

```mermaid
flowchart TD

subgraph Key_Access ["Key Access"]
end

subgraph Keys_Managed ["Keys Managed"]
end

subgraph Key_Generation_Methods ["Key Generation Methods"]
end

CTX["TenSEALContext"]
CREATE["Context Creation"]
GEN_GAL["generate_galois_keys()"]
GEN_RELIN["generate_relin_keys()"]
SK["Secret KeyGenerated automaticallyRequired for decryption"]
PK["Public KeyGenerated automaticallyRequired for encryption"]
GK["Galois KeysOptionalRequired for rotations"]
RK["Relinearization KeysOptionalRequired for multiplication"]
GET_SK["secret_key()"]
DROP_SK["make_context_public()"]

    CTX --> CREATE
    CREATE --> SK
    CREATE --> PK
```

### Key Generation

Upon context creation, the secret key and public key are automatically generated. Additional keys must be explicitly generated:

```
context = ts.context(ts.SCHEME_TYPE.CKKS, poly_modulus_degree=8192, 
                     coeff_mod_bit_sizes=[40, 20, 40])

# Generate Galois keys for rotation operations
context.generate_galois_keys()

# Generate relinearization keys for multiplication
context.generate_relin_keys()
```

### Key Storage and Retrieval

```
# Retrieve secret key before making context public
sk = context.secret_key()

# Check if context has secret key
if context.is_private():
    print("Secret key is present")
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

111-123](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L111-L123)

 [Tutorial 3 - Benchmarks.ipynb

474-476](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L474-L476)

 [Tutorial 3 - Benchmarks.ipynb

518-520](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L518-L520)

---

## State Transitions: Private vs Public Context

```
#mermaid-bx9rp7xbxuq{font-family:ui-sans-serif,-apple-system,system-ui,Segoe UI,Helvetica;font-size:16px;fill:#333;}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#mermaid-bx9rp7xbxuq .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#mermaid-bx9rp7xbxuq .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#mermaid-bx9rp7xbxuq .error-icon{fill:#dddddd;}#mermaid-bx9rp7xbxuq .error-text{fill:#222222;stroke:#222222;}#mermaid-bx9rp7xbxuq .edge-thickness-normal{stroke-width:1px;}#mermaid-bx9rp7xbxuq .edge-thickness-thick{stroke-width:3.5px;}#mermaid-bx9rp7xbxuq .edge-pattern-solid{stroke-dasharray:0;}#mermaid-bx9rp7xbxuq .edge-thickness-invisible{stroke-width:0;fill:none;}#mermaid-bx9rp7xbxuq .edge-pattern-dashed{stroke-dasharray:3;}#mermaid-bx9rp7xbxuq .edge-pattern-dotted{stroke-dasharray:2;}#mermaid-bx9rp7xbxuq .marker{fill:#999;stroke:#999;}#mermaid-bx9rp7xbxuq .marker.cross{stroke:#999;}#mermaid-bx9rp7xbxuq svg{font-family:ui-sans-serif,-apple-system,system-ui,Segoe UI,Helvetica;font-size:16px;}#mermaid-bx9rp7xbxuq p{margin:0;}#mermaid-bx9rp7xbxuq defs #statediagram-barbEnd{fill:#999;stroke:#999;}#mermaid-bx9rp7xbxuq g.stateGroup text{fill:#dddddd;stroke:none;font-size:10px;}#mermaid-bx9rp7xbxuq g.stateGroup text{fill:#333;stroke:none;font-size:10px;}#mermaid-bx9rp7xbxuq g.stateGroup .state-title{font-weight:bolder;fill:#333;}#mermaid-bx9rp7xbxuq g.stateGroup rect{fill:#ffffff;stroke:#dddddd;}#mermaid-bx9rp7xbxuq g.stateGroup line{stroke:#999;stroke-width:1;}#mermaid-bx9rp7xbxuq .transition{stroke:#999;stroke-width:1;fill:none;}#mermaid-bx9rp7xbxuq .stateGroup .composit{fill:#f4f4f4;border-bottom:1px;}#mermaid-bx9rp7xbxuq .stateGroup .alt-composit{fill:#e0e0e0;border-bottom:1px;}#mermaid-bx9rp7xbxuq .state-note{stroke:#e6d280;fill:#fff5ad;}#mermaid-bx9rp7xbxuq .state-note text{fill:#333;stroke:none;font-size:10px;}#mermaid-bx9rp7xbxuq .stateLabel .box{stroke:none;stroke-width:0;fill:#ffffff;opacity:0.5;}#mermaid-bx9rp7xbxuq .edgeLabel .label rect{fill:#ffffff;opacity:0.5;}#mermaid-bx9rp7xbxuq .edgeLabel{background-color:#ffffff;text-align:center;}#mermaid-bx9rp7xbxuq .edgeLabel p{background-color:#ffffff;}#mermaid-bx9rp7xbxuq .edgeLabel rect{opacity:0.5;background-color:#ffffff;fill:#ffffff;}#mermaid-bx9rp7xbxuq .edgeLabel .label text{fill:#333;}#mermaid-bx9rp7xbxuq .label div .edgeLabel{color:#333;}#mermaid-bx9rp7xbxuq .stateLabel text{fill:#333;font-size:10px;font-weight:bold;}#mermaid-bx9rp7xbxuq .node circle.state-start{fill:#999;stroke:#999;}#mermaid-bx9rp7xbxuq .node .fork-join{fill:#999;stroke:#999;}#mermaid-bx9rp7xbxuq .node circle.state-end{fill:#dddddd;stroke:#f4f4f4;stroke-width:1.5;}#mermaid-bx9rp7xbxuq .end-state-inner{fill:#f4f4f4;stroke-width:1.5;}#mermaid-bx9rp7xbxuq .node rect{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-bx9rp7xbxuq .node polygon{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-bx9rp7xbxuq #statediagram-barbEnd{fill:#999;}#mermaid-bx9rp7xbxuq .statediagram-cluster rect{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-bx9rp7xbxuq .cluster-label,#mermaid-bx9rp7xbxuq .nodeLabel{color:#333;}#mermaid-bx9rp7xbxuq .statediagram-cluster rect.outer{rx:5px;ry:5px;}#mermaid-bx9rp7xbxuq .statediagram-state .divider{stroke:#dddddd;}#mermaid-bx9rp7xbxuq .statediagram-state .title-state{rx:5px;ry:5px;}#mermaid-bx9rp7xbxuq .statediagram-cluster.statediagram-cluster .inner{fill:#f4f4f4;}#mermaid-bx9rp7xbxuq .statediagram-cluster.statediagram-cluster-alt .inner{fill:#f8f8f8;}#mermaid-bx9rp7xbxuq .statediagram-cluster .inner{rx:0;ry:0;}#mermaid-bx9rp7xbxuq .statediagram-state rect.basic{rx:5px;ry:5px;}#mermaid-bx9rp7xbxuq .statediagram-state rect.divider{stroke-dasharray:10,10;fill:#f8f8f8;}#mermaid-bx9rp7xbxuq .note-edge{stroke-dasharray:5;}#mermaid-bx9rp7xbxuq .statediagram-note rect{fill:#fff5ad;stroke:#e6d280;stroke-width:1px;rx:0;ry:0;}#mermaid-bx9rp7xbxuq .statediagram-note rect{fill:#fff5ad;stroke:#e6d280;stroke-width:1px;rx:0;ry:0;}#mermaid-bx9rp7xbxuq .statediagram-note text{fill:#333;}#mermaid-bx9rp7xbxuq .statediagram-note .nodeLabel{color:#333;}#mermaid-bx9rp7xbxuq .statediagram .edgeLabel{color:red;}#mermaid-bx9rp7xbxuq #dependencyStart,#mermaid-bx9rp7xbxuq #dependencyEnd{fill:#999;stroke:#999;stroke-width:1;}#mermaid-bx9rp7xbxuq .statediagramTitleText{text-anchor:middle;font-size:18px;fill:#333;}#mermaid-bx9rp7xbxuq :root{--mermaid-font-family:"trebuchet ms",verdana,arial,sans-serif;}ts.context()Encryption/DecryptionAll operations availablemake_context_public()Encryption onlyNo decryptionPrivatePublicHas secret_keyis_private() = Trueis_public() = FalseCan decryptNo secret_keyis_private() = Falseis_public() = TrueCannot decrypt
```

### State Transition Methods

| Method | Description | Effect |
| --- | --- | --- |
| `is_private()` | Check if context holds secret key | Returns `True` if secret key present |
| `is_public()` | Check if context is public | Returns `True` if secret key dropped |
| `secret_key()` | Retrieve secret key | Returns secret key object; raises error if public |
| `make_context_public()` | Drop secret key from context | Transitions context to public state |

### State Transition Example

```
# Create context (starts as private)
public_context = ts.context(ts.SCHEME_TYPE.BFV, 
                           poly_modulus_degree=4096, 
                           plain_modulus=1032193)

print(public_context.is_private())  # True
print(public_context.is_public())   # False

# Extract secret key before making public
sk = public_context.secret_key()

# Transition to public state
public_context.make_context_public()

print(public_context.is_private())  # False
print(public_context.is_public())   # True
```

### Use Cases for Public Context

The public context pattern is essential for client-server architectures where:

1. **Client** retains secret key and private context
2. **Server** receives public context without secret key
3. **Server** performs computations on encrypted data
4. **Client** decrypts results using retained secret key

**Sources:** [Tutorial 0 - Getting Started.ipynb

95-130](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L95-L130)

---

## Context Serialization

```mermaid
flowchart TD

subgraph Output_Sizes ["Output Sizes"]
end

subgraph Serialization_Options ["Serialization Options"]
end

subgraph Key_Selection_Flags ["Key Selection Flags"]
end

CTX["TenSEALContext"]
SER_METHOD["serialize()Method"]
FLAG_PUB["save_public_key: bool"]
FLAG_SEC["save_secret_key: bool"]
FLAG_GAL["save_galois_keys: bool"]
FLAG_REL["save_relin_keys: bool"]
MINIMAL["Minimal Context~78B - 112BNo keys"]
SECRET_ONLY["Secret Key Only~10KB - 265KBDepends on params"]
GALOIS["With Galois Keys~1MB - 87MBLarge overhead"]
RELIN["With Relin Keys~40KB - 3.6MBModerate overhead"]
ALL["All KeysComplete contextMaximum size"]
```

### Serialization Method Signature

```
context.serialize(
    save_public_key: bool = False,
    save_secret_key: bool = False,
    save_galois_keys: bool = False,
    save_relin_keys: bool = False
) -> bytes
```

### Context Serialization Size Examples

| Polynomial Modulus | Coefficient Modulus | Keys Included | Size |
| --- | --- | --- | --- |
| 8192 | [40, 21, 21, 21, 21, 21, 21, 40] | None | 112 B |
| 8192 | [40, 21, 21, 21, 21, 21, 21, 40] | Secret key | 263 KB |
| 8192 | [40, 21, 21, 21, 21, 21, 21, 40] | Galois keys | 86.87 MB |
| 8192 | [40, 21, 21, 21, 21, 21, 21, 40] | Relin keys | 3.63 MB |
| 8192 | [40, 21, 21, 21, 21, 21, 21, 40] | All keys | 263 KB + keys |
| 4096 | [40, 20, 40] | None | 91 B |
| 4096 | [40, 20, 40] | Secret key | 62.57 KB |
| 4096 | [40, 20, 40] | Galois keys | 5.48 MB |
| 4096 | [40, 20, 40] | Relin keys | 253 KB |

### Serialization Strategies

**Strategy 1: Minimal Context (Parameters Only)**

```
# Send only encryption parameters
serialized = context.serialize()
# Size: ~78-112 bytes
```

**Strategy 2: Public Context with Evaluation Keys**

```
# Server needs to perform rotations and multiplications
serialized = context.serialize(
    save_galois_keys=True,
    save_relin_keys=True
)
# Size: ~1MB - 90MB depending on parameters
```

**Strategy 3: Context with Secret Key**

```
# Transfer context including secret key (secure channel required)
serialized = context.serialize(save_secret_key=True)
# Size: ~10KB - 265KB depending on parameters
```

### Key Observations

1. **Symmetric vs Asymmetric**: Encryption type does not affect ciphertext size, only context size
2. **Galois Keys**: Largest contributor to context size; only include if rotations needed
3. **Relin Keys**: Moderate size increase; only include if multiplications needed on server
4. **Secret Key Regeneration**: If secret key is transmitted, Galois/Relin keys can be regenerated on receiving end

**Sources:** [Tutorial 3 - Benchmarks.ipynb

130-557](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L130-L557)

---

## Automatic Optimization Features

```mermaid
flowchart TD

subgraph Effects ["Effects"]
end

subgraph Automatic_Features ["Automatic Features"]
end

AUTO_RELIN["auto_relinAutomatic Relinearization"]
AUTO_RESCALE["auto_rescaleAutomatic Rescaling(CKKS only)"]
AUTO_MOD["auto_mod_switchAutomatic Modulus Switching"]
RELIN_EFF["After multiplication:Reduces ciphertext sizeMaintains noise budget"]
RESCALE_EFF["After multiplication:Scales down to matchMaintains precision"]
MOD_EFF["After add/multiply:Switches to smaller modulusReduces noise growth"]
```

### Feature Configuration

All automatic optimization features are **enabled by default**:

```
context = ts.context(ts.SCHEME_TYPE.CKKS, 
                     poly_modulus_degree=8192,
                     coeff_mod_bit_sizes=[40, 21, 21, 40])

# Check automatic feature status (all True by default)
print(context.auto_relin)      # True
print(context.auto_rescale)    # True
print(context.auto_mod_switch) # True
```

### Feature Details

| Feature | Description | When Applied | Scheme Support | Requirements |
| --- | --- | --- | --- | --- |
| `auto_relin` | Automatically relinearizes after multiplication | After each ciphertext-ciphertext multiplication | BFV, CKKS | Relinearization keys |
| `auto_rescale` | Automatically rescales to maintain scale consistency | After each multiplication | CKKS only | N/A |
| `auto_mod_switch` | Automatically switches to next modulus level | After operations | BFV, CKKS | Multiple modulus primes |

### Disabling Automatic Features

Advanced users may disable automatic features for manual control:

```
# Disable automatic relinearization
context.auto_relin = False

# Disable automatic rescaling (CKKS)
context.auto_rescale = False

# Disable automatic modulus switching
context.auto_mod_switch = False
```

When disabled, users must manually call corresponding operations on ciphertexts to maintain performance and correctness.

**Sources:** [Tutorial 0 - Getting Started.ipynb

332-363](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L332-L363)

---

## Global Scale Configuration

```mermaid
flowchart TD

subgraph Global_Scale_CKKS_Only ["Global Scale (CKKS Only)"]
end

CTX["TenSEALContext"]
GLOBAL["global_scale property"]
DEFAULT["No default valueRaises ValueError if accessed"]
SET["Set once:context.global_scale = 2**20"]
USAGE["Used as default scale for:- ts.ckks_vector()- CKKSTensor operations"]

    CTX --> GLOBAL
    GLOBAL --> DEFAULT
    GLOBAL --> SET
    SET --> USAGE
```

### Global Scale Purpose

The `global_scale` property provides a default scaling factor for CKKS encoding operations, eliminating the need to pass the scale parameter to every encryption call.

### Setting Global Scale

```
context = ts.context(
    scheme=ts.SCHEME_TYPE.CKKS,
    poly_modulus_degree=8192,
    coeff_mod_bit_sizes=[40, 21, 21, 21, 40]
)

# Attempting to access undefined global_scale raises ValueError
try:
    print(context.global_scale)
except ValueError:
    print("global_scale not defined yet")

# Define global scale (typically a power of 2)
context.global_scale = 2 ** 20  # 1048576.0

# Now it can be accessed
print(context.global_scale)  # 1048576.0
```

### Common Scale Values

| Scale Value | Binary | Typical Use Case |
| --- | --- | --- |
| 2^20 | 1,048,576 | Basic operations, moderate precision |
| 2^21 | 2,097,152 | Training scenarios |
| 2^26 | 67,108,864 | High precision CNN inference |
| 2^40 | ~1.1 trillion | Maximum precision scenarios |

### Usage with Encrypted Vectors

```
context.global_scale = 2 ** 21

# Scale automatically applied from context
vec = ts.ckks_vector(context, [1.5, 2.7, 3.9])
# Equivalent to: ts.ckks_vector(context, [1.5, 2.7, 3.9], scale=2**21)
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

364-391](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L364-L391)

---

## Encryption Type Configuration

### Symmetric vs Asymmetric Encryption

```mermaid
flowchart TD

subgraph Asymmetric_Characteristics ["Asymmetric Characteristics"]
end

subgraph Symmetric_Characteristics ["Symmetric Characteristics"]
end

subgraph Encryption_Types ["Encryption Types"]
end

SYM["ts.ENCRYPTION_TYPE.SYMMETRIC"]
ASYM["ts.ENCRYPTION_TYPE.ASYMMETRIC"]
SYM_SIZE["Smaller context size"]
SYM_ENC["Uses secret key for encryption"]
SYM_USE["Use when: Single party holds key"]
ASYM_SIZE["Larger context size"]
ASYM_ENC["Uses public key for encryptionSecret key for decryption"]
ASYM_USE["Use when: Client-server deployment"]

    SYM --> SYM
    ASYM --> ASYM
```

### Encryption Type Selection

```
# Symmetric encryption (default in some configurations)
context_sym = ts.context(
    scheme=ts.SCHEME_TYPE.CKKS,
    poly_modulus_degree=8192,
    coeff_mod_bit_sizes=[40, 20, 40],
    encryption_type=ts.ENCRYPTION_TYPE.SYMMETRIC
)

# Asymmetric encryption (typical for client-server)
context_asym = ts.context(
    scheme=ts.SCHEME_TYPE.CKKS,
    poly_modulus_degree=8192,
    coeff_mod_bit_sizes=[40, 20, 40],
    encryption_type=ts.ENCRYPTION_TYPE.ASYMMETRIC
)
```

### Impact on Serialization

| Configuration | Symmetric Size | Asymmetric Size |
| --- | --- | --- |
| poly=8192, coeff=[40,20,40], all keys | 124.71 KB | 376.41 KB |
| poly=8192, coeff=[40,20,40], secret only | 124.71 KB | 124.80 KB |
| poly=4096, coeff=[40,20,40], all keys | 62.57 KB | 188.88 KB |

**Key Insight**: Asymmetric encryption increases context size when public key is included, but does not affect ciphertext size.

**Sources:** [Tutorial 3 - Benchmarks.ipynb

451-494](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L451-L494)

---

## Context Lifecycle in Client-Server Architecture

```mermaid
sequenceDiagram
  participant Client
  participant Context_Client
  participant Network
  participant Context_Server
  participant Server

  Note over Client,Context_Client: Phase 1: Client Setup
  Client->Context_Client: ts.context(CKKS, params)
  Client->Context_Client: Generate keys
  Client->Context_Client: (secret, public, galois, relin)
  Client->Context_Client: context.global_scale = 2**26
  Note over Context_Client,Network: Phase 2: Context Transmission
  Context_Client->Network: sk = context.secret_key()
  Network->Context_Server: context.make_context_public()
  Server->Context_Server: serialize(save_galois_keys=True,
  Server->Context_Server: save_relin_keys=True)
  Server->Network: Deserialize public context
  Note over Context_Server,Server: Phase 3: Server Operations
  Network->Client: Validate galois_keys present
  Client->Context_Client: Validate relin_keys present
  Note over Client,Network: Phase 4: Result Decryption
```

### Context Sharing Pattern

**Client Side:**

```
# Create context with all keys
context = ts.context(ts.SCHEME_TYPE.CKKS, 
                     poly_modulus_degree=8192,
                     coeff_mod_bit_sizes=[31, 26, 26, 26, 26, 26, 26, 31])
context.generate_galois_keys()
context.generate_relin_keys()
context.global_scale = 2 ** 26

# Retain secret key before making public
secret_key = context.secret_key()

# Remove secret key from context
context.make_context_public()

# Serialize for transmission
context_bytes = context.serialize(
    save_galois_keys=True,
    save_relin_keys=True
)

# Send context_bytes to server
# Size: ~86.87 MB for this configuration
```

**Server Side:**

```
# Deserialize received context
context = ts.context_from(context_bytes)

# Verify context is public
assert context.is_public()
assert not context.is_private()

# Perform operations (encryption, homomorphic operations)
# Cannot decrypt results (no secret key)
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

111-123](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L111-L123)

 [Tutorial 3 - Benchmarks.ipynb

130-557](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L130-L557)

---

## Summary

The `TenSEALContext` is the foundational object that orchestrates all homomorphic encryption operations in TenSEAL. Key capabilities include:

1. **Unified Configuration**: Single object manages scheme selection, parameters, and keys
2. **Flexible Key Management**: Support for public/private contexts and selective key serialization
3. **State Transitions**: Seamless transition between private and public states for client-server deployment
4. **Automatic Optimizations**: Built-in relinearization, rescaling, and modulus switching
5. **Efficient Serialization**: Granular control over serialized components for optimal communication overhead

The context pattern enables secure client-server architectures where sensitive data never leaves the client in plaintext form, while allowing powerful server-side computations on encrypted data.

**Sources:** [Tutorial 0 - Getting Started.ipynb

57-391](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L57-L391)

 [Tutorial 3 - Benchmarks.ipynb

130-557](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L130-L557)