# Machine Learning Applications

> **Relevant source files**
> * [tenseal/cpp/tensors/ckkstensor.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.cpp)
> * [tenseal/cpp/tensors/ckkstensor.h](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.h)
> * [tests/python/tenseal/tensors/test_ckks_tensor.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_ckks_tensor.py)
> * [tutorials/Tutorial 0 - Getting Started.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb)
> * [tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)
> * [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb)
> * [tutorials/Tutorial 3 - Benchmarks.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 3 - Benchmarks.ipynb)
> * [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)
> * [tutorials/assets/he-black-box.png](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/assets/he-black-box.png)
> * [tutorials/data/framingham.csv](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/data/framingham.csv)

This page documents how TenSEAL supports privacy-preserving machine learning applications through homomorphic encryption (HE). TenSEAL enables performing machine learning training and inference on encrypted data, allowing sensitive information to remain protected throughout the entire computation process. For general information about homomorphic encryption in TenSEAL, see [Overview](/OpenMined/TenSEAL/1-overview) and [Homomorphic Encryption Schemes](/OpenMined/TenSEAL/2.1-homomorphic-encryption-schemes).

## Encrypted Machine Learning Overview

Privacy-preserving machine learning with homomorphic encryption allows computations on encrypted data without decryption. This enables scenarios where sensitive data can be processed while maintaining privacy. TenSEAL supports this through:

1. **Encrypted Tensor Operations**: Matrix multiplication, convolution, and other operations essential for ML models
2. **Activation Function Approximations**: Polynomial approximations of common activation functions
3. **Full ML Workflows**: Training and inference with data encrypted end-to-end

```mermaid
flowchart TD

subgraph Model_OwnerService_Provider ["Model Owner/Service Provider"]
end

subgraph Data_Owner ["Data Owner"]
end

Data["Private Data"]
Enc["Encryption"]
ML["ML Model"]
HE["Homomorphic Computation"]
Results["Encrypted Results"]

    Data --> Enc
    Enc --> HE
    ML --> HE
    HE --> Results
    Results --> Data
```

Sources: [tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)

## Supported ML Operations

TenSEAL provides a set of homomorphic operations that enable various machine learning algorithms. These operations are primarily implemented in the `CKKSTensor` class.

### Basic Arithmetic Operations

TenSEAL supports element-wise operations on encrypted tensors:

* Addition: `add_inplace`, `add_plain_inplace`
* Subtraction: `sub_inplace`, `sub_plain_inplace`
* Multiplication: `mul_inplace`, `mul_plain_inplace`
* Negation: `negate_inplace`
* Power: `power_inplace`

These operations can be performed between two encrypted tensors or between an encrypted tensor and plaintext.

```

```

Sources: [tenseal/cpp/tensors/ckkstensor.h L32-L52](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.h#L32-L52)

 [tenseal/cpp/tensors/ckkstensor.cpp L152-L349](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.cpp#L152-L349)

### Linear Algebra Operations

For more complex ML computations, TenSEAL implements:

* Matrix Multiplication: `matmul_inplace`, `matmul_plain_inplace`
* Dot Product: `dot_inplace`, `dot_plain_inplace`
* Sum: `sum_inplace`, `sum_batch_inplace`

```mermaid
flowchart TD

subgraph Matrix_Multiplication_Implementation ["Matrix Multiplication Implementation"]
end

Input["Encrypted Vector"]
InnerProductOp["Inner Product Operation"]
MatrixRows["Matrix Rows"]
Result["Encrypted Result"]

    Input --> InnerProductOp
    MatrixRows --> InnerProductOp
    InnerProductOp --> Result
```

Sources: [tenseal/cpp/tensors/ckkstensor.h L64-L71](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.h#L64-L71)

 [tenseal/cpp/tensors/ckkstensor.cpp L541-L630](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.cpp#L541-L630)

### Polynomial Evaluation

TenSEAL supports polynomial evaluation on encrypted data, which is crucial for implementing activation functions:

```
# Example: Approximate sigmoid with polynomial
# sigmoid(x) ≈ 0.5 + 0.197 * x - 0.004 * x^3
enc_output = enc_input.polyval([0.5, 0.197, 0, -0.004])
```

Sources: [tenseal/cpp/tensors/ckkstensor.cpp L403-L453](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.cpp#L403-L453)

### Convolution Operations

TenSEAL supports convolution operations, which are essential for neural networks that process image data. The implementation uses the image-to-column (im2col) approach:

```mermaid
flowchart TD

subgraph Encrypted_Convolution ["Encrypted Convolution"]
end

Input["Encrypted Image"]
Im2Col["Im2Col Transformation"]
FilterMul["Filter Multiplication"]
Rotation["Rotate and Sum"]
Output["Convolution Result"]

    Input --> Im2Col
    Im2Col --> FilterMul
    FilterMul --> Rotation
    Rotation --> Output
```

Sources: [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)

## Machine Learning Applications

### Logistic Regression

TenSEAL enables privacy-preserving logistic regression through:

1. **Forward pass**: Computing the linear transformation and applying an approximated sigmoid
2. **Backward pass**: Computing gradients on encrypted data
3. **Parameter updates**: Updating model parameters while maintaining encryption

```mermaid
flowchart TD

subgraph Encrypted_Logistic_Regression ["Encrypted Logistic Regression"]
end

EncInput["Encrypted Input"]
LinearOp["Linear Operation: dot(W,x) + b"]
SigmoidApprox["Sigmoid Approximation(Polynomial)"]
EncOutput["Encrypted Output"]

    EncInput --> LinearOp
    LinearOp --> SigmoidApprox
    SigmoidApprox --> EncOutput
```

The sigmoid function is approximated using a low-degree polynomial to reduce the number of multiplications:

```
# Polynomial approximation of sigmoid
# sigmoid(x) ≈ 0.5 + 0.197 * x - 0.004 * x^3
```

Sources: [tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)

### Neural Networks

TenSEAL supports privacy-preserving neural network inference:

1. **Encrypted Input**: The input data (e.g., images) is encrypted
2. **Layer Computations**: Each layer computes on encrypted data
3. **Activation Functions**: Non-linear activations are approximated with polynomials
4. **Encrypted Output**: Results remain encrypted until the data owner decrypts them

The following example shows a CNN architecture for MNIST classification using TenSEAL:

```mermaid
flowchart TD

EncImage["Encrypted MNIST Image"]
Conv["Encrypted Convolution4 kernels, 7x7, stride 3"]
Square1["Square Activation"]
FC1["Fully Connected Layer256 → 64"]
Square2["Square Activation"]
FC2["Fully Connected Layer64 → 10"]
Output["Encrypted Output Scores"]

    EncImage --> Conv
    Conv --> Square1
    Square1 --> FC1
    FC1 --> Square2
    Square2 --> FC2
    FC2 --> Output
```

Example implementation:

```
class EncConvNet:
    def forward(self, enc_x, windows_nb):
        # conv layer
        enc_channels = []
        for kernel, bias in zip(self.conv1_weight, self.conv1_bias):
            y = enc_x.conv2d_im2col(kernel, windows_nb) + bias
            enc_channels.append(y)
        # pack all channels into a single flattened vector
        enc_x = ts.CKKSVector.pack_vectors(enc_channels)
        # square activation
        enc_x.square_()
        # fc1 layer
        enc_x = enc_x.mm(self.fc1_weight) + self.fc1_bias
        # square activation
        enc_x.square_()
        # fc2 layer
        enc_x = enc_x.mm(self.fc2_weight) + self.fc2_bias
        return enc_x
```

Sources: [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)

## Encryption Parameter Considerations

When performing machine learning operations on encrypted data, several considerations around encryption parameters are important:

### Multiplicative Depth

Each multiplication increases the noise in the ciphertext, and the encryption parameters must accommodate for the maximum depth of multiplications in the network:

```mermaid
flowchart TD

subgraph Example_Network_Depth ["Example Network Depth"]
end

dot1["Dot Product: depth 1"]
sigmoid["Sigmoid: depth 2 (polynomial)"]
backprop["Backpropagation: depth 3-6"]
```

### Scale and Precision

The scale parameter influences the precision of computations:

| Operation | Scale Influence |
| --- | --- |
| Addition | Maintains scale |
| Multiplication | Squares the scale, requiring rescaling |
| Activation Functions | Depends on polynomial complexity |

### Polynomial Approximation of Activation Functions

Typical activation functions must be approximated with polynomials due to homomorphic encryption constraints:

| Activation Function | Polynomial Approximation | Valid Range |
| --- | --- | --- |
| Sigmoid | 0.5 + 0.197x - 0.004x³ | [-5, 5] |
| ReLU | Various polynomials | Limited range |
| Square | x² (exact) | All inputs |

Sources: [tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)

 [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)

## Implementation Architecture

TenSEAL's machine learning functionality is implemented through several key components:

```

```

Sources: [tenseal/cpp/tensors/ckkstensor.h](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.h)

 [tenseal/cpp/tensors/ckkstensor.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.cpp)

## Performance Considerations

Homomorphic encryption introduces performance overhead compared to plaintext computation:

1. **Ciphertext-Plaintext vs. Ciphertext-Ciphertext**: Operations between encrypted data and plaintext are much faster than between two encrypted values.
2. **Complex Operations**: Matrix multiplications and convolutions require careful implementation to be efficient with encrypted data.
3. **Batching**: TenSEAL leverages CKKS batching capabilities to perform operations on multiple encrypted values simultaneously.
4. **Trade-offs**: Security level, polynomial modulus degree, and coefficient modulus sizes all affect performance and must be balanced for the specific application.

Example performance comparison:

| Operation | Plaintext | Homomorphic Encryption |
| --- | --- | --- |
| Linear Layer (256→64) | ~0.1ms | ~100ms |
| Convolution (MNIST) | ~0.5ms | ~500ms |
| Full Neural Network Inference | ~2ms | ~2000ms |

Sources: [tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)

 [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)

## Conclusion

TenSEAL provides a comprehensive framework for implementing privacy-preserving machine learning applications. By supporting key operations required for machine learning algorithms and offering an intuitive API, it enables developers to build secure ML solutions that operate on encrypted data. While performance considerations exist, the library continues to optimize operations to make privacy-preserving ML increasingly practical.

Sources: [tutorials/Tutorial 0 - Getting Started.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb)

 [tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)

 [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)