# Encrypted Neural Networks

> **Relevant source files**
> * [Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb)
> * [Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)

## Purpose and Scope

This page introduces encrypted neural network inference using TenSEAL, focusing on convolutional neural networks (CNNs) that can evaluate encrypted inputs while maintaining model weights in plaintext. This architecture enables privacy-preserving inference where the server never observes the client's input data or intermediate computations.

For detailed information on specific topics:

* CNN architecture design considerations for homomorphic encryption: see [CNN Architecture Design for HE](/pfsongzw/TenSEAL/6.2.1-cnn-architecture-design-for-he)
* Technical details on convolution operations: see [Encrypted Convolution Operations](/pfsongzw/TenSEAL/6.2.2-encrypted-convolution-operations)
* Client-server deployment patterns: see [Client-Server Deployment](/pfsongzw/TenSEAL/6.2.3-client-server-deployment)
* Encrypted logistic regression (simpler ML model): see [Encrypted Logistic Regression](/pfsongzw/TenSEAL/6.1-encrypted-logistic-regression)

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

1-39](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L1-L39)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

1-18](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L1-L18)

## What are Encrypted Neural Networks

Encrypted neural networks in TenSEAL are neural network models that can perform inference on encrypted inputs using the CKKS homomorphic encryption scheme. The model weights remain in plaintext, but all input data and intermediate activations are encrypted throughout the computation. This enables a privacy-preserving inference scenario where:

* The client encrypts their sensitive input data
* The server evaluates the model on the encrypted input without learning anything about the data
* The encrypted result is returned to the client for decryption

TenSEAL provides tensor operations compatible with CKKS encryption, allowing neural networks to be implemented using familiar PyTorch-like APIs.

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

501-512](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L501-L512)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

24-80](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L24-L80)

## Model Architecture Overview

TenSEAL demonstrates encrypted neural networks using a CNN for MNIST digit classification. The architecture is carefully designed to work within the constraints of homomorphic encryption, particularly the limited multiplicative depth supported by CKKS.

### Plain PyTorch Model

The `ConvNet` class implements a simple CNN with three layers:

| Layer | Type | Configuration |
| --- | --- | --- |
| Conv1 | Convolution | 1→4 channels, 7×7 kernel, stride 3 |
| Activation 1 | Square | x² activation function |
| FC1 | Linear | 256→64 units |
| Activation 2 | Square | x² activation function |
| FC2 | Linear | 64→10 units (output) |

The model uses square activation functions (x²) instead of ReLU or sigmoid because they require only a single homomorphic multiplication, whereas approximating non-polynomial activations would consume more multiplicative depth.

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

130-146](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L130-L146)

### Encrypted TenSEAL Model

The `EncConvNet` class wraps the trained PyTorch model and reimplements the forward pass using TenSEAL's encrypted operations:

```mermaid
flowchart TD

subgraph Encrypted_Operations ["Encrypted Operations"]
end

subgraph Encrypted_TenSEAL_Model ["Encrypted TenSEAL Model"]
end

subgraph Plain_PyTorch_Model ["Plain PyTorch Model"]
end

PM["ConvNettorch.nn.Module"]
PM_CONV["conv1: Conv2d(1,4,7,3)"]
PM_FC1["fc1: Linear(256,64)"]
PM_FC2["fc2: Linear(64,10)"]
EM["EncConvNet"]
EM_WEIGHTS["Extract weightsconv1_weight, conv1_biasfc1_weight, fc1_biasfc2_weight, fc2_bias"]
EM_FORWARD["forward(enc_x, windows_nb)"]
OP_CONV["conv2d_im2col()"]
OP_PACK["pack_vectors()"]
OP_SQUARE["square_()"]
OP_MM["mm()"]

    PM --> PM
    EM --> EM
```

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

280-314](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L280-L314)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

577-626](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L577-L626)

## Encrypted Inference Pipeline

The complete encrypted inference workflow involves several stages coordinated between client and server:

```mermaid
sequenceDiagram
  participant Client
  participant PlainModel
  participant EncModel
  participant Context

  Note over PlainModel: Training Phase (Plain)
  Client->Context: Train on MNIST dataset
  Client->Context: Achieve ~97% accuracy
  Note over Client,Context: Client Setup
  Context->Client: Create CKKS context
  PlainModel->EncModel: poly_mod=8192, scale=2^26
  Client->EncModel: Generate galois keys
  EncModel->Client: Load test image (28×28)
  Client->Context: im2col_encoding()
  Note over EncModel: Server Setup
  Note over EncModel,Context: Encrypted Evaluation
  Note over Client: Result Processing
```

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

317-362](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L317-L362)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

664-753](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L664-L753)

## Key Classes and Components

### ConvNet Class

The `ConvNet` class is a standard PyTorch neural network used for training on plaintext data. It defines the model architecture with three learnable layers and square activation functions.

**Location:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

130-146](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L130-L146)

**Key attributes:**

* `conv1`: Convolutional layer (1→4 channels, 7×7 kernel, stride 3)
* `fc1`: First fully connected layer (256→64)
* `fc2`: Output layer (64→10)

### EncConvNet Class

The `EncConvNet` class wraps a trained `ConvNet` and provides an encrypted evaluation interface using TenSEAL operations.

**Location:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

280-314](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L280-L314)

**Initialization:** Extracts and stores weights from the PyTorch model as plain Python lists:

```
# Weight extraction pattern
self.conv1_weight = torch_nn.conv1.weight.data.view(
    torch_nn.conv1.out_channels, torch_nn.conv1.kernel_size[0],
    torch_nn.conv1.kernel_size[1]
).tolist()
```

**Forward method:** Implements encrypted inference using TenSEAL operations:

* `conv2d_im2col()`: Performs convolution on encrypted input
* `pack_vectors()`: Combines multiple encrypted channels
* `square_()`: In-place squaring for activation
* `mm()`: Matrix multiplication for fully connected layers

### Context Configuration

The CKKS context must be configured to support the required multiplicative depth (6 multiplications for this model):

| Parameter | Value | Purpose |
| --- | --- | --- |
| `poly_modulus_degree` | 8192 | Security and capacity |
| `coeff_mod_bit_sizes` | [31,26,26,26,26,26,26,31] | 6 middle primes for depth 6 |
| `global_scale` | 2²⁶ | Precision (26 bits) |
| Galois keys | Required | For ciphertext rotations |

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

392-408](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L392-L408)

## Encrypted Operations

The encrypted neural network uses four primary TenSEAL operations:

### conv2d_im2col

Performs a single 2D convolution on an encrypted vector that has been pre-encoded using `im2col_encoding`. This operation:

* Takes an encrypted input and a plain kernel
* Returns an encrypted output for one channel
* Requires the number of windows as a parameter

```
# Used for each convolutional kernel
y = enc_x.conv2d_im2col(kernel, windows_nb) + bias
```

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

296-300](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L296-L300)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

594-598](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L594-L598)

For technical details, see [Encrypted Convolution Operations](/pfsongzw/TenSEAL/6.2.2-encrypted-convolution-operations).

### pack_vectors

Combines multiple encrypted vectors (e.g., from different convolution channels) into a single flattened encrypted vector:

```
enc_x = ts.CKKSVector.pack_vectors(enc_channels)
```

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

302](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L302-L302)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

599](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L599-L599)

### square_

Performs in-place squaring of an encrypted vector, used as the activation function:

```
enc_x.square_()  # x = x²
```

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

304-308](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L304-L308)

### mm

Performs vector-matrix multiplication between an encrypted vector and a plain matrix, implementing fully connected layers:

```
enc_x = enc_x.mm(self.fc1_weight) + self.fc1_bias
```

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

306-310](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L306-L310)

For implementation details of the diagonal method used, see [Advanced Operations](/pfsongzw/TenSEAL/4.3-advanced-operations).

## Multiplicative Depth Analysis

The CNN architecture requires exactly 6 homomorphic multiplications:

```mermaid
flowchart TD

Input["Encrypted InputDepth: 0"]
Conv["Convolution(4 kernels)Depth: 1"]
Act1["Square ActivationDepth: 2"]
FC1["Linear Layer 1Depth: 3"]
Act2["Square ActivationDepth: 4"]
FC2["Linear Layer 2Depth: 5"]
Output["Encrypted OutputDepth: 6"]

    Input --> Conv
    Conv --> Act1
    Act1 --> FC1
    FC1 --> Act2
    Act2 --> FC2
    FC2 --> Output
```

Each multiplication consumes one level from the coefficient modulus chain. The context must have at least 6 middle primes to support this depth, plus two edge primes for special purposes.

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

80](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L80-L80)

 [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

376-383](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L376-L383)

## Input Encoding

Before encryption, the 28×28 MNIST image must be encoded using `im2col_encoding` to prepare it for the convolution operation:

```
x_enc, windows_nb = ts.im2col_encoding(
    context, data.view(28, 28).tolist(), 
    kernel_height=7, kernel_width=7, stride=3
)
```

This encoding:

* Transforms the 2D image into a format compatible with the `conv2d_im2col` operation
* Returns the encoded encrypted vector and the number of windows (64 for this configuration)
* Must be done before encryption as the client-side pre-processing step

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

325-328](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L325-L328)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

555-558](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L555-L558)

For details on the im2col technique, see [Encrypted Convolution Operations](/pfsongzw/TenSEAL/6.2.2-encrypted-convolution-operations).

## Model Accuracy and Performance

### Accuracy Comparison

| Model | Test Accuracy | Notes |
| --- | --- | --- |
| Plain ConvNet | 97% | 9777/10000 correct |
| EncConvNet | 97% | 9748/10000 correct |

The encrypted model achieves nearly identical accuracy to the plain model, with minimal degradation due to CKKS approximation errors.

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

208-440](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L208-L440)

### Performance Metrics

| Metric | Value | Notes |
| --- | --- | --- |
| Inference time | ~2 seconds | Per encrypted sample on Intel i7-3612QM @ 2.10GHz |
| Encrypted input size | ~476 KB | Serialized CKKSVector |
| Encrypted output size | ~70 KB | Serialized CKKSVector |
| Context size | 78B - 87MB | Depends on galois keys inclusion |

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

453-456](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L453-L456)

### Testing Infrastructure

The `enc_test` function provides a testing harness for encrypted evaluation:

**Location:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

317-362](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L317-L362)

**Process:**

1. Load test images one at a time
2. Encode and encrypt each image using `im2col_encoding`
3. Perform encrypted evaluation with `enc_model`
4. Decrypt the result
5. Compute loss and accuracy metrics

## Usage Example

Complete workflow for encrypted CNN inference:

```
# 1. Train plain model
model = ConvNet()
criterion = torch.nn.CrossEntropyLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
model = train(model, train_loader, criterion, optimizer, n_epochs=10)

# 2. Create TenSEAL context
context = ts.context(
    ts.SCHEME_TYPE.CKKS,
    poly_modulus_degree=8192,
    coeff_mod_bit_sizes=[31, 26, 26, 26, 26, 26, 26, 31]
)
context.global_scale = pow(2, 26)
context.generate_galois_keys()

# 3. Create encrypted model wrapper
enc_model = EncConvNet(model)

# 4. Prepare input (client-side)
x_enc, windows_nb = ts.im2col_encoding(
    context, image_28x28, 7, 7, 3
)

# 5. Encrypted evaluation (server-side)
enc_output = enc_model(x_enc, windows_nb)

# 6. Decrypt and post-process (client-side)
output = enc_output.decrypt()
prediction = torch.argmax(torch.softmax(torch.tensor(output), 0))
```

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

114-446](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L114-L446)

## Design Constraints and Considerations

### Activation Functions

The model uses square activation (x²) instead of ReLU or sigmoid because:

* Polynomial functions can be evaluated homomorphically
* Square requires only 1 multiplication
* Non-polynomial activations require approximation with high-degree polynomials, consuming more depth

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

24-77](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L24-L77)

See [CNN Architecture Design for HE](/pfsongzw/TenSEAL/6.2.1-cnn-architecture-design-for-he) for more design considerations.

### Single Convolution Limitation

The `im2col_encoding` pre-processing step fixes the input layout for a specific convolution configuration. This means:

* Only one convolutional layer can be used
* Multiple kernels in that layer are supported via repeated `conv2d_im2col` calls
* Subsequent layers must be linear (fully connected)

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

40-43](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L40-L43)

### Parameter Selection

Choosing encryption parameters requires balancing:

* **Security:** 128-bit security level with poly_modulus_degree=8192
* **Depth:** 6 middle primes for 6 multiplications
* **Precision:** 26-bit scale for acceptable accuracy
* **Performance:** Larger parameters increase computation time

**Sources:** [Tutorial 4 - Encrypted Convolution on MNIST.ipynb

376-383](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L376-L383)

For comprehensive parameter selection guidance, see [Parameter Selection and Performance](/pfsongzw/TenSEAL/5-parameter-selection-and-performance).

## Related Models

### ConvMNIST (Tutorial 2)

Tutorial 2 demonstrates a similar architecture called `ConvMNIST`:

**Location:** [Tutorial 2 - Working with Approximate Numbers.ipynb

577-626](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L577-L626)

**Differences from Tutorial 4:**

* Used as a server-side model accepting serialized context and ciphertext
* Includes `prepare_input` static method for deserialization
* Uses slightly different parameter configuration (scale=2²¹)
* Demonstrates client-server communication patterns

This model illustrates the same concepts with emphasis on deployment architecture covered in [Client-Server Deployment](/pfsongzw/TenSEAL/6.2.3-client-server-deployment).

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

564-753](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L564-L753)