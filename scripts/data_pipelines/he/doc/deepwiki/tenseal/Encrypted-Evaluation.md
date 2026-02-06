# Encrypted Evaluation

> **Relevant source files**
> * [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)

## Purpose and Scope

This page documents the evaluation-only workflow for logistic regression models on encrypted data using TenSEAL. This approach allows making predictions on encrypted test data using a pre-trained model with plain (or optionally encrypted) parameters. This is distinct from encrypted training covered in [6.1.1](/pfsongzw/TenSEAL/6.1.1-encrypted-training), which involves training the model itself on encrypted data. For information about the overall logistic regression architecture and sigmoid approximation, see [6.1](/pfsongzw/TenSEAL/6.1-encrypted-logistic-regression).

## Overview

Encrypted evaluation enables privacy-preserving inference by encrypting the input data while keeping the model parameters in plaintext. The server can compute predictions without ever seeing the raw input data, and the client decrypts only the final prediction. This workflow is significantly more efficient than encrypted training because it requires minimal multiplicative depth and avoids complex operations like sigmoid approximation during the forward pass.

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

233-236](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L233-L236)

## Key Differences from Training

The evaluation-only workflow differs substantially from encrypted training in terms of computational requirements, parameter selection, and operational complexity:

| Aspect | Encrypted Evaluation | Encrypted Training |
| --- | --- | --- |
| **Multiplicative Depth** | 1 (single dot product) | 6 (forward + backward + update) |
| **Sigmoid Required** | No (label deducible without it) | Yes (polynomial approximation needed) |
| **poly_modulus_degree** | 4096 | 8192 |
| **coeff_mod_bit_sizes** | [40, 20, 40] | [40, 21, 21, 21, 21, 21, 21, 40] |
| **global_scale** | 2^20 | 2^21 |
| **Decrypt-Encrypt Cycles** | None | Required per epoch |
| **Computational Time** | ~1 second (334 samples) | ~160 seconds per epoch |

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

283-301](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L283-L301)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

508-515](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L508-L515)

## The EncryptedLR Class for Evaluation

The `EncryptedLR` class provides a PyTorch-like interface for evaluating logistic regression models on encrypted data. For evaluation purposes, it implements a simplified forward pass that omits the sigmoid activation.

### Class Structure

```mermaid
flowchart TD

subgraph EncryptedLR_for_Evaluation ["EncryptedLR for Evaluation"]
end

INIT["init(torch_lr)Extracts weights and biasfrom PyTorch model"]
FORWARD["forward(enc_x)Returns: enc_x.dot(weight) + biasNO sigmoid applied"]
ENCRYPT["encrypt(context)Optional: Encrypt model parameters"]
DECRYPT["decrypt(context)Optional: Decrypt model parameters"]
TORCH_MODEL["PyTorch LR Modeltorch.nn.Linear"]
WEIGHTS["self.weight: list[float]self.bias: list[float]"]

    INIT --> WEIGHTS
    WEIGHTS --> FORWARD
    WEIGHTS --> ENCRYPT
```

### Rationale for Omitting Sigmoid

The sigmoid function is not computed during encrypted evaluation because:

1. **Label determination**: The sign of the output (positive/negative) is sufficient to determine the predicted class without computing σ(x)
2. **Efficiency**: Sigmoid approximation requires polynomial evaluation (depth 2-3 operations), increasing computation time
3. **Parameter requirements**: Omitting sigmoid allows using much smaller encryption parameters
4. **Decryption position**: Since decryption happens after the linear layer, sigmoid can be applied in plaintext if probabilities are needed

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

244-276](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L244-L276)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

342-345](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L342-L345)

## Context Configuration for Evaluation

### Parameter Selection

The evaluation context uses minimal parameters optimized for a single multiplication (dot product operation):

```mermaid
flowchart TD

subgraph Evaluation_Context_Setup ["Evaluation Context Setup"]
end

PARAMS["poly_modulus_degree: 4096coeff_mod_bit_sizes: [40, 20, 40]global_scale: 2^20"]
CONTEXT["ts.context(SCHEME_TYPE.CKKS)"]
GALOIS["generate_galois_keys()Required for dot product"]
DEPTH["Supports multiplicativedepth of 1"]
SECURITY["Maintains 128-bitsecurity level"]

    PARAMS --> CONTEXT
    CONTEXT --> GALOIS
    CONTEXT --> DEPTH
    CONTEXT --> SECURITY
```

### Context Creation Example

The context is created with CKKS scheme parameters that balance security and performance for evaluation:

* **poly_modulus_degree = 4096**: Determines the number of slots for SIMD batching (up to 2048 values)
* **coeff_mod_bit_sizes = [40, 20, 40]**: First and last primes handle encoding/decoding, middle prime handles one multiplication
* **global_scale = 2^20**: Precision level (~20 bits) sufficient for inference accuracy
* **galois_keys**: Essential for rotation operations during dot product computation

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

288-301](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L288-L301)

## Evaluation Process Flow

The encrypted evaluation workflow follows a straightforward pipeline from data encryption to accuracy computation:

```mermaid
sequenceDiagram
  participant Client
  participant EncData
  participant Model
  participant Result

  Note over Client: Create evaluation context
  Client->EncData: Encrypt test set
  EncData->Model: [ts.ckks_vector(ctx_eval, x.tolist())
  Model->Result: for x in x_test]
  Note over Client: Takes ~1 second for 334 samples
  Result->Client: forward(enc_x)
  Note over Client: Compute accuracy
```

### Step-by-Step Process

1. **Context Creation**: Initialize `ctx_eval` with evaluation-optimized parameters
2. **Test Set Encryption**: Encrypt all test samples using `ts.ckks_vector()`
3. **Model Initialization**: Create `EncryptedLR` instance from trained PyTorch model
4. **Optional Model Encryption**: Encrypt model parameters if hiding weights from server
5. **Encrypted Forward Pass**: Compute `enc_x.dot(weight) + bias` for each sample
6. **Decryption**: Decrypt output ciphertext to plaintext value
7. **Plaintext Sigmoid**: Apply sigmoid in plaintext (if probabilities needed)
8. **Accuracy Computation**: Compare predictions with true labels

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

307-388](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L307-L388)

## Implementation Details

### Data Encryption

Test data is encrypted as a list of CKKS vectors, with each sample encrypted independently:

```
enc_x_test = [ts.ckks_vector(ctx_eval, x.tolist()) for x in x_test]
```

This approach allows:

* Per-sample processing without batching complexity
* Independent decryption of individual predictions
* Flexibility in handling variable-length inference requests

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

324-328](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L324-L328)

### The encrypted_evaluation Function

The evaluation function processes each encrypted sample sequentially:

```mermaid
flowchart TD

START["encrypted_evaluation(model, enc_x_test, y_test)"]
LOOP["For each (enc_x, y) pair"]
FORWARD["enc_out = model(enc_x)Encrypted forward pass"]
DECRYPT["out = enc_out.decrypt()Plaintext value"]
SIGMOID["out = torch.sigmoid(out)Apply activation"]
COMPARE["if |out - y| < 0.5:correct += 1"]
ACCURACY["Return correct / len(x_test)"]

    START --> LOOP
    LOOP --> FORWARD
    FORWARD --> DECRYPT
    DECRYPT --> SIGMOID
    SIGMOID --> COMPARE
    COMPARE --> LOOP
    LOOP --> ACCURACY
```

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

363-381](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L363-L381)

## Model Parameter Handling

### Plain Parameters (Default)

By default, model weights and bias remain in plaintext during evaluation:

* **Advantages**: Faster computation, no additional encryption overhead
* **Security model**: Server learns model weights but never sees input data
* **Use case**: When model is public or server-owned

### Encrypted Parameters (Optional)

Model parameters can be encrypted using the `encrypt()` method:

```
eelr.encrypt(ctx_eval)
```

* **Advantages**: Complete privacy - server sees neither data nor model
* **Disadvantages**: Slower computation (ciphertext-ciphertext multiplication), higher depth requirement
* **Use case**: When both model and data must remain private from server

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

262-275](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L262-L275)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

336-338](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L336-L338)

## Performance Characteristics

### Time Complexity

For the heart disease dataset (334 test samples, 9 features):

| Operation | Time | Notes |
| --- | --- | --- |
| Test set encryption | ~1 second | One-time cost |
| Evaluation (334 samples) | ~1 second | Sequential processing |
| Per-sample inference | ~3 milliseconds | Dominated by dot product |

### Accuracy Preservation

Encrypted evaluation maintains high accuracy compared to plaintext:

```mermaid
flowchart TD

PLAIN["Plain Accuracy0.7036"]
ENCRYPTED["Encrypted Accuracy0.6737"]
DIFF["Difference0.0299(~3%)"]
NOTE["Small difference due toapproximate arithmetic in CKKS"]

    PLAIN --> DIFF
    ENCRYPTED --> DIFF
    DIFF --> NOTE
```

The minor accuracy difference stems from:

* **CKKS approximation**: Fixed-point representation introduces rounding errors
* **Noise growth**: Operations accumulate small computational noise
* **Beneficial noise**: Occasionally, noise can improve accuracy on specific samples

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

356-388](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L356-L388)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

392-395](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L392-L395)

## Use Cases and Deployment Patterns

### Client-Server Architecture

Encrypted evaluation is the foundation for privacy-preserving client-server inference:

```mermaid
flowchart TD

subgraph Communication ["Communication"]
end

subgraph Server_Side ["Server Side"]
end

subgraph Client_Side ["Client Side"]
end

DATA["Sensitive Data(medical, financial)"]
ENCRYPT["Encrypt withctx_eval"]
DECRYPT["Decrypt predictions"]
MODEL["Trained LR Model(plain parameters)"]
COMPUTE["Encrypted Inferenceenc_x.dot(weight) + bias"]
SEND["Send encrypted input~1-2KB per sample"]
RETURN["Return encrypted output~1KB per sample"]
CONTEXT["Public Context(no secret key)"]

    DATA --> ENCRYPT
    ENCRYPT --> SEND
    SEND --> COMPUTE
    MODEL --> COMPUTE
    COMPUTE --> RETURN
    RETURN --> DECRYPT
    CONTEXT --> COMPUTE
```

### Typical Applications

1. **Medical Diagnosis**: Patient data encrypted on device, diagnosis computed on hospital server
2. **Financial Risk Assessment**: Encrypted customer data evaluated against credit risk models
3. **Biometric Authentication**: Encrypted biometric templates matched against stored models
4. **Regulatory Compliance**: Data processing that meets GDPR/HIPAA requirements

### Integration with Larger Systems

For integration into full neural network pipelines, see:

* Convolutional neural networks: [6.2](/pfsongzw/TenSEAL/6.2-encrypted-neural-networks)
* Client-server deployment: [6.2.3](/pfsongzw/TenSEAL/6.2.3-client-server-deployment)
* Parameter selection for production: [5.3](/pfsongzw/TenSEAL/5.3-security-vs-performance-tradeoffs)

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

6-12](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L6-L12)

## Comparison: Evaluation vs Training Parameters

The parameter requirements for evaluation are significantly lower than for training:

```mermaid
flowchart TD

subgraph Computational_Time ["Computational Time"]
end

subgraph Context_Size_Impact ["Context Size Impact"]
end

subgraph Multiplicative_Depth_Requirements ["Multiplicative Depth Requirements"]
end

EVAL_DEPTH["Evaluation: Depth 1• dot(weight, x)• add(bias)"]
TRAIN_DEPTH["Training: Depth 6• Forward: dot + sigmoid (depth 3)• Backward: gradient computation (depth 2)• Update: parameter adjustment (depth 1)"]
EVAL_SIZE["Evaluation Context~78B - 1KB(minimal galois keys)"]
TRAIN_SIZE["Training Context~1-87MB(full galois keys)"]
EVAL_TIME["Evaluation~1 secondfor 334 samples"]
TRAIN_TIME["Training~160 secondsper epoch"]
```

### Why Evaluation is Faster

1. **No sigmoid approximation**: Saves 2 multiplications (x^2 and x^3 terms)
2. **No backward pass**: Training requires gradient computation through all operations
3. **No parameter updates**: Training performs encrypted arithmetic on gradients and weights
4. **Smaller ciphertexts**: Less coefficient modulus primes means smaller serialized data
5. **No decrypt-encrypt cycles**: Training must refresh ciphertext levels after each epoch

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

430-431](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L430-L431)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

508-515](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L508-L515)

## Code Structure Reference

### Key Classes and Functions

| Component | Location | Purpose |
| --- | --- | --- |
| `EncryptedLR.__init__()` | [Tutorial 1 <br> 246-251](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L246-L251) | Extracts PyTorch model parameters to lists |
| `EncryptedLR.forward()` | [Tutorial 1 <br> 252-257](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L252-L257) | Encrypted forward pass (no sigmoid) |
| `EncryptedLR.encrypt()` | [Tutorial 1 <br> 267-269](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L267-L269) | Optional model parameter encryption |
| `encrypted_evaluation()` | [Tutorial 1 <br> 363-381](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L363-L381) | Main evaluation loop with accuracy computation |
| Context setup | [Tutorial 1 <br> 292-301](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L292-L301) | Creates evaluation-optimized TenSEALContext |
| Test encryption | [Tutorial 1 <br> 324-328](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L324-L328) | Encrypts test data as list of CKKS vectors |

### Related Tutorial Sections

* **Plain LR training**: [Tutorial 1

129-220](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L129-L220)

 - Baseline for comparison
* **Encrypted training**: [Tutorial 1

402-698](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L402-L698)

 - Full training workflow
* **Distribution analysis**: [Tutorial 1

550-626](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1#L550-L626)

 - Validates sigmoid approximation range

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

244-388](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L244-L388)

## Best Practices

### Parameter Selection

1. **Start minimal**: Use evaluation parameters (depth 1) whenever possible
2. **Scale as needed**: Only increase parameters if operations require more depth
3. **Test accuracy**: Verify encryption noise doesn't significantly degrade predictions
4. **Monitor serialization size**: Smaller contexts reduce network overhead

### Error Handling

1. **Validate context**: Ensure galois keys are present before dot product operations
2. **Check ciphertext level**: Verify remaining multiplicative depth before operations
3. **Handle decryption errors**: CKKS produces approximate results - establish tolerance thresholds
4. **Monitor noise budget**: Track remaining computation capacity in ciphertexts

### Performance Optimization

1. **Batch when possible**: Encode multiple features in single ciphertext using SIMD slots
2. **Minimize decryptions**: Decrypt only final results, not intermediate values
3. **Reuse contexts**: Create context once, encrypt multiple samples with same parameters
4. **Consider model encryption tradeoff**: Weigh privacy gain against performance cost

**Sources**: [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

283-301](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L283-L301)

 [Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

342-345](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L342-L345)