# Encrypted Training

> **Relevant source files**
> * [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)

## Purpose and Scope

This page describes the process of training a logistic regression model on encrypted data using TenSEAL's CKKS scheme. It covers the implementation of encrypted gradient descent, the mathematical adaptations required for homomorphic encryption constraints, and the decrypt-encrypt cycles necessary to maintain computational depth within limits.

For information about evaluation-only workflows without training, see [Encrypted Evaluation](/pfsongzw/TenSEAL/6.1.2-encrypted-evaluation). For general context on logistic regression in TenSEAL, see [Encrypted Logistic Regression](/pfsongzw/TenSEAL/6.1-encrypted-logistic-regression). For parameter selection guidance, see [Understanding HE Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters).

---

## Training Workflow Overview

Encrypted training implements a complete gradient descent loop where both forward propagation (prediction) and backward propagation (gradient computation) operate on encrypted data. The workflow requires periodic decryption and re-encryption of model parameters to manage ciphertext noise accumulation.

```mermaid
flowchart TD

subgraph Encrypted_Training_Loop ["Encrypted Training Loop"]
end

subgraph Client_Side_Secret_Key_Holder ["Client Side: Secret Key Holder"]
end

INIT["Initialize Model(Plain Parameters)"]
ENCRYPT["Encrypt Parametersts.ckks_vector()"]
DECRYPT["Decrypt Parameters.decrypt()"]
RE_ENC["Re-encrypt ParametersFresh Noise Budget"]
EVAL["Evaluate on Plain Test SetCheck Accuracy"]
FWD["Forward Passenc_out = enc_x.dot(w) + benc_out = sigmoid(enc_out)"]
BWD["Backward Passout_minus_y = enc_out - enc_y_delta_w += enc_x * out_minus_y_delta_b += out_minus_y"]
UPDATE["Update Parametersw -= _delta_w / count + w * 0.05b -= _delta_b / count"]
DATA["Encrypted Training Dataenc_x_train, enc_y_train"]

    INIT --> ENCRYPT
    ENCRYPT --> FWD
    DATA --> FWD
    FWD --> BWD
    BWD --> UPDATE
    UPDATE --> DECRYPT
    DECRYPT --> EVAL
```

**Encrypted Training Workflow**

The decrypt-encrypt cycle occurs once per epoch because accumulated gradients consume the ciphertext's multiplicative depth budget. Decrypting parameters, then re-encrypting them with fresh noise budgets, allows the next epoch to proceed.

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

664-698](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L664-L698)

---

## Mathematical Formulation

### Loss Function

The training uses binary cross-entropy loss with L2 regularization:

$$Loss(\theta) = - \frac{1}{m} \sum_{i=1}^m [y^{(i)} \log(\hat{y}^{(i)}) + (1 - y^{(i)}) \log (1 - \hat{y}^{(i)})] + \frac{\lambda}{2m} \sum_{j=1}^n \theta_j^2$$

Where:

* $m$ is the number of training samples
* $y^{(i)}$ is the i-th true label
* $\hat{y}^{(i)}$ is the i-th model prediction
* $\theta$ is the weight vector
* $\lambda$ is the regularization coefficient

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

406-410](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L406-L410)

### Parameter Update Rule

Standard gradient descent with learning rate $\alpha$:

$$\theta_j = \theta_j - \alpha ; [ \frac{1}{m} \sum_{i=1}^m (\hat{y}^{(i)} - y^{(i)}) x^{(i)} + \frac{\lambda}{m} \theta_j]$$

For homomorphic encryption, this is simplified to $\alpha = 1$ and $\frac{\lambda}{m} = 0.05$ to reduce multiplicative depth:

$$\theta_j = \theta_j - [ \frac{1}{m} \sum_{i=1}^m (\hat{y}^{(i)} - y^{(i)}) x^{(i)} + 0.05 \theta_j]$$

The simplified rule avoids one multiplication operation (for the learning rate) and uses a fixed regularization constant rather than computing it dynamically.

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

412-420](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L412-L420)

### Sigmoid Approximation

Since the sigmoid function cannot be computed exactly on encrypted data, a degree-3 polynomial approximation is used:

$$\sigma(x) = 0.5 + 0.197x - 0.004x^3$$

This approximation is accurate in the range $[-5, 5]$. The regularization term (0.05) serves a dual purpose: it improves generalization and keeps the linear layer outputs within this range where the approximation is valid.

| Characteristic | Value |
| --- | --- |
| Polynomial degree | 3 |
| Approximation range | $[-5, 5]$ |
| Multiplicative depth | 2 (one for $x^2$, one for $x^3$) |
| Source | [eprint.iacr.org/2018/462.pdf](https://eprint.iacr.org/2018/462.pdf) |

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

422-426](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L422-L426)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

473-479](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L473-L479)

---

## EncryptedLR Class Implementation

The `EncryptedLR` class implements logistic regression with encrypted forward and backward passes.

```mermaid
classDiagram
    class EncryptedLR {
        +weight: list or CKKSVector
        +bias: list or CKKSVector
        +_delta_w: CKKSVector or int
        +_delta_b: CKKSVector or int
        +_count: int
        +init(torch_lr)
        +forward(enc_x) : CKKSVector
        +backward(enc_x, enc_out, enc_y) : void
        +update_parameters() : void
        +encrypt(context) : void
        +decrypt() : void
        +plain_accuracy(x_test, y_test) : float
        +sigmoid(enc_x) : CKKSVector
    }
    class TorchLR {
        +lr: torch.nn.Linear
        +forward(x)
    }
    EncryptedLR --> TorchLR : initialized from
```

**EncryptedLR Class Structure**

### Key Methods

| Method | Purpose | Returns |
| --- | --- | --- |
| `__init__(torch_lr)` | Initialize from PyTorch model, extract weights/bias | - |
| `forward(enc_x)` | Compute encrypted prediction with sigmoid | `CKKSVector` |
| `backward(enc_x, enc_out, enc_y)` | Accumulate encrypted gradients | - |
| `update_parameters()` | Apply accumulated gradients to parameters | - |
| `encrypt(context)` | Convert parameters to encrypted form | - |
| `decrypt()` | Convert parameters back to plaintext | - |
| `sigmoid(enc_x)` | Static method for polynomial approximation | `CKKSVector` |
| `plain_accuracy(x_test, y_test)` | Evaluate accuracy on plaintext data | `float` |

### Gradient Accumulation

The class accumulates gradients over the entire training set before updating parameters:

* `_delta_w`: Accumulated weight gradients (initialized to 0)
* `_delta_b`: Accumulated bias gradients (initialized to 0)
* `_count`: Number of samples processed

This approach reduces the number of operations on encrypted data and simplifies the update rule.

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

439-499](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L439-L499)

---

## Multiplicative Depth Requirements

Training requires careful tracking of multiplicative depth to ensure ciphertext noise remains manageable.

```mermaid
flowchart TD

subgraph Backward_Pass ["Backward Pass"]
end

subgraph Forward_Pass ["Forward Pass"]
end

INPUT["Encrypted Inputdepth: 0"]
DOT["Dot Productenc_x.dot(weight)depth: 1"]
SIG1["x^2 computationdepth: 2"]
SIG2["x^3 computationdepth: 3"]
OUT_MIN["out - ydepth: 3"]
GRAD_W["enc_x * (out-y)depth: 4"]
MASK["Slot maskingdepth: 5"]
REPLICATE["Slot replicationdepth: 6"]

    INPUT --> DOT
    DOT --> SIG1
    SIG1 --> SIG2
    MASK --> REPLICATE
```

**Multiplicative Depth Consumption During Training**

### Depth Breakdown

| Operation | Depth Consumed | Cumulative Depth | Location |
| --- | --- | --- | --- |
| Dot product (`enc_x.dot(weight)`) | 1 | 1 | Forward pass |
| Sigmoid: $x^2$ | 1 | 2 | Forward pass |
| Sigmoid: $x^3$ (multiply $x^2$ by $x$) | 1 | 3 | Forward pass |
| Gradient: `enc_x * (out - y)` (vector-scalar) | 3 | 6 | Backward pass |

The backward pass gradient computation requires 3 levels because multiplying a 1-sized vector with an n-sized vector requires masking the first slot and replicating it n times, which involves additional multiplications internally.

**Total multiplicative depth required: 6**

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

428-431](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L428-L431)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

454-458](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L454-L458)

---

## Context Configuration for Training

Training requires significantly larger parameters than evaluation-only workflows.

### Training Context Parameters

```
poly_mod_degree = 8192
coeff_mod_bit_sizes = [40, 21, 21, 21, 21, 21, 21, 40]
global_scale = 2 ** 21
```

### Comparison: Training vs Evaluation

| Parameter | Training | Evaluation | Reason for Difference |
| --- | --- | --- | --- |
| `poly_modulus_degree` | 8192 | 4096 | Training needs higher degree for depth |
| `coeff_mod_bit_sizes` | `[40, 21, 21, 21, 21, 21, 21, 40]` | `[40, 20, 40]` | 6 middle primes for depth 6 |
| `global_scale` | $2^{21}$ | $2^{20}$ | Higher precision for training |
| Multiplicative depth | 6 | 1 | Training requires backward pass |
| Total bit count | ~187 bits | ~100 bits | More primes = higher security requirement |

The 8192 polynomial modulus degree supports up to ~218 total coefficient modulus bits at 128-bit security, which accommodates the 7 middle primes (6×21 + 40 + 40 = 187 bits).

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

508-514](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L508-L514)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

292-300](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L292-L300)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

428-431](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L428-L431)

---

## Training Loop Implementation

The complete training process involves encrypting data once, then performing decrypt-encrypt cycles on parameters per epoch.

```mermaid
sequenceDiagram
  participant Client
  participant EncLR
  participant EncData

  Note over Client: One-time setup
  Client->EncData: Encrypt training data
  Client->EncLR: enc_x_train, enc_y_train
  Client->EncLR: Initialize with plain weights
  Note over EncLR: Encrypt parameters
  EncData->EncLR: encrypt(ctx_training)
  EncData->EncLR: forward(enc_x)
  Client->EncLR: Compute encrypted prediction
  Note over EncLR: Apply gradients
  Note over EncLR: Decrypt parameters
```

**Training Loop Sequence with Decrypt-Encrypt Cycles**

### Code Flow

1. **Data Encryption (One-time):**

```
enc_x_train = [ts.ckks_vector(ctx_training, x.tolist()) for x in x_train]
enc_y_train = [ts.ckks_vector(ctx_training, y.tolist()) for y in y_train]
```
2. **Per-Epoch Cycle:**

* Encrypt parameters with fresh noise budget
* Process all training samples (forward + backward)
* Update parameters (still encrypted)
* Decrypt parameters for accuracy check
* Re-encrypt for next epoch
3. **Forward and Backward:**

```
enc_out = eelr.forward(enc_x)  # Uses sigmoid approximation
eelr.backward(enc_x, enc_out, enc_y)  # Accumulates gradients
```
4. **Parameter Update:**

```
self.weight -= self._delta_w * (1 / self._count) + self.weight * 0.05
self.bias -= self._delta_b * (1 / self._count)
```

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

664-698](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L664-L698)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

530-536](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L530-L536)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

460-471](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L460-L471)

---

## Regularization and Input Range Management

Regularization serves two critical purposes in encrypted training.

### Dual Purpose of Regularization

1. **Standard Machine Learning:** Prevents overfitting by penalizing large weights
2. **HE-Specific:** Keeps linear layer outputs within $[-5, 5]$ range where sigmoid approximation is valid

```mermaid
flowchart TD

INPUT["Standardized Input Datamean=0, std=1"]
LINEAR["Linear Layer Outputx.dot(w) + b"]
REG["Regularizationw * 0.05"]
RANGE["Output RangeMostly within [-5, 5]"]
SIGMOID["Sigmoid ApproximationValid for [-5, 5]"]

    INPUT --> LINEAR
    REG --> LINEAR
    LINEAR --> RANGE
    RANGE --> SIGMOID
    REG --> RANGE
    INPUT --> RANGE
```

**Input Range Control Mechanism**

### Data Standardization Requirements

The training data must be standardized (mean=0, std=1) before encryption:

```
data = (data - data.mean()) / data.std()
```

This preprocessing, combined with regularization, ensures most linear layer outputs fall within the sigmoid approximation's valid range.

### Distribution Verification

The notebook includes code to verify the distribution of linear layer outputs:

```
def encrypted_out_distribution(eelr, enc_x_test):
    data = []
    for enc_x in enc_x_test:
        enc_out = enc_x.dot(w) + b
        data.append(enc_out.decrypt())
    data = torch.tensor(data)
    mean, var = map(float, [data.mean(), data.std() ** 2])
```

Most outputs should fall within $[-5, 5]$ to ensure accurate sigmoid approximation.

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

542-546](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L542-L546)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

98-100](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L98-L100)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

610-625](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L610-L625)

---

## Performance Characteristics

Training on encrypted data is computationally intensive compared to plaintext training.

### Timing Results

Based on the tutorial's example with 780 training samples:

| Metric | Value |
| --- | --- |
| Data encryption time | ~26 seconds |
| Average time per epoch | ~160 seconds |
| Total training time (5 epochs) | ~800 seconds (~13 minutes) |
| Final accuracy | ~70.4% |
| Accuracy difference (plain vs encrypted) | ~0% |

### Performance Factors

1. **Per-Sample Processing:**

* Forward pass: Dot product + sigmoid (3 multiplications)
* Backward pass: Gradient computation (3 multiplications)
* Each sample requires ~6 HE multiplications
2. **Decrypt-Encrypt Overhead:**

* Decryption: Near-instant
* Re-encryption: Negligible compared to training iteration
* Communication (in production): Few kilobytes per epoch
3. **Accuracy Preservation:**

* The encrypted training achieves the same accuracy as plaintext
* Sometimes noise can slightly improve or degrade results

### Optimization Opportunities

To reduce training time:

* Batch multiple samples (limited by SIMD slots)
* Use lower polynomial modulus degree (trades security/depth)
* Reduce number of epochs
* Use more powerful hardware

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

664-698](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L664-L698)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

530-536](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L530-L536)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

639-640](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L639-L640)

---

## Practical Deployment Considerations

In a real-world privacy-preserving scenario, the decrypt-encrypt cycle implies specific architectural patterns.

### Client-Server Architecture

```mermaid
flowchart TD

subgraph Server_Computation_Provider ["Server: Computation Provider"]
end

subgraph Client_Secret_Key_Holder ["Client: Secret Key Holder"]
end

SK["Secret Key"]
INIT_PARAMS["Initialize Model"]
DECRYPT_CYCLE["Decrypt ParametersEvery Epoch"]
RE_ENC["Re-encrypt Parameters"]
EVAL["Evaluate Accuracy"]
ENC_DATA["Encrypted Training Data"]
TRAIN_ITER["Training IterationForward + Backward"]
PARAM_UPDATE["Update Encrypted Parameters"]
```

**Distributed Training Architecture**

### Communication Pattern

Each epoch requires:

1. **Server → Client:** Encrypted updated parameters (~few KB)
2. **Client:** Decrypt, evaluate, re-encrypt
3. **Client → Server:** Re-encrypted parameters (~few KB)

Total communication per epoch: ~10-20 KB (depending on model size)

### Security Properties

* **Server never sees:** Raw training data, plaintext parameters, gradients in plain form
* **Client never reveals:** Secret key, plaintext parameters (only at initialization)
* **Privacy guarantee:** Server cannot learn anything about individual training samples beyond what's revealed by the final model

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

639-640](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L639-L640)

---

## Key Takeaways

| Aspect | Detail |
| --- | --- |
| **Multiplicative Depth** | 6 levels required (1 forward + 2 sigmoid + 3 backward) |
| **Parameter Configuration** | `poly_modulus_degree=8192`, 6 middle primes of 21 bits |
| **Sigmoid Approximation** | Degree-3 polynomial valid in $[-5, 5]$ |
| **Regularization** | Dual purpose: generalization + keeping outputs in valid range |
| **Decrypt-Encrypt Cycle** | Once per epoch to refresh noise budget |
| **Performance** | ~160 seconds/epoch for 780 samples |
| **Accuracy** | Matches plaintext training (~70.4% in example) |
| **Communication** | ~10-20 KB per epoch in client-server setup |

**Sources:** [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

402-698](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L402-L698)