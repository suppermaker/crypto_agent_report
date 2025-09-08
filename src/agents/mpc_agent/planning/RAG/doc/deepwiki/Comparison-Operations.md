# Comparison Operations

> **Relevant source files**
> * [NssMPC/crypto/aux_parameter/mac_keys/mac_key.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/aux_parameter/mac_keys/mac_key.py)
> * [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/base.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/base.py)
> * [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py)
> * [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py)
> * [csprng/version.txt](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/csprng/version.txt)
> * [debug/application/neural_network/3pc/P1.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/3pc/P1.py)

This document details the secure comparison operations available in NssMPClib. Comparison operations are fundamental building blocks in secure multi-party computation (MPC) but are significantly more complex to implement than basic arithmetic operations due to their non-linear nature. This page covers the implementation of secure comparison protocols, focusing on the honest majority 3-party model using Replicated Secret Sharing.

For information about basic arithmetic operations, see [Arithmetic Operations](/XidianNSS/NssMPClib/4.1-arithmetic-operations).

## 1. Overview of Comparison Operations

NssMPClib implements secure comparison operations that work on secret-shared values without revealing the underlying data. The primary implementation focuses on the honest majority 3-party model using Replicated Secret Sharing (RSS).

### Core Comparison Functions

| Function | Purpose | Implementation |
| --- | --- | --- |
| `secure_ge(x, y)` | Greater than or equal comparison | MSB extraction of `x - y` |
| MSB extraction | Extract most significant bit | VSigma protocol with Function Secret Sharing |

Comparison Operations Architecture

```mermaid
flowchart TD

SecureGE["secure_ge"]
MSBWithOS["msb_with_os_without_mac_check"]
VSigmaKeys["VSigmaKey retrieval"]
DeltaComp["Delta computation"]
ReconOp["recon operations"]
VSigmaEval["VSigma.eval"]
B2A["b2a conversion"]
MacCheck["mac_check"]
CheckZero["check_zero"]
CheckEqual["check_is_all_element_equal"]
MACBuffer["MAC_BUFFER"]
VSigma["VSigma protocol"]
BaseOps["Base operations"]
ASSProtocols["ASS protocols"]

MSBWithOS --> VSigmaKeys
MSBWithOS --> DeltaComp
MSBWithOS --> ReconOp
MSBWithOS --> VSigmaEval
MSBWithOS --> B2A
SecureGE --> MACBuffer
VSigmaKeys --> VSigma
ReconOp --> BaseOps
B2A --> ASSProtocols

subgraph Dependencies ["Dependencies"]
    VSigma
    BaseOps
    ASSProtocols
end

subgraph subGraph2 ["Integrity Verification"]
    MacCheck
    CheckZero
    CheckEqual
    MACBuffer
    MacCheck --> CheckZero
end

subgraph subGraph1 ["MSB Implementation"]
    VSigmaKeys
    DeltaComp
    ReconOp
    VSigmaEval
    B2A
end

subgraph subGraph0 ["Compare Module"]
    SecureGE
    MSBWithOS
    SecureGE --> MSBWithOS
end
```

Sources: [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py L1-L29](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py#L1-L29)

 [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py L1-L95](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py#L1-L95)

 [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/base.py L152-L210](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/base.py#L152-L210)

## 2. Greater Than or Equal Implementation

The `secure_ge` function implements secure comparison for RSS-shared values using MSB extraction.

### Function Signature and Flow

The `secure_ge` function is defined in [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py L8-L29](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py#L8-L29)

:

```python
def secure_ge(x, y):
    """
    Gets the most significant bit of an RSS sharing ⟨x⟩
    :param x: an RSS sharing ⟨x⟩  
    :param y: an RSS sharing ⟨y⟩
    :return: the most significant bit of x
    """
```

Secure Greater-Equal Implementation Flow

```mermaid
flowchart TD

Input["x_RSS_y_RSS"]
Diff["z_equals_x_minus_y"]
TypeCast["dtype_conversion_to_int"]
MSBCall["msb_with_os_without_mac_check"]
MACBuf["MAC_BUFFER_add"]
Transform["result_transformation"]
Output["comparison_result"]
ResMAC["res_mac_v_mac_key"]
Shape["shape_restoration"]
Scale["scale_adjustment"]
Final["res_star_scale_minus_1_star_minus_1"]

MSBCall --> ResMAC

subgraph subGraph1 ["Data Flow Details"]
    ResMAC
    Shape
    Scale
    Final
    ResMAC --> Shape
    Shape --> Scale
    Scale --> Final
end

subgraph subGraph0 ["secure_ge Execution"]
    Input
    Diff
    TypeCast
    MSBCall
    MACBuf
    Transform
    Output
    Input --> Diff
    Diff --> TypeCast
    TypeCast --> MSBCall
    MSBCall --> MACBuf
    MACBuf --> Transform
    Transform --> Output
end
```

### Implementation Steps

1. **Difference Computation**: `z = x - y`
2. **Type Conversion**: Convert `dtype` to `'int'` for MSB extraction
3. **MSB Extraction**: Call `msb_with_os_without_mac_check(z)`
4. **MAC Buffering**: Add result to `MAC_BUFFER` for integrity verification
5. **Result Transformation**: `(res.view(shape) * res.scale - 1) * -1`

The transformation in step 5 converts the MSB result to a proper comparison result where 1 indicates `x >= y` and 0 indicates `x < y`.

Sources: [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py L8-L29](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py#L8-L29)

## 3. Most Significant Bit Extraction

The `msb_with_os_without_mac_check` function implements MSB extraction using the VSigma protocol, which is based on Function Secret Sharing techniques for secure bit extraction.

### Protocol Implementation

MSB Extraction with VSigma Protocol

```mermaid
flowchart TD

GetSelfKeys["party_get_param_VSigmaKey_self"]
GetNextKeys["next_party_get_param_VSigmaKey"]
GetPrevKeys["pre_party_get_param_VSigmaKey"]
BuildRDXList["rdx_list_construction"]
ComputeDeltas["delta0_delta1_delta2_computation"]
ReconDeltas["recon_delta_values_to_parties"]
VSigmaEval1["VSigma_eval_dt1_k1_c1"]
VSigmaEval2["VSigma_eval_dt2_k0_c0"]
B2AConvert["b2a_conversion_v1_v2"]
ShareTableOps["share_table_operations"]
MACComputation["mac_v1_mac_v2_computation"]
ReshareResult["reshare_v_mac_v"]

GetSelfKeys --> BuildRDXList
GetNextKeys --> BuildRDXList
GetPrevKeys --> BuildRDXList
ReconDeltas --> VSigmaEval1
ReconDeltas --> VSigmaEval2
B2AConvert --> ShareTableOps

subgraph subGraph3 ["Final Assembly"]
    ShareTableOps
    MACComputation
    ReshareResult
    ShareTableOps --> MACComputation
    MACComputation --> ReshareResult
end

subgraph subGraph2 ["VSigma Evaluation Phase"]
    VSigmaEval1
    VSigmaEval2
    B2AConvert
    VSigmaEval1 --> B2AConvert
    VSigmaEval2 --> B2AConvert
end

subgraph subGraph1 ["Delta Computation Phase"]
    BuildRDXList
    ComputeDeltas
    ReconDeltas
    BuildRDXList --> ComputeDeltas
    ComputeDeltas --> ReconDeltas
end

subgraph subGraph0 ["Key Retrieval Phase"]
    GetSelfKeys
    GetNextKeys
    GetPrevKeys
end
```

### Key Components

1. **VSigma Key Management**: Each party retrieves `VSigmaKey` parameters using `party.get_param()`
2. **Random Masking**: Constructs `rdx_list` with appropriate random values for each party
3. **Delta Computation**: Computes `delta0`, `delta1`, `delta2` by adding masks to input
4. **Reconstruction**: Uses `recon()` to reconstruct specific delta values at designated parties
5. **VSigma Evaluation**: Calls `VSigma.eval()` with reconstructed values and keys
6. **Boolean to Arithmetic**: Converts boolean shares to arithmetic shares using `b2a()`
7. **MAC Integration**: Computes MAC values for integrity verification
8. **Resharing**: Final `reshare()` operation to distribute the result

### MAC Integration

The function generates MAC verification data but defers the actual checking:

* Returns `mac_v` alongside the result for later verification
* MAC keys are retrieved from `PartyRuntime.party.get_param(MACKey, num)`
* MAC values are computed using `RingTensor.mul()` operations

Sources: [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py L21-L95](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py#L21-L95)

 [NssMPC/crypto/aux_parameter/mac_keys/mac_key.py L1-L28](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/aux_parameter/mac_keys/mac_key.py#L1-L28)

## 4. Integrity Verification and MAC Operations

The comparison operations in NssMPClib include comprehensive integrity verification through Message Authentication Codes (MAC) and consistency checking.

### MAC Verification Functions

The base module provides several integrity verification functions:

| Function | Purpose | Implementation |
| --- | --- | --- |
| `mac_check(x, mx, mac_key)` | Verify MAC of RSS value | Uses random masking and zero checking |
| `check_zero(x)` | Check if RSS sharing is zero | Multiplies with random value and opens |
| `check_is_all_element_equal(x, y)` | Check element-wise equality | Computes difference and validates sum |

MAC Verification Protocol

```mermaid
sequenceDiagram
  participant Current Party
  participant Party i+1
  participant Party i+2

  note over Current Party,Party i+2: mac_check(x, mx, mac_key)
  Current Party->>Current Party: "r = rand_like(x)"
  Current Party->>Current Party: "mr = mul_with_out_trunc(r, mac_key)"
  Current Party->>Current Party: "ro = coin(x.numel())"
  Current Party->>Current Party: "v = r + x * ro"
  Current Party->>Current Party: "w = mr + mx * ro"
  Current Party->>Party i+1: "open(v)"
  Current Party->>Party i+2: "open(v)"
  Current Party->>Current Party: "check_zero(w - mac_key * v)"
```

### Zero Checking Protocol

The `check_zero` function verifies if a secret-shared value is zero:

1. Generate random value `r` with `rand_like(x)`
2. Compute `w = mul_with_out_trunc(x, r)`
3. Open `w` to all parties
4. Verify `w == 0` for all elements
5. Raise `ValueError` if any element is non-zero

### Consistency Verification

The `open` and `recon` functions include built-in consistency checking:

* Compare shares received from different parties
* Raise `ValueError` if shares don't match: "The two parties' calculations do not agree, and there may be a malicious party involved!"

Sources: [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/base.py L152-L210](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/base.py#L152-L210)

 [NssMPC/crypto/aux_parameter/mac_keys/mac_key.py L1-L28](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/aux_parameter/mac_keys/mac_key.py#L1-L28)

## 5. Auxiliary Parameters for Comparison

Comparison operations require several types of pre-computed auxiliary parameters for secure and efficient execution.

### Parameter Types

| Parameter | Class/Module | Purpose | Usage in Comparison |
| --- | --- | --- | --- |
| VSigma Keys | `VSigmaKey` | Function Secret Sharing keys | MSB extraction in `msb_with_os_without_mac_check` |
| MAC Keys | `MACKey` | Integrity verification | MAC computation and verification |
| Share Tables | `MACKey.share_table` | Shared random values | Used in MSB protocol for masking |
| MAC Tables | `MACKey.smac_table` | Shared MAC values | MAC value computation |

### MAC Key Structure

The `MACKey` class encapsulates multiple components:

```python
class MACKey(Parameter):
    def __init__(self, share_table=None, mac_key=None, smac_table=None):
        self.share_table = share_table    # ReplicatedSecretSharing
        self.mac_key = mac_key           # RingTensor  
        self.smac_table = smac_table     # ReplicatedSecretSharing
```

### Parameter Generation

MAC keys are generated using the `MACKey.gen()` static method:

1. Generate `table1 = RingTensor.ones([num_of_keys, 1])`
2. Create `share_tables = ReplicatedSecretSharing.share(table1)`
3. Generate `mac_key = RingTensor.random([num_of_keys, 1])`
4. Create `share_keys = ReplicatedSecretSharing.share(mac_key)`
5. Compute `mac_table = table1 * mac_key`
6. Create `smac_tables = ReplicatedSecretSharing.share(mac_table)`

### Parameter Retrieval

Parameters are retrieved during protocol execution using `party.get_param()`:

* VSigma keys: `party.get_param(f'VSigmaKey_{party.party_id}_0', num)`
* MAC keys: `party.get_param(MACKey, num)`

Sources: [NssMPC/crypto/aux_parameter/mac_keys/mac_key.py L1-L28](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/aux_parameter/mac_keys/mac_key.py#L1-L28)

 [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py L27-L77](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py#L27-L77)

## 6. Integration with Applications

Comparison operations are essential for secure neural network inference and other privacy-preserving applications.

### Neural Network Integration

In the neural network party implementations, comparison operations are configured through provider setup:

```markdown
# From debug/application/neural_network/3pc/P1.py
P.set_comparison_provider()  # Sets up comparison operation providers
```

Application Usage in Neural Networks

```mermaid
flowchart TD

PartyInit["HonestMajorityNeuralNetWork3PC"]
CompProvider["set_comparison_provider"]
OnlinePhase["P_online"]
ReceiveInput["receive_share_from"]
NetForward["net_forward_pass"]
OutputResult["output_restore"]
ReLUActivation["ReLU_secure_ge_0_x"]
MaxPooling["MaxPool_secure_ge_comparisons"]
Classification["argmax_secure_ge"]

OnlinePhase --> ReceiveInput
NetForward --> ReLUActivation
NetForward --> MaxPooling
NetForward --> Classification
Classification --> OutputResult

subgraph subGraph2 ["Comparison Usage"]
    ReLUActivation
    MaxPooling
    Classification
end

subgraph subGraph1 ["Secure Inference Operations"]
    ReceiveInput
    NetForward
    OutputResult
    ReceiveInput --> NetForward
end

subgraph subGraph0 ["Neural Network Setup"]
    PartyInit
    CompProvider
    OnlinePhase
    PartyInit --> CompProvider
    CompProvider --> OnlinePhase
end
```

### Usage Pattern

The typical usage pattern in applications:

1. **Setup Phase**: Call `set_comparison_provider()` to configure auxiliary parameters
2. **Input Phase**: Receive secret-shared inputs using `receive_share_from()`
3. **Computation Phase**: Neural network operations internally use `secure_ge()` for activations
4. **Output Phase**: Restore and convert results using `restore().convert_to_real_field()`

The comparison operations are abstracted away from the application developer - they are used internally by the neural network operations but configured through the provider system.

Sources: [debug/application/neural_network/3pc/P1.py L15-L34](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/application/neural_network/3pc/P1.py#L15-L34)

## 7. Performance Considerations

Comparison operations have higher computational and communication costs compared to arithmetic operations due to their complexity.

### Complexity Sources

1. **Interactive Protocols**: MSB extraction requires multiple communication rounds
2. **Function Secret Sharing**: VSigma evaluation adds computational overhead
3. **Parameter Dependencies**: Requires pre-computed VSigma keys and MAC keys
4. **Type Conversions**: Boolean to arithmetic conversion (`b2a`) adds overhead
5. **Integrity Verification**: MAC computations and consistency checks

### Optimization Strategies

| Optimization | Implementation | Benefit |
| --- | --- | --- |
| Deferred MAC Checking | `msb_with_os_without_mac_check` | Reduces immediate round complexity |
| MAC Buffering | `MAC_BUFFER.add()` | Batches MAC verification |
| Batched Operations | Vectorized operations on tensors | Amortizes setup costs |
| Parameter Reuse | Pre-computed auxiliary parameters | Reduces online computation |

### Communication Patterns

The comparison operations involve several communication phases:

1. **Parameter Exchange**: VSigma key sharing between virtual parties
2. **Reconstruction**: `recon()` operations for delta values
3. **Opening**: `open()` operations for MAC verification
4. **Resharing**: Final `reshare()` to distribute results

The implementation minimizes communication by using the replicated secret sharing structure efficiently.

Sources: [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py L8-L29](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py#L8-L29)

 [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py L21-L95](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py#L21-L95)

## 8. Summary

Secure comparison operations in NssMPClib are implemented primarily using MSB extraction and Function Secret Sharing techniques. The core operation is `secure_ge`, which determines if one secret-shared value is greater than or equal to another. These operations are crucial building blocks for more complex secure computation applications, particularly in machine learning inference.

The implementation focuses on the 3-party honest majority model using Replicated Secret Sharing, with consideration for both security and performance.

Sources: [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py L1-L29](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py#L1-L29)

 [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py L1-L94](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py#L1-L94)