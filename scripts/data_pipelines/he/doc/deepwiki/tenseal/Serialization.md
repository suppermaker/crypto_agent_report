# Serialization

> **Relevant source files**
> * [cmake/protobuf.cmake](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/protobuf.cmake)
> * [cmake/tenseal.cmake](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/tenseal.cmake)
> * [cmake/tests.cmake](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/tests.cmake)
> * [requirements_dev.lock](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/requirements_dev.lock)
> * [tenseal/enc_context.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/enc_context.py)
> * [tests/python/tenseal/tensors/test_serialization.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_serialization.py)
> * [tests/python/tenseal/test_serialization.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_serialization.py)
> * [tests/python/tenseal/test_tensealcontext.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_tensealcontext.py)

This page documents the serialization system in TenSEAL, which enables saving and loading encrypted objects like contexts, vectors, and tensors. Serialization is crucial for sharing encrypted data between applications, persisting encrypted computations, and implementing distributed homomorphic encryption workflows. For information about specific encrypted data types that can be serialized, see [Encrypted Vectors](/OpenMined/TenSEAL/3.2-encrypted-vectors) and [Encrypted Tensors](/OpenMined/TenSEAL/3.3-encrypted-tensors).

## Overview of Serialization in TenSEAL

TenSEAL uses Protocol Buffers (protobuf) as its serialization framework, providing a compact binary format for encrypted objects. The serialization system supports both full and partial serialization of cryptographic contexts and allows encrypted objects to be serialized independently from their contexts.

```mermaid
flowchart TD

subgraph Protocol_Buffers ["Protocol Buffers"]
end

subgraph Serializable_Components ["Serializable Components"]
end

Context["TenSEALContext"]
BFVVec["BFVVector"]
CKKSVec["CKKSVector"]
BFVTensor["BFVTensor"]
CKKSTensor["CKKSTensor"]
ContextProto["tensealcontext.proto"]
TensorsProto["tensors.proto"]

    Context --> ContextProto
    BFVVec --> TensorsProto
    CKKSVec --> TensorsProto
    BFVTensor --> TensorsProto
    CKKSTensor --> TensorsProto
    ContextProto --> Context
    TensorsProto --> BFVVec
    TensorsProto --> CKKSVec
    TensorsProto --> BFVTensor
    TensorsProto --> CKKSTensor
```

Sources: [cmake/protobuf.cmake L1-L88](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/protobuf.cmake#L1-L88)

 [tenseal/enc_context.py L181-L191](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/enc_context.py#L181-L191)

## Context Serialization

The `TenSEALContext` object is the central component that holds encryption parameters and keys. Serializing and deserializing this object properly is essential for working with encrypted data.

### Serializing a Context

You can control which keys are included in the serialized context through parameters to the `serialize()` method:

```mermaid
flowchart TD

Context["TenSEALContext"]
Serialize["serialize()Params:- save_public_key- save_secret_key- save_galois_keys- save_relin_keys"]
SerializedData["Serialized Binary Data"]
Deserialize["context_from()"]
NewContext["New TenSEALContext"]

    Context --> Serialize
    Serialize --> SerializedData
    SerializedData --> Deserialize
    Deserialize --> NewContext
```

Sources: [tenseal/enc_context.py L181-L191](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/enc_context.py#L181-L191)

 [tests/python/tenseal/test_serialization.py L242-L391](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_serialization.py#L242-L391)

The serialization parameters allow fine-grained control over which keys are included:

| Parameter | Default | Purpose |
| --- | --- | --- |
| `save_public_key` | `True` | Include public key in serialized data |
| `save_secret_key` | `False` | Include secret key in serialized data |
| `save_galois_keys` | `True` | Include Galois keys in serialized data |
| `save_relin_keys` | `True` | Include relinearization keys in serialized data |

Sources: [tenseal/enc_context.py L181-L191](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/enc_context.py#L181-L191)

 [tests/python/tenseal/test_serialization.py L242-L391](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_serialization.py#L242-L391)

### Deserializing a Context

To load a context from serialized data:

```
# Deserialize a context
serialized_context = original_context.serialize()
loaded_context = ts.context_from(serialized_context)
```

When deserializing, you can optionally specify the number of threads for parallel computation:

```
# Deserialize with specific thread count
loaded_context = ts.context_from(serialized_context, n_threads=4)
```

Sources: [tenseal/enc_context.py L167-L179](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/enc_context.py#L167-L179)

 [tests/python/tenseal/test_serialization.py L25-L28](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_serialization.py#L25-L28)

### Context Serialization Use Cases

1. **Private Context Sharing**: Serialize with `save_secret_key=True` to share a complete context including decryption capabilities.
2. **Public Context Distribution**: Serialize with `save_secret_key=False` (default) to share only encryption capabilities.
3. **Optimized Context Distribution**: Selectively include only the keys needed for specific operations.

Sources: [tests/python/tenseal/test_serialization.py L242-L391](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_serialization.py#L242-L391)

## Encrypted Vector and Tensor Serialization

TenSEAL provides serialization for both BFV and CKKS encrypted vectors and tensors.

### Vector Serialization

Encrypt vectors can be serialized using the `serialize()` method:

```mermaid
flowchart TD

subgraph Vector_Serialization ["Vector Serialization"]
end

Vec["BFVVector/CKKSVector"]
VecSerialize["serialize()"]
SerializedVec["Serialized Vector"]
RegularDeserialize["*_vector_from(context, data)"]
LazyDeserialize["lazy_*_vector_from(data)"]
ReconVec["Reconstructed Vector"]
LazyVec["Lazy Vector (no context)"]
LinkContext["link_context(context)"]

    Vec --> VecSerialize
    VecSerialize --> SerializedVec
    SerializedVec --> RegularDeserialize
    SerializedVec --> LazyDeserialize
    RegularDeserialize --> ReconVec
    LazyDeserialize --> LazyVec
    LazyVec --> LinkContext
    LinkContext --> ReconVec
```

Sources: [tests/python/tenseal/tensors/test_serialization.py L47-L64](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_serialization.py#L47-L64)

 [tests/python/tenseal/tensors/test_serialization.py L252-L272](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_serialization.py#L252-L272)

 [tests/python/tenseal/tensors/test_serialization.py L496-L512](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_serialization.py#L496-L512)

### Tensor Serialization

Encrypted tensors are serialized in the same way as vectors:

```
# Serialize and deserialize a CKKS tensor
serialized_tensor = ckks_tensor.serialize()
loaded_tensor = ts.ckks_tensor_from(context, serialized_tensor)

# Using lazy loading
lazy_tensor = ts.lazy_ckks_tensor_from(serialized_tensor)
lazy_tensor.link_context(context)
```

Sources: [tests/python/tenseal/tensors/test_serialization.py L518-L548](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_serialization.py#L518-L548)

## Lazy Loading

TenSEAL supports a unique "lazy loading" feature for encrypted vectors and tensors. This allows you to deserialize an encrypted object without immediately attaching it to a context, which is useful for scenarios where:

1. The context might not be available at deserialization time
2. You want to defer context selection until later in the application flow
3. You're building a system that manages multiple contexts

```mermaid
sequenceDiagram
  participant App
  participant Vector
  participant Storage
  participant Context

  App->Vector: serialize()
  Vector-->App: serialized_data
  App->Storage: Save serialized_data
  Note over App,Storage: Later in application lifecycle
  App->Storage: Load serialized_data
  Storage-->App: serialized_data
  App->Vector: lazy_*_from(serialized_data)
  Vector-->App: lazy_vector (no context)
  Note over App,Context: When context becomes available
  App->Context: Load or create context
  Context-->App: context
  App->Vector: link_context(context)
  Vector-->App: Fully functional encrypted vector
```

Sources: [tests/python/tenseal/tensors/test_serialization.py L252-L272](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_serialization.py#L252-L272)

 [tests/python/tenseal/tensors/test_serialization.py L496-L512](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_serialization.py#L496-L512)

 [tests/python/tenseal/tensors/test_serialization.py L529-L548](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_serialization.py#L529-L548)

## Implementation Details

TenSEAL's serialization is implemented using Protocol Buffers with two main proto files:

1. `tensealcontext.proto` - Defines the serialization format for `TenSEALContext`
2. `tensors.proto` - Defines the serialization formats for all encrypted vectors and tensors

The Protocol Buffers code is compiled during the build process and linked with the TenSEAL library:

```mermaid
flowchart TD

subgraph TenSEAL_Library ["TenSEAL Library"]
end

subgraph Build_System ["Build System"]
end

ProtoFiles["Proto Filestensealcontext.prototensors.proto"]
ProtocCompiler["protoc Compiler"]
CppFiles["Generated C++ Filestensealcontext.pb.cctensors.pb.cc"]
ProtoLib["tenseal_proto Library"]
TenSEALLib["TenSEAL C++ Library"]
PythonModule["Python _tenseal_cpp Module"]

    ProtoFiles --> ProtocCompiler
    ProtocCompiler --> CppFiles
    CppFiles --> ProtoLib
    ProtoLib --> TenSEALLib
    TenSEALLib --> PythonModule
```

Sources: [cmake/protobuf.cmake L69-L86](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/protobuf.cmake#L69-L86)

 [cmake/tenseal.cmake L15-L33](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/cmake/tenseal.cmake#L15-L33)

## Serialization Compatibility

TenSEAL's serialization format ensures compatibility between:

1. Different application instances using the same version of TenSEAL
2. Different platforms (Windows, Linux, macOS) using compatible TenSEAL versions

However, it's important to note that serialization formats may change between major versions of TenSEAL, potentially affecting backward compatibility.

## Best Practices

1. **Context Management**:

* When sharing data with third parties, use `save_secret_key=False` to avoid exposing decryption capabilities
* For long-term storage, consider saving the secret key if decryption will be needed later
2. **Lazy Loading**:

* Use lazy loading when building systems that may handle multiple contexts or when context availability is delayed
* Always call `link_context()` before performing operations on lazily loaded objects
3. **Security Considerations**:

* Serialized data containing secret keys should be handled with appropriate security measures
* Consider encrypting serialized data with additional application-level encryption for sensitive use cases

Sources: [tests/python/tenseal/test_serialization.py L242-L391](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_serialization.py#L242-L391)

 [tests/python/tenseal/tensors/test_serialization.py L252-L272](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_serialization.py#L252-L272)

 [tests/python/tenseal/tensors/test_serialization.py L496-L512](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_serialization.py#L496-L512)

## Testing Serialization

TenSEAL includes comprehensive tests for serialization functionality. These tests verify that:

1. Objects can be properly serialized and deserialized
2. Operations on deserialized objects produce correct results
3. Lazy loading works as expected

You can refer to the test files for additional examples of serialization usage:

* `tests/python/tenseal/test_serialization.py`
* `tests/python/tenseal/tensors/test_serialization.py`

Sources: [tests/python/tenseal/test_serialization.py L1-L391](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_serialization.py#L1-L391)

 [tests/python/tenseal/tensors/test_serialization.py L1-L548](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_serialization.py#L1-L548)