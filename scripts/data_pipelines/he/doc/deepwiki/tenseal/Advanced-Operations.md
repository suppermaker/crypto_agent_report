# Advanced Operations

> **Relevant source files**
> * [Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb)
> * [Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)

## Purpose and Scope

This page documents advanced operations available in TenSEAL for encrypted data manipulation beyond basic arithmetic. These operations include matrix multiplication, convolution, and vector packing techniques specifically designed for homomorphic encryption contexts.

For basic arithmetic operations like addition, subtraction, and multiplication, see [Basic Operations](/pfsongzw/TenSEAL/4.2-basic-operations). For understanding the data structures that support these operations, see [Encrypted Vectors and Tensors](/pfsongzw/TenSEAL/4.1-encrypted-vectors-and-tensors). For automatic optimization features that work alongside these operations, see [Automatic Optimization Features](/pfsongzw/TenSEAL/4.4-automatic-optimization-features).

The operations covered here are primarily used in machine learning applications, particularly neural network inference on encrypted data, as demonstrated in the encrypted logistic regression ([Encrypted Logistic Regression](/pfsongzw/TenSEAL/6.1-encrypted-logistic-regression)) and CNN evaluation ([Encrypted Neural Networks](/pfsongzw/TenSEAL/6.2-encrypted-neural-networks)) use cases.

---

## Matrix Multiplication Operations

TenSEAL provides specialized matrix multiplication methods optimized for homomorphic encryption. These operations are essential for implementing linear layers in neural networks on encrypted data.

### Operation Variants

| Method | Description | Input Types | Use Case |
| --- | --- | --- | --- |
| `mm()` | Vector-matrix multiplication | Encrypted vector × Plain matrix | Linear layer forward pass |
| `mm_()` | In-place vector-matrix multiplication | Encrypted vector × Plain matrix | Memory-efficient linear layers |
| `matmul()` | Matrix multiplication | Encrypted matrix × Plain matrix/vector | General matrix operations |
| `matmul_plain()` | Encrypted matrix with plain vector | Encrypted matrix × Plain vector | Batch operations |
| `dot()` | Dot product | Two encrypted vectors | Vector similarity |
| `dot_plain()` | Dot product with plain | Encrypted vector × Plain vector | Weighted sums |

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

309-333](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L309-L333)

### Diagonal Method for Vector-Matrix Multiplication

The `mm()` and `matmul()` operations implement the Halevi-Shoup diagonal method, which efficiently performs vector-matrix multiplication on encrypted data using ciphertext rotations and accumulations.

```mermaid
flowchart TD

subgraph Diagonal_Method_Algorithm ["Diagonal Method Algorithm"]
end

Input["Encrypted Vector v[v₀, v₁, v₂, ..., vₙ]"]
Matrix["Plain Matrix M(n × m)"]
Init["Initialize result = 0"]
ExtractDiag["For each diagonal d(0 to n-1)"]
Rotate["Rotate v left by d slots"]
GetDiag["Extract diagonal d from M"]
Multiply["Multiply rotated v × diagonal d"]
Accumulate["Accumulate to result"]
CheckDone["More diagonals?"]
Output["Encrypted Result[r₀, r₁, ..., rₘ]"]
Note1["Complexity: O(n) operationsn rotations + n multiplications"]
Note2["Requires: Galois keysfor ciphertext rotation"]

    Input --> Init
    Matrix --> ExtractDiag
    ExtractDiag --> Rotate
    ExtractDiag --> GetDiag
    Rotate --> Multiply
    GetDiag --> Multiply
    Multiply --> Accumulate
    Accumulate --> CheckDone
    CheckDone --> ExtractDiag
    CheckDone --> Output
    Output --> Note1
    Rotate --> Note2
```

**Diagram: Vector-Matrix Multiplication using Diagonal Method**

The algorithm iterates over each diagonal of the plain matrix, multiplying it element-wise with the encrypted vector (after appropriate rotation), then accumulates the results. This requires O(n) ciphertext-plaintext multiplications and O(n) rotations, where n is the size of the encrypted vector.

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

69-74](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L69-L74)

### Usage Example

The following code pattern demonstrates matrix multiplication in an encrypted linear layer:

```
# From EncConvNet forward pass
enc_x = enc_x.mm(self.fc1_weight) + self.fc1_bias
```

Here, `enc_x` is a `CKKSVector` containing the encrypted input, `fc1_weight` is a plain list representing the weight matrix (transposed), and `fc1_bias` is a plain list for the bias vector. The `mm()` method performs the diagonal method multiplication, and the result is added to the bias using ciphertext-plaintext addition.

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

306](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L306-L306)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

604](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L604-L604)

---

## Convolution Operations

Convolution operations in TenSEAL use the image-to-column (im2col) technique, which transforms 2D convolution into matrix multiplication. This approach requires special encoding before encryption and limits convolution to a single operation per encrypted input.

### im2col Encoding Process

```mermaid
flowchart TD

subgraph Function_Call ["Function Call"]
end

subgraph PreEncryption_im2col_encoding ["Pre-Encryption: im2col_encoding"]
end

Input28x28["Input Image28×28 matrix"]
Windows["Extract sliding windowskernel_size × kernel_size"]
Flatten["Flatten each windowto column vector"]
Arrange["Arrange columnsusing vertical scan"]
Output["Encoded Vector+ windows_nb count"]
FuncCall["ts.im2col_encoding(context, image,kernel_h, kernel_w,stride)"]
Returns["Returns: (CKKSVector, int)encrypted encoded data+ number of windows"]

    Input28x28 --> Windows
    Windows --> Flatten
    Flatten --> Arrange
    Arrange --> Output
    FuncCall --> Returns
    Output --> FuncCall
```

**Diagram: im2col Encoding Preparation**

The `im2col_encoding()` function is called before encryption to prepare the input image for convolution. It extracts overlapping windows according to the kernel size and stride, flattens each window, and arranges them into a vector that can be encrypted efficiently.

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

47-53](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L47-L53)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

556-558](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L556-L558)

### Convolution Execution Flow

```mermaid
sequenceDiagram
  participant Client
  participant im2col_encoding
  participant CKKSVector
  participant conv2d_im2col
  participant Result

  Note over Client,im2col_encoding: Preparation Phase
  Client->im2col_encoding: #quot;ts.im2col_encoding(ctx, image,
  im2col_encoding->Client: kernel_h, kernel_w, stride)#quot;
  Client->conv2d_im2col: #quot;(enc_input, windows_nb)#quot;
  Note over Client,conv2d_im2col: Server-Side Execution
  conv2d_im2col->Result: #quot;enc_input.conv2d_im2col(
  Result->Client: kernel, windows_nb)#quot;
  Note over conv2d_im2col: Internal Steps
```

**Diagram: Convolution Operation Sequence**

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

54-66](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L54-L66)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

594-598](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L594-L598)

### conv2d_im2col Implementation Details

The `conv2d_im2col()` method performs convolution on pre-encoded encrypted data:

```mermaid
flowchart TD

subgraph conv2d_im2col_Algorithm ["conv2d_im2col Algorithm"]
end

EncInput["Encrypted im2col vector(contains all windows)"]
Kernel["Plain kernel(k_h × k_w)"]
WindowsNb["windows_nb parameter(number of windows)"]
Step1["Step 1: Replicate KernelEach element repeatedwindows_nb times"]
Step2["Step 2: Element-wiseMultiply encrypted vector× replicated kernel"]
Step3["Step 3: Rotate & SumSum elements withineach window"]
Result["Result: CKKSVectorwindows_nb convolution outputs"]
Complexity["Complexity:1 ciphertext-plaintext multiplication+ log₂(windows_nb) rotations"]

    EncInput --> Step1
    Kernel --> Step1
    WindowsNb --> Step1
    Step1 --> Step2
    Step2 --> Step3
    WindowsNb --> Step3
    Step3 --> Result
    Step3 --> Complexity
```

**Diagram: conv2d_im2col Internal Algorithm**

The rotation and sum step (Step 3) requires logarithmic rotations because it uses a binary tree accumulation pattern to sum elements belonging to the same window.

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

54-66](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L54-L66)

### Multi-Kernel Convolution Pattern

For convolutional layers with multiple output channels (kernels), the pattern involves iterating over each kernel:

```
# From ConvMNIST and EncConvNet implementations
enc_channels = []
for kernel, bias in zip(self.conv1_weight, self.conv1_bias):
    y = enc_x.conv2d_im2col(kernel, windows_nb) + bias
    enc_channels.append(y)
```

Each kernel produces a separate encrypted output. These outputs are later combined using `pack_vectors()`.

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

594-599](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L594-L599)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

296-301](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L296-L301)

### Encoding Parameters

| Parameter | Description | Example | Notes |
| --- | --- | --- | --- |
| `context` | TenSEALContext | `ctx` | Must have Galois keys generated |
| `input_matrix` | 2D image data | `[[...], [...], ...]` | Plain data before encryption |
| `kernel_height` | Kernel height | `7` | Must match conv layer kernel |
| `kernel_width` | Kernel width | `7` | Must match conv layer kernel |
| `stride` | Stride value | `3` | Controls window overlap |

The function returns a tuple: `(CKKSVector, int)` where the integer is `windows_nb`, the number of extracted windows.

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

556-558](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L556-L558)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

325-328](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L325-L328)

---

## Vector Packing Operations

Vector packing combines multiple encrypted vectors into a single ciphertext, which is crucial for efficiently handling multi-channel convolution outputs and preparing data for subsequent linear layers.

### pack_vectors Method

```mermaid
flowchart TD

subgraph Vector_Packing_Process ["Vector Packing Process"]
end

Input1["CKKSVector 1[a₀, a₁, ..., aₙ]"]
Input2["CKKSVector 2[b₀, b₁, ..., bₙ]"]
Input3["CKKSVector 3[c₀, c₁, ..., cₙ]"]
Input4["CKKSVector 4[d₀, d₁, ..., dₙ]"]
PackOp["ts.CKKSVector.pack_vectors([vec1, vec2, vec3, vec4])"]
Result["Single CKKSVector[a₀, a₁, ..., aₙ,b₀, b₁, ..., bₙ,c₀, c₁, ..., cₙ,d₀, d₁, ..., dₙ]"]
UseCase["Use Case: Combine convchannels into flattenedinput for linear layer"]

    Input1 --> PackOp
    Input2 --> PackOp
    Input3 --> PackOp
    Input4 --> PackOp
    PackOp --> Result
    Result --> UseCase
```

**Diagram: Vector Packing Operation**

The `pack_vectors()` static method concatenates multiple encrypted vectors into a single vector. This is particularly useful after multi-kernel convolution, where each kernel produces a separate output vector.

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

599](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L599-L599)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

302](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L302-L302)

### Usage Pattern in Neural Networks

```
# From EncConvNet forward method
# After applying convolution with multiple kernels
enc_channels = []
for kernel, bias in zip(self.conv1_weight, self.conv1_bias):
    y = enc_x.conv2d_im2col(kernel, windows_nb) + bias
    enc_channels.append(y)

# Pack all channels into single flattened vector
enc_x = ts.CKKSVector.pack_vectors(enc_channels)

# Now ready for linear layer
enc_x.square_()
enc_x = enc_x.mm(self.fc1_weight) + self.fc1_bias
```

This pattern transforms the list of per-channel outputs into a single encrypted vector containing all channels in sequence, which serves as input to the fully connected layer.

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

296-306](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L296-L306)

---

## Operation Compatibility Matrix

Different encrypted data structures support different advanced operations:

| Operation | BFVVector | CKKSVector | CKKSTensor | Notes |
| --- | --- | --- | --- | --- |
| `mm()` | ❌ | ✅ | ✅ | Vector-matrix multiplication |
| `matmul()` | ❌ | ✅ | ✅ | General matrix multiplication |
| `dot()` | ❌ | ✅ | ✅ | Dot product of two encrypted |
| `dot_plain()` | ❌ | ✅ | ✅ | Dot product with plain |
| `conv2d_im2col()` | ❌ | ✅ | ❌ | Only on CKKSVector with pre-encoding |
| `pack_vectors()` | ❌ | ✅ (static) | ❌ | Static method on CKKSVector class |

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

307-333](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L307-L333)

---

## Performance Characteristics

### Computational Complexity

| Operation | Multiplications | Rotations | Depth Consumed |
| --- | --- | --- | --- |
| `mm(n×m matrix)` | n (ct-pt) | n | 1 |
| `conv2d_im2col(w windows)` | 1 (ct-pt) | log₂(w) | 1 |
| `dot(n elements)` | n (ct-ct) | log₂(n) | 1 |
| `pack_vectors(k vectors)` | k-1 (ct-ct) | varies | 1 |

All these operations consume one level of the coefficient modulus chain due to multiplication. The `mm()` operation requires the most rotations (linear in input size), while `conv2d_im2col()` is more efficient with logarithmic rotations.

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

66-80](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L66-L80)

### Memory and Communication Costs

For a complete encrypted inference example on MNIST (as demonstrated in Tutorial 4):

* **Encrypted input size:** ~476 KB (28×28 image after im2col encoding)
* **Encrypted output size:** ~70 KB (10-element classification result)
* **Inference time:** ~2 seconds (on Intel i7-3612QM @ 2.10GHz)
* **Total multiplicative depth:** 6 operations (1 conv + 1 square + 1 linear + 1 square + 1 linear)

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

453-456](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L453-L456)

---

## Advanced Operation Requirements

### Context Configuration

All advanced operations require proper context setup:

```
# Galois keys required for rotations in mm() and conv2d_im2col()
context.generate_galois_keys()

# Relinearization keys required for ct-ct multiplications
# (automatically generated by default in TenSEAL)
```

Without Galois keys, operations that require rotation (`mm()`, `conv2d_im2col()`, `dot()`) will fail. The context must include these keys before encryption for server-side evaluation.

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

203](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L203-L203)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

408](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L408-L408)

### Precision Considerations

Advanced operations accumulate approximation errors:

* **After `mm()`**: Error increases linearly with matrix dimensions
* **After `conv2d_im2col()`**: Error depends on kernel size and window count
* **After `pack_vectors()`**: Minimal additional error (no multiplication)

The `global_scale` parameter in the context controls precision. For deep neural networks with multiple advanced operations, higher scales (e.g., 2^26) are recommended to maintain accuracy through the computation chain.

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

380-383](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L380-L383)

---

## Integration with Neural Network Layers

The following diagram shows how advanced operations map to neural network components:

```mermaid
flowchart TD

subgraph Example_CNN_Forward_Pass ["Example: CNN Forward Pass"]
end

subgraph Neural_Network_Layer_Implementations ["Neural Network Layer Implementations"]
end

ConvLayer["Convolutional Layer"]
LinearLayer["Fully Connected Layer"]
ActivationLayer["Activation Function"]
ConvImpl["Implementation:1. im2col_encoding (client)2. conv2d_im2col (server)3. pack_vectors (multi-kernel)"]
LinearImpl["Implementation:1. mm() or matmul()2. Add bias (plaintext)"]
ActImpl["Implementation:1. square_() for x²2. polyval() for polynomials"]
Input["Encrypted Input(im2col encoded)"]
Conv["conv2d_im2col()"]
Pack["pack_vectors()"]
Square1["square_()"]
FC1["mm()"]
Square2["square_()"]
FC2["mm()"]
Output["Encrypted Output"]

    ConvLayer --> ConvImpl
    LinearLayer --> LinearImpl
    ActivationLayer --> ActImpl
    Input --> Conv
    Conv --> Pack
    Pack --> Square1
    Square1 --> FC1
    FC1 --> Square2
    Square2 --> FC2
    FC2 --> Output
    ConvImpl --> Conv
    LinearImpl --> FC1
    LinearImpl --> FC2
    ActImpl --> Square1
    ActImpl --> Square2
```

**Diagram: Advanced Operations in Neural Network Context**

This pattern demonstrates how advanced operations compose to implement a complete convolutional neural network for encrypted inference, as shown in the `EncConvNet` class.

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

280-314](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L280-L314)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

577-609](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L577-L609)