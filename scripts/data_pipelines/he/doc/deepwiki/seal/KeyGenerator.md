# KeyGenerator

> **Relevant source files**
> * [native/examples/1_bfv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp)
> * [native/examples/examples.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp)
> * [native/examples/examples.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h)
> * [native/src/seal/ciphertext.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.cpp)
> * [native/src/seal/ciphertext.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h)
> * [native/src/seal/decryptor.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp)
> * [native/src/seal/decryptor.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.h)
> * [native/src/seal/encryptionparams.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.cpp)
> * [native/src/seal/encryptionparams.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h)
> * [native/src/seal/encryptor.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp)
> * [native/src/seal/encryptor.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.h)
> * [native/src/seal/keygenerator.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp)
> * [native/src/seal/keygenerator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h)
> * [native/src/seal/kswitchkeys.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/kswitchkeys.h)
> * [native/src/seal/plaintext.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.h)
> * [native/src/seal/publickey.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/publickey.h)
> * [native/src/seal/secretkey.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/secretkey.h)
> * [native/src/seal/serialization.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.cpp)
> * [native/src/seal/serialization.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.h)
> * [native/src/seal/util/rlwe.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp)
> * [native/src/seal/util/rlwe.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.h)
> * [native/src/seal/util/scalingvariant.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/scalingvariant.cpp)
> * [native/src/seal/util/scalingvariant.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/scalingvariant.h)
> * [native/src/seal/util/streambuf.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/streambuf.h)

## Purpose and Scope

The `KeyGenerator` class is responsible for generating all cryptographic keys required for homomorphic encryption operations in Microsoft SEAL. This includes secret keys, public keys, relinearization keys, and Galois keys. This page documents the key generation mechanisms, internal algorithms, and usage patterns.

For information about using the generated keys, see [Encryptor and Decryptor](/pfsongzw/SEAL/4.1-encryptor-and-decryptor). For details on the underlying cryptographic parameters, see [Encryption Parameters and SEALContext](/pfsongzw/SEAL/3.1-encryption-parameters-and-sealcontext).

---

## Overview

The `KeyGenerator` class provides the following functionality:

| Key Type | Method | Purpose |
| --- | --- | --- |
| SecretKey | Automatic on construction | Private key for decryption |
| PublicKey | `create_public_key()` | Public key for asymmetric encryption |
| RelinKeys | `create_relin_keys()` | Keys for reducing ciphertext size after multiplication |
| GaloisKeys | `create_galois_keys()` | Keys for rotation and conjugation operations |

Sources: [native/src/seal/keygenerator.h L19-L379](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h#L19-L379)

---

## Class Construction and Key Generation Flow

```mermaid
flowchart TD

subgraph Galois_Keys ["Galois Keys"]
end

subgraph Relinearization_Keys ["Relinearization Keys"]
end

subgraph Public_Key_Generation ["Public Key Generation"]
end

subgraph Secret_Key_Storage ["Secret Key Storage"]
end

subgraph KeyGenerator_Construction ["KeyGenerator Construction"]
end

User["User Code"]
Constructor1["KeyGenerator(context)"]
Constructor2["KeyGenerator(context, secret_key)"]
GenerateSK["generate_sk()"]
SampleTernary["sample_poly_ternary()"]
NTTTransform["ntt_negacyclic_harvey()"]
SecretKey["secret_key_SecretKey"]
SecretKeyArray["secret_key_array_Pointer<uint64_t>"]
SKGenerated["sk_generated_bool flag"]
CreatePK["create_public_key()"]
GeneratePK["generate_pk()"]
EncryptZeroSym["encrypt_zero_symmetric()"]
PublicKeyOut["PublicKey"]
CreateRelin["create_relin_keys()"]
ComputeSKArray["compute_secret_key_array()"]
GenerateKSwitch["generate_kswitch_keys()"]
RelinKeysOut["RelinKeys"]
CreateGalois["create_galois_keys()"]
ApplyGalois["apply_galois_ntt()"]
GenerateOneKSwitch["generate_one_kswitch_key()"]
GaloisKeysOut["GaloisKeys"]

    User --> Constructor1
    User --> Constructor2
    Constructor1 --> GenerateSK
    Constructor2 --> GenerateSK
    GenerateSK --> SampleTernary
    SampleTernary --> NTTTransform
    NTTTransform --> SecretKey
    NTTTransform --> SecretKeyArray
    GenerateSK --> SKGenerated
    User --> CreatePK
    CreatePK --> GeneratePK
    GeneratePK --> EncryptZeroSym
    EncryptZeroSym --> PublicKeyOut
    User --> CreateRelin
    CreateRelin --> ComputeSKArray
    ComputeSKArray --> GenerateKSwitch
    GenerateKSwitch --> RelinKeysOut
    User --> CreateGalois
    CreateGalois --> ApplyGalois
    ApplyGalois --> GenerateOneKSwitch
    GenerateOneKSwitch --> GaloisKeysOut
```

Sources: [native/src/seal/keygenerator.h L30-L379](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h#L30-L379)

 [native/src/seal/keygenerator.cpp L21-L364](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L21-L364)

---

## Secret Key Generation

### Algorithm

The secret key is a polynomial sampled from a ternary distribution (coefficients in {-1, 0, 1}) and transformed to NTT representation.

```mermaid
flowchart TD

subgraph generate_sk ["generate_sk()"]
end

Start["Start"]
InitSK["secret_key_ = SecretKey()"]
AllocData["secret_key_.data().resize()"]
CreatePRNG["prng = random_generator()->create()"]
Sample["sample_poly_ternary(prng, parms, secret_key)"]
ToNTT["ntt_negacyclic_harvey(secret_key)"]
SetParmsID["secret_key_.parms_id() = context_data.parms_id()"]
StoreSKArray["secret_key_array_ = secret_key copy"]
SetFlag["sk_generated_ = true"]
End["End"]

    Start --> InitSK
    InitSK --> AllocData
    AllocData --> CreatePRNG
    CreatePRNG --> Sample
    Sample --> ToNTT
    ToNTT --> SetParmsID
    SetParmsID --> StoreSKArray
    StoreSKArray --> SetFlag
    SetFlag --> End
```

### Implementation Details

| Step | Location | Description |
| --- | --- | --- |
| Initialization | [keygenerator.cpp L66-L70](https://github.com/pfsongzw/SEAL/blob/c9c807c3/keygenerator.cpp#L66-L70) | Allocates memory for secret key polynomial |
| Sampling | [keygenerator.cpp L73-L74](https://github.com/pfsongzw/SEAL/blob/c9c807c3/keygenerator.cpp#L73-L74) | Calls `sample_poly_ternary` to generate random ternary polynomial |
| NTT Transform | [keygenerator.cpp L76-L78](https://github.com/pfsongzw/SEAL/blob/c9c807c3/keygenerator.cpp#L76-L78) | Converts to NTT form for efficient operations |
| Storage | [keygenerator.cpp L84-L87](https://github.com/pfsongzw/SEAL/blob/c9c807c3/keygenerator.cpp#L84-L87) | Stores in both `secret_key_` and `secret_key_array_` |

The ternary sampling ensures the secret key has small coefficients, which is important for security and noise management.

Sources: [native/src/seal/keygenerator.cpp L56-L91](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L56-L91)

---

## Public Key Generation

### Overview

The public key is generated by encrypting zero with the secret key using a symmetric encryption algorithm. This creates a tuple `(pk[0], pk[1])` where:

* `pk[0] = -(a*s + e) mod q` (in BFV/CKKS) or `-(a*s + p*e) mod q` (in BGV)
* `pk[1] = a` (randomly sampled polynomial)

```mermaid
flowchart TD

subgraph encrypt_zero_symmetric_Details ["encrypt_zero_symmetric() Details"]
end

subgraph generate_pk ["generate_pk()"]
end

CheckSK["Check sk_generated_"]
ExtractParams["Extract coeff_modulus, coeff_count"]
InitPK["PublicKey public_key"]
CallEncrypt["encrypt_zero_symmetric(secret_key_, context_, parms_id, is_ntt_form=true, save_seed, public_key.data())"]
SetParmsID["public_key.parms_id() = parms_id"]
Return["return public_key"]
CreatePool["MemoryPool with clear_on_destruction"]
GetContext["context.get_context_data(parms_id)"]
ResizeDestination["destination.resize(context, parms_id, 2)"]
CreateBootstrapPRNG["bootstrap_prng = random_generator()->create()"]
SampleSeed["Sample public_prng_seed"]
CreateCiphertextPRNG["ciphertext_prng = create(public_prng_seed)"]
SampleA["sample_poly_uniform(ciphertext_prng, parms, c1)"]
SampleE["SEAL_NOISE_SAMPLER(bootstrap_prng, parms, noise)"]
ComputeC0["c0 = -(as + e) or -(as + p*e)"]
OptionalSaveSeed["if save_seed: store seed in c1"]

    CheckSK --> ExtractParams
    ExtractParams --> InitPK
    InitPK --> CallEncrypt
    CallEncrypt --> SetParmsID
    SetParmsID --> Return
    CallEncrypt --> CreatePool
    CreatePool --> GetContext
    GetContext --> ResizeDestination
    ResizeDestination --> CreateBootstrapPRNG
    CreateBootstrapPRNG --> SampleSeed
    SampleSeed --> CreateCiphertextPRNG
    CreateCiphertextPRNG --> SampleA
    SampleA --> SampleE
    SampleE --> ComputeC0
    ComputeC0 --> OptionalSaveSeed
```

### Seeded vs Non-Seeded Keys

KeyGenerator supports two modes for public key generation:

| Mode | Method | Serialization Size | Use Case |
| --- | --- | --- | --- |
| Non-seeded | `create_public_key(PublicKey&)` | Full size (2 polynomials) | Direct use without serialization |
| Seeded | `create_public_key()` returns `Serializable<PublicKey>` | ~50% smaller | Network transmission or storage |

In seeded mode, the second polynomial (`a`) is replaced with a PRNG seed during serialization. The receiver can regenerate `a` from the seed.

Sources: [native/src/seal/keygenerator.cpp L93-L120](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L93-L120)

 [native/src/seal/util/rlwe.cpp L276-L406](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L276-L406)

---

## Relinearization Keys

### Purpose

After homomorphic multiplication, a ciphertext of size 2 grows to size 3. Relinearization keys allow reducing it back to size 2, which is essential for:

* Reducing memory usage
* Maintaining noise growth characteristics
* Enabling further operations

### Generation Algorithm

```mermaid
flowchart TD

subgraph compute_secret_key_arraymax_power ["compute_secret_key_array(max_power)"]
end

subgraph create_relin_keys ["create_relin_keys()"]
end

CheckSK["Verify sk_generated_"]
CheckCount["Verify count parameter"]
ExtractParams["Extract encryption parameters"]
ComputePowers["compute_secret_key_array(context_data, count+1)"]
CreateRelinKeys["RelinKeys relin_keys"]
GetSKArray["ConstPolyIter secret_key(secret_key_array_)"]
GenerateKeys["generate_kswitch_keys(secret_key+1, count, relin_keys, save_seed)"]
SetParmsID["relin_keys.parms_id() = parms_id"]
Return["return relin_keys"]
CheckSize["Check if extension needed"]
AllocNew["allocate_poly_array(new_size)"]
CopyOld["Copy existing secret_key_array_"]
ComputeLoop["for i in old_size..new_size:secret_key^i = secret_key^(i-1) * secret_key"]
DyadicProduct["dyadic_product_coeffmod()"]
UpdateArray["Acquire new array with lock"]

    CheckSK --> CheckCount
    CheckCount --> ExtractParams
    ExtractParams --> ComputePowers
    ComputePowers --> CreateRelinKeys
    CreateRelinKeys --> GetSKArray
    GetSKArray --> GenerateKeys
    GenerateKeys --> SetParmsID
    SetParmsID --> Return
    ComputePowers --> CheckSize
    CheckSize --> AllocNew
    AllocNew --> CopyOld
    CopyOld --> ComputeLoop
    ComputeLoop --> DyadicProduct
    DyadicProduct --> UpdateArray
```

### Secret Key Powers

Relinearization requires powers of the secret key. The `compute_secret_key_array` method computes `s, s^2, s^3, ...` in NTT form:

| Power | Computation | Use |
| --- | --- | --- |
| s^1 | Original secret key | Base |
| s^2 | s^1 * s^1 | Relinearization after 1 multiplication |
| s^3 | s^2 * s^1 | Relinearization after 2 multiplications (rare) |

The powers are computed lazily and cached for efficiency.

Sources: [native/src/seal/keygenerator.cpp L122-L160](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L122-L160)

 [native/src/seal/keygenerator.cpp L232-L299](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L232-L299)

---

## Galois Keys

### Purpose

Galois keys enable rotation operations and complex conjugation on encrypted data. Each rotation/conjugation operation requires a specific Galois key.

### Galois Elements

Galois elements are odd integers in [1, M-1] where M = 2*N and N = `poly_modulus_degree`:

| Operation | Galois Element | Description |
| --- | --- | --- |
| Left rotation by i | 3^i mod M | Cyclic shift left |
| Right rotation by i | 3^(N/2-i) mod M | Cyclic shift right |
| Column rotation / Conjugation | M-1 | Row swap (BFV) or complex conjugation (CKKS) |

### Generation Flow

```mermaid
flowchart TD

subgraph create_galois_keysgalois_elts ["create_galois_keys(galois_elts)"]
end

subgraph For_each_galois_elt ["For each galois_elt"]
end

ValidateElt["Verify galois_elt is odd and < 2N"]
CheckSK["Verify sk_generated_"]
ExtractParams["Extract parameters"]
CreateGaloisKeys["GaloisKeys galois_keys"]
ResizeData["galois_keys.data().resize(coeff_count)"]
CheckExists["if has_key(galois_elt): continue"]
AllocRotated["SEAL_ALLOCATE_GET_RNS_ITER(rotated_secret_key)"]
GetSK["RNSIter secret_key(secret_key_.data())"]
ApplyGalois["galois_tool->apply_galois_ntt(secret_key, galois_elt, rotated_secret_key)"]
GetIndex["index = GaloisKeys::get_index(galois_elt)"]
GenerateKey["generate_one_kswitch_key(rotated_secret_key, galois_keys.data()[index], save_seed)"]
SetParmsID["galois_keys.parms_id_ = parms_id"]
Return["return galois_keys"]

    CheckSK --> ExtractParams
    ExtractParams --> CreateGaloisKeys
    CreateGaloisKeys --> ResizeData
    ResizeData --> ValidateElt
    ValidateElt --> CheckExists
    CheckExists --> AllocRotated
    AllocRotated --> GetSK
    GetSK --> ApplyGalois
    ApplyGalois --> GetIndex
    GetIndex --> GenerateKey
    GenerateKey --> SetParmsID
    SetParmsID --> Return
```

### Key Switching for Rotations

Each Galois key is a key switching key that transforms `Enc(m(X))` to `Enc(m(X^k))` where k is the Galois element. The process:

1. Apply Galois automorphism to secret key: `s(X) → s(X^k)`
2. Generate key switching key from `s(X^k)` to `s(X)`
3. During rotation, apply the automorphism to the ciphertext and key-switch back

Sources: [native/src/seal/keygenerator.cpp L162-L221](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L162-L221)

---

## Key Switching Keys Generation

### Overview

Both relinearization keys and Galois keys are types of key switching keys. The key switching mechanism is the core primitive that enables both operations.

```mermaid
flowchart TD

subgraph generate_one_kswitch_keynew_key_destination ["generate_one_kswitch_key(new_key, destination)"]
end

subgraph For_each_RNS_component_i ["For each RNS component i"]
end

AllocTemp["SEAL_ALLOCATE_GET_COEFF_ITER(temp)"]
CheckKeyswitching["Verify context.using_keyswitching()"]
GetParams["coeff_count = poly_modulus_degreedecomp_mod_count = coeff_modulus.size()"]
ResizeDestination["destination.resize(decomp_mod_count)"]
EncryptZero["encrypt_zero_symmetric(secret_key_, context_, parms_id, true, save_seed, destination[i].data())"]
ComputeFactor["factor = barrett_reduce_64(q_L, q_i)"]
MultiplyKey["multiply_poly_scalar_coeffmod(new_key[i], factor, q_i, temp)"]
AddToC0["destination[i].data()[0][i] += temp"]

    CheckKeyswitching --> GetParams
    GetParams --> ResizeDestination
    ResizeDestination --> AllocTemp
    AllocTemp --> EncryptZero
    EncryptZero --> ComputeFactor
    ComputeFactor --> MultiplyKey
    MultiplyKey --> AddToC0
```

### Key Switching Structure

Each key switching key is a vector of `decomp_mod_count` public keys (2-element ciphertexts). For key component `i`:

```
KSK[i] = Enc(q_L/q_i * new_key[i]) + e
```

where:

* `q_L` is the last (special) prime in the coefficient modulus
* `q_i` is the i-th prime in the coefficient modulus
* `new_key[i]` is the i-th RNS component of the new key

During key switching, these components are used to transform a ciphertext encrypted under `new_key` to one encrypted under `secret_key_`.

Sources: [native/src/seal/keygenerator.cpp L301-L334](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L301-L334)

 [native/src/seal/keygenerator.cpp L336-L363](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L336-L363)

---

## Polynomial Sampling Functions

### Sample Functions

The key generation process uses several polynomial sampling functions from [util/rlwe.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/util/rlwe.cpp)

:

| Function | Distribution | Use Case | Parameters |
| --- | --- | --- | --- |
| `sample_poly_ternary` | {-1, 0, 1} | Secret key generation | Standard |
| `sample_poly_normal` | Gaussian (clipped) | Error terms in BFV/CKKS | σ = 3.2 (default) |
| `sample_poly_cbd` | Centered Binomial | Error terms (alternative) | σ = 3.2 |
| `sample_poly_uniform` | Uniform mod q_i | Public key component | Each RNS prime |

### Ternary Sampling Detail

```mermaid
flowchart TD

subgraph sample_poly_ternary ["sample_poly_ternary()"]
end

subgraph For_each_coefficient ["For each coefficient"]
end

subgraph For_each_RNS_component ["For each RNS component"]
end

MapValue["coeff[i] = rand + (flag & q_i) - 1"]
CreateAdapter["RandomToStandardAdapter engine(prng)"]
CreateDist["uniform_int_distribution dist(0, 2)"]
SampleRand["rand = dist(engine) in {0,1,2}"]
ComputeFlag["flag = -(rand == 0)"]

    CreateAdapter --> CreateDist
    CreateDist --> SampleRand
    SampleRand --> ComputeFlag
    ComputeFlag --> MapValue
```

The mapping produces:

* rand=0 → -1 (mod q_i)
* rand=1 → 0
* rand=2 → 1

Sources: [native/src/seal/util/rlwe.cpp L21-L38](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L21-L38)

---

## Thread Safety and Memory Management

### Memory Pools

KeyGenerator uses a dedicated memory pool with the `clear_on_destruction` flag:

```
MemoryPoolHandle pool_ = MemoryManager::GetPool(mm_prof_opt::mm_force_new, true);
```

This ensures that:

* Memory is cleared when deallocated (security)
* Each KeyGenerator instance has its own pool (thread safety)

### Secret Key Array Locking

The `secret_key_array_` is protected by a reader-writer lock (`secret_key_array_locker_`) to allow:

* Concurrent reads of the array
* Exclusive writes when expanding the array with new powers

```mermaid
flowchart TD

subgraph compute_secret_key_array_Locking ["compute_secret_key_array() Locking"]
end

AcquireRead["ReaderLock reader_lock(acquire_read())"]
CheckSize1["Check if old_size == new_size"]
ReleaseRead["reader_lock.unlock()"]
Compute["Compute new powers(no lock held)"]
AcquireWrite["WriterLock writer_lock(acquire_write())"]
CheckSize2["Check again if old_size == new_size"]
UpdateArray["Update secret_key_array_"]
ReleaseWrite["writer_lock auto-releases"]
Return["Return"]

    AcquireRead --> CheckSize1
    CheckSize1 --> Return
    CheckSize1 --> ReleaseRead
    ReleaseRead --> Compute
    Compute --> AcquireWrite
    AcquireWrite --> CheckSize2
    CheckSize2 --> UpdateArray
    CheckSize2 --> Return
    UpdateArray --> ReleaseWrite
```

This double-check pattern prevents race conditions while minimizing lock contention.

Sources: [native/src/seal/keygenerator.cpp L232-L299](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L232-L299)

 [native/src/seal/keygenerator.h L365-L378](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h#L365-L378)

---

## Usage Example

```
// Setup encryption parameters
EncryptionParameters parms(scheme_type::bfv);
parms.set_poly_modulus_degree(4096);
parms.set_coeff_modulus(CoeffModulus::BFVDefault(4096));
parms.set_plain_modulus(1024);

// Create SEALContext
SEALContext context(parms);

// Generate keys
KeyGenerator keygen(context);
SecretKey secret_key = keygen.secret_key();  // Automatic on construction

PublicKey public_key;
keygen.create_public_key(public_key);  // Non-seeded

// For relinearization after multiplication
RelinKeys relin_keys;
keygen.create_relin_keys(relin_keys);

// For rotations (example: generate all possible rotation keys)
GaloisKeys galois_keys;
keygen.create_galois_keys(galois_keys);

// Alternative: generate keys for specific rotations
vector<int> steps = {1, 2, 3, -1, -2, -3};
GaloisKeys specific_galois_keys;
keygen.create_galois_keys(steps, specific_galois_keys);
```

Sources: [native/examples/1_bfv_basics.cpp L154-L166](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L154-L166)

 [native/examples/2_encoders.cpp L75-L80](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L75-L80)

---

## Serializable Keys for Network Transmission

When transmitting keys over a network or saving to disk, use the seeded versions:

```
KeyGenerator keygen(context);

// Seeded versions return Serializable<T>
auto serializable_pk = keygen.create_public_key();       // ~50% smaller
auto serializable_relin = keygen.create_relin_keys();    // ~50% smaller
auto serializable_galois = keygen.create_galois_keys();  // ~50% smaller

// Save to stream
stringstream stream;
serializable_pk.save(stream);

// Load at receiver
PublicKey received_pk;
received_pk.load(context, stream);  // Seed is expanded automatically
```

The `save_seed` parameter controls whether the seed is stored or the full polynomial data.

Sources: [native/src/seal/keygenerator.h L73-L86](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h#L73-L86)

 [native/src/seal/keygenerator.h L103-L118](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h#L103-L118)