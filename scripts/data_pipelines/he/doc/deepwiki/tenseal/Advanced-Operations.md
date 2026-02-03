# Advanced Operations

> **Relevant source files**
> * [tenseal/BUILD](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/BUILD)
> * [tenseal/cpp/tensors/utils/utils.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/utils/utils.cpp)
> * [tenseal/tensors/BUILD](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/BUILD)
> * [tenseal/tensors/bfvvector.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/bfvvector.py)
> * [tenseal/tensors/ckksvector.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/ckksvector.py)
> * [tests/python/tenseal/tensors/test_ckks_vector.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_ckks_vector.py)
> * [tutorials/Tutorial 0 - Getting Started.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb)
> * [tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)
> * [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb)
> * [tutorials/Tutorial 3 - Benchmarks.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 3 - Benchmarks.ipynb)
> * [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)
> * [tutorials/assets/he-black-box.png](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/assets/he-black-box.png)
> * [tutorials/data/framingham.csv](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/data/framingham.csv)

This page documents the advanced operations available in TenSEAL beyond basic arithmetic. These operations enable complex computations on encrypted data, including matrix multiplication, dot products, polynomial evaluation, and convolutions. For basic operations like addition, subtraction, and element-wise multiplication, see [Basic Operations](/OpenMined/TenSEAL/5.1-basic-operations).

## Vector Operations

TenSEAL supports several advanced vector operations that facilitate complex computations while maintaining data privacy.

### Dot Product

The dot product is a fundamental operation that computes the sum of the products of corresponding elements from two vectors. In TenSEAL, this operation requires Galois keys to be generated first.

```mermaid
flowchart TD

subgraph Required_Setup ["Required Setup"]
end

subgraph Dot_Product_Operation ["Dot Product Operation"]
end

EncV1["Encrypted Vector 1"]
DotP["dot()"]
EncV2["Encrypted Vector 2orPlain Vector"]
Result["Encrypted Result(single value)"]
Context["TenSEALContext"]
GaloisKeys["Galois Keys"]

    EncV1 --> DotP
    EncV2 --> DotP
    DotP --> Result
    Context --> GaloisKeys
    GaloisKeys --> DotP
```

Sources: [tests/python/tenseal/tensors/test_ckks_vector.py L741-L790](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_ckks_vector.py#L741-L790)

 [tenseal/tensors/ckksvector.py L133-L140](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/ckksvector.py#L133-L140)

Example usage:

* For ciphertext-ciphertext dot product:

```
# Generate Galois keys (required for rotation operations)
context.generate_galois_keys()

# Create encrypted vectors
enc_vec1 = ts.ckks_vector(context, [1, 2, 3, 4])
enc_vec2 = ts.ckks_vector(context, [5, 6, 7, 8])

# Compute dot product
result = enc_vec1.dot(enc_vec2)  # Returns an encrypted vector with a single value
```
* For ciphertext-plaintext dot product:

```
result = enc_vec1.dot([5, 6, 7, 8])
```

### Vector Sum

The sum operation computes the sum of all elements in an encrypted vector, returning an encrypted vector containing a single value.

```mermaid
flowchart TD

subgraph Required_Setup ["Required Setup"]
end

subgraph Vector_Sum_Operation ["Vector Sum Operation"]
end

EncV["Encrypted Vector"]
Sum["sum()"]
Result["Encrypted Result(single value)"]
Context["TenSEALContext"]
GaloisKeys["Galois Keys"]

    EncV --> Sum
    Sum --> Result
    Context --> GaloisKeys
    GaloisKeys --> Sum
```

Sources: [tests/python/tenseal/tensors/test_ckks_vector.py L860-L914](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_ckks_vector.py#L860-L914)

 [tenseal/cpp/tensors/utils/utils.cpp L24-L70](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/utils/utils.cpp#L24-L70)

Example usage:

```
# Generate Galois keys (required for rotation operations)
context.generate_galois_keys()

# Create encrypted vector
enc_vec = ts.ckks_vector(context, [1, 2, 3, 4, 5])

# Compute sum
result = enc_vec.sum()  # Returns an encrypted vector with a single value
```

### Power Operations

TenSEAL allows raising each element of an encrypted vector to a power, which is useful for implementing polynomial functions on encrypted data.

```mermaid
flowchart TD

EncV["Encrypted Vector"]
Result["Encrypted Result"]
Squared["Squared Vector"]

    EncV --> Result
    EncV --> Squared
```

Sources: [tests/python/tenseal/tensors/test_ckks_vector.py L70-L131](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_ckks_vector.py#L70-L131)

 [tests/python/tenseal/tensors/test_ckks_vector.py L133-L180](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_ckks_vector.py#L133-L180)

Example usage:

```
# Create encrypted vector
enc_vec = ts.ckks_vector(context, [1, 2, 3, 4])

# Compute power
result = enc_vec**2  # Each element squared
squared = enc_vec.square()  # Same as above, but can be more efficient

# Higher powers (careful with precision and depth)
cubed = enc_vec**3
```

## Matrix Operations

TenSEAL implements efficient matrix operations on encrypted data, enabling complex linear algebra while preserving privacy.

### Matrix-Vector Multiplication

Matrix-vector multiplication is a key operation in many machine learning algorithms. TenSEAL provides the `mm()` method for this purpose.

```mermaid
flowchart TD

subgraph Required_Setup ["Required Setup"]
end

subgraph Matrix_Multiplication ["Matrix Multiplication"]
end

EncV["Encrypted Vector"]
MM["mm()"]
PlainM["Plain Matrix"]
Result["Encrypted Result Vector"]
Context["TenSEALContext"]
GaloisKeys["Galois Keys"]

    EncV --> MM
    PlainM --> MM
    MM --> Result
    Context --> GaloisKeys
    GaloisKeys --> MM
```

Sources: [tests/python/tenseal/tensors/test_ckks_vector.py L950-L992](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_ckks_vector.py#L950-L992)

 [tenseal/tensors/ckksvector.py L153-L166](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/ckksvector.py#L153-L166)

Example usage:

```
# Generate Galois keys
context.generate_galois_keys()

# Create encrypted vector
enc_vec = ts.ckks_vector(context, [1, 2, 3])

# Define a matrix
matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]

# Compute matrix-vector multiplication
result = enc_vec.mm(matrix)
# or using the @ operator
result = enc_vec @ matrix
```

### Specialized Matrix Multiplication

TenSEAL also offers specialized encodings for matrix multiplication with `enc_matmul_plain` for efficient encrypted matrix multiplication with plain vectors.

```mermaid
flowchart TD

subgraph Specialized_Matrix_Multiplication ["Specialized Matrix Multiplication"]
end

EncMatrix["Encoded Matrix(encrypted)"]
MatMul["enc_matmul_plain()"]
PlainVec["Plain Vector"]
RowSize["Row Size"]
Result["Encrypted Result Vector"]

    EncMatrix --> MatMul
    PlainVec --> MatMul
    RowSize --> MatMul
    MatMul --> Result
```

Sources: [tests/python/tenseal/tensors/test_ckks_vector.py L1029-L1068](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_ckks_vector.py#L1029-L1068)

 [tenseal/tensors/ckksvector.py L206-L213](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/ckksvector.py#L206-L213)

Example usage:

```
# Create special matrix encoding
enc_matrix = ts.enc_matmul_encoding(context, matrix)

# Multiply with a plain vector
plain_vec = [1, 2, 3, 4]
result = enc_matrix.enc_matmul_plain(plain_vec, row_size)
```

## Polynomial Evaluation

TenSEAL provides efficient methods for evaluating polynomials on encrypted data, which is crucial for implementing non-linear functions in privacy-preserving machine learning.

### Polynomial Evaluation

The `polyval()` method evaluates polynomials on encrypted data. The polynomial is represented as a list of coefficients, from the constant term to the highest degree term.

```mermaid
flowchart TD

subgraph Coefficient_Order ["Coefficient Order"]
end

Const["constant term"]
X1["x term"]
X2["x² term"]
X3["x³ term"]
EncV["Encrypted Vector"]
PolyEval["polyval([coefficients])"]
Result["Encrypted Result"]

    EncV --> PolyEval
    PolyEval --> Result
    Const --> X1
    X1 --> X2
    X2 --> X3
```

Sources: [tests/python/tenseal/tensors/test_ckks_vector.py L1071-L1148](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_ckks_vector.py#L1071-L1148)

Example usage:

```
# Create encrypted vector
enc_vec = ts.ckks_vector(context, [1, 2, 3, 4])

# Evaluate polynomial: f(x) = 3 + 2x - 4x³
# Coefficients are in order: constant, x, x², x³
poly_coeffs = [3, 2, 0, -4]
result = enc_vec.polyval(poly_coeffs)
```

### Function Approximation

One of the most powerful applications of polynomial evaluation is approximating non-linear functions like sigmoid or tanh, which are essential for many machine learning models.

```mermaid
flowchart TD

subgraph Example_Sigmoid_Approximation ["Example: Sigmoid Approximation"]
end

subgraph Function_Approximation_Process ["Function Approximation Process"]
end

SigmoidApprox["sigmoid(x) ≈ 0.5 + 0.197x - 0.004x³"]
EncV["Encrypted Vector"]
PolyApprox["polyval([approximation coefficients])"]
Result["Encrypted Approximationof f(x)"]

    EncV --> PolyApprox
    PolyApprox --> Result
```

Sources: [tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

473-479](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L473-L479)

Example usage for sigmoid approximation:

```
# Create encrypted vector
enc_vec = ts.ckks_vector(context, [1, 2, 3, 4])

# Sigmoid approximation: sigmoid(x) ≈ 0.5 + 0.197x - 0.004x³
sigmoid_coeffs = [0.5, 0.197, 0, -0.004]
result = enc_vec.polyval(sigmoid_coeffs)
```

## Convolution Operations

TenSEAL supports encrypted convolution operations, which are crucial for privacy-preserving implementations of convolutional neural networks.

### Image-to-Column Convolution

The `conv2d_im2col` method implements convolution using the image-to-column transformation approach, which is computationally efficient for encrypted data.

```mermaid
flowchart TD

subgraph Preprocessing ["Preprocessing"]
end

subgraph Convolution_Process ["Convolution Process"]
end

EncInput["Encrypted Input(im2col format)"]
Conv["conv2d_im2col()"]
Kernel["Plain Kernel"]
WindowsNb["Number of Windows"]
Result["Encrypted Result"]
Image["Original Image"]
Im2Col["im2col_encoding()"]
KernelSize["Kernel Size"]
Stride["Stride"]
EncodedImage["Encoded Image"]

    EncInput --> Conv
    Kernel --> Conv
    WindowsNb --> Conv
    Conv --> Result
    Image --> Im2Col
    KernelSize --> Im2Col
    Stride --> Im2Col
    Im2Col --> EncodedImage
    EncodedImage --> EncInput
```

Sources: [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb

32-66](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L32-L66)

 [tenseal/tensors/ckksvector.py L185-L192](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/ckksvector.py#L185-L192)

Example usage:

```
# Prepare input with im2col encoding
x_enc, windows_nb = ts.im2col_encoding(
    context, image_data, kernel_height, kernel_width, stride
)

# Perform convolution for each kernel
for kernel, bias in zip(kernels, biases):
    result = x_enc.conv2d_im2col(kernel, windows_nb) + bias
```

## Applications in Machine Learning

TenSEAL's advanced operations enable privacy-preserving implementations of various machine learning algorithms.

### Encrypted Logistic Regression

Logistic regression can be implemented using polynomial approximation of the sigmoid function, dot products, and matrix multiplications.

```mermaid
flowchart TD

subgraph Training_Process ["Training Process"]
end

subgraph Encrypted_Logistic_Regression ["Encrypted Logistic Regression"]
end

SigmoidDeriv["Sigmoid Derivative(polyval)"]
GradientCalc["Gradient Calculation(encrypted operations)"]
WeightUpdate["Weight Update(plain operation)"]
EncInput["Encrypted Input"]
Linear["Linear Layer(mm operation)"]
Sigmoid["Sigmoid Approximation(polyval operation)"]
Output["Encrypted Prediction"]

    SigmoidDeriv --> GradientCalc
    GradientCalc --> WeightUpdate
    EncInput --> Linear
    Linear --> Sigmoid
    Sigmoid --> Output
```

Sources: [tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

402-480](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L402-L480)

### Encrypted Convolutional Neural Networks

Convolutional neural networks can be implemented by combining convolution operations, matrix multiplications, and non-linear activations.

```mermaid
flowchart TD

subgraph Encrypted_CNN_Forward_Pass ["Encrypted CNN Forward Pass"]
end

EncInput["Encrypted Input"]
Conv["Convolution(conv2d_im2col)"]
Activation["Activation(e.g., square)"]
Flatten["Flatten"]
FC["Fully Connected(mm operation)"]
Output["Encrypted Output"]

    EncInput --> Conv
    Conv --> Activation
    Activation --> Flatten
    Flatten --> FC
    FC --> Output
```

Sources: [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb

280-311](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L280-L311)

## Performance Considerations

When using advanced operations, several factors affect performance and accuracy:

| Factor | Consideration |
| --- | --- |
| **Polynomial Degree** | Higher-degree polynomials for function approximation require more multiplications and thus more depth in the encryption parameters |
| **Encryption Parameters** | Operations like dot product and convolution require Galois keys; more complex operations require larger polynomial modulus degree |
| **Precision** | CKKS is an approximate scheme; the scale parameter affects precision of results |
| **Computational Cost** | Matrix operations and convolutions are computationally intensive on encrypted data |
| **Depth Consumption** | Each multiplication consumes one level of the available depth; plan your operations accordingly |

Sources: [tutorials/Tutorial 3 - Benchmarks.ipynb

30-67](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 3 - Benchmarks.ipynb#L30-L67)

 [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb

65-94](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb#L65-L94)

## Example: Matrix Multiplication Implementation

TenSEAL implements matrix multiplication using the diagonal method described by Halevi and Shoup, which involves ciphertext rotations and multiplications.

```mermaid
flowchart TD

subgraph MatrixVector_Multiplication_Process ["Matrix-Vector Multiplication Process"]
end

EncVec["Encrypted Vector"]
MultDiag1["Multiply withFirst Diagonal"]
Rotate["Rotate Left1 Slot"]
MultDiag2["Multiply withSecond Diagonal"]
Sum["Sum Results"]
Result["Encrypted Result"]

    EncVec --> MultDiag1
    EncVec --> Rotate
    Rotate --> MultDiag2
    MultDiag1 --> Sum
    MultDiag2 --> Sum
    Sum --> Result
```

Sources: [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb

69-70](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L69-L70)

## Example: Encrypted Convolution Implementation

The convolution implementation in TenSEAL transforms the 2D convolution operation into a matrix multiplication that can be efficiently computed on encrypted data.

```mermaid
flowchart TD

subgraph Convolution_Implementation ["Convolution Implementation"]
end

Image["Input Image"]
Im2Col["Image to ColumnTransformation"]
EncTransform["Encrypt Transformed Data"]
MatMul["Matrix Multiplicationwith Kernel"]
Rotate["Rotate and Sum"]
Result["Encrypted Convolution Result"]

    Image --> Im2Col
    Im2Col --> EncTransform
    EncTransform --> MatMul
    MatMul --> Rotate
    Rotate --> Result
```

Sources: [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb

32-66](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L32-L66)

## Conclusion

TenSEAL's advanced operations provide the building blocks for implementing complex privacy-preserving algorithms. By combining these operations, it's possible to perform sophisticated computations on encrypted data, enabling secure machine learning and data analysis while preserving privacy.