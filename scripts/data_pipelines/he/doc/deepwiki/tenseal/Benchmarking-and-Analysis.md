# Benchmarking and Analysis

> **Relevant source files**
> * [Tutorial 3 - Benchmarks.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb)

This page documents the methodology and tools for benchmarking TenSEAL homomorphic encryption applications. It covers systematic testing approaches for measuring context serialization sizes, ciphertext overhead, and decryption precision across different parameter configurations. These benchmarks inform practical parameter selection for production deployments.

For theoretical background on HE parameters, see [Understanding HE Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters). For guidance on balancing security and performance requirements, see [Security vs Performance Tradeoffs](/pfsongzw/TenSEAL/5.3-security-vs-performance-tradeoffs).

## Overview

Benchmarking homomorphic encryption systems requires evaluating three key dimensions:

1. **Context Serialization Size**: The overhead of transmitting encryption context, including keys, in client-server architectures
2. **Ciphertext Overhead**: The expansion factor when encrypting data compared to plaintext size
3. **Decryption Precision**: The accuracy of results after decryption, which depends on parameters and value ranges

The benchmarking workflow uses the TenSEAL API to systematically vary parameters, serialize contexts and ciphertexts, and measure resulting sizes and precision.

**Sources:** [Tutorial 3 - Benchmarks.ipynb

1-29](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L1-L29)

## Benchmarking Methodology

### Core Benchmarking Functions

```mermaid
flowchart TD

subgraph Serialization_Options ["Serialization Options"]
end

subgraph Parameter_Variations ["Parameter Variations"]
end

subgraph Benchmarking_Workflow ["Benchmarking Workflow"]
end

CREATE["ts.context()Create context with params"]
KEYS["generate_galois_keys()generate_relin_keys()"]
SERIALIZE["context.serialize()With key flags"]
MEASURE["len(serialized)Measure byte size"]
CONVERT["convert_size()Human-readable format"]
SCHEME["ts.SCHEME_TYPECKKS or BFV"]
ENC_TYPE["ts.ENCRYPTION_TYPESYMMETRIC or ASYMMETRIC"]
POLY_MOD["poly_modulus_degree2048, 4096, 8192"]
COEFF_MOD["coeff_mod_bit_sizesList of primes"]
PUB_KEY["save_public_key"]
SEC_KEY["save_secret_key"]
GAL_KEY["save_galois_keys"]
REL_KEY["save_relin_keys"]

    CREATE --> KEYS
    KEYS --> SERIALIZE
    SERIALIZE --> MEASURE
    MEASURE --> CONVERT
    SCHEME --> CREATE
```

The `convert_size()` utility function converts byte counts to human-readable formats (B, KB, MB, GB), essential for interpreting benchmark results across orders of magnitude.

**Sources:** [Tutorial 3 - Benchmarks.ipynb

89-123](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L89-L123)

### Benchmark Parameter Matrix

```mermaid
flowchart TD

subgraph Key_Combinations ["Key Combinations"]
end

subgraph Encryption_Types ["Encryption Types"]
end

subgraph Test_Configurations ["Test Configurations"]
end

CKKS_CONF["CKKS Configurations14 parameter setspoly_mod: 2048-8192coeff_mod: various"]
BFV_CONF["BFV Configurations12 parameter setspoly_mod: 2048-8192plain_mod: 786433"]
SYM["SYMMETRICSingle secret key"]
ASYM["ASYMMETRICPublic/private keypair"]
ALL["all keys"]
PUB["public_key only"]
SEC["secret_key only"]
GAL["galois_keys only"]
REL["relin_keys only"]
NONE["no keys"]

    SYM --> ALL
    SYM --> SEC
    SYM --> GAL
    SYM --> REL
    SYM --> NONE
    ASYM --> ALL
    ASYM --> PUB
    ASYM --> SEC
    ASYM --> GAL
    ASYM --> REL
    ASYM --> NONE
```

Each configuration is tested with all key combination options to measure their individual contributions to serialization size.

**Sources:** [Tutorial 3 - Benchmarks.ipynb

448-542](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L448-L542)

## Context Serialization Benchmarking

### Benchmark Execution

The context serialization benchmark iterates through parameter combinations and measures serialized size for each key configuration:

```

```

The benchmark generates a comprehensive table with columns: `Encryption Type`, `Scheme Type`, `Polynomial modulus`, `Coefficient modulus sizes`, `Saved keys`, and `Context serialized size`.

**Sources:** [Tutorial 3 - Benchmarks.ipynb

448-542](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L448-L542)

### Key Observations from Context Serialization

| Factor | Impact | Size Range |
| --- | --- | --- |
| **Symmetric vs Asymmetric** | Symmetric contexts are smaller (no public key) | Symmetric: 78B-263KBAsymmetric: 76B-790KB |
| **Galois Keys** | Dominate context size for public contexts | 1MB-87MB depending on parameters |
| **Relinearization Keys** | Significant but smaller than Galois | 19KB-3.6MB depending on parameters |
| **Polynomial Modulus** | Linear impact on key sizes | 2048: ~0.5MB max8192: ~87MB max |
| **Coefficient Modulus Length** | Each additional prime increases key material | 2 primes: ~1MB8 primes: ~87MB |
| **Bare Context (no keys)** | Minimal overhead | 78B-112B regardless of parameters |

### Context Serialization Pattern

```mermaid
flowchart TD

subgraph Typical_Sizes ["Typical Sizes"]
end

subgraph Context_Size_Components ["Context Size Components"]
end

SMALL["Minimal Configpoly_mod=2048coeff_mod=[16,16]~28KB total"]
MEDIUM["Standard Configpoly_mod=4096coeff_mod=[40,20,40]~189KB total"]
LARGE["Deep Computationpoly_mod=8192coeff_mod=[40,21×6,40]~790KB total"]
BASE["Base Context78-112 bytes"]
SEC["Secret Key~12KB - 263KB(varies with poly_mod)"]
PUB["Public Key~18KB - 528KB(asymmetric only)"]
REL["Relin Keys~19KB - 3.6MB(varies with coeff_mod)"]
GAL["Galois Keys~0.4MB - 87MB(largest component)"]
```

For client-server deployments, context is transmitted only during initial handshake. Galois keys should be included only if the server needs to perform rotations. Relinearization keys are needed only for multiplications.

**Sources:** [Tutorial 3 - Benchmarks.ipynb

544-557](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L544-L557)

## Ciphertext Serialization Benchmarking

### Methodology

Ciphertext benchmarks encrypt a fixed dataset (1000 random floats in range [-10, 10]) and measure the serialized size:

```mermaid
flowchart TD

DATA["data = [random.uniform(-10, 10)]for _ in range(10^3)"]
PICKLE["pickle.dumps(data)Baseline: 8.8 KB"]
CTX["Create context with params"]
CKKS_ENC["ts.ckks_vector(context, data, scale)"]
BFV_ENC["ts.bfv_vector(context, data)"]
SER["vec.serialize()"]
MEASURE["len(enc_network_data)Compute encryption ratio"]

    DATA --> PICKLE
    SER --> MEASURE
    PICKLE --> MEASURE
```

The encryption increase ratio is calculated as `len(encrypted) / len(plaintext)`, showing the overhead factor.

**Sources:** [Tutorial 3 - Benchmarks.ipynb

633-703](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L633-L703)

### Ciphertext Size Analysis

| Configuration | Poly Mod | Coeff Mod Sizes | Ciphertext Size | Increase Ratio |
| --- | --- | --- | --- | --- |
| Minimal | 2048 | [16, 16] | 8.86 KB | 1.01× |
| Small | 4096 | [17, 17] | 18.55 KB | 2.11× |
| Medium | 4096 | [40, 20, 40] | 78.97 KB | 8.97× |
| Large | 8192 | [40, 20, 40] | 153.29 KB | 17.41× |
| Deep | 8192 | [40, 21×6, 40] | 427.15 KB | 48.51× |

### Key Findings

```mermaid
flowchart TD

subgraph Factors_Affecting_Ciphertext_Size ["Factors Affecting Ciphertext Size"]
end

POLY["poly_modulus_degree ↑Ciphertext size ↑Linear relationship"]
COEFF_LEN["coeff_mod length ↑Ciphertext size ↑Each prime adds overhead"]
COEFF_VAL["coeff_mod values ↑Ciphertext size ↑Larger primes = more bits"]
SCALE["global_scale changesNO IMPACT on sizeFixed params = fixed size"]
ENC_TYPE["SYMMETRIC vs ASYMMETRICNO IMPACT on sizeOnly affects context"]
```

**Important:** For fixed `poly_modulus_degree` and `coeff_mod_bit_sizes`, changing the precision (scale factor) does **not** affect ciphertext size. The ciphertext size is determined solely by the polynomial and coefficient modulus parameters.

**Sources:** [Tutorial 3 - Benchmarks.ipynb

705-716](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L705-L716)

## Precision Analysis

### Testing Methodology

Precision benchmarks evaluate whether encryption succeeds and measure decryption accuracy across different value ranges:

```mermaid
flowchart TD

subgraph Precision_Verification ["Precision Verification"]
end

subgraph Operations_Tested ["Operations Tested"]
end

subgraph Value_Range_Testing ["Value Range Testing"]
end

RANGES["Test Ranges[2^-1, 2^0][2^0, 2^1][2^1, 2^2][2^5, 2^6][2^11, 2^12][2^21, 2^22][2^41, 2^42][2^51, 2^52]"]
ENC["Encrypt only"]
SUM["Addition (c + c)"]
MUL["Multiplication (c * c)"]
DEC["decrypt(ciphertext)"]
CHECK["pytest.approx(decrypted, abs=2**-prec)"]
RESULT["Find minimum precwhere check passes"]

    RANGES --> ENC
    RANGES --> SUM
    RANGES --> MUL
    ENC --> DEC
    SUM --> DEC
    MUL --> DEC
    DEC --> CHECK
    CHECK --> RESULT
```

The test uses `pytest.approx()` with decreasing absolute tolerance to find the actual decryption precision achieved.

**Sources:** [Tutorial 3 - Benchmarks.ipynb

992-1094](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L992-L1094)

### Precision Test Implementation

The precision benchmark iterates through decreasing precision thresholds to find the actual decryption accuracy:

```
# Example structure from benchmark
for dec_prec in reversed(range(prec)):
    if pytest.approx(decrypted, abs=2 ** -dec_prec) == data:
        # Record the precision level where decryption is accurate
        status = "decryption prec 2 ** {}".format(-dec_prec)
        break
```

This determines the effective bits of precision retained after encryption and operations.

**Sources:** [Tutorial 3 - Benchmarks.ipynb

1036-1047](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L1036-L1047)

### Precision Results by Value Range

| Value Range | Config | Scale | Encrypt Status | Sum Precision | Mul Precision |
| --- | --- | --- | --- | --- | --- |
| [2^-1, 2^0] | poly=8192, coeff=[60,40,60] | 2^40 | ✓ | 2^-27 | 2^-23 |
| [2^-1, 2^0] | poly=8192, coeff=[40,21×6,40] | 2^40 | ✓ | 2^-29 | N/A (depth 1) |
| [2^-1, 2^0] | poly=8192, coeff=[40,21×6,40] | 2^21 | ✓ | 2^-10 | 2^-3 |
| [2^0, 2^1] | poly=8192, coeff=[20,20,20] | 2^38 | ✗ Failed | N/A | N/A |
| [2^0, 2^1] | poly=4096, coeff=[30,30,30] | 2^25 | ✓ | 2^-22 | 2^0 |
| [2^21, 2^22] | poly=8192, coeff=[60,40,60] | 2^40 | ✓ | 2^-30 | N/A |
| [2^21, 2^22] | poly=8192, coeff=[40,20,40] | 2^40 | ✗ Failed | N/A | N/A |
| [2^51, 2^52] | poly=8192, coeff=[40,21×6,40] | 2^21 | ✓ | 2^-20 | N/A |

### Precision Patterns

```mermaid
flowchart TD

subgraph Recommendations ["Recommendations"]
end

subgraph Precision_Loss_Sources ["Precision Loss Sources"]
end

subgraph Encryption_Success_Factors ["Encryption Success Factors"]
end

REC1["Small values [2^-1, 2^0]:scale=2^20 to 2^40precision: 2^-11 to 2^-30"]
REC2["Medium values [2^0, 2^1]:scale=2^25 to 2^40Need larger coeff_mod"]
REC3["Large values [2^21, 2^22]:scale=2^40Require [60,40,60] or larger"]
ENC_NOISE["Encoding noise~log2(scale) - actual_prec"]
OP_NOISE["Operation noiseEach operation adds noise"]
MUL_LOSS["MultiplicationDoubles noise growthRequires rescaling"]
SCALE_VAL["Scale value must belarge enough forvalue range"]
COEFF_BITS["Coefficient modulustotal bits must exceedscale + log2(max_value)"]
POLY_SIZE["Larger poly_modulusprovides more noisebudget tolerance"]
```

**Key Insight:** Encryption fails when the scale factor is insufficient for the value range. The rule of thumb is: `scale >= 2^(log2(max_value) + desired_precision_bits)`.

**Sources:** [Tutorial 3 - Benchmarks.ipynb

726-1094](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L726-L1094)

## Practical Benchmarking Workflow

### Step-by-Step Process

1. **Define Application Requirements**

* Determine value ranges for input data
* Identify required operations (additions, multiplications, depth)
* Set target precision for results
2. **Generate Initial Parameter Candidates**

* Start with common configurations from Tutorial 3
* Use [Understanding HE Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters) for baseline selection
3. **Run Context Serialization Benchmark**

* Test with symmetric and asymmetric encryption
* Measure impact of including/excluding Galois and Relin keys
* Evaluate network transmission feasibility
4. **Run Ciphertext Serialization Benchmark**

* Encrypt representative data samples
* Measure serialization overhead
* Calculate acceptable increase ratios
5. **Run Precision Tests**

* Test encryption with actual value ranges
* Verify operations complete without failure
* Measure decryption accuracy
6. **Iterate and Optimize**

* Adjust parameters based on failures
* Balance size vs. precision vs. depth
* Document final configuration

### Utility Functions Reference

| Function | Purpose | Location |
| --- | --- | --- |
| `convert_size(size_bytes)` | Format byte sizes as KB/MB/GB | [Tutorial 3 - Benchmarks.ipynb <br> 102-109](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L102-L109) |
| `decrypt(enc)` | Wrapper for `enc.decrypt()` | [Tutorial 3 - Benchmarks.ipynb <br> 121-122](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L121-L122) |
| `context.serialize(save_*)` | Serialize context with key flags | Used throughout benchmarks |
| `ckks_vector.serialize()` | Serialize encrypted vector | [Tutorial 3 - Benchmarks.ipynb <br> 673](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L673-L673) |
| `pytest.approx(val, abs=tol)` | Check approximate equality | [Tutorial 3 - Benchmarks.ipynb <br> 1039-1046](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L1039-L1046) |

**Sources:** [Tutorial 3 - Benchmarks.ipynb

89-123](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L89-L123)

## Benchmark Result Interpretation

### Context Size Decision Tree

```mermaid
flowchart TD

START["Context SizeRequirements?"]
GAL_YES["Include Galois keys+1MB to +87MB"]
GAL_NO["Exclude Galois keysSave major size"]
MUL_YES["Need server-sidemultiplications?"]
REL_YES["Include Relin keys+19KB to +3.6MB"]
REL_NO["Exclude Relin keysSave size"]
ENC_TYPE["Client-serveror local?"]
ASYM["Use ASYMMETRIC+public key overhead"]
FINAL["Benchmark specificconfiguration"]
MEASURE["Measure serializationwith context.serialize()"]

    ASYM --> FINAL
    SYM --> FINAL
    FINAL --> MEASURE
```

### Ciphertext Size Optimization

For applications sensitive to communication overhead:

1. **Minimize poly_modulus_degree**: Use smallest value that supports required depth
2. **Reduce coefficient modulus length**: Fewer primes = smaller ciphertexts
3. **Balance prime sizes**: Smaller primes reduce size but limit precision
4. **Batch operations**: Leverage SIMD packing to amortize ciphertext overhead

### When Precision Tests Fail

| Error Type | Cause | Solution |
| --- | --- | --- |
| **Encryption failed** | Scale too small for value range | Increase `global_scale` or reduce max value |
| **Encryption failed** | Total coeff_mod bits insufficient | Add more primes to `coeff_mod_bit_sizes` |
| **Operation failed** | Insufficient multiplicative depth | Add middle primes to coefficient modulus |
| **Poor decryption precision** | Scale too low | Increase scale, but check coeff_mod capacity |
| **Poor decryption precision** | Too many operations | Reduce operation chain or increase parameters |

**Sources:** [Tutorial 3 - Benchmarks.ipynb

544-716](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L544-L716)

## Example Benchmark Configurations

### Configuration 1: Lightweight Evaluation Only

```
Purpose: Simple encrypted inference, no training
poly_modulus_degree: 4096
coeff_mod_bit_sizes: [40, 20, 40]
global_scale: 2^20
encryption_type: ASYMMETRIC

Results:
- Context size: ~189 KB (with all keys)
- Ciphertext overhead: 8.97× (79 KB for 1000 floats)
- Precision: 2^-30 for small values
- Multiplicative depth: 1
```

### Configuration 2: Encrypted Training

```
Purpose: Encrypted logistic regression training
poly_modulus_degree: 8192
coeff_mod_bit_sizes: [40, 21, 21, 21, 21, 21, 21, 40]
global_scale: 2^21
encryption_type: SYMMETRIC

Results:
- Context size: ~263 KB (symmetric, all keys)
- Ciphertext overhead: 48.52× (427 KB for 1000 floats)
- Precision: 2^-10 to 2^-13 depending on operations
- Multiplicative depth: 6
```

### Configuration 3: CNN Inference

```
Purpose: Encrypted convolutional neural network
poly_modulus_degree: 8192
coeff_mod_bit_sizes: [31, 26, 26, 26, 26, 26, 26, 31]
global_scale: 2^26
encryption_type: ASYMMETRIC

Results:
- Context size: ~200-300 KB (estimated, similar to training config)
- Ciphertext overhead: ~40-50× (similar to deep configs)
- Precision: High (~2^-26 to 2^-31)
- Multiplicative depth: 6
```

**Sources:** [Tutorial 3 - Benchmarks.ipynb

1-1159](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L1-L1159)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)

## Integration with Parameter Selection

Benchmarking results inform the parameter selection process described in [Understanding HE Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters):

1. **Security Requirements** → Minimum `poly_modulus_degree` (e.g., 8192 for 128-bit security)
2. **Computational Depth** → `coeff_mod_bit_sizes` length
3. **Precision Requirements** → `global_scale` and prime sizes
4. **Size Constraints** → Benchmarked serialization sizes
5. **Performance Needs** → Tradeoffs explored in [Security vs Performance Tradeoffs](/pfsongzw/TenSEAL/5.3-security-vs-performance-tradeoffs)

The iterative process:

```
Theoretical Selection → Benchmark → Measure → Adjust → Re-benchmark → Deploy
```

**Sources:** [Tutorial 3 - Benchmarks.ipynb

35-67](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L35-L67)