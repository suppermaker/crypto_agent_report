# Machine Learning Applications

> **Relevant source files**
> * [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)
> * [Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb)
> * [Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)

## Purpose and Scope

This page introduces the privacy-preserving machine learning use cases implemented with TenSEAL, demonstrating how to perform encrypted training and evaluation using homomorphic encryption. It covers the general architectural patterns, workflow, and key considerations for building machine learning systems that operate on encrypted data.

For detailed parameter selection and performance tuning, see [Parameter Selection and Performance](/pfsongzw/TenSEAL/5-parameter-selection-and-performance). For information about the CKKS encryption scheme used extensively in ML applications, see [CKKS Scheme](/pfsongzw/TenSEAL/3.3.2-ckks-scheme).

## Overview

TenSEAL enables privacy-preserving machine learning through homomorphic encryption, allowing computations on encrypted data without exposing the underlying information. The library supports two primary machine learning workflows:

1. **Encrypted Evaluation**: Model parameters remain in plaintext while input data is encrypted
2. **Encrypted Training**: Both data and intermediate computations are encrypted, with periodic decrypt-update-encrypt cycles

Both workflows leverage the CKKS scheme for approximate arithmetic over real numbers, which is essential for machine learning operations involving floating-point values.

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

1-17](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L1-L17)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

1-40](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L1-L40)

## Machine Learning Workflow Architecture

```mermaid
flowchart TD

subgraph Model_Owner__Server ["Model Owner / Server"]
end

subgraph Data_Owner__Client ["Data Owner / Client"]
end

DATA["Raw Data"]
CTX_CREATE["TenSEALContextCreation"]
ENCRYPT["Encryptionts.ckks_vector()"]
DECRYPT["Decryption.decrypt()"]
SECRET_KEY["Secret Key(Private)"]
MODEL["Plain ModelParameters"]
FWD["Encrypted ForwardPass"]
OPERATIONS["HE Operationsdot, mm, conv2d_im2col"]
RESULT["PredictionResult"]

    DATA --> ENCRYPT
    ENCRYPT --> FWD
    MODEL --> FWD
    FWD --> OPERATIONS
    OPERATIONS --> DECRYPT
    DECRYPT --> RESULT
```

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

234-389](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L234-L389)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

664-754](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L664-L754)

## Supported Use Cases

TenSEAL demonstrates two primary machine learning applications with different complexity levels and architectural requirements:

### Logistic Regression

A binary classification model demonstrating both encrypted evaluation and encrypted training workflows. The model consists of a single linear layer with sigmoid activation.

| Aspect | Details |
| --- | --- |
| **Model Class** | `LR` (plain), `EncryptedLR` (encrypted) |
| **Dataset** | Heart disease prediction (9 features) |
| **Operations** | `dot()`, polynomial evaluation for sigmoid approximation |
| **Multiplicative Depth** | Evaluation: 1, Training: 6 |
| **Key Functions** | `forward()`, `backward()`, `update_parameters()` |

For detailed implementation, see [Encrypted Logistic Regression](/pfsongzw/TenSEAL/6.1-encrypted-logistic-regression).

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

129-220](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L129-L220)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

434-500](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L434-L500)

### Convolutional Neural Networks

A multi-layer convolutional network for MNIST digit classification, demonstrating encrypted inference on image data.

| Aspect | Details |
| --- | --- |
| **Model Classes** | `ConvNet` (plain), `EncConvNet` (encrypted), `ConvMNIST` (server) |
| **Dataset** | MNIST handwritten digits (28×28 images) |
| **Architecture** | Conv2D → Square → FC1 → Square → FC2 |
| **Operations** | `conv2d_im2col()`, `mm()`, `pack_vectors()` |
| **Multiplicative Depth** | 6 |
| **Performance** | ~2 seconds per inference |

For CNN-specific details, see [Encrypted Neural Networks](/pfsongzw/TenSEAL/6.2-encrypted-neural-networks).

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

24-82](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L24-L82)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

573-626](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L573-L626)

## Key Components and Operations

### Core Classes for Encrypted ML

```mermaid
flowchart TD

subgraph Core_Operations ["Core Operations"]
end

subgraph TenSEAL_Data_Types ["TenSEAL Data Types"]
end

subgraph Encrypted_Models ["Encrypted Models"]
end

subgraph Plain_Models ["Plain Models"]
end

LR["LRtorch.nn.Module"]
ConvNet["ConvNettorch.nn.Module"]
EncryptedLR["EncryptedLR"]
EncConvNet["EncConvNet"]
ConvMNIST["ConvMNIST"]
CKKSVector["CKKSVector"]
PlainTensor["PlainTensor"]
DOT["dot()Vector dot product"]
MM["mm()Matrix multiplication"]
CONV["conv2d_im2col()Convolution"]
POLYVAL["polyval()Polynomial eval"]
PACK["pack_vectors()Channel packing"]

    LR --> EncryptedLR
    ConvNet --> EncConvNet
    ConvNet --> ConvMNIST
    EncryptedLR --> DOT
    EncryptedLR --> POLYVAL
    EncConvNet --> CONV
    EncConvNet --> MM
    EncConvNet --> PACK
    CKKSVector --> DOT
    CKKSVector --> MM
    CKKSVector --> CONV
```

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

244-277](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L244-L277)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

269-315](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L269-L315)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

573-626](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L573-L626)

### ML-Specific Operations

TenSEAL provides specialized operations for machine learning workloads:

| Operation | Method | Purpose | File Reference |
| --- | --- | --- | --- |
| **Dot Product** | `enc_x.dot(weight)` | Linear layer computation | [Tutorial 1 <br> 256](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L256-L256) |
| **Matrix Multiplication** | `enc_x.mm(weight)` | Diagonal method for vector-matrix product | [Tutorial 4 <br> 306-310](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4#L306-L310) |
| **Convolution** | `enc_x.conv2d_im2col(kernel, windows_nb)` | Image-to-column convolution | [Tutorial 4 <br> 299](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4#L299-L299) <br>  [Tutorial 2 <br> 597](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L597-L597) |
| **Polynomial Evaluation** | `enc_x.polyval([0.5, 0.197, 0, -0.004])` | Sigmoid approximation | [Tutorial 1 <br> 479](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L479-L479) |
| **Vector Packing** | `CKKSVector.pack_vectors(channels)` | Combine multiple channels | [Tutorial 4 <br> 302](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4#L302-L302) <br>  [Tutorial 2 <br> 599](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L599-L599) |

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

252-260](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L252-L260)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

295-311](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L295-L311)

## Client-Server Deployment Pattern

```mermaid
sequenceDiagram
  participant Client
  participant Context
  participant Server
  participant Model

  Note over Client: Data Preparation
  Client->Context: load_input()
  Client->Context: prepare data
  Context-->Client: create_ctx()
  Client->Server: or context()
  Server->Model: generate_galois_keys()
  Note over Client: Encryption
  Model-->Server: ts.ckks_vector(ctx, data)
  Server->Client: or ts.im2col_encoding()
  Client->Context: enc_input
  Note over Client,Server: Serialization & Transfer
  Note over Server: Encrypted Inference
  Note over Client,Server: Return Result
  Note over Client: Decryption
```

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

519-753](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L519-L753)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

286-389](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L286-L389)

### Context Management for Deployment

The TenSEAL context must be carefully managed for client-server scenarios:

```mermaid
flowchart TD

subgraph Server_Side ["Server Side"]
end

subgraph Client_Side ["Client Side"]
end

CTX_FULL["Full Context+ Secret Key"]
CTX_PUBLIC["Public Context- Secret Key"]
SERIALIZE_CTX["context.serialize()"]
DESERIALIZE["ts.context_from(bytes)"]
CHECK_KEYS["Validate galois_keys()"]
SERVER_CTX["Server ContextCan encrypt/computeCannot decrypt"]
```

**Key Methods:**

* `context.make_context_public()`: Removes secret key from context [Tutorial 2

690](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L690-L690)
* `ts.context_from(serialized_bytes)`: Deserializes context on server [Tutorial 2

614](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L614-L614)
* `context.galois_keys()`: Validates required keys are present [Tutorial 2

619](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L619-L619)

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

612-626](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L612-L626)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

676-701](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L676-L701)

## Activation Function Approximations

Homomorphic encryption schemes support addition and multiplication but not arbitrary non-linear functions. TenSEAL uses polynomial approximations for activation functions:

### Sigmoid Approximation

The CKKS scheme approximates sigmoid using a degree-3 polynomial that is accurate in the range [-5, 5]:

$$\sigma(x) \approx 0.5 + 0.197x - 0.004x^3$$

**Implementation:**

```
enc_out = enc_x.polyval([0.5, 0.197, 0, -0.004])
```

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

422-479](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L422-L479)

### Square Activation

For deeper networks, the square activation function is preferred as it requires only one multiplication:

$$f(x) = x^2$$

**Implementation:**

```
enc_x.square_()  # In-place operation
```

This is used in the CNN architecture between layers to introduce non-linearity while minimizing multiplicative depth.

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

76-80](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L76-L80)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

139-145](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L139-L145)

## Encrypted Training Workflow

For training scenarios, TenSEAL implements a decrypt-update-encrypt cycle to manage noise accumulation:

```mermaid
flowchart TD

subgraph Epoch_Loop ["Epoch Loop"]
end

ENCRYPT["encrypt(ctx)Parameters → CKKSVector"]
FORWARD["forward(enc_x)Encrypted inference"]
BACKWARD["backward(enc_x, enc_out, enc_y)Gradient accumulation"]
UPDATE["update_parameters()Apply gradients"]
DECRYPT["decrypt()CKKSVector → float"]

    ENCRYPT --> FORWARD
    FORWARD --> BACKWARD
    BACKWARD --> UPDATE
    UPDATE --> DECRYPT
    DECRYPT --> ENCRYPT
```

**Key Components:**

| Component | Purpose | File Reference |
| --- | --- | --- |
| `_delta_w`, `_delta_b` | Gradient accumulators | [Tutorial 1 <br> 445-447](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L445-L447) |
| `_count` | Number of samples processed | [Tutorial 1 <br> 447](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L447-L447) |
| `backward()` | Accumulate encrypted gradients | [Tutorial 1 <br> 454-458](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L454-L458) |
| `update_parameters()` | Apply gradients with regularization | [Tutorial 1 <br> 460-471](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L460-L471) |
| Regularization term | `0.05 * weight` keeps outputs in sigmoid range | [Tutorial 1 <br> 466](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L466-L466) |

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

439-500](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L439-L500)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

664-698](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L664-L698)

## Data Preparation for Encrypted ML

### Image Encoding with im2col

For convolutional operations, TenSEAL uses image-to-column (im2col) encoding as a preprocessing step:

```
enc_input, windows_nb = ts.im2col_encoding(
    ctx, image_matrix, kernel_height, kernel_width, stride
)
```

This operation:

1. Extracts sliding windows from the input image
2. Flattens each window into a column
3. Encrypts the resulting matrix into a single `CKKSVector`

**Parameters:**

* `kernel_height`, `kernel_width`: Convolution kernel dimensions (e.g., 7×7)
* `stride`: Step size for sliding window (e.g., 3)
* `windows_nb`: Number of windows extracted (returned value, needed for convolution)

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

556-558](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L556-L558)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

325-328](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L325-L328)

### Data Normalization Requirements

Input data must be normalized to keep intermediate values within the range where polynomial approximations remain accurate:

| Requirement | Reason | Implementation |
| --- | --- | --- |
| Standardization | Sigmoid approximation valid in [-5, 5] | `(data - mean) / std` |
| Mean=0, Std=1 | Keeps linear layer outputs bounded | [Tutorial 1 <br> 98-100](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L98-L100) |
| MNIST normalization | Mean=0.1307, Std=0.3081 | [Tutorial 2 <br> 546](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L546-L546) |

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

542-547](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L542-L547)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

544-552](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L544-L552)

## Performance Characteristics

### Computational Cost

| Use Case | Operation | Time per Sample | Notes |
| --- | --- | --- | --- |
| Logistic Regression Evaluation | Single dot product + bias | ~1-2 seconds per batch | [Tutorial 1 <br> 356](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L356-L356) |
| Logistic Regression Training | Full epoch | ~160 seconds average | 780 samples, 5 epochs [Tutorial 1 <br> 691](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L691-L691) |
| CNN Inference | Conv + 2 FC layers | ~2 seconds | Intel i7-3612QM @ 2.10GHz [Tutorial 4 <br> 455](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4#L455-L455) |

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

356-389](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L356-L389)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

669-698](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L669-L698)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

453-456](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L453-L456)

### Communication Overhead

For client-server deployments, serialized object sizes are critical:

| Object | Size | Context |
| --- | --- | --- |
| TenSEAL Context (public) | ~78B to 87MB | Varies with poly_mod_degree and galois keys [Diagram 5](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Diagram 5) |
| Encrypted MNIST Image | ~476KB | Single 28×28 image encoded with im2col [Tutorial 4 <br> 455](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4#L455-L455) |
| Encrypted CNN Output | ~70KB | 10-class prediction vector [Tutorial 4 <br> 455](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4#L455-L455) |
| Encrypted Test Set | ~334 vectors | Full test set size [Tutorial 1 <br> 319](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L319-L319) |

The context size is dominated by Galois keys when included, which are required for rotations used in convolutions and matrix multiplications.

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

453-456](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L453-L456)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

319-328](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L319-L328)

## Accuracy Considerations

Homomorphic encryption introduces approximation errors due to:

1. **Polynomial Approximations**: Sigmoid and other activation functions are approximated
2. **Fixed-Point Representation**: CKKS uses fixed-point arithmetic with limited precision
3. **Noise Accumulation**: Each operation adds small errors

### Typical Accuracy Results

| Model | Plain Accuracy | Encrypted Accuracy | Difference |
| --- | --- | --- | --- |
| Logistic Regression (Evaluation) | 70.36% | 67.37% | 2.99% [Tutorial 1 <br> 358](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L358-L358) |
| Logistic Regression (Training) | 70.36% | 70.36% | 0.00% [Tutorial 1 <br> 695](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L695-L695) |
| CNN (Evaluation) | 97% | 97% | 0% [Tutorial 4 <br> 441](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4#L441-L441) |

The minimal accuracy loss demonstrates that properly tuned encryption parameters can preserve model performance while maintaining data privacy.

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

353-389](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L353-L389)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

690-697](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L690-L697)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

422-447](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L422-L447)

## Design Considerations for HE-Friendly Models

When designing machine learning models for homomorphic encryption:

### Multiplicative Depth Constraints

Each multiplication consumes one level from the coefficient modulus. Plan operations carefully:

* Logistic Regression Evaluation: 1 multiplication (dot product)
* Logistic Regression Training: 6 multiplications (forward + backward + regularization)
* CNN: 6 multiplications (2 for conv, 1 for square, 1 for FC1, 1 for square, 1 for FC2)

See [Security vs Performance Tradeoffs](/pfsongzw/TenSEAL/5.3-security-vs-performance-tradeoffs) for parameter selection based on depth requirements.

### Activation Function Selection

| Function | Suitability | Reason |
| --- | --- | --- |
| Square | ✓ Excellent | Single multiplication, predictable noise |
| Polynomial | ✓ Good | Can be evaluated exactly, depth = degree |
| Sigmoid | ⚠ Approximate | Requires degree-3 polynomial approximation |
| ReLU | ✗ Poor | Requires comparison operations (not supported) |
| Softmax | ✗ Not supported | Apply on client after decryption |

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

26-27](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L26-L27)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

422-427](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L422-L427)

### Architectural Recommendations

1. **Prefer square activation** over sigmoid when possible to save multiplicative depth
2. **Minimize layer count** to reduce total multiplications
3. **Use larger stride values** in convolutions to reduce window count
4. **Apply non-HE-friendly operations** (like softmax) on client after decryption
5. **Regularize aggressively** to keep values within polynomial approximation ranges

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

24-80](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L24-L80)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

542-633](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L542-L633)

## Related Pages

* [Encrypted Logistic Regression](/pfsongzw/TenSEAL/6.1-encrypted-logistic-regression): Detailed logistic regression implementation
* [Encrypted Training](/pfsongzw/TenSEAL/6.1.1-encrypted-training): In-depth encrypted training workflow
* [Encrypted Evaluation](/pfsongzw/TenSEAL/6.1.2-encrypted-evaluation): Evaluation-only deployment patterns
* [Encrypted Neural Networks](/pfsongzw/TenSEAL/6.2-encrypted-neural-networks): CNN-specific implementations
* [CNN Architecture Design for HE](/pfsongzw/TenSEAL/6.2.1-cnn-architecture-design-for-he): Design patterns for HE-friendly neural networks
* [Encrypted Convolution Operations](/pfsongzw/TenSEAL/6.2.2-encrypted-convolution-operations): Convolution operation details
* [Client-Server Deployment](/pfsongzw/TenSEAL/6.2.3-client-server-deployment): Production deployment architectures
* [Parameter Selection and Performance](/pfsongzw/TenSEAL/5-parameter-selection-and-performance): Choosing encryption parameters
* [CKKS Scheme](/pfsongzw/TenSEAL/3.3.2-ckks-scheme): Understanding the underlying encryption scheme