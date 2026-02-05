# Thread Safety and Multi-threading

> **Relevant source files**
> * [NOTICE](https://github.com/pfsongzw/SEAL/blob/c9c807c3/NOTICE)
> * [native/examples/4_bgv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/4_bgv_basics.cpp)
> * [native/examples/8_performance.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/8_performance.cpp)
> * [native/src/seal/c/modulus.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.cpp)
> * [native/src/seal/c/modulus.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.h)
> * [native/src/seal/context.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.cpp)
> * [native/src/seal/context.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h)
> * [native/src/seal/evaluator.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp)
> * [native/src/seal/evaluator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h)
> * [native/src/seal/memorymanager.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h)
> * [native/src/seal/util/common.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h)
> * [native/src/seal/util/iterator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h)
> * [native/src/seal/util/pointer.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/pointer.h)

## Purpose and Scope

This page explains Microsoft SEAL's thread safety guarantees and provides guidance for using SEAL in multi-threaded applications. It covers which SEAL objects are thread-safe, memory pool strategies for avoiding thread contention, and best practices for parallel homomorphic computation.

For information about memory pool implementation details, see [Memory Management](/pfsongzw/SEAL/6.1-memory-management). For performance optimization strategies, see [Performance Optimization Guide](/pfsongzw/SEAL/7.2-performance-optimization-guide).

---

## Thread Safety Model Overview

Microsoft SEAL follows a **read-only thread-safe** model: objects that are immutable after construction can be safely shared across threads, while mutable objects require external synchronization.

### Thread Safety Classification

```mermaid
flowchart TD

OBJECTS["SEAL Objects"]
THREADSAFE["Thread-Safe(Read-Only After Construction)"]
NOTTHREADSAFE["Not Thread-Safe(Mutable State)"]
CONTEXT["SEALContext"]
KEYS["Keys: SecretKey, PublicKey,RelinKeys, GaloisKeys"]
EVALUATORS["Evaluator, Encryptor,Decryptor (const methods)"]
ENCODERS["BatchEncoder, CKKSEncoder"]
PARAMS["EncryptionParameters(after parms_id set)"]
CIPHERTEXT["Ciphertext"]
PLAINTEXT["Plaintext"]
MEMPOOL["MemoryPoolHandle(shared pool access)"]

    OBJECTS --> THREADSAFE
    OBJECTS --> NOTTHREADSAFE
    THREADSAFE --> CONTEXT
    THREADSAFE --> KEYS
    THREADSAFE --> EVALUATORS
    THREADSAFE --> ENCODERS
    THREADSAFE --> PARAMS
    NOTTHREADSAFE --> CIPHERTEXT
    NOTTHREADSAFE --> PLAINTEXT
    NOTTHREADSAFE --> MEMPOOL
```

**Sources:** [native/src/seal/context.h L211-L249](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L211-L249)

 [native/src/seal/memorymanager.h L27-L70](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L27-L70)

---

## Thread-Safe Objects

### SEALContext

The `SEALContext` class performs parameter validation and pre-computations during construction, then becomes immutable. Multiple threads can safely use the same `SEALContext` instance.

**Key properties:**

* All internal data structures (NTT tables, RNS tools, Galois tools) are read-only after construction
* The modulus switching chain is built during construction and never modified
* Thread-safe to share across all threads in an application

```
// Safe: Share SEALContext across threads
SEALContext context(parms);

// Thread 1
Evaluator evaluator1(context);

// Thread 2
Evaluator evaluator2(context);
```

**Sources:** [native/src/seal/context.h L250-L481](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L250-L481)

 [native/src/seal/context.cpp L135-L420](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.cpp#L135-L420)

 [native/src/seal/context.cpp L455-L523](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.cpp#L455-L523)

### Cryptographic Keys

All key types (`SecretKey`, `PublicKey`, `RelinKeys`, `GaloisKeys`) are immutable after generation and safe to share across threads.

```
// Safe: Share keys across threads
KeyGenerator keygen(context);
PublicKey public_key;
keygen.create_public_key(public_key);

// Both threads can use the same public_key
// Thread 1: Encryptor encryptor1(context, public_key);
// Thread 2: Encryptor encryptor2(context, public_key);
```

**Sources:** [native/examples/4_bgv_basics.cpp L51-L56](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/4_bgv_basics.cpp#L51-L56)

### Operation Classes (Evaluator, Encryptor, Decryptor, Encoders)

These classes only hold references to immutable objects (`SEALContext`, keys) and their methods are const. However, they operate on mutable `Ciphertext` and `Plaintext` objects that must not be accessed concurrently.

**Thread-safe usage pattern:**

* Each thread should have its own `Ciphertext` and `Plaintext` instances
* Multiple threads can share the same `Evaluator`, `Encryptor`, `Decryptor`, or encoder instances
* Operations on different ciphertext objects in different threads are safe

```
// Safe: Same evaluator, different ciphertexts
Evaluator evaluator(context);

// Thread 1 operates on encrypted1
evaluator.add_inplace(encrypted1, encrypted2);

// Thread 2 operates on encrypted3 (different object)
evaluator.multiply_inplace(encrypted3, encrypted4);
```

**Sources:** [native/src/seal/evaluator.h L74-L83](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L74-L83)

 [native/src/seal/evaluator.cpp L121-L128](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L121-L128)

---

## Not Thread-Safe Objects

### Ciphertext and Plaintext

These objects contain mutable data buffers and must not be accessed concurrently from multiple threads without external synchronization.

**Not safe:**

```
// UNSAFE: Multiple threads modifying the same ciphertext
Ciphertext encrypted;
// Thread 1: evaluator.add_inplace(encrypted, ct1);
// Thread 2: evaluator.multiply_inplace(encrypted, ct2);  // Race condition!
```

**Safe approach:**

```
// Safe: Each thread has its own ciphertext
// Thread 1:
Ciphertext result1 = encrypted;
evaluator.add_inplace(result1, ct1);

// Thread 2:
Ciphertext result2 = encrypted;
evaluator.multiply_inplace(result2, ct2);
```

**Sources:** [native/src/seal/evaluator.cpp L155-L240](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L155-L240)

---

## Memory Pool Strategies for Multi-Threading

Memory pools in SEAL manage the frequent heap allocations required for polynomial operations. In multi-threaded applications, choosing the right memory pool strategy is critical for performance.

### Memory Pool Architecture

```mermaid
flowchart TD

APP["Multi-Threaded Application"]
GLOBAL["MemoryPoolHandle::Global()Thread-Safe Memory Pool"]
THREADLOCAL["MemoryPoolHandle::ThreadLocal()Per-Thread Pool (No Locking)"]
CUSTOM["MemoryPoolHandle::New()Custom Thread-Safe Pool"]
GLOBALPOOL["MemoryPoolMTShared across all threadsProtected by mutex"]
TLS["thread_local storageSeparate pool per threadNo contention"]
CUSTOMPOOL["MemoryPoolMTUser-managed lifetime"]
CONTENTION["High ContentionUnder Heavy Load"]
NOCONTENTION["Zero ContentionIsolated Allocations"]

    APP --> GLOBAL
    APP --> THREADLOCAL
    APP --> CUSTOM
    GLOBAL --> GLOBALPOOL
    THREADLOCAL --> TLS
    CUSTOM --> CUSTOMPOOL
    GLOBALPOOL --> CONTENTION
    TLS --> NOCONTENTION
```

**Sources:** [native/src/seal/memorymanager.h L71-L240](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L71-L240)

 [native/src/seal/util/mempool.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/mempool.h)

### Global Memory Pool

The default memory pool shared by all threads. Uses locks to ensure thread safety, which can cause contention under heavy load.

```
// Uses global pool by default
Evaluator evaluator(context);
evaluator.multiply_inplace(encrypted1, encrypted2);
// Internally calls: MemoryManager::GetPool()
```

**When to use:**

* Single-threaded applications
* Light multi-threading with minimal contention
* When memory reuse across threads is beneficial

**Sources:** [native/src/seal/memorymanager.h L140-L143](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L140-L143)

 [native/src/seal/memorymanager.h L289-L317](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L289-L317)

### Thread-Local Memory Pool

Each thread has its own memory pool, eliminating lock contention. This is the recommended approach for heavily multi-threaded applications.

```
// Each thread uses its own pool
void worker_thread() {
    auto pool = MemoryPoolHandle::ThreadLocal();
    
    Evaluator evaluator(context);
    evaluator.multiply_inplace(encrypted1, encrypted2, pool);
    evaluator.relinearize_inplace(encrypted1, relin_keys, pool);
    // All temporary allocations use the thread-local pool
}
```

**When to use:**

* Parallel homomorphic computation with multiple independent threads
* High-performance scenarios where lock contention is a bottleneck
* When threads perform substantial work independently

**Important:** Thread-local memory pools are destroyed when the thread exits. Do not pass data allocated from a thread-local pool to other threads.

**Sources:** [native/src/seal/memorymanager.h L144-L151](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L144-L151)

 [native/src/seal/memorymanager.h L390-L398](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L390-L398)

### Custom Memory Pools

Create dedicated memory pools for specific use cases or to isolate memory usage.

```
// Create a custom pool for a specific task
auto custom_pool = MemoryPoolHandle::New(clear_on_destruction=true);

evaluator.multiply_inplace(encrypted1, encrypted2, custom_pool);
```

**When to use:**

* Need to clear sensitive data on destruction
* Want to isolate memory usage for monitoring
* Require a pool with specific lifetime guarantees

**Sources:** [native/src/seal/memorymanager.h L160-L163](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L160-L163)

 [native/src/seal/memorymanager.h L319-L348](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L319-L348)

### Memory Pool Comparison Table

| Pool Type | Thread Safety | Contention | Lifetime | Use Case |
| --- | --- | --- | --- | --- |
| **Global** | Thread-safe (locks) | High under load | Application lifetime | Single-threaded, light multi-threading |
| **Thread-Local** | No locks needed | Zero | Thread lifetime | Heavy multi-threading, parallel computation |
| **Custom** | Thread-safe (locks) | Depends on sharing | User-managed | Isolation, security, monitoring |

**Sources:** [native/src/seal/memorymanager.h L27-L70](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L27-L70)

---

## Performance Impact of Thread Contention

### Memory Pool Contention Diagram

```mermaid
flowchart TD

subgraph ThreadLocal_Pools_No_Contention ["Thread-Local Pools (No Contention)"]
end

subgraph Global_Pool_High_Contention ["Global Pool (High Contention)"]
end

T1T["Thread 1"]
TLP1["Thread-LocalPool 1"]
T2T["Thread 2"]
TLP2["Thread-LocalPool 2"]
T3T["Thread 3"]
TLP3["Thread-LocalPool 3"]
T4T["Thread 4"]
TLP4["Thread-LocalPool 4"]
FAST["OptimalPerformance"]
T1G["Thread 1"]
GP["GlobalMemoryPoolMT"]
T2G["Thread 2"]
T3G["Thread 3"]
T4G["Thread 4"]
SLOW["PerformanceBottleneck"]

    T1T --> TLP1
    T2T --> TLP2
    T3T --> TLP3
    T4T --> TLP4
    TLP1 --> FAST
    TLP2 --> FAST
    TLP3 --> FAST
    TLP4 --> FAST
    T1G --> GP
    T2G --> GP
    T3G --> GP
    T4G --> GP
    GP --> SLOW
```

In the global pool scenario, all threads compete for the same lock, causing serialization. With thread-local pools, each thread has independent access with no contention.

**Sources:** [native/src/seal/memorymanager.h L35-L44](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L35-L44)

---

## Best Practices for Multi-Threaded Applications

### Pattern 1: Thread-Local Pools for Parallel Computation

**Scenario:** Performing independent homomorphic operations on different data in parallel.

```
// Thread function for parallel computation
void compute_batch(
    const SEALContext &context,
    const vector<Ciphertext> &inputs,
    vector<Ciphertext> &outputs,
    const RelinKeys &relin_keys)
{
    // Use thread-local pool to avoid contention
    auto pool = MemoryPoolHandle::ThreadLocal();
    
    Evaluator evaluator(context);
    
    for (size_t i = 0; i < inputs.size(); i++) {
        // Each ciphertext is independent
        outputs[i] = inputs[i];
        evaluator.square_inplace(outputs[i], pool);
        evaluator.relinearize_inplace(outputs[i], relin_keys, pool);
    }
}
```

**Key points:**

* Each thread gets its own `MemoryPoolHandle::ThreadLocal()`
* All operations in the thread use this pool via the `pool` parameter
* Zero lock contention between threads
* SEALContext and keys are shared (read-only)

**Sources:** [native/examples/8_performance.cpp L9-L298](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/8_performance.cpp#L9-L298)

 [native/src/seal/evaluator.h L214-L216](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L214-L216)

### Pattern 2: Shared Context, Independent Data

```mermaid
flowchart TD

SHARED["Shared Objects(Read-Only)"]
CONTEXT["SEALContext"]
KEYS["Keys: SecretKey,PublicKey, RelinKeys"]
EVALUATOR["Evaluator"]
THREAD1["Thread 1"]
THREAD2["Thread 2"]
THREAD3["Thread 3"]
CT1["Ciphertext 1Thread-Local Data"]
CT2["Ciphertext 2Thread-Local Data"]
CT3["Ciphertext 3Thread-Local Data"]
POOL1["Thread-LocalMemory Pool 1"]
POOL2["Thread-LocalMemory Pool 2"]
POOL3["Thread-LocalMemory Pool 3"]

    SHARED --> CONTEXT
    SHARED --> KEYS
    SHARED --> EVALUATOR
    CONTEXT --> THREAD1
    CONTEXT --> THREAD2
    CONTEXT --> THREAD3
    KEYS --> THREAD1
    KEYS --> THREAD2
    KEYS --> THREAD3
    THREAD1 --> CT1
    THREAD1 --> POOL1
    THREAD2 --> CT2
    THREAD2 --> POOL2
    THREAD3 --> CT3
    THREAD3 --> POOL3
```

**Sources:** [native/src/seal/evaluator.cpp L121-L128](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L121-L128)

 [native/src/seal/context.h L250-L481](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L250-L481)

### Pattern 3: Avoiding SEAL_ITERATE in Multi-Threaded Contexts

The `SEAL_ITERATE` macro currently expands to a sequential loop. When writing parallel code, avoid capturing SEAL iterators from outside the parallel region.

```
// Inside a thread worker function
void process_ciphertext_component(const Ciphertext &encrypted) {
    auto pool = MemoryPoolHandle::ThreadLocal();
    
    // SEAL_ITERATE uses seal_for_each_n internally
    // All allocations should use thread-local pool
    // Capture pool in the lambda if needed
    
    // The library handles this internally, but when writing
    // custom parallel code, allocate inside the lambda function
}
```

**Note:** Future versions of SEAL may use `std::execution::par` with C++17's parallel algorithms. When this happens, be especially careful about memory allocation in lambda functions.

**Sources:** [native/src/seal/util/iterator.h L189-L267](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L189-L267)

 [native/src/seal/util/common.h L30-L38](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h#L30-L38)

### Pattern 4: Batch Processing with Work Distribution

```
void parallel_batch_processing(
    const SEALContext &context,
    const vector<Ciphertext> &ciphertexts,
    vector<Ciphertext> &results,
    const RelinKeys &relin_keys,
    size_t num_threads)
{
    results.resize(ciphertexts.size());
    
    // Divide work among threads
    size_t batch_size = (ciphertexts.size() + num_threads - 1) / num_threads;
    
    vector<std::thread> threads;
    for (size_t t = 0; t < num_threads; t++) {
        size_t start = t * batch_size;
        size_t end = std::min(start + batch_size, ciphertexts.size());
        
        threads.emplace_back(<FileRef file-url="https://github.com/pfsongzw/SEAL/blob/c9c807c3/&, start, end" undefined  file-path="&, start, end">Hii</FileRef> {
            auto pool = MemoryPoolHandle::ThreadLocal();
            Evaluator evaluator(context);
            
            for (size_t i = start; i < end; i++) {
                results[i] = ciphertexts[i];
                evaluator.square_inplace(results[i], pool);
                evaluator.relinearize_inplace(results[i], relin_keys, pool);
            }
        });
    }
    
    for (auto &thread : threads) {
        thread.join();
    }
}
```

**Sources:** [native/examples/4_bgv_basics.cpp L100-L207](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/4_bgv_basics.cpp#L100-L207)

---

## Platform-Specific Considerations

### C++/CLI and .NET Framework Wrapper

When compiling for C++/CLI (.NET Framework wrapper), SEAL disables thread-safe memory pools because C++ mutexes cannot cross the C++/CLI boundary.

```
// native/src/seal/memorymanager.h
#ifndef _M_CEE
#include <mutex>
#include <thread>
#endif
```

In this configuration:

* Thread-local pools are **not available** (`MemoryPoolHandle::ThreadLocal()` is undefined)
* Only the global pool can be used
* External synchronization is required for multi-threaded scenarios

**Sources:** [native/src/seal/memorymanager.h L14-L23](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L14-L23)

---

## Summary of Thread Safety Rules

| Object Type | Shared Across Threads? | Notes |
| --- | --- | --- |
| `SEALContext` | ✅ Yes | Immutable after construction |
| `EncryptionParameters` | ✅ Yes | Immutable after `parms_id()` computed |
| `SecretKey`, `PublicKey`, `RelinKeys`, `GaloisKeys` | ✅ Yes | Immutable after generation |
| `Evaluator`, `Encryptor`, `Decryptor` | ✅ Yes | Only hold references to immutable objects |
| `BatchEncoder`, `CKKSEncoder` | ✅ Yes | Stateless after construction |
| `Ciphertext` | ❌ No | Mutable; each thread needs its own instance |
| `Plaintext` | ❌ No | Mutable; each thread needs its own instance |
| Global `MemoryPoolHandle` | ⚠️ Yes, but... | Thread-safe but may cause contention |
| Thread-local `MemoryPoolHandle` | ✅ Yes (per-thread) | Recommended for parallel computation |

**Sources:** [native/src/seal/evaluator.h L22-L73](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L22-L73)

 [native/src/seal/memorymanager.h L27-L70](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L27-L70)

---

## Code Example: Complete Multi-Threaded Application

```
void multi_threaded_computation_example() {
    // Setup (shared across threads)
    EncryptionParameters parms(scheme_type::bfv);
    // ... configure parameters ...
    SEALContext context(parms);
    
    KeyGenerator keygen(context);
    PublicKey public_key;
    keygen.create_public_key(public_key);
    RelinKeys relin_keys;
    keygen.create_relin_keys(relin_keys);
    
    // Prepare input data
    std::vector<Ciphertext> inputs = /* ... encrypted inputs ... */;
    std::vector<Ciphertext> outputs(inputs.size());
    
    // Launch parallel computation
    const size_t num_threads = 4;
    std::vector<std::thread> threads;
    
    for (size_t t = 0; t < num_threads; t++) {
        threads.emplace_back(<FileRef file-url="https://github.com/pfsongzw/SEAL/blob/c9c807c3/&, t" undefined  file-path="&, t">Hii</FileRef> {
            // Thread-local pool for zero contention
            auto pool = MemoryPoolHandle::ThreadLocal();
            
            // Shared evaluator (thread-safe because operations
            // are const and work on separate ciphertext objects)
            Evaluator evaluator(context);
            
            // Process assigned portion
            for (size_t i = t; i < inputs.size(); i += num_threads) {
                outputs[i] = inputs[i];
                evaluator.square_inplace(outputs[i], pool);
                evaluator.relinearize_inplace(outputs[i], relin_keys, pool);
            }
        });
    }
    
    // Wait for completion
    for (auto &thread : threads) {
        thread.join();
    }
}
```

**Sources:** [native/examples/8_performance.cpp L9-L298](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/8_performance.cpp#L9-L298)

 [native/src/seal/memorymanager.h L35-L70](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L35-L70)