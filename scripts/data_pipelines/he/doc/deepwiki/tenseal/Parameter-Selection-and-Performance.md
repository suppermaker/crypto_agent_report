# Parameter Selection and Performance

> **Relevant source files**
> * [Tutorial 3 - Benchmarks.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb)

## Purpose and Scope

This page provides an overview of parameter selection and performance optimization in TenSEAL homomorphic encryption applications. It introduces the key dimensions that affect performance—context serialization size, ciphertext serialization size, computational depth, decryption precision, and security level—and outlines the systematic approach to benchmarking and parameter tuning.

For detailed explanations of individual parameters (`poly_modulus_degree`, `coeff_mod_bit_sizes`, `global_scale`), see [Understanding HE Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters). For specific benchmarking methodologies and serialization analysis, see [Benchmarking and Analysis](/pfsongzw/TenSEAL/5.2-benchmarking-and-analysis). For guidance on balancing competing requirements, see [Security vs Performance Tradeoffs](/pfsongzw/TenSEAL/5.3-security-vs-performance-tradeoffs).

---

## Overview

Parameter selection in TenSEAL directly determines the feasibility and performance characteristics of homomorphic encryption applications. Unlike typical cryptographic systems where parameter choices are fixed by standards, homomorphic encryption requires application-specific tuning based on the computational depth required, data precision needs, network constraints, and security requirements.

The primary parameters that must be configured when creating a `TenSEALContext` are:

| Parameter | Purpose | Impact |
| --- | --- | --- |
| `scheme` | Encryption scheme (BFV or CKKS) | Determines exact vs. approximate arithmetic |
| `poly_modulus_degree` | Polynomial ring dimension | Affects security, performance, and all size metrics |
| `coeff_mod_bit_sizes` | Coefficient modulus prime chain | Controls multiplicative depth and precision |
| `global_scale` (CKKS only) | Encoding scale factor | Determines fixed-point precision |
| `encryption_type` | Symmetric vs. asymmetric | Affects context size but not ciphertext size |

Sources: [Tutorial 3 - Benchmarks.ipynb

35-67](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L35-L67)

---

## Parameter Selection Workflow

The following diagram illustrates the systematic approach to parameter selection, showing the key functions and methods used in benchmarking:

```mermaid
flowchart TD

subgraph Analysis__Iteration ["Analysis & Iteration"]
end

subgraph Precision_Testing ["Precision Testing"]
end

subgraph Ciphertext_Benchmarking ["Ciphertext Benchmarking"]
end

subgraph Context_Creation__Serialization ["Context Creation & Serialization"]
end

subgraph Parameter_Definition ["Parameter Definition"]
end

DEFINE["Define Application Requirements- Multiplicative depth- Precision needs- Value ranges"]
PARAMS["Configure ts.context()poly_modulus_degreecoeff_mod_bit_sizesglobal_scale"]
CTX["ts.context(scheme, poly_modulus_degree,coeff_mod_bit_sizes, encryption_type)"]
GENKEYS["context.generate_galois_keys()context.generate_relin_keys()"]
CTXSER["context.serialize(save_public_key,save_secret_key, save_galois_keys,save_relin_keys)"]
CTXSIZE["Measure len(serialized_context)Use convert_size() helper"]
ENCRYPT["ts.ckks_vector(context, data, scale)or ts.bfv_vector(context, data)"]
CTSER["vector.serialize()"]
CTSIZE["Measure len(serialized_ciphertext)Calculate encryption overhead ratio"]
OPS["Perform operations:+ addition* multiplication"]
DECRYPT["vector.decrypt()"]
VALIDATE["pytest.approx(decrypted, abs=2**-prec)Find actual precision achieved"]
ANALYZE["Compare Results:- Context size vs. keys included- Ciphertext size vs. params- Precision vs. value range- Depth vs. coeff modulus"]
ADJUST["Adjust Parameters:Increase/decrease poly_modAdd/remove coeff primesChange scale value"]

    DEFINE --> PARAMS
    PARAMS --> CTX
    CTX --> GENKEYS
    GENKEYS --> CTXSER
    CTXSER --> CTXSIZE
    CTX --> ENCRYPT
    ENCRYPT --> CTSER
    CTSER --> CTSIZE
    ENCRYPT --> OPS
    OPS --> DECRYPT
    DECRYPT --> VALIDATE
    CTXSIZE --> ANALYZE
    CTSIZE --> ANALYZE
    VALIDATE --> ANALYZE
    ANALYZE --> ADJUST
    ADJUST --> PARAMS
```

Sources: [Tutorial 3 - Benchmarks.ipynb

448-541](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L448-L541)

 [Tutorial 3 - Benchmarks.ipynb

633-702](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L633-L702)

 [Tutorial 3 - Benchmarks.ipynb

992-1093](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L992-L1093)

---

## Key Benchmarking Areas

### Context Serialization

Context serialization size varies dramatically based on which keys are included. The tutorial demonstrates systematic benchmarking of different key combinations:

```mermaid
flowchart TD

subgraph Context_Components ["Context Components"]
end

BASE["Base Context~78-112 bytes"]
SKEY[""]
PKEY[""]
GKEYS[""]
RKEYS[""]
MINIMAL["context.serialize(all_flags=False)~78-112B"]
FULL_SYM["Symmetric Full Contextcontext.serialize(save_secret_key=True,save_galois_keys=True,save_relin_keys=True)"]
FULL_ASYM["Asymmetric Full Contextcontext.serialize(save_public_key=True,save_galois_keys=True,save_relin_keys=True)"]
SIZE_SYM["Size: 44KB to 263KB(without Galois keys)"]
SIZE_ASYM["Size: 65KB to 790KB(with all keys)"]

    BASE --> MINIMAL
    BASE --> SKEY
    BASE --> PKEY
```

**Key Observations:**

* Galois keys dominate context size (up to 87MB for `poly_modulus_degree=8192` with long coefficient modulus chains)
* Secret key regenerates relin/galois keys on receiving end, avoiding transmission overhead
* Context size grows linearly with `poly_modulus_degree` and coefficient modulus chain length

Sources: [Tutorial 3 - Benchmarks.ipynb

130-541](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L130-L541)

 [Tutorial 3 - Benchmarks.ipynb

548-556](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L548-L556)

### Ciphertext Serialization

The tutorial measures ciphertext overhead across different parameter configurations:

| Configuration | Ciphertext Size | Overhead Ratio | Use Case |
| --- | --- | --- | --- |
| `poly_mod=2048, coeff=[16,16], scale=2^14` | 8.86 KB | 1.01× | Minimal overhead, very limited depth |
| `poly_mod=4096, coeff=[17,17], scale=2^15` | 18.55 KB | 2.11× | Low-depth operations |
| `poly_mod=4096, coeff=[40,20,40], scale=2^40` | 78.97 KB | 8.97× | Medium depth, high precision |
| `poly_mod=8192, coeff=[40,21,21,21,21,21,21,40], scale=2^40` | 427.15 KB | 48.51× | Deep computation, high precision |

Sources: [Tutorial 3 - Benchmarks.ipynb

563-702](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L563-L702)

 [Tutorial 3 - Benchmarks.ipynb

709-715](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L709-L715)

### Precision Analysis

The tutorial systematically tests encryption and decryption precision across different value ranges and parameter configurations. The key findings are encoded in [Tutorial 3 - Benchmarks.ipynb

992-1093](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L992-L1093)

:

```mermaid
flowchart TD

subgraph Precision_Testing_Methodology ["Precision Testing Methodology"]
end

RANGE["Value Range Selection2^-1 to 2^02^0 to 2^12^5 to 2^62^21 to 2^22etc."]
ENCRYPT["ts.ckks_vector(context, data, scale)Attempt encryption"]
CHECK_ENC["EncryptionSuccessful?"]
OPS["Perform operations:encrypt: just decryptsum: add two vectorsmul: multiply vectors"]
DEC["vector.decrypt()"]
PREC_TEST["for dec_prec in reversed(range(prec)):    if pytest.approx(decrypted,        abs=2**-dec_prec) == expected:        record actual precision"]
FAIL["Record: encryption failed"]
RECORD["Record: decryption prec 2^-X"]

    RANGE --> ENCRYPT
    OPS --> DEC
```

**Key Patterns:**

* Larger value ranges require higher scale factors to maintain precision
* Multiplication consumes precision budget faster than addition
* Parameters like `poly_mod=8192, coeff=[40,21,21,21,21,21,21,40], scale=2^40` achieve ~30 bits of precision for values in range `[2^-1, 2^0]`
* Lower parameter sets (e.g., `poly_mod=4096, coeff=[17,17], scale=2^15`) provide only ~6 bits of precision

Sources: [Tutorial 3 - Benchmarks.ipynb

722-1093](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L722-L1093)

---

## Common Parameter Configurations

The following table shows parameter configurations extracted from TenSEAL's tutorials, mapped to their intended use cases:

| Use Case | `poly_modulus_degree` | `coeff_mod_bit_sizes` | `global_scale` | Multiplicative Depth | Context Size (all keys) |
| --- | --- | --- | --- | --- | --- |
| Simple evaluation | 4096 | `[40, 20, 40]` | `2^20` | 1 | ~62 KB |
| Encrypted training (Tutorial 1) | 8192 | `[40, 21, 21, 21, 21, 21, 21, 40]` | `2^21` | 6 | ~263 KB |
| CNN inference (Tutorial 4) | 8192 | `[31, 26, 26, 26, 26, 26, 26, 31]` | `2^26` | 6 | Similar to training |
| High precision, low depth | 8192 | `[60, 40, 60]` | `2^40` | 1 | ~230 KB (ciphertext only) |
| Balanced | 4096 | `[30, 20, 30]` | `2^40` | 1 | ~51 KB |

Sources: [Tutorial 3 - Benchmarks.ipynb

452-467](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L452-L467)

 [Tutorial 3 - Benchmarks.ipynb

642-663](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L642-L663)

---

## Code Entity Reference

### Context Creation and Configuration

The primary interface for parameter configuration is the `ts.context()` function:

```
context = ts.context(
    scheme=ts.SCHEME_TYPE.CKKS,
    poly_modulus_degree=8192,
    coeff_mod_bit_sizes=[40, 21, 21, 21, 21, 21, 21, 40],
    encryption_type=ts.ENCRYPTION_TYPE.SYMMETRIC
)
context.generate_galois_keys()
context.generate_relin_keys()
```

Sources: [Tutorial 3 - Benchmarks.ipynb

468-476](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L468-L476)

### Serialization Methods

Context serialization supports selective key inclusion:

```
# Full context with all keys
serialized = context.serialize(
    save_public_key=True,
    save_secret_key=True,
    save_galois_keys=True,
    save_relin_keys=True
)

# Minimal context (parameters only)
serialized = context.serialize(
    save_public_key=False,
    save_secret_key=False,
    save_galois_keys=False,
    save_relin_keys=False
)
```

Sources: [Tutorial 3 - Benchmarks.ipynb

477-494](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L477-L494)

### Vector Encryption

CKKS and BFV vectors use different encryption APIs:

```
# CKKS with explicit scale
ckks_vec = ts.ckks_vector(context, data, scale=2**21)
serialized = ckks_vec.serialize()

# BFV with plain_modulus from context
bfv_vec = ts.bfv_vector(context, data)
serialized = bfv_vec.serialize()
```

Sources: [Tutorial 3 - Benchmarks.ipynb

671-673](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L671-L673)

 [Tutorial 3 - Benchmarks.ipynb

697-698](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L697-L698)

### Precision Validation

The tutorial uses `pytest.approx` to find achieved precision:

```
decrypted = ckks_vec.decrypt()
for dec_prec in reversed(range(prec)):
    if pytest.approx(decrypted, abs=2**-dec_prec) == expected:
        actual_precision = dec_prec
        break
```

Sources: [Tutorial 3 - Benchmarks.ipynb

1037-1041](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L1037-L1041)

---

## Utility Functions

The tutorial defines helper functions for benchmarking:

### Size Conversion

```
def convert_size(size_bytes):
    if size_bytes == 0:
        return "0B"
    size_name = ("B", "KB", "MB", "GB", "TB", "PB", "EB", "ZB", "YB")
    i = int(math.floor(math.log(size_bytes, 1024)))
    p = math.pow(1024, i)
    s = round(size_bytes / p, 2)
    return "%s %s" % (s, size_name[i])
```

Sources: [Tutorial 3 - Benchmarks.ipynb

102-109](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L102-L109)

### Scheme and Encryption Type Mappings

```
enc_type_str = {
    ts.ENCRYPTION_TYPE.SYMMETRIC: "symmetric",
    ts.ENCRYPTION_TYPE.ASYMMETRIC: "asymmetric",
}

scheme_str = {
    ts.SCHEME_TYPE.CKKS: "ckks",
    ts.SCHEME_TYPE.BFV: "bfv",
}
```

Sources: [Tutorial 3 - Benchmarks.ipynb

111-119](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L111-L119)

---

## Workflow Integration

The following diagram shows how parameter selection fits into the broader TenSEAL application development workflow:

```mermaid
flowchart TD

subgraph Deployment_Phase ["Deployment Phase"]
end

subgraph Tuning_Phase ["Tuning Phase"]
end

subgraph Analysis_Phase ["Analysis Phase"]
end

subgraph Benchmarking_Phase ["Benchmarking Phase"]
end

subgraph Development_Phase ["Development Phase"]
end

REQ["Define ApplicationRequirements"]
INIT_PARAMS["Initial ParameterSelection"]
IMPL["Implement Operationsusing TenSEAL API"]
CTX_BENCH["Context SizeBenchmarkingTutorial 3: Lines 448-541"]
CT_BENCH["Ciphertext SizeBenchmarkingTutorial 3: Lines 633-702"]
PREC_BENCH["Precision TestingTutorial 3: Lines 992-1093"]
CHECK_SIZE["Context/Ciphertextsize acceptable?"]
CHECK_PREC["Precisionsufficient?"]
CHECK_DEPTH["Multiplicativedepth sufficient?"]
TUNE_SIZE["Adjust poly_modulus_degreeor key inclusion"]
TUNE_PREC["Adjust global_scale orcoeff_mod_bit_sizes values"]
TUNE_DEPTH["Adjust coeff_mod_bit_sizeschain length"]
FINALIZE["Finalize Parameters"]
DEPLOY["Deploy Application"]

    FINALIZE --> DEPLOY
```

Sources: [Tutorial 3 - Benchmarks.ipynb

1-1159](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L1-L1159)

---

## Next Steps

For comprehensive understanding of parameter selection and performance optimization:

1. **[Understanding HE Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters)** - Detailed explanation of each parameter's mathematical role and constraints
2. **[Benchmarking and Analysis](/pfsongzw/TenSEAL/5.2-benchmarking-and-analysis)** - Complete benchmark results and interpretation guidelines
3. **[Security vs Performance Tradeoffs](/pfsongzw/TenSEAL/5.3-security-vs-performance-tradeoffs)** - Decision frameworks for balancing competing requirements

Sources: [Tutorial 3 - Benchmarks.ipynb

1-1159](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L1-L1159)