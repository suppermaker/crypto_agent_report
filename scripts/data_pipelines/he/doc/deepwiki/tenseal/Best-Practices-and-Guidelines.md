# Best Practices and Guidelines

> **Relevant source files**
> * [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)
> * [Tutorial 3 - Benchmarks.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb)
> * [Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)

## Purpose and Scope

This page consolidates practical recommendations for developing, optimizing, and deploying applications using TenSEAL. It synthesizes lessons learned from the tutorial implementations and provides decision-making frameworks for:

* Preparing data for encrypted computation
* Designing HE-friendly model architectures
* Selecting homomorphic encryption parameters
* Optimizing performance and memory usage
* Deploying client-server privacy-preserving systems

For detailed explanations of the underlying encryption schemes, see [Encryption Schemes](/pfsongzw/TenSEAL/3.3-encryption-schemes). For performance benchmarking methodology, see [Benchmarking and Analysis](/pfsongzw/TenSEAL/5.2-benchmarking-and-analysis). For deployment architecture patterns, see [Client-Server Deployment](/pfsongzw/TenSEAL/6.2.3-client-server-deployment).

---

## Data Preparation Best Practices

### Standardization is Critical

**Always standardize input data** to mean=0 and standard deviation=1 before encryption. This serves two purposes:

1. **Improved numerical stability**: Keeps intermediate computation results within manageable ranges
2. **Compatibility with polynomial approximations**: Ensures inputs fall within the valid range for approximated functions (e.g., sigmoid ≈ [-5, 5])

```
# Standardize data
data = (data - data.mean()) / data.std()
```

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

98-99](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L98-L99)

### Train/Test Split Before Encryption

Perform all data splitting and preprocessing operations **before encryption**. Encrypted data manipulation is computationally expensive and limited.

```mermaid
flowchart TD

A["Raw Data"]
B["Standardize"]
C["Train/Test Split"]
D["Encrypt Train"]
E["Encrypt Test"]
F["Encrypted Training"]
G["Encrypted Evaluation"]

    A --> B
    B --> C
    C --> D
    C --> E
    D --> F
    E --> G
```

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

77-83](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L77-L83)

### Encoding Strategy Selection

| **Use Case** | **Encoding Method** | **When to Use** |
| --- | --- | --- |
| Vector operations | `ts.ckks_vector()` | Linear layers, element-wise operations |
| Convolution input | `ts.im2col_encoding()` | CNN first layer only |
| Batching multiple samples | Vector packing | Evaluation-only scenarios |

The `im2col_encoding` method is a **preprocessing step** that transforms image data into a format suitable for encrypted convolution. This encoding can only be applied once (at the input layer).

```
# Convolution encoding example
x_enc, windows_nb = ts.im2col_encoding(
    context, 
    data.view(28, 28).tolist(),
    kernel_height=7,
    kernel_width=7, 
    stride=3
)
```

**Sources**: [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

325-328](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L325-L328)

---

## Model Design for Homomorphic Encryption

### Choose HE-Friendly Activation Functions

```mermaid
flowchart TD

A["Activation FunctionSelection"]
B["ComputationalDepth?"]
C["Square: x²"]
D["Polynomial approxof ReLU/Sigmoid"]
E["Avoid - requireslarger parameters"]
F["Example:CNN layers"]
G["Example:LR training"]

    A --> B
    B --> C
    B --> D
    B --> E
    C --> F
    D --> G
```

**Square activation** (`x²`) is the most efficient choice:

* Single multiplication operation
* No approximation error
* Minimal depth consumption

**Polynomial approximations** for traditional activations:

* Sigmoid: `0.5 + 0.197x - 0.004x³` (degree 3, valid in [-5, 5])
* Higher degree = more multiplications = larger parameters required

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

474-479](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L474-L479)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

137-145](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L137-L145)

### Minimize Multiplicative Depth

```mermaid
flowchart TD

subgraph Depth_Budget_Example_CNN_Total6 ["Depth Budget Example: CNN (Total=6)"]
end

A["ConvolutionDepth: 2"]
B["Square ActDepth: 1"]
C["Linear 1Depth: 1"]
D["Square ActDepth: 1"]
E["Linear 2Depth: 1"]

    A --> B
    B --> C
    C --> D
    D --> E
```

Each operation consumes depth:

* **Multiplication (ciphertext × ciphertext)**: 1 depth
* **Multiplication (ciphertext × plaintext)**: 1 depth
* **Addition**: 0 depth (nearly free)
* **Rotation**: 0 depth (but requires galois keys)

**Design strategy**: Structure models to minimize total multiplicative depth. Each additional depth level requires larger `coeff_mod_bit_sizes`, increasing computation time and memory.

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

428-430](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L428-L430)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

80](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L80-L80)

### Convolution Constraints

```mermaid
flowchart TD

A["ConvolutionLimitations"]
B["Only one conv layerdue to im2col encoding"]
C["Stride must divideimage dimensions evenly"]
D["Kernel size impactswindows_nb calculation"]
E["Workaround:Use Linear layersfor deeper networks"]

    A --> B
    A --> C
    A --> D
    B --> E
```

The `conv2d_im2col` method has limitations:

* **Single convolution only**: Input must be im2col-encoded before encryption
* Cannot chain multiple convolutional layers on encrypted data
* Design networks with one conv layer followed by linear layers

**Sources**: [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

46-66](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L46-L66)

### Weight Regularization for Training

When training on encrypted data, apply **L2 regularization** to keep weights small:

```
# Update with regularization
self.weight -= self._delta_w * (1 / self._count) + self.weight * 0.05
```

**Why this matters**:

* Small weights → smaller intermediate values
* Keeps linear layer outputs within polynomial approximation range
* Prevents overflow in fixed-point representation

The regularization coefficient (0.05 in example) should be tuned based on:

* Input data scale
* Polynomial approximation range
* Network depth

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

464-466](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L464-L466)

---

## Parameter Selection Guidelines

### Decision Framework

```mermaid
flowchart TD

Start["Parameter Selection"]
Depth["DetermineMultiplicative Depth"]
Security["Choose Security Level(typically 128-bit)"]
PolyMod["Select poly_modulus_degreebased on total bits needed"]
Scale["Choose global_scalebased on precision needs"]
Coeff["Configure coeff_mod_bit_sizesmatching depth + scale"]
D1["Evaluation only: 1-2"]
D2["Training: 6+"]
P1["Small depth: 4096"]
P2["Deep networks: 8192"]
S1["Low precision: 2^20"]
S2["High precision: 2^26"]

    Start --> Depth
    Depth --> Security
    Security --> PolyMod
    PolyMod --> Scale
    Scale --> Coeff
    Depth --> D1
    Depth --> D2
    PolyMod --> P1
    PolyMod --> P2
    Scale --> S1
    Scale --> S2
```

### Parameter Configurations by Use Case

| **Use Case** | **poly_modulus_degree** | **coeff_mod_bit_sizes** | **global_scale** | **Depth** |
| --- | --- | --- | --- | --- |
| Evaluation (LR) | 4096 | `[40, 20, 40]` | 2^20 | 1 |
| Training (LR) | 8192 | `[40, 21, 21, 21, 21, 21, 21, 40]` | 2^21 | 6 |
| CNN Inference | 8192 | `[31, 26, 26, 26, 26, 26, 26, 31]` | 2^26 | 6 |

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

292-298](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L292-L298)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

508-513](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L508-L513)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

398-408](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L398-L408)

### Scale Selection Strategy

```mermaid
flowchart TD

A["Select global_scale"]
B["PrecisionRequirements?"]
C["2^20 bits~6 decimal digits"]
D["2^21-23 bits~6-7 decimal digits"]
E["2^26 bits~8 decimal digits"]
F["Smaller contextFaster computation"]
G["Larger contextMore accuracy"]

    A --> B
    B --> C
    B --> D
    B --> E
    C --> F
    E --> G
```

**Guidelines**:

* Start with 2^20 for prototyping
* Increase scale if seeing significant accuracy loss vs plaintext
* All middle primes in `coeff_mod_bit_sizes` should match scale bit size
* Example: scale=2^26 requires middle primes of 26 bits each

**Sources**: [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

376-383](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L376-L383)

### Security Constraints

For **128-bit security** (recommended standard):

| **poly_modulus_degree** | **Max Total Bits** | **Example Valid Config** |
| --- | --- | --- |
| 2048 | 54 | `[20, 20]` → 40 bits |
| 4096 | 109 | `[40, 20, 40]` → 100 bits |
| 8192 | 218 | `[40, 21×6, 40]` → 206 bits |
| 16384 | 438 | Higher depth possible |

**Formula**: `sum(coeff_mod_bit_sizes) ≤ max_total_bits` for security level

If you exceed the limit, you must:

1. Increase `poly_modulus_degree` (increases memory/time), OR
2. Reduce multiplicative depth (simplify model), OR
3. Lower precision (reduce scale)

**Sources**: [Tutorial 3 - Benchmarks.ipynb

46-66](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L46-L66)

---

## Performance Optimization

### Minimize Ciphertext Size

```mermaid
flowchart TD

subgraph Context_Serialization_Size_Factors ["Context Serialization Size Factors"]
end

A["poly_modulus_degree+50% per doubling"]
B["Number of primes+Linear growth"]
C["Galois keys+Largest component"]
D["Relin keys+Medium component"]
E["Total Context Size"]
F["Example: 78B to 87MBdepending on config"]

    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
```

**Optimization strategies**:

1. **Generate only required keys**:

```
# Only if rotation operations needed
context.generate_galois_keys()

# Only if ciphertext-ciphertext multiplication needed
context.generate_relin_keys()
```
2. **Use smallest sufficient `poly_modulus_degree`**:

* 4096 for depth ≤3
* 8192 for depth ≤6
* 16384 for depth >6
3. **Serialize strategically**:

```
# Server-side: public context only
context.make_context_public()
serialized = context.serialize(
    save_public_key=True,
    save_secret_key=False,
    save_galois_keys=True,
    save_relin_keys=True
)
```

**Sources**: [Tutorial 3 - Benchmarks.ipynb

449-492](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L449-L492)

### Computation Time Reduction

| **Optimization** | **Impact** | **Tradeoff** |
| --- | --- | --- |
| Reduce `poly_modulus_degree` | -50% time per halving | Lower security or depth |
| Eliminate key generation | -5-10% initialization | Limits operations available |
| Use ciphertext-plaintext ops | 10-100× faster than c2c | Model weights must be plain |
| Batch using SIMD | Near-linear speedup | Only for evaluation |

**Example timings** (Tutorial 4 CNN):

* Single encrypted inference: ~2 seconds
* Input encryption: ~476 KB
* Output decryption: ~70 KB

**Sources**: [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

453-456](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L453-L456)

### Memory Management

Ciphertext sizes scale with parameters:

```
# Approximate ciphertext size formula
size_bytes ≈ poly_modulus_degree × num_primes × 8 bytes × 2
```

**Example**: For `poly_modulus_degree=8192` and 8 primes:

* Single ciphertext: ~1 MB
* Batch of 64: ~64 MB (can exhaust memory)

**Best practices**:

* Process samples individually for large test sets
* Clear intermediate ciphertexts when possible
* Monitor memory usage during development

**Sources**: [Tutorial 3 - Benchmarks.ipynb

102-109](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L102-L109)

---

## Deployment Considerations

### Client-Server Protocol

```mermaid
sequenceDiagram
  participant C
  participant S

  Note over C: Setup Phase
  C->S: context.generate_keys()
  C->S: context.make_context_public()
  S->C: Serialize public context
  Note over C,S: Inference Phase (Per Sample)
```

**Key points**:

* Context setup is **one-time** per session
* Server never sees plaintext data
* Server never has secret key
* Client performs decryption and final activation (if needed)

**Sources**: [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

317-362](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L317-L362)

### Communication Overhead

| **Object** | **Typical Size** | **When Transmitted** |
| --- | --- | --- |
| Public context (with galois keys) | 78 B - 87 MB | Once per session |
| Public context (no keys) | 78 B - 500 KB | Once per session |
| Encrypted input (CNN, im2col) | ~476 KB | Per inference |
| Encrypted output (10 classes) | ~70 KB | Per inference |
| Secret key | 13-263 KB | Never (client-only) |

**Optimization**: Send context without keys when possible, generate keys server-side if server will perform key-dependent operations.

**Sources**: [Tutorial 3 - Benchmarks.ipynb

449-492](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - Benchmarks.ipynb#L449-L492)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

453-456](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L453-L456)

### Training vs Evaluation Deployment

```mermaid
flowchart TD

A["Deployment Mode"]
B["Training orEvaluation?"]
C["Simpler Setup"]
D["Complex Setup"]
C1["Encrypt once"]
C2["No decrypt cycles"]
C3["Smaller parameters"]
D1["Decrypt-encrypt cyclesper epoch"]
D2["Larger parameters(depth 6+)"]
D3["Weight updates onencrypted gradients"]
E["Communication:~263 KB per epochfor weight transfer"]

    A --> B
    B --> C
    B --> D
    C --> C1
    C --> C2
    C --> C3
    D --> D1
    D --> D2
    D --> D3
    D1 --> E
```

**Training-specific challenges**:

* Must transfer encrypted weights back to client for re-encryption after each epoch
* Requires significantly larger parameters (8192 poly_mod vs 4096)
* ~160 seconds per epoch for logistic regression example
* Only practical for relatively simple models

**Recommendation**: For most applications, **train plaintext model**, then deploy for **encrypted evaluation only**.

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

664-698](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L664-L698)

---

## Common Pitfalls and Solutions

### Pitfall 1: Sigmoid/Activation Out of Range

**Problem**: Polynomial approximations only valid in limited ranges (e.g., sigmoid in [-5, 5]).

**Symptoms**:

* Wildly inaccurate predictions
* Training divergence
* Accuracy worse than random guessing

**Solutions**:

1. **Standardize input data** (mean=0, std=1)
2. **Apply L2 regularization** to weights (keeps outputs small)
3. **Verify distribution** before training:
```
# Check that linear layer output falls in [-5, 5]
data = model.linear(x_train)
print(f"Mean: {data.mean()}, Std: {data.std()}")
```

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

542-633](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L542-L633)

### Pitfall 2: Insufficient Multiplicative Depth

**Problem**: Parameters chosen don't support required number of multiplications.

**Symptoms**:

* Runtime errors during encrypted operations
* "Noise budget exhausted" or similar errors
* Decrypt returns garbage values

**Solution**:

```mermaid
flowchart TD

A["Count totalmultiplications"]
B["Add one prime permultiplication"]
C["Include first/lastprimes for encoding"]
D["Example: 6 multsneeds 8 primes"]

    A --> B
    B --> C
    C --> D
```

**Formula**: `len(coeff_mod_bit_sizes) ≥ multiplicative_depth + 2`

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

428-430](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L428-L430)

### Pitfall 3: Forgetting Galois Keys

**Problem**: Performing rotations without generating galois keys.

**Symptoms**:

* Runtime error when calling `.dot()`, `.mm()`, or `.conv2d_im2col()`
* "Galois keys not generated" error

**Solution**:

```
context = ts.context(...)
context.generate_galois_keys()  # Required for rotation operations
```

**Note**: Galois keys significantly increase context size (~87 MB vs ~263 KB).

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

300](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L300-L300)

### Pitfall 4: Not Using Auto Features

**Problem**: Manually managing relinearization and rescaling.

**Symptoms**:

* Complex error-prone code
* Noise budget issues
* Scale mismatch errors

**Solution**: Enable automatic optimization features:

```
context.global_scale = 2 ** 20  # Sets consistent scale
# TenSEAL automatically:
# - Rescales after multiplication
# - Relinearizes when needed  
# - Switches modulus appropriately
```

TenSEAL's `auto_relin`, `auto_rescale`, and `auto_mod_switch` features handle these operations transparently.

**Sources**: The library documentation and Tutorial 2 (not included in provided files, but referenced in diagrams)

### Pitfall 5: Incorrect im2col Encoding

**Problem**: Mismatch between encoding parameters and convolution parameters.

**Symptoms**:

* Wrong output dimensions
* Runtime errors in conv2d_im2col
* Incorrect results after convolution

**Solution**: Ensure consistency between encoding and convolution:

```
# Encoding parameters must match convolution
x_enc, windows_nb = ts.im2col_encoding(
    context, data,
    kernel_shape[0],  # Must match Conv2d kernel size
    kernel_shape[1],
    stride            # Must match Conv2d stride
)

# Then use same windows_nb in forward pass
output = enc_x.conv2d_im2col(kernel, windows_nb)
```

**Sources**: [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

325-328](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L325-L328)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

296-300](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L296-L300)

---

## Quick Reference: Parameter Selection Checklist

```mermaid
flowchart TD

Start["New TenSEAL Project"]
Q1["Need trainingor evaluation?"]
E1["Start with:poly_mod=4096scale=2^20depth=2-3"]
T1["Start with:poly_mod=8192scale=2^21depth=6+"]
Q2["Accuracyacceptable?"]
Q3["Type of issue?"]
Done["Test performanceand deploy"]
Fix1["Increase scalee.g., 2^20 → 2^26"]
Fix2["Add more primesto coeff_mod"]
Fix3["Check datastandardization &regularization"]
Retest["Retest"]

    Start --> Q1
    Q1 --> E1
    Q1 --> T1
    E1 --> Q2
    T1 --> Q2
    Q2 --> Q3
    Q2 --> Done
    Q3 --> Fix1
    Q3 --> Fix2
    Q3 --> Fix3
    Fix1 --> Retest
    Fix2 --> Retest
    Fix3 --> Retest
    Retest --> Q2
```

1. **Identify multiplicative depth** of your model
2. **Choose `poly_modulus_degree`**: 4096 (depth≤3), 8192 (depth≤6), 16384 (depth>6)
3. **Set `global_scale`**: Start with 2^20, increase if precision insufficient
4. **Configure `coeff_mod_bit_sizes`**:
* First prime: 31-40 bits
* Middle primes: Match `global_scale` bit size, one per multiplication
* Last prime: 31-40 bits
5. **Generate required keys**: Galois keys for rotations, Relin keys for c2c multiplication
6. **Validate**: Test accuracy and adjust parameters as needed

**Sources**: All tutorial files