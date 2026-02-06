# Client-Server Deployment

> **Relevant source files**
> * [Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb)

## Purpose and Scope

This page documents the client-server deployment architecture for privacy-preserving machine learning with TenSEAL. It covers the separation of responsibilities between client and server, context state management, serialization protocols, and communication patterns that enable encrypted inference without revealing sensitive data.

For neural network architecture considerations specific to homomorphic encryption, see [CNN Architecture Design for HE](/pfsongzw/TenSEAL/6.2.1-cnn-architecture-design-for-he). For details on encrypted convolution operations, see [Encrypted Convolution Operations](/pfsongzw/TenSEAL/6.2.2-encrypted-convolution-operations). For parameter selection affecting serialization size, see [Understanding HE Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters) and [Benchmarking and Analysis](/pfsongzw/TenSEAL/5.2-benchmarking-and-analysis).

## Architecture Overview

The client-server deployment pattern enables a privacy-preserving machine learning service where the client retains exclusive control of the secret key while the server performs encrypted inference using only public keys.

```mermaid
flowchart TD

subgraph Server_Side ["Server Side"]
end

subgraph Serialization_Layer ["Serialization Layer"]
end

subgraph Client_Side ["Client Side"]
end

CTX_PRIV["TenSEALContext(with secret_key)"]
DATA["Plain Data"]
ENC_DATA["Encrypted Data(CKKSVector)"]
SECRET["Secret Key(never transmitted)"]
DECRYPT["Decryptiondecrypt()"]
CTX_PUB["Public Contextmake_context_public()"]
CTX_BYTES["Serialized Contextserialize()"]
ENC_BYTES["Serialized Ciphertextserialize()"]
CTX_DESER["Deserialized Contextcontext_from()"]
ENC_INPUT["Encrypted Inputckks_vector_from()"]
MODEL["ModelConvMNIST.forward()"]
ENC_OUTPUT["Encrypted Output"]
VALIDATE["Validationgalois_keys()"]
Result["Plain Result"]

    VALIDATE --> MODEL
    DECRYPT --> Result
```

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

509-754](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L509-L754)

## TenSEALContext State Management

### Private vs Public Context

A `TenSEALContext` can exist in two states:

| State | Contains Secret Key | Can Decrypt | Can Encrypt | Use Case |
| --- | --- | --- | --- | --- |
| **Private** | Yes | Yes | Yes | Client-side operations |
| **Public** | No | No | Yes | Server-side computation |

The transition from private to public context is irreversible and performed using `make_context_public()`.

```
#mermaid-ozusutj7vk{font-family:ui-sans-serif,-apple-system,system-ui,Segoe UI,Helvetica;font-size:16px;fill:#333;}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#mermaid-ozusutj7vk .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#mermaid-ozusutj7vk .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#mermaid-ozusutj7vk .error-icon{fill:#dddddd;}#mermaid-ozusutj7vk .error-text{fill:#222222;stroke:#222222;}#mermaid-ozusutj7vk .edge-thickness-normal{stroke-width:1px;}#mermaid-ozusutj7vk .edge-thickness-thick{stroke-width:3.5px;}#mermaid-ozusutj7vk .edge-pattern-solid{stroke-dasharray:0;}#mermaid-ozusutj7vk .edge-thickness-invisible{stroke-width:0;fill:none;}#mermaid-ozusutj7vk .edge-pattern-dashed{stroke-dasharray:3;}#mermaid-ozusutj7vk .edge-pattern-dotted{stroke-dasharray:2;}#mermaid-ozusutj7vk .marker{fill:#999;stroke:#999;}#mermaid-ozusutj7vk .marker.cross{stroke:#999;}#mermaid-ozusutj7vk svg{font-family:ui-sans-serif,-apple-system,system-ui,Segoe UI,Helvetica;font-size:16px;}#mermaid-ozusutj7vk p{margin:0;}#mermaid-ozusutj7vk defs #statediagram-barbEnd{fill:#999;stroke:#999;}#mermaid-ozusutj7vk g.stateGroup text{fill:#dddddd;stroke:none;font-size:10px;}#mermaid-ozusutj7vk g.stateGroup text{fill:#333;stroke:none;font-size:10px;}#mermaid-ozusutj7vk g.stateGroup .state-title{font-weight:bolder;fill:#333;}#mermaid-ozusutj7vk g.stateGroup rect{fill:#ffffff;stroke:#dddddd;}#mermaid-ozusutj7vk g.stateGroup line{stroke:#999;stroke-width:1;}#mermaid-ozusutj7vk .transition{stroke:#999;stroke-width:1;fill:none;}#mermaid-ozusutj7vk .stateGroup .composit{fill:#f4f4f4;border-bottom:1px;}#mermaid-ozusutj7vk .stateGroup .alt-composit{fill:#e0e0e0;border-bottom:1px;}#mermaid-ozusutj7vk .state-note{stroke:#e6d280;fill:#fff5ad;}#mermaid-ozusutj7vk .state-note text{fill:#333;stroke:none;font-size:10px;}#mermaid-ozusutj7vk .stateLabel .box{stroke:none;stroke-width:0;fill:#ffffff;opacity:0.5;}#mermaid-ozusutj7vk .edgeLabel .label rect{fill:#ffffff;opacity:0.5;}#mermaid-ozusutj7vk .edgeLabel{background-color:#ffffff;text-align:center;}#mermaid-ozusutj7vk .edgeLabel p{background-color:#ffffff;}#mermaid-ozusutj7vk .edgeLabel rect{opacity:0.5;background-color:#ffffff;fill:#ffffff;}#mermaid-ozusutj7vk .edgeLabel .label text{fill:#333;}#mermaid-ozusutj7vk .label div .edgeLabel{color:#333;}#mermaid-ozusutj7vk .stateLabel text{fill:#333;font-size:10px;font-weight:bold;}#mermaid-ozusutj7vk .node circle.state-start{fill:#999;stroke:#999;}#mermaid-ozusutj7vk .node .fork-join{fill:#999;stroke:#999;}#mermaid-ozusutj7vk .node circle.state-end{fill:#dddddd;stroke:#f4f4f4;stroke-width:1.5;}#mermaid-ozusutj7vk .end-state-inner{fill:#f4f4f4;stroke-width:1.5;}#mermaid-ozusutj7vk .node rect{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-ozusutj7vk .node polygon{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-ozusutj7vk #statediagram-barbEnd{fill:#999;}#mermaid-ozusutj7vk .statediagram-cluster rect{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-ozusutj7vk .cluster-label,#mermaid-ozusutj7vk .nodeLabel{color:#333;}#mermaid-ozusutj7vk .statediagram-cluster rect.outer{rx:5px;ry:5px;}#mermaid-ozusutj7vk .statediagram-state .divider{stroke:#dddddd;}#mermaid-ozusutj7vk .statediagram-state .title-state{rx:5px;ry:5px;}#mermaid-ozusutj7vk .statediagram-cluster.statediagram-cluster .inner{fill:#f4f4f4;}#mermaid-ozusutj7vk .statediagram-cluster.statediagram-cluster-alt .inner{fill:#f8f8f8;}#mermaid-ozusutj7vk .statediagram-cluster .inner{rx:0;ry:0;}#mermaid-ozusutj7vk .statediagram-state rect.basic{rx:5px;ry:5px;}#mermaid-ozusutj7vk .statediagram-state rect.divider{stroke-dasharray:10,10;fill:#f8f8f8;}#mermaid-ozusutj7vk .note-edge{stroke-dasharray:5;}#mermaid-ozusutj7vk .statediagram-note rect{fill:#fff5ad;stroke:#e6d280;stroke-width:1px;rx:0;ry:0;}#mermaid-ozusutj7vk .statediagram-note rect{fill:#fff5ad;stroke:#e6d280;stroke-width:1px;rx:0;ry:0;}#mermaid-ozusutj7vk .statediagram-note text{fill:#333;}#mermaid-ozusutj7vk .statediagram-note .nodeLabel{color:#333;}#mermaid-ozusutj7vk .statediagram .edgeLabel{color:red;}#mermaid-ozusutj7vk #dependencyStart,#mermaid-ozusutj7vk #dependencyEnd{fill:#999;stroke:#999;stroke-width:1;}#mermaid-ozusutj7vk .statediagramTitleText{text-anchor:middle;font-size:18px;fill:#333;}#mermaid-ozusutj7vk :root{--mermaid-font-family:"trebuchet ms",verdana,arial,sans-serif;}context() createsgenerate_relin_keys()make_context_public()serialize() for transmissionPrivatePublicContains:- secret_key- public_key- galois_keys- relin_keysContains:- public_key- galois_keys- relin_keys        Missing:
        - secret_key (dropped)
```

**Client-side context preparation:**
[Tutorial 2 - Working with Approximate Numbers.ipynb

689-691](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L689-L691)

The client creates a copy of the context and drops the secret key before transmission:

```
server_context = context.copy()
server_context.make_context_public()
```

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

689-694](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L689-L694)

### Context Serialization

Serialization converts the context to bytes for network transmission:

```mermaid
flowchart TD

CTX["TenSEALContext"]
COPY["context.copy()"]
PUB["make_context_public()"]
SERIAL["serialize()"]
BYTES["bytes object"]
DESER["context_from(bytes)"]
SERVER_CTX["Server TenSEALContext"]

    CTX --> COPY
    COPY --> PUB
    PUB --> SERIAL
    SERIAL --> BYTES
    BYTES --> DESER
```

**Sources:** [Tutorial 2 - Working with Appropriate Numbers.ipynb

689-694](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Appropriate Numbers.ipynb#L689-L694)

## Communication Flow

### Complete Request-Response Cycle

```mermaid
sequenceDiagram
  participant Client
  participant create_ctx
  participant prepare_input
  participant Network
  participant prepare_input_server
  participant forward
  participant Server

  Note over Client,prepare_input: Phase 1: Client Preparation
  Client->create_ctx: create_ctx()
  create_ctx-->Client: ts.context(SCHEME_TYPE.CKKS, 8192, ...)
  Client->prepare_input: generate_galois_keys()
  prepare_input-->Client: context
  Client->Network: load_input() -> plain_image
  Network->Server: prepare_input(ctx, plain_image)
  Server->prepare_input_server: ts.im2col_encoding(ctx, plain_input, 7, 7, 3)
  prepare_input_server-->Server: enc_input
  Server->forward: context.copy()
  forward-->Server: server_context.make_context_public()
  Server->Network: server_context.serialize()
  Network->Client: encrypted_image.serialize()
  Note over Client,Network: Phase 2: Transmission
  Note over prepare_input_server,Server: Phase 3: Server Processing
  Note over Client,Network: Phase 4: Response Processing
```

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

528-750](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L528-L750)

## Client-Side Implementation

### Context Creation Function

The `create_ctx()` helper creates a CKKS context with parameters suitable for CNN inference:

[Tutorial 2 - Working with Approximate Numbers.ipynb

528-541](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L528-L541)

**Key parameters:**

* `poly_mod_degree`: 8192
* `coeff_mod_bit_sizes`: [40, 21, 21, 21, 21, 21, 21, 40]
* `global_scale`: 2^21
* Galois keys: Required for `conv2d_im2col` rotations

### Data Encryption Pipeline

```mermaid
flowchart TD

LOAD["load_input()Load image from disk"]
TRANSFORM["transforms.ComposeToTensor + Normalize"]
VIEW["view(28, 28)"]
PREPARE["prepare_input(ctx, plain_input)"]
IM2COL["ts.im2col_encoding(ctx, plain_input, 7, 7, 3)"]
VECTOR["CKKSVectorwindows_nb = 64"]
note1["Image preprocessing:mean=0.1307, std=0.3081"]
note2["Encoding for 7x7 kernelwith stride 3"]

    LOAD --> TRANSFORM
    TRANSFORM --> VIEW
    VIEW --> PREPARE
    PREPARE --> IM2COL
    IM2COL --> VECTOR
    TRANSFORM --> note1
    IM2COL --> note2
```

**Image loading and preprocessing:**
[Tutorial 2 - Working with Approximate Numbers.ipynb

544-552](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L544-L552)

**Encryption with im2col encoding:**
[Tutorial 2 - Working with Approximate Numbers.ipynb

555-558](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L555-L558)

### Client Query Construction

[Tutorial 2 - Working with Approximate Numbers.ipynb

676-701](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L676-L701)

The client constructs a dictionary containing serialized context and data:

```
client_query = {
    "data": encrypted_image,      # serialized CKKSVector
    "context": server_context,    # serialized public context
}
```

### Result Decryption and Post-Processing

[Tutorial 2 - Working with Approximate Numbers.ipynb

746-750](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L746-L750)

The client deserializes, decrypts, and applies softmax to obtain final predictions:

```mermaid
flowchart TD

RECV["Receive server_response"]
DESER["ts.ckks_vector_from(context, data)"]
DECRYPT["decrypt()"]
SOFTMAX["torch.softmax(result, 0)"]
ARGMAX["torch.argmax(probs)"]
LABEL["Final label"]
note["Softmax runs on clientbecause non-linear operationsare not HE-compatible"]

    RECV --> DESER
    DESER --> DECRYPT
    DECRYPT --> SOFTMAX
    SOFTMAX --> ARGMAX
    ARGMAX --> LABEL
    SOFTMAX --> note
```

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

746-750](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L746-L750)

## Server-Side Implementation

### ConvMNIST Model Class

The `ConvMNIST` class implements encrypted inference over MNIST images:

[Tutorial 2 - Working with Approximate Numbers.ipynb

577-626](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L577-L626)

**Class structure:**

| Component | Type | Purpose |
| --- | --- | --- |
| `conv1_weight` | list | First convolution layer weights |
| `conv1_bias` | list | First convolution layer biases |
| `fc1_weight` | list | First fully connected layer weights |
| `fc1_bias` | list | First fully connected layer bias |
| `fc2_weight` | list | Output layer weights |
| `fc2_bias` | list | Output layer bias |
| `windows_nb` | int | Number of im2col windows (64) |

### Input Preparation and Validation

The `prepare_input` static method handles deserialization and validation:

[Tutorial 2 - Working with Approximate Numbers.ipynb

612-622](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L612-L622)

```mermaid
flowchart TD

INPUT["prepare_input(context_bytes, ckks_vector_bytes)"]
DESER_CTX["ts.context_from(context)"]
DESER_VEC["ts.ckks_vector_from(ctx, ckks_vector)"]
VALIDATE["ctx.galois_keys()"]
RETURN["Return enc_x"]
ERROR1["DeserializationError"]
ERROR2["InvalidContext"]

    VALIDATE --> RETURN
    VALIDATE --> ERROR2
```

**Validation checks:**

1. Context deserialization succeeds
2. CKKSVector deserialization succeeds
3. Galois keys are present in the context

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

612-622](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L612-L622)

### Forward Pass Implementation

The `forward` method performs encrypted inference:

[Tutorial 2 - Working with Approximate Numbers.ipynb

593-609](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L593-L609)

```mermaid
flowchart TD

subgraph Output_Layer ["Output Layer"]
end

subgraph First_FC_Layer ["First FC Layer"]
end

subgraph Convolution_Layer ["Convolution Layer"]
end

INPUT["forward(enc_x: CKKSVector)"]
LOOP["for kernel, bias in zip(conv1_weight, conv1_bias)"]
CONV["y = enc_x.conv2d_im2col(kernel, windows_nb)"]
ADD1["y = y + bias"]
APPEND["channels.append(y)"]
PACK["ts.CKKSVector.pack_vectors(channels)"]
SQUARE1["out.square_()"]
MM1["out.mm_(fc1_weight)"]
ADD2["out = out + fc1_bias"]
SQUARE2["out.square_()"]
MM2["out.mm_(fc2_weight)"]
ADD3["out = out + fc2_bias"]
OUTPUT["return out"]

    INPUT --> LOOP
    LOOP --> CONV
    CONV --> ADD1
    ADD1 --> APPEND
    APPEND --> PACK
    PACK --> SQUARE1
    SQUARE1 --> MM1
    MM1 --> ADD2
    ADD2 --> SQUARE2
    SQUARE2 --> MM2
    MM2 --> ADD3
    ADD3 --> OUTPUT
```

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

593-609](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L593-L609)

### Server Inference Execution

[Tutorial 2 - Working with Approximate Numbers.ipynb

720-726](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L720-L726)

The server deserializes inputs, runs inference, and serializes the result:

```
encrypted_query = model.prepare_input(client_query["context"], client_query["data"])
encrypted_result = model(encrypted_query).serialize()

server_response = {
    "data": encrypted_result
}
```

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

720-726](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L720-L726)

## Privacy Guarantees

### Information Isolation

```mermaid
flowchart TD

subgraph Server_Never_Sees ["Server Never Sees"]
end

subgraph Server_Has_Access_To ["Server Has Access To"]
end

subgraph Client_Has_Access_To ["Client Has Access To"]
end

N1["Secret Key"]
N2["Plain Input Data"]
N3["Plain Intermediate Activations"]
N4["Plain Output Predictions"]
S1["Public Context"]
S2["Encrypted Input"]
S3["Encrypted Intermediate Results"]
S4["Encrypted Output"]
S5["Model Weights (plain)"]
C1["Secret Key"]
C2["Plain Data"]
C3["Plain Results"]
C4["Encrypted Data"]
C5["Public Context"]
BARRIER["Cryptographic Boundary"]
```

### What the Server Cannot Do

| Operation | Possible | Reason |
| --- | --- | --- |
| Decrypt ciphertext | ❌ | No secret key |
| View input data | ❌ | Only sees ciphertext |
| View intermediate activations | ❌ | All operations preserve encryption |
| View output predictions | ❌ | Result is encrypted |
| Modify computation | ✅ | Server controls model weights |
| Refuse service | ✅ | Server can choose not to compute |
| Log ciphertexts | ✅ | But cannot decrypt them |

### What the Client Must Trust

The client must trust that:

1. The server executes the correct model architecture
2. The server uses the intended model weights
3. The server does not substitute different encrypted results

The client does **not** need to trust the server to keep data private—cryptographic guarantees ensure privacy regardless of server behavior.

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

509-754](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L509-L754)

## Communication Overhead

### Serialization Sizes

| Component | Approximate Size | Parameters Affecting Size |
| --- | --- | --- |
| **Public Context** | 78 B to 87 MB | `poly_modulus_degree`, `coeff_mod_bit_sizes`, presence of `galois_keys` |
| **Encrypted Input** (28×28 image) | ~476 KB | `poly_modulus_degree`, `coeff_mod_bit_sizes`, number of ciphertexts |
| **Encrypted Output** (10 logits) | ~70 KB | Same as input |

For detailed benchmarking methodology and size analysis, see [Benchmarking and Analysis](/pfsongzw/TenSEAL/5.2-benchmarking-and-analysis).

### Data Transfer Pattern

```mermaid
flowchart TD

CLIENT["Client"]
NETWORK["Network"]
SERVER["Server"]

    CLIENT --> NETWORK
    NETWORK --> SERVER
    SERVER --> NETWORK
    NETWORK --> CLIENT
```

**Optimization considerations:**

* Context needs to be transmitted only once per session
* Context can be cached on the server
* Multiple inferences can reuse the same context
* Total per-inference overhead: ~546 KB round-trip

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

528-750](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L528-L750)

 [Tutorial 3 - benchmarking](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 3 - benchmarking)

 (referenced from diagram 6 in context)

## Best Practices

### Context Management

1. **Create context once**: Generate the context on the client and reuse it for multiple inferences
2. **Cache public context**: Server can cache the deserialized public context across requests
3. **Validate galois keys**: Always check `ctx.galois_keys()` on the server to ensure rotations are possible
4. **Never transmit secret key**: Always call `make_context_public()` before serialization

### Error Handling

Implement proper exception handling for:

| Error Type | When It Occurs | Mitigation |
| --- | --- | --- |
| `DeserializationError` | Invalid serialized bytes | Validate serialization format, check network integrity |
| `InvalidContext` | Missing galois keys | Client must call `generate_galois_keys()` before serialization |
| Decryption failure | Corrupted ciphertext | Verify ciphertext integrity, check parameter compatibility |

[Tutorial 2 - Working with Approximate Numbers.ipynb

614-621](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L614-L621)

### Parameter Selection

For CNN inference with convolutions:

* **Minimum `poly_modulus_degree`**: 8192
* **Required keys**: Galois keys (for rotations), relinearization keys (for multiplications)
* **Multiplicative depth**: Plan for depth ≥ 6 for multi-layer networks
* **Scale**: 2^21 to 2^26 depending on precision requirements

For parameter tuning guidance, see [Security vs Performance Tradeoffs](/pfsongzw/TenSEAL/5.3-security-vs-performance-tradeoffs).

### Performance Optimization

1. **Minimize serialization calls**: Serialize only when necessary for transmission
2. **Batch processing**: Process multiple inputs with the same context
3. **Server-side caching**: Cache deserialized context and model parameters
4. **Parallel inference**: Server can process multiple encrypted queries independently

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

528-750](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L528-L750)