# Encrypted Convolution Operations

> **Relevant source files**
> * [Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb)
> * [Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)

## Purpose and Scope

This page provides a technical deep dive into how TenSEAL implements 2D convolution operations on encrypted data using the CKKS scheme. It covers the im2col encoding technique, window calculation, kernel application through multiply-rotate-sum algorithms, and vector packing for multi-channel outputs.

For architectural considerations when designing HE-compatible CNNs, see [CNN Architecture Design for HE](/pfsongzw/TenSEAL/6.2.1-cnn-architecture-design-for-he). For deployment patterns using these operations, see [Client-Server Deployment](/pfsongzw/TenSEAL/6.2.3-client-server-deployment). For general encrypted operations, see [Advanced Operations](/pfsongzw/TenSEAL/4.3-advanced-operations).

---

## The im2col Convolution Technique

### Overview

Standard 2D convolution cannot be directly computed on encrypted data due to the limitations of homomorphic encryption operations. TenSEAL uses the **image-to-column (im2col)** technique, which transforms 2D convolution into a single matrix multiplication operation. This transformation is critical because matrix multiplication can be efficiently implemented using the diagonal method on encrypted CKKS vectors.

### Key Constraint

The im2col technique requires arranging the input matrix elements in a specific way before encryption. Since encrypted ciphertexts cannot be easily rearranged, **this encoding must be done as a pre-processing step before encryption**. This means:

* Only a single convolution layer can be performed per encrypted input
* The input must be encoded specifically for the expected kernel size and stride
* Multiple convolution layers require decrypt-encode-encrypt cycles

### im2col Transformation

```

```

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

45-66](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L45-L66)

---

## Pre-Encryption Encoding with im2col_encoding

### Function Signature

The `im2col_encoding` function prepares a plaintext image for encrypted convolution:

```
ts.im2col_encoding(context, input_matrix, kernel_height, kernel_width, stride)
```

**Returns:** `(encrypted_vector, windows_nb)` tuple where:

* `encrypted_vector`: A `CKKSVector` containing the encoded and encrypted input
* `windows_nb`: Integer count of convolution windows (needed for the convolution operation)

### Window Calculation

For an input image of size `H x W`, kernel size `KH x KW`, and stride `S`:

| Parameter | Formula |
| --- | --- |
| **Output Height** | `(H - KH) // S + 1` |
| **Output Width** | `(W - KW) // S + 1` |
| **Number of Windows** | `output_height * output_width` |

For MNIST examples (28×28 images, 7×7 kernel, stride=3):

* Output dimensions: `(28-7)//3 + 1 = 8`
* Windows: `8 * 8 = 64`

### Encoding Process

```mermaid
flowchart TD

subgraph Encryption ["Encryption"]
end

subgraph Encoded_Matrix ["Encoded Matrix"]
end

subgraph Vertical_Scan ["Vertical Scan"]
end

subgraph Window_Extraction ["Window Extraction"]
end

subgraph Input_Image_28x28 ["Input Image 28x28"]
end

PIXEL["Original Pixelsrow-major order"]
W1["Window 17x7 region"]
W2["Window 27x7 region"]
W3["Window 37x7 region"]
WDOT["..."]
W64["Window 647x7 region"]
COL1["Column vectorfrom Window 149 elements"]
COL2["Column vectorfrom Window 249 elements"]
COL3["Column vectorfrom Window 349 elements"]
COLDOT["..."]
COL64["Column vectorfrom Window 6449 elements"]
ENCODED["Matrix: 49 x 64Each column = one windowEncoded using vertical scan"]
CIPHERTEXT["CKKSVectorEncrypted representationof the matrix"]

    PIXEL --> W1
    PIXEL --> W2
    PIXEL --> W3
    PIXEL --> W64
    W1 --> COL1
    W2 --> COL2
    W3 --> COL3
    W64 --> COL64
    COL1 --> ENCODED
    COL2 --> ENCODED
    COL3 --> ENCODED
    COL64 --> ENCODED
    ENCODED --> CIPHERTEXT
```

**Key Implementation Detail:** The matrix is encoded using vertical scan, meaning each window's pixels are read column-by-column and stacked into the encoded matrix.

### Code Example

[Tutorial 2 - Working with Approximate Numbers.ipynb

555-558](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L555-L558)

[Tutorial 4 - Encrypted Convolution on MNIST.ipynb

324-329](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L324-L329)

```
# Client-side encoding before sending to server
x_enc, windows_nb = ts.im2col_encoding(
    context, 
    data.view(28, 28).tolist(),  # Input as 2D list
    7,  # kernel_height
    7,  # kernel_width
    3   # stride
)
# windows_nb will be 64 for MNIST with these parameters
```

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

555-558](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L555-L558)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

324-329](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L324-L329)

---

## Encrypted Convolution Execution with conv2d_im2col

### Method Signature

The `conv2d_im2col` method of `CKKSVector` performs the actual convolution on encrypted data:

```
encrypted_output = encrypted_vector.conv2d_im2col(kernel, windows_nb)
```

**Parameters:**

* `kernel`: Plaintext kernel as a 2D list (e.g., 7×7 filter weights)
* `windows_nb`: Number of windows returned from `im2col_encoding`

**Returns:** A `CKKSVector` containing one encrypted value per window

### Kernel Preparation

The kernel must be flattened and replicated to match the encoded input structure:

| Step | Description | Dimension |
| --- | --- | --- |
| **Original Kernel** | 2D filter weights | `KH x KW` |
| **Flatten** | Convert to 1D vector | `KH*KW x 1` |
| **Replicate** | Repeat each element `windows_nb` times | `(KH*KW*windows_nb) x 1` |

For a 7×7 kernel with 64 windows:

* Flattened size: 49 elements
* After replication: Each of the 49 elements appears 64 times

### Multiply-Rotate-Sum Algorithm

```mermaid
flowchart TD

subgraph Step_3_Result_Extraction ["Step 3: Result Extraction"]
end

subgraph Step_2_Rotate_and_Sum ["Step 2: Rotate and Sum"]
end

subgraph Step_1_Elementwise_Multiplication ["Step 1: Element-wise Multiplication"]
end

ENC["Encrypted Matrix49x64 in CKKSVector"]
FLAT["Flattened Kernel49 elements replicated64 times each"]
MUL["Ciphertext-PlaintextMultiplication"]
PROD["Product VectorEach position = pixel * weight"]
PROD2["Product Vector"]
ROT1["Rotate left by offset_1Add to accumulator"]
ROT2["Rotate left by offset_2Add to accumulator"]
ROT3["Rotate left by offset_3Add to accumulator"]
ROTDOT["..."]
ROTLOG["log2(windows_nb)rotation operations"]
RESULT["Output CKKSVector64 values(one per window)"]
NOTE["Algorithm Complexity:1 multiplication+ log2(n) rotationswhere n = windows_nb"]

    ENC --> MUL
    FLAT --> MUL
    MUL --> PROD
    PROD2 --> ROT1
    ROT1 --> ROT2
    ROT2 --> ROT3
    ROT3 --> ROTDOT
    ROTDOT --> ROTLOG
    ROTLOG --> RESULT
    PROD --> PROD2
    RESULT --> NOTE
```

The rotate-and-sum operations aggregate all products belonging to the same window. This is necessary because the element-wise multiplication produces a flat vector where elements from different windows are interleaved. The rotations and summations group them together.

### Complexity Analysis

| Operation | Count | Notes |
| --- | --- | --- |
| **Ciphertext-Plaintext Multiplication** | 1 | Single operation for all windows |
| **Ciphertext Rotations** | `log₂(windows_nb)` | For 64 windows: 6 rotations |
| **Total Multiplicative Depth** | 1 | Only the initial multiplication |

**Critical:** Rotations require Galois keys but do not consume multiplicative depth.

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

593-609](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L593-L609)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

295-311](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L295-L311)

---

## Multi-Kernel Convolution and Vector Packing

### Processing Multiple Channels

Convolutional layers typically use multiple kernels to extract different features. Each kernel must be applied separately to the same encrypted input:

```mermaid
flowchart TD

subgraph Vector_Packing ["Vector Packing"]
end

subgraph Kernel_4_Processing ["Kernel 4 Processing"]
end

subgraph Kernel_3_Processing ["Kernel 3 Processing"]
end

subgraph Kernel_2_Processing ["Kernel 2 Processing"]
end

subgraph Kernel_1_Processing ["Kernel 1 Processing"]
end

subgraph Input ["Input"]
end

ENC_INPUT["Encrypted InputCKKSVectorim2col encoded"]
K1["Kernel 17x7 weights"]
CONV1["conv2d_im2colkernel_1, windows_nb"]
OUT1["Output Channel 1CKKSVector64 values"]
BIAS1[""]
K2["Kernel 27x7 weights"]
CONV2["conv2d_im2colkernel_2, windows_nb"]
OUT2["Output Channel 2CKKSVector64 values"]
BIAS2[""]
K3["Kernel 37x7 weights"]
CONV3["conv2d_im2colkernel_3, windows_nb"]
OUT3["Output Channel 3CKKSVector64 values"]
BIAS3[""]
K4["Kernel 47x7 weights"]
CONV4["conv2d_im2colkernel_4, windows_nb"]
OUT4["Output Channel 4CKKSVector64 values"]
BIAS4[""]
PACK["CKKSVector.pack_vectorschannels"]
PACKED["Single CKKSVector256 values(64 per channel)"]
NOTE["Result: All channelsflattened into oneencrypted vector"]

    K1 --> CONV1
    CONV1 --> OUT1
    OUT1 --> BIAS1
    K2 --> CONV2
    CONV2 --> OUT2
    OUT2 --> BIAS2
    K3 --> CONV3
    CONV3 --> OUT3
    OUT3 --> BIAS3
    K4 --> CONV4
    CONV4 --> OUT4
    OUT4 --> BIAS4
    BIAS1 --> PACK
    BIAS2 --> PACK
    BIAS3 --> PACK
    BIAS4 --> PACK
    PACK --> PACKED
    PACKED --> NOTE
```

### The pack_vectors Static Method

After computing all channel outputs, `CKKSVector.pack_vectors` combines them into a single ciphertext:

```
enc_channels = []
for kernel, bias in zip(self.conv1_weight, self.conv1_bias):
    y = enc_x.conv2d_im2col(kernel, windows_nb) + bias
    enc_channels.append(y)

# Pack all channels into a single flattened vector
enc_x = ts.CKKSVector.pack_vectors(enc_channels)
```

**Memory Layout After Packing:**

For 4 kernels with 64 windows each:

```
[Ch1_Window1, Ch1_Window2, ..., Ch1_Window64, 
 Ch2_Window1, Ch2_Window2, ..., Ch2_Window64,
 Ch3_Window1, Ch3_Window2, ..., Ch3_Window64,
 Ch4_Window1, Ch4_Window2, ..., Ch4_Window64]
```

Total: 256 useful slots in a single `CKKSVector`

**Performance Benefit:** Packing enables the subsequent fully-connected layer to process all channels with a single vector-matrix multiplication instead of multiple operations.

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

593-609](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L593-L609)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

295-311](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L295-L311)

---

## Complete Convolution Implementation

### Code Structure in ConvMNIST/EncConvNet

```mermaid
flowchart TD

subgraph Subsequent_Layers ["Subsequent Layers"]
end

subgraph ServerSide_Model_forward_Method ["Server-Side Model forward Method"]
end

subgraph Client_Preparation ["Client Preparation"]
end

PLAIN["Plain Image28x28 matrix"]
ENCODE["ts.im2col_encodingcontext, image,7, 7, 3"]
ENC_VEC["Encrypted Vectorwindows_nb = 64"]
ENC_INPUT["enc_x: CKKSVectorwindows_nb: int"]
LOOP["for kernel, bias inzip(conv1_weight, conv1_bias)"]
CONV_OP["y = enc_x.conv2d_im2colkernel, windows_nb"]
ADD_BIAS["y = y + bias"]
APPEND["enc_channels.append(y)"]
PACK_OP["ts.CKKSVector.pack_vectorsenc_channels"]
PACKED_OUT["Single CKKSVector256 values"]
ACT["Square Activationout.square_()"]
FC1["Fully Connected 1out.mm(fc1_weight)+ fc1_bias"]

    PLAIN --> ENCODE
    APPEND --> LOOP
    ACT --> FC1
```

### Function and Method Reference

| Entity | Type | File Location | Description |
| --- | --- | --- | --- |
| `ts.im2col_encoding` | Function | TenSEAL C++ backend | Encodes and encrypts image for convolution |
| `CKKSVector.conv2d_im2col` | Method | TenSEAL C++ backend | Performs encrypted convolution |
| `CKKSVector.pack_vectors` | Static Method | TenSEAL C++ backend | Combines multiple vectors into one |
| `ConvMNIST.forward` | Method | [Tutorial 2 <br> 593-609](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2#L593-L609) | Example usage in Tutorial 2 |
| `EncConvNet.forward` | Method | [Tutorial 4 <br> 295-311](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4#L295-L311) | Example usage in Tutorial 4 |

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

593-609](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L593-L609)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

295-311](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L295-L311)

---

## Parameter Requirements

### Context Configuration

Encrypted convolution requires specific TenSEAL context setup:

```
context = ts.context(
    ts.SCHEME_TYPE.CKKS,
    poly_modulus_degree=8192,
    coeff_mod_bit_sizes=[31, 26, 26, 26, 26, 26, 26, 31]
)
context.global_scale = pow(2, 26)
context.generate_galois_keys()  # REQUIRED for rotations
```

**Critical Requirements:**

| Parameter | Requirement | Reason |
| --- | --- | --- |
| **Galois Keys** | Must be generated | Rotation operations need these keys |
| **Multiplicative Depth** | At least 6 primes | Conv (1 mult) + activation (1 mult) + FC1 (1 mult) + activation (1 mult) + FC2 (1 mult) = 5 total, plus margin |
| **poly_modulus_degree** | 8192 or higher | Larger images or more windows require more slots |

### Example: MNIST ConvNet Requirements

From Tutorial 4:

* **Scheme:** CKKS
* **poly_modulus_degree:** 8192
* **coeff_mod_bit_sizes:** `[31, 26, 26, 26, 26, 26, 26, 31]`
* **global_scale:** 2²⁶ (26 bits)
* **Keys:** Galois keys required

This configuration supports:

* 64 convolution windows
* 4 output channels = 256 values after packing
* Subsequent fully-connected layers
* Total multiplicative depth: 6

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

392-408](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L392-L408)

---

## Performance Characteristics

### Computational Cost

For a single convolution with N windows and K kernels:

| Operation | Count per Kernel | Total for K Kernels |
| --- | --- | --- |
| **Ciphertext-Plaintext Multiplications** | 1 | K |
| **Ciphertext Rotations** | log₂(N) | K × log₂(N) |
| **Ciphertext Additions** | log₂(N) + 1 | K × (log₂(N) + 1) |

For MNIST example (64 windows, 4 kernels):

* Multiplications: 4
* Rotations: 4 × 6 = 24
* Additions: 4 × 7 = 28

### Memory and Communication

From Tutorial 4's empirical measurements:

| Object | Size | Notes |
| --- | --- | --- |
| **Encrypted Input** | ~476 KB | After `im2col_encoding` |
| **Encrypted Output** | ~70 KB | Single channel output |
| **Inference Time** | ~2 seconds | On Intel Core i7-3612QM @ 2.10GHz |

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

453-456](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L453-L456)

---

## Limitations and Constraints

### Single Convolution Restriction

**Key Limitation:** Because im2col encoding must be done before encryption, only **one convolution layer** can be performed on a single encrypted input.

**Implications:**

* Deep CNNs with multiple conv layers require:
* Client decrypts intermediate results
* Client re-encodes for next convolution
* Or: Avoid multiple convolutions entirely

**Common Workaround:** Use a single convolution followed by fully-connected layers, as demonstrated in both Tutorial 2 and Tutorial 4.

### Window Count Limitations

The number of windows affects:

* **Ciphertext slot usage:** Must fit within `poly_modulus_degree / 2` slots
* **Rotation complexity:** More windows = more rotations = slower computation
* **Precision:** More operations can accumulate noise

### Stride and Kernel Size Constraints

The client must know the exact stride and kernel size at encoding time. These cannot be changed after encryption without re-encoding the input.

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

45-66](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L45-L66)

---

## Usage Examples

### Example 1: Single Kernel Convolution

```
# Client side
ctx = ts.context(ts.SCHEME_TYPE.CKKS, 8192, 
                 coeff_mod_bit_sizes=[40, 21, 21, 21, 21, 21, 21, 40])
ctx.global_scale = 2 ** 21
ctx.generate_galois_keys()

# Encode and encrypt 28x28 image for 7x7 kernel with stride 3
enc_input, windows_nb = ts.im2col_encoding(ctx, image_28x28, 7, 7, 3)
# windows_nb = 64

# Server side
kernel = [[...]]  # 7x7 plaintext kernel
bias = 0.1

enc_output = enc_input.conv2d_im2col(kernel, windows_nb) + bias
# enc_output contains 64 encrypted values
```

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

555-558](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L555-L558)

### Example 2: Multi-Kernel with Vector Packing

```
# Server side with 4 kernels
kernels = [kernel1_7x7, kernel2_7x7, kernel3_7x7, kernel4_7x7]
biases = [bias1, bias2, bias3, bias4]

enc_channels = []
for kernel, bias in zip(kernels, biases):
    channel_output = enc_input.conv2d_im2col(kernel, windows_nb) + bias
    enc_channels.append(channel_output)

# Combine all 4 channels into single vector: 4 * 64 = 256 values
enc_combined = ts.CKKSVector.pack_vectors(enc_channels)

# Now can proceed to FC layer
enc_fc1_output = enc_combined.mm(fc1_weight) + fc1_bias
```

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

295-311](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L295-L311)

---

## Related Operations

* For general matrix multiplication on encrypted data, see [Advanced Operations](/pfsongzw/TenSEAL/4.3-advanced-operations)
* For architectural design considerations, see [CNN Architecture Design for HE](/pfsongzw/TenSEAL/6.2.1-cnn-architecture-design-for-he)
* For understanding the CKKS scheme fundamentals, see [CKKS Scheme](/pfsongzw/TenSEAL/3.3.2-ckks-scheme)
* For parameter selection guidance, see [Understanding HE Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters)
* For deployment patterns using convolution, see [Client-Server Deployment](/pfsongzw/TenSEAL/6.2.3-client-server-deployment)