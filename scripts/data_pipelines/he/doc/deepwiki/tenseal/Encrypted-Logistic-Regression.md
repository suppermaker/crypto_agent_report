# Encrypted Logistic Regression

> **Relevant source files**
> * [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)

## Purpose and Scope

This page documents the implementation of logistic regression on encrypted data using TenSEAL's CKKS scheme. It covers the model architecture, the `EncryptedLR` class design, sigmoid function approximation using polynomials, regularization techniques, and the differences between evaluation-only and training workflows. For detailed information on the training process, see [Encrypted Training](/pfsongzw/TenSEAL/6.1.1-encrypted-training). For evaluation-only workflows, see [Encrypted Evaluation](/pfsongzw/TenSEAL/6.1.2-encrypted-evaluation). For general machine learning context and parameter selection, see [Machine Learning Applications](/pfsongzw/TenSEAL/6-machine-learning-applications).

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

1-17](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L1-L17)

## Overview

Logistic regression on encrypted data enables privacy-preserving prediction and training of binary classification models. The implementation uses TenSEAL's CKKS scheme to perform approximate arithmetic on encrypted real numbers. The key challenge is computing the sigmoid activation function, which requires polynomial approximation since exact sigmoid computation is not feasible in homomorphic encryption.

The workflow involves:

1. Training a baseline plain PyTorch logistic regression model
2. Creating an encrypted equivalent that operates on `CKKSVector` objects
3. Approximating the sigmoid function with a degree-3 polynomial
4. Managing multiplicative depth through parameter selection and decrypt-encrypt cycles

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

4-132](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L4-L132)

## Model Architecture

### Plain Logistic Regression Model

The baseline model is implemented as a single-layer PyTorch neural network with sigmoid activation:

```mermaid
flowchart TD

Input["Input x(n_features)"]
Linear["torch.nn.Linearweight, bias"]
Sigmoid["torch.sigmoid()"]
Output["Output ŷ(probability)"]

    Input --> Linear
    Linear --> Sigmoid
    Sigmoid --> Output
```

**Architecture Diagram: Plain Logistic Regression Forward Pass**

The `LR` class consists of:

* One `torch.nn.Linear` layer mapping `n_features` inputs to 1 output
* Sigmoid activation for binary classification
* Binary Cross Entropy (BCE) loss function
* SGD optimizer with learning rate = 1

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

140-163](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L140-L163)

### Encrypted Model Architecture

The encrypted model replicates the plain model's functionality using TenSEAL operations:

```mermaid
flowchart TD

subgraph EncryptedLR_Class ["EncryptedLR Class"]
end

subgraph Helper_Methods ["Helper Methods"]
end

subgraph Core_Methods ["Core Methods"]
end

Weight["weight(list or CKKSVector)"]
Bias["bias(list or CKKSVector)"]
Forward["forward(enc_x)Returns enc_out"]
Backward["backward(enc_x, enc_out, enc_y)Accumulates gradients"]
Update["update_parameters()Applies gradient descent"]
Sigmoid["sigmoid(enc_x)Polynomial approximation"]
Encrypt["encrypt(context)Converts to CKKSVector"]
Decrypt["decrypt()Converts to list"]
Accuracy["plain_accuracy(x, y)Evaluates on plain data"]
Input["enc_x: CKKSVector"]
DotProduct["DotProduct"]
Output["CKKSVector output"]

    Input --> Forward
    Forward --> DotProduct
    DotProduct --> Sigmoid
    Sigmoid --> Output
    Forward --> Backward
    Backward --> Update
```

**Architecture Diagram: EncryptedLR Class Structure**

The `EncryptedLR` class extracts weights and bias from a trained PyTorch model and converts them to lists (or encrypted `CKKSVector` objects). The forward pass computes `enc_out = enc_x.dot(weight) + bias` followed by sigmoid approximation.

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

244-499](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L244-L499)

## Forward Pass Operations

The encrypted forward pass performs the following operations:

| Step | Operation | Code Method | Multiplicative Depth |
| --- | --- | --- | --- |
| 1 | Dot product | `enc_x.dot(self.weight)` | 1 |
| 2 | Add bias | `+ self.bias` | 0 |
| 3 | Sigmoid approximation | `EncryptedLR.sigmoid(enc_out)` | 2 (for degree-3 polynomial) |

For **evaluation-only** mode, the sigmoid step is omitted since comparing `enc_out > 0` is sufficient for classification without decrypting the intermediate values.

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

252-452](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L252-L452)

## Sigmoid Approximation

### Polynomial Approximation Formula

Since the sigmoid function cannot be computed directly on encrypted data, a degree-3 polynomial approximation is used:

$$\sigma(x) \approx 0.5 + 0.197x - 0.004x^3$$

This approximation is valid in the range $[-5, 5]$ and is implemented using the `polyval` method:

```
enc_x.polyval([0.5, 0.197, 0, -0.004])
```

```mermaid
flowchart TD

subgraph Ensuring_Valid_Range ["Ensuring Valid Range"]
end

subgraph Sigmoid_Approximation_Flow ["Sigmoid Approximation Flow"]
end

EncOut["enc_out from linear layer"]
PolyVal["enc_out.polyval()Coefficients: [0.5, 0.197, 0, -0.004]"]
ApproxSigmoid["Approximate sigmoid output"]
RangeCheck["Value must be in [-5, 5]for good approximation"]
Standardize["Data standardizationmean=0, std=1"]
Regularize["Regularizationλ/m = 0.05"]

    EncOut --> PolyVal
    PolyVal --> ApproxSigmoid
    RangeCheck --> PolyVal
    Standardize --> RangeCheck
    Regularize --> RangeCheck
```

**Diagram: Sigmoid Approximation Strategy**

The polynomial coefficients `[0.5, 0.197, 0, -0.004]` represent the approximation from [IACR eprint 2018/462](https://eprint.iacr.org/2018/462.pdf). The zero coefficient for $x^2$ reduces multiplicative depth.

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

422-479](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L422-L479)

### Maintaining Value Range

To ensure values stay within $[-5, 5]$ for accurate sigmoid approximation:

1. **Data Standardization**: Input data is standardized to mean 0 and standard deviation 1
2. **Regularization**: A regularization term of `0.05 * weight` is added during parameter updates to keep weights small
3. **Distribution Monitoring**: Optional visualization of the distribution of linear layer outputs

```mermaid
flowchart TD

RawData["Raw Input Data"]
Standardize["Standardize(data - mean) / std"]
Linear["Linear Layerx · w + b"]
Distribution["Output distributionShould fall in [-5, 5]"]
Regularization["Regularization term0.05 × θ"]
WeightUpdate["Parameter Updateθ = θ - (gradient + 0.05θ)"]
Check["In range?"]
Sigmoid["Apply sigmoid approx"]
Warning["Poor approximationIncrease regularization"]

    RawData --> Standardize
    Standardize --> Linear
    Linear --> Distribution
    Regularization --> WeightUpdate
    Distribution --> Check
    Check --> Sigmoid
    Check --> Warning
    WeightUpdate --> Linear
```

**Diagram: Value Range Management**

The regularization term serves dual purposes: improving generalization (standard ML benefit) and keeping outputs in the valid range for sigmoid approximation (HE-specific requirement).

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

464-633](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L464-L633)

## Training Workflow

### Gradient Computation and Parameter Updates

The encrypted training process implements gradient descent with the following update rule:

$$\theta_j = \theta_j - \left[\frac{1}{m}\sum_{i=1}^m (\hat{y}^{(i)} - y^{(i)})x^{(i)} + 0.05\theta_j\right]$$

where:

* Learning rate $\alpha = 1$ (to avoid an extra multiplication)
* Regularization parameter $\lambda/m = 0.05$

```mermaid
flowchart TD

subgraph After_Epoch ["After Epoch"]
end

subgraph Single_Training_Step ["Single Training Step"]
end

EncX["enc_x: CKKSVector(encrypted input)"]
EncY["enc_y: CKKSVector(encrypted label)"]
Forward["forward(enc_x)→ enc_out"]
Backward["backward(enc_x, enc_out, enc_y)"]
AccumDeltaW["_delta_w += enc_x * (enc_out - enc_y)"]
AccumDeltaB["_delta_b += (enc_out - enc_y)"]
Count["_count += 1"]
UpdateW["weight -= _delta_w/count + 0.05*weight"]
UpdateB["bias -= _delta_b/count"]
Reset["Reset accumulators_delta_w = 0_delta_b = 0_count = 0"]

    EncX --> Forward
    Forward --> Backward
    Backward --> AccumDeltaW
    Backward --> AccumDeltaB
    Backward --> Count
    AccumDeltaW --> UpdateW
    AccumDeltaB --> UpdateB
    UpdateW --> Reset
    UpdateB --> Reset
```

**Diagram: Encrypted Training Step and Parameter Update**

The `backward` method accumulates gradients over the entire training set, and `update_parameters` applies them at the end of each epoch. The multiplication in `enc_x * (enc_out - enc_y)` internally uses masking and replication, consuming additional multiplicative depth.

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

410-471](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L410-L471)

### Decrypt-Encrypt Cycle

```mermaid
sequenceDiagram
  participant Client
  participant EncLR
  participant Context

  Note over Client,Context: Start of Epoch
  Client->EncLR: encrypt(ctx_training)
  EncLR->Context: ts.ckks_vector(weight)
  EncLR->Context: ts.ckks_vector(bias)
  Context-->EncLR: Fresh ciphertexts at depth 0
  Client->EncLR: forward(enc_x)
  Client->EncLR: Consume depth for operations
  Client->EncLR: backward(enc_x, enc_out, enc_y)
  Client->EncLR: Accumulate gradients (encrypted)
  EncLR->Context: update_parameters()
  EncLR->Context: Apply gradients (high depth)
  Note over Client,Context: End of Epoch
  Context-->EncLR: decrypt()
  Client->EncLR: weight.decrypt()
  EncLR-->Client: bias.decrypt()
  Note over Client,Context: Next Epoch (repeat cycle)
```

**Sequence Diagram: Decrypt-Encrypt Cycle During Training**

After each epoch, weights are decrypted to plaintext, accuracy is computed on plain test data, and weights are re-encrypted for the next epoch. This is necessary because the accumulated multiplicative depth after parameter updates prevents further operations. In a real-world scenario, this would involve sending encrypted weights (a few KB) to the secret-key holder for decryption and re-encryption.

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

639-698](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L639-L698)

## Multiplicative Depth Analysis

The total multiplicative depth required for one training iteration:

| Operation | Depth Consumed | Cumulative Depth |
| --- | --- | --- |
| Dot product (`enc_x.dot(weight)`) | 1 | 1 |
| Sigmoid polynomial (degree 3) | 2 | 3 |
| Gradient computation (`enc_x * out_minus_y`) | 3* | 6 |

*The gradient computation's hidden depth comes from masking and replicating the 1-sized vector `(enc_out - enc_y)` to match the `n_features`-sized vector `enc_x`.

### Parameter Configuration Mapping

```mermaid
flowchart TD

subgraph Training_Context_ctx_training ["Training Context (ctx_training)"]
end

subgraph Evaluation_Context_ctx_eval ["Evaluation Context (ctx_eval)"]
end

EvalParams["poly_modulus_degree: 4096coeff_mod_bit_sizes: [40, 20, 40]global_scale: 2^20"]
EvalDepth["Multiplicative depth: 1(dot product only, no sigmoid)"]
TrainParams["poly_modulus_degree: 8192coeff_mod_bit_sizes: [40, 21×6, 40]global_scale: 2^21"]
TrainDepth["Multiplicative depth: 6(dot + sigmoid + backprop)"]
UseCase1["Evaluation Only"]
UseCase2["Training"]
Note["8192 poly_mod allows up to4096 values in single ciphertext(SIMD batching)"]

    EvalParams --> EvalDepth
    TrainParams --> TrainDepth
    UseCase1 --> EvalParams
    UseCase2 --> TrainParams
```

**Diagram: Parameter Configuration for Different Use Cases**

The evaluation context uses smaller parameters since sigmoid is not needed (classification based on sign of output). The training context requires 6 coefficient modulus primes of size 21 bits (plus two edge primes of 40 bits) to support depth-6 operations.

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

292-515](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L292-L515)

## Evaluation Without Sigmoid

For encrypted evaluation only (no training), the sigmoid computation can be skipped:

```
def forward(self, enc_x):
    # Compute linear layer output only
    enc_out = enc_x.dot(self.weight) + self.bias
    # No sigmoid - classification based on sign
    return enc_out
```

The label can be determined without applying sigmoid by checking if the decrypted output is positive (class 1) or negative (class 0). This reduces multiplicative depth from 3 to 1, allowing much smaller parameters.

**Comparison Table:**

| Metric | With Sigmoid | Without Sigmoid |
| --- | --- | --- |
| Multiplicative depth | 3 | 1 |
| `poly_modulus_degree` | 8192 | 4096 |
| `coeff_mod_bit_sizes` | [40, 21×6, 40] | [40, 20, 40] |
| Use case | Training | Evaluation only |

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

252-388](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L252-L388)

## Data Preparation

The implementation uses heart disease prediction data from Kaggle or generates random linearly separable data:

```mermaid
flowchart TD

subgraph Data_Loading ["Data Loading"]
end

CSV["framingham.csvHeart disease data"]
Drop["Drop columnseducation, currentSmoker,BPMeds, diabetes, diaBP, BMI"]
Balance["Balance classesEqual samples per class"]
Random["random_data()Linearly separabley = (x[0] >= x[1])"]
Split["split_train_test()70/30 split"]
Standardize["Standardize(data - mean) / std"]
ToTensor["torch.tensor()"]
TrainSet["x_train: (780, 9)y_train: (780, 1)"]
TestSet["x_test: (334, 9)y_test: (334, 1)"]

    CSV --> Drop
    Drop --> Balance
    Random --> Split
    Balance --> Split
    Split --> Standardize
    Standardize --> ToTensor
    ToTensor --> TrainSet
    ToTensor --> TestSet
```

**Diagram: Data Preparation Pipeline**

Standardization is critical for two reasons:

1. Improved training convergence (standard ML practice)
2. Ensuring linear layer outputs stay in $[-5, 5]$ for sigmoid approximation (HE requirement)

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

49-123](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L49-L123)

## Encryption Process

```mermaid
flowchart TD

subgraph Model_Encryption_Optional ["Model Encryption (Optional)"]
end

subgraph Data_Encryption ["Data Encryption"]
end

PlainX["x_train: torch.Tensor(780, 9)"]
ToList["x.tolist() for each sample"]
PlainY["y_train: torch.Tensor(780, 1)"]
ToListY["y.tolist() for each label"]
EncryptX["ts.ckks_vector(ctx, x)for each sample"]
EncryptY["ts.ckks_vector(ctx, y)for each label"]
EncXList["enc_x_train: List[CKKSVector]334 vectors"]
EncYList["enc_y_train: List[CKKSVector]334 vectors"]
PlainW["weight: list"]
EncryptW["ts.ckks_vector(ctx, weight)"]
PlainB["bias: list"]
EncryptB["ts.ckks_vector(ctx, bias)"]
EncModel["Encrypted model parameters"]
Context["TenSEALContextwith galois_keys"]

    PlainX --> ToList
    PlainY --> ToListY
    ToList --> EncryptX
    ToListY --> EncryptY
    EncryptX --> EncXList
    EncryptY --> EncYList
    PlainW --> EncryptW
    PlainB --> EncryptB
    EncryptW --> EncModel
    EncryptB --> EncModel
    Context --> EncryptX
    Context --> EncryptY
    Context --> EncryptW
    Context --> EncryptB
```

**Diagram: Encryption of Data and Model**

Each sample and label is encrypted as a separate `CKKSVector`. For the 780-sample training set with 8192 `poly_modulus_degree`, encryption takes approximately 26 seconds. Model parameters can optionally be encrypted for fully encrypted evaluation.

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

267-536](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L267-L536)

## Performance Characteristics

Based on the tutorial notebook execution:

| Metric | Value | Context |
| --- | --- | --- |
| Training data encryption time | ~26 seconds | 780 samples, 9 features |
| Test data encryption time | ~1 second | 334 samples, 9 features |
| Evaluation time (encrypted) | ~1 second | 334 samples |
| Average time per training epoch | ~160 seconds | 780 forward+backward passes |
| Final accuracy | ~70% | Comparable to plain accuracy |
| Accuracy difference (plain vs encrypted) | ~0-3% | Noise introduces small variations |

The time per epoch is dominated by:

* 780 forward passes (dot product + sigmoid approximation)
* 780 backward passes (gradient accumulation with masking/replication)
* Parameter update (one operation per epoch)

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

319-698](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L319-L698)

## Complete Training Example

The following workflow demonstrates the complete encrypted training process:

```mermaid
flowchart TD

Start["Initialize EncryptedLRwith random weights"]
Loop["For each epoch (5 total)"]
Encrypt["encrypt(ctx_training)Convert weights to CKKSVector"]
ForwardBackward["For each (enc_x, enc_y) in training set:1. forward(enc_x)2. backward(enc_x, enc_out, enc_y)"]
Update["update_parameters()Apply accumulated gradients"]
Decrypt["decrypt()Convert weights to list"]
Evaluate["plain_accuracy(x_test, y_test)Compute accuracy on plain test set"]
Check["More epochs?"]
End["Final accuracy~70% (comparable to plain)"]

    Start --> Loop
    Loop --> Encrypt
    Encrypt --> ForwardBackward
    ForwardBackward --> Update
    Update --> Decrypt
    Decrypt --> Evaluate
    Evaluate --> Check
    Check --> Loop
    Check --> End
```

**Diagram: Complete Encrypted Training Loop**

Each epoch requires the decrypt-encrypt cycle to refresh ciphertext levels. The final model achieves comparable accuracy to plain training, demonstrating that homomorphic encryption noise does not significantly impact model quality.

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

664-698](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L664-L698)

## Key Takeaways

1. **Sigmoid Approximation**: The degree-3 polynomial approximation is accurate in $[-5, 5]$, requiring data standardization and regularization to maintain this range
2. **Multiplicative Depth**: Training requires depth 6 (vs depth 1 for evaluation), necessitating larger parameters
3. **Decrypt-Encrypt Cycles**: Necessary between epochs to refresh ciphertext levels, involving minimal communication overhead
4. **Accuracy Preservation**: Encrypted training achieves comparable accuracy to plain training, with differences typically under 3%
5. **Performance**: Approximately 160 seconds per epoch for 780 samples, making it practical for small to medium datasets

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

12-698](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L12-L698)