# CNN Architecture Design for HE

> **Relevant source files**
> * [Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb)
> * [Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)

## Purpose and Scope

This page documents the architectural design considerations and constraints for building convolutional neural networks (CNNs) that can perform inference on homomorphically encrypted data using TenSEAL's CKKS scheme. It covers activation function selection, layer composition, multiplicative depth management, and input encoding requirements specific to encrypted evaluation.

For implementation details of the convolution operation itself, see [Encrypted Convolution Operations](/pfsongzw/TenSEAL/6.2.2-encrypted-convolution-operations). For deployment patterns and client-server architecture, see [Client-Server Deployment](/pfsongzw/TenSEAL/6.2.3-client-server-deployment). For general CKKS scheme background, see [CKKS Scheme](/pfsongzw/TenSEAL/3.3.2-ckks-scheme).

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

1-81](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L1-L81)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

501-515](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L501-L515)

## Design Constraints Overview

Designing CNNs for homomorphic encryption requires fundamental architectural changes compared to plaintext neural networks. The CKKS scheme imposes specific constraints that directly impact model architecture.

### Fundamental Limitations

| Constraint | Impact | Design Response |
| --- | --- | --- |
| **Multiplicative Depth** | Limited number of sequential multiplications before noise overwhelms ciphertext | Minimize depth through activation choice and layer count |
| **Activation Functions** | Non-polynomial functions (ReLU, sigmoid, tanh) cannot be computed directly on ciphertexts | Use polynomial approximations (square activation) |
| **Convolution Encoding** | im2col encoding must be applied before encryption | Only single convolution layer possible; pre-processing required |
| **Computational Cost** | Each encrypted operation is 1000-10000x slower than plaintext | Minimize total operation count and ciphertext-ciphertext multiplications |
| **Plaintext Parameters** | Model weights remain unencrypted | Architecture must support plaintext weight multiplication |

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

24-81](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L24-L81)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

126-142](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L126-L142)

## Activation Function Selection

### Square Activation vs Traditional Functions

The choice of activation function is the most critical architectural decision for HE-compatible CNNs. Traditional activation functions like ReLU, sigmoid, and tanh are non-polynomial and cannot be computed efficiently on encrypted data.

```mermaid
flowchart TD

subgraph HECompatible_CNN ["HE-Compatible CNN"]
end

subgraph Traditional_CNN ["Traditional CNN"]
end

I2["Input (encrypted)"]
C2["Convolution"]
S1["Square: x²"]
F2["Fully Connected"]
S2["Square: x²"]
O2["Output (encrypted)"]
I1["Input"]
C1["Convolution"]
R1["ReLU: max(0,x)"]
F1["Fully Connected"]
R2["ReLU: max(0,x)"]
O1["Output"]

    I2 --> C2
    C2 --> S1
    S1 --> F2
    F2 --> S2
    S2 --> O2
    I1 --> C1
    C1 --> R1
    R1 --> F1
    F1 --> R2
    R2 --> O1
```

**Diagram: Traditional vs HE-Compatible Activation Functions**

The `ConvNet` class in Tutorial 4 demonstrates this pattern:

```
# Traditional activation (not HE-compatible)
x = torch.relu(x)

# HE-compatible activation
x = x * x  # Square activation
```

### Implementation in PyTorch and TenSEAL

| Operation | PyTorch (Training) | TenSEAL (Encrypted Inference) |
| --- | --- | --- |
| Square activation | `x = x * x` | `enc_x.square_()` |
| Multiplicative depth consumed | 1 | 1 |
| Alternative polynomial | `polyval([a₀, a₁, a₂, a₃])` | `enc_x.polyval([a₀, a₁, a₂, a₃])` |

The square activation is optimal because:

1. Requires only a single multiplication (minimal depth consumption)
2. Provides non-linearity necessary for learning
3. Maintains training convergence with proper initialization
4. Maps directly to efficient HE operations

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

130-146](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L130-L146)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

269-315](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L269-L315)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

478-497](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L478-L497)

## Layer Architecture and Multiplicative Depth

### Reference Architecture: ConvMNIST

The `ConvNet` model demonstrates a practical HE-compatible CNN architecture:

```mermaid
flowchart TD

subgraph Depth_Analysis ["Depth Analysis"]
end

subgraph Layer_Composition ["Layer Composition"]
end

D1["Depth 1:conv2d_im2col"]
D2["Depth 2:square"]
D3["Depth 3:mm (fc1)"]
D4["Depth 4:square"]
D5["Depth 5:mm (fc2)"]
TOTAL["Total: 5 multiplications+ 1 for convolution packing= 6 total"]
INPUT["Input: 28×28MNIST Image"]
CONV["Conv2dkernels=4kernel_size=7×7stride=3padding=0"]
ACT1["SquareActivation"]
FLAT["Flattento 256"]
FC1["Linear256 → 64"]
ACT2["SquareActivation"]
FC2["Linear64 → 10"]
OUTPUT["Output10 logits"]

    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> D5
    D5 --> TOTAL
    INPUT --> CONV
    CONV --> ACT1
    ACT1 --> FLAT
    FLAT --> FC1
    FC1 --> ACT2
    ACT2 --> FC2
    FC2 --> OUTPUT
```

**Diagram: ConvMNIST Layer Architecture and Multiplicative Depth**

### Multiplicative Depth Accounting

The model requires exactly **6 sequential multiplications**:

| Operation | Method | Depth Consumed | Cumulative Depth |
| --- | --- | --- | --- |
| Convolution (per kernel) | `conv2d_im2col()` | 1 | 1 |
| Channel packing | `CKKSVector.pack_vectors()` | 1 | 2 |
| First square activation | `square_()` | 1 | 3 |
| First linear layer | `mm()` | 1 | 4 |
| Second square activation | `square_()` | 1 | 5 |
| Second linear layer | `mm()` | 1 | 6 |

This directly determines the CKKS parameter requirements: with 6 multiplications, the coefficient modulus must contain at least 6 middle primes (plus first and last primes).

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

76-81](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L76-L81)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

280-315](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L280-L315)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

376-384](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L376-L384)

## Input Encoding and Convolution Constraints

### im2col Encoding Requirement

The most significant architectural constraint is that **only a single convolution layer can be performed** due to the im2col encoding requirement. The input must be specially encoded before encryption, and this encoding cannot be changed after encryption.

```mermaid
flowchart TD

subgraph Limitation ["Limitation"]
end

subgraph Encrypted_Operations ["Encrypted Operations"]
end

subgraph Encryption ["Encryption"]
end

subgraph Plaintext_Preprocessing ["Plaintext Preprocessing"]
end

IMG["MNIST Image28×28 matrix"]
IM2COL["im2col_encoding()kernel_size=7stride=3"]
ENC_PREP["Encoded MatrixReady for encryption"]
ENCRYPT["ts.im2col_encoding(ctx, image, 7, 7, 3)"]
ENC_VEC["CKKSVectorwindows_nb=64"]
CONV["conv2d_im2col()Applied to each kernel"]
KERNEL1["Channel 1"]
KERNEL2["Channel 2"]
KERNEL3["Channel 3"]
KERNEL4["Channel 4"]
PACK["CKKSVector.pack_vectors()"]
FLAT["Flattened vector256 useful slots"]
LIMIT["No second convolution possibleInput encoding is fixed"]

    IMG --> IM2COL
    CONV --> KERNEL1
    CONV --> KERNEL2
    CONV --> KERNEL3
    CONV --> KERNEL4
    KERNEL1 --> PACK
    KERNEL2 --> PACK
    KERNEL3 --> PACK
    KERNEL4 --> PACK
    PACK --> FLAT
    FLAT --> LIMIT
```

**Diagram: im2col Encoding and Single Convolution Constraint**

### Window Calculation

For a given input size, kernel size, and stride, the number of windows is fixed and must be computed before encryption:

```
# From Tutorial 4
enc_x, windows_nb = ts.im2col_encoding(
    context, data.view(28, 28).tolist(), 
    kernel_shape[0],  # 7
    kernel_shape[1],  # 7
    stride            # 3
)
assert windows_nb == 64  # For 28×28 input, 7×7 kernel, stride 3
```

The formula for window count in one dimension: `windows = (input_size - kernel_size) / stride + 1`

* Horizontal: `(28 - 7) / 3 + 1 = 8`
* Vertical: `(28 - 7) / 3 + 1 = 8`
* Total windows: `8 × 8 = 64`

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

41-67](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L41-L67)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

323-328](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L323-L328)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

554-558](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L554-L558)

## Model Implementation Patterns

### PyTorch Training Model

The plain PyTorch model used for training with plaintext data:

```mermaid
classDiagram
    class ConvNet {
        +Conv2d conv1
        +Linear fc1
        +Linear fc2
        +forward(x) : tensor
    }
    class Conv2d {
        +in_channels: 1
        +out_channels: 4
        +kernel_size: 7
        +stride: 3
        +padding: 0
    }
    class Linear_fc1 {
        +in_features: 256
        +out_features: 64
    }
    class Linear_fc2 {
        +in_features: 64
        +out_features: 10
    }
    ConvNet --> Conv2d
    ConvNet --> Linear
    ConvNet --> Linear
```

**Diagram: PyTorch ConvNet Class Structure**

Implementation: [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

130-146](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L130-L146)

### TenSEAL Encrypted Model

The corresponding encrypted evaluation model that uses the trained weights:

```mermaid
classDiagram
    class EncConvNet {
        +list conv1_weight
        +list conv1_bias
        +list fc1_weight
        +list fc1_bias
        +list fc2_weight
        +list fc2_bias
        +forward(enc_x, windows_nb) : CKKSVector
        +call(*args, **kwargs)
    }
    class CKKSVector {
        +conv2d_im2col(kernel, windows_nb)
        +square_()
        +mm(weight)
        +pack_vectors(channels)
        +decrypt()
    }
    EncConvNet --> CKKSVector : operates on
```

**Diagram: EncConvNet Class Structure**

### Weight Extraction and Formatting

The `EncConvNet` constructor extracts weights from the trained PyTorch model and reformats them for HE operations:

| Layer | PyTorch Format | TenSEAL Format | Transformation |
| --- | --- | --- | --- |
| `conv1.weight` | `[out_channels, in_channels, H, W]` | `list[list[list]]` of `[out_channels, H, W]` | `.view().tolist()` |
| `conv1.bias` | `[out_channels]` | `list` | `.tolist()` |
| `fc1.weight` | `[out_features, in_features]` | Transposed `list[list]` | `.T.tolist()` |
| `fc1.bias` | `[out_features]` | `list` | `.tolist()` |

The linear layer weights are transposed because TenSEAL's `.mm()` method performs vector-matrix multiplication (not matrix-vector), requiring the weight matrix to be transposed.

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

280-293](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L280-L293)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

577-626](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L577-L626)

## Architecture Design Guidelines

### Model Size Constraints

When designing HE-compatible CNNs, follow these guidelines:

| Design Aspect | Constraint | Recommendation |
| --- | --- | --- |
| **Convolution layers** | Maximum 1 | Place single conv layer first; use larger kernels if needed |
| **Output channels** | Limited by ciphertext size | 4-16 channels typical; requires packing operation |
| **Hidden layer size** | Trade-off with computation time | 64-256 neurons; affects vector-matrix multiplication cost |
| **Total layers** | Limited by multiplicative depth | 2-3 layers typical with square activation |
| **Kernel size** | Larger kernels need more windows | 5×5 to 9×9 typical; balance receptive field vs window count |
| **Stride** | Affects window count | Larger stride (3-5) reduces windows, improves performance |

### Parameter Selection for ConvMNIST

The Tutorial 4 model uses carefully chosen parameters to achieve 97% accuracy:

```
# From Tutorial 4, lines 392-408
bits_scale = 26

context = ts.context(
    ts.SCHEME_TYPE.CKKS,
    poly_modulus_degree=8192,
    coeff_mod_bit_sizes=[31, 26, 26, 26, 26, 26, 26, 31]
    #                     ^   ^^^^^^^^^^^^^^^^^^^^^^  ^
    #                     |   6 middle primes for     |
    #                     |   6 multiplications       |
    #                  first                        last
)

context.global_scale = pow(2, 26)
context.generate_galois_keys()  # Required for conv2d_im2col
```

**Rationale:**

* **6 middle primes** (26 bits each): Supports 6 multiplicative depth operations
* **First/last primes** (31 bits): Provide 5 bits (31-26) for integer part, sufficient for output range
* **Scale 2^26**: Balances precision (fractional part) with computation stability
* **poly_modulus_degree=8192**: Minimum degree for 128-bit security with this coefficient modulus size
* **Galois keys**: Required for rotation operations in `conv2d_im2col`

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

373-409](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L373-L409)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

527-541](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L527-L541)

## Performance and Accuracy Trade-offs

### Computational Cost

For the ConvMNIST model on a personal computer (Intel i7-3612QM @ 2.10GHz):

| Metric | Value | Notes |
| --- | --- | --- |
| **Inference time** | ~2 seconds per image | Encrypted evaluation |
| **Encrypted input size** | ~476 KB | After im2col encoding |
| **Encrypted output size** | ~70 KB | 10 logits encrypted |
| **Context size** | 78B to 87MB | Depends on galois keys inclusion |

### Accuracy Comparison

| Model Type | Test Accuracy | Test Loss |
| --- | --- | --- |
| **Plain PyTorch** | 97% (9777/10000) | 0.099 |
| **Encrypted TenSEAL** | 97% (9748/10000) | 0.136 |
| **Accuracy difference** | -0.29% (29 examples) | - |

The minimal accuracy degradation demonstrates that the approximation error from CKKS encryption is well-controlled with proper parameter selection.

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

453-456](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L453-L456)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

187-252](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L187-L252)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

419-447](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L419-L447)

## Architectural Limitations and Future Directions

### Current Limitations

```mermaid
flowchart TD

subgraph Workarounds ["Workarounds"]
end

subgraph Architectural_Limitations ["Architectural Limitations"]
end

L1["Single Convolution Layerim2col encoding is fixed"]
L2["No Pooling OperationsMax pooling requires comparisons"]
L3["No Batch NormalizationRequires division operations"]
L4["Limited Non-linearityPolynomial approximations only"]
L5["Shallow NetworksMultiplicative depth constraint"]
W1["Use larger kernelsand strides"]
W2["Average pooling may be approximatedwith plain multiplication"]
W3["Use batch norm during trainingfold into weights for inference"]
W4["Square activationor low-degree polynomials"]
W5["Careful parameter selectionminimize depth per layer"]

    L1 --> W1
    L2 --> W2
    L3 --> W3
    L4 --> W4
    L5 --> W5
```

**Diagram: Architectural Limitations and Practical Workarounds**

### Design Trade-off Summary

The core trade-off in HE-compatible CNN design is balancing:

1. **Model expressiveness** (depth, width, non-linearity) vs **Multiplicative depth budget**
2. **Accuracy** (more layers/neurons) vs **Computational cost** (inference time)
3. **Flexibility** (multiple convolutions) vs **Practical constraints** (im2col encoding)
4. **Security level** (larger parameters) vs **Performance and communication overhead**

The ConvMNIST architecture represents a carefully optimized point in this trade-off space, achieving 97% accuracy with practical inference times (~2 seconds) while maintaining 128-bit security.

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

1-81](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L1-L81)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

501-626](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L501-L626)