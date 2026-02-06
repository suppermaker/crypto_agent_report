# Modulus and Level Reduction

> **Relevant source files**
> * [src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h)
> * [src/pke/include/schemerns/rns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-leveledshe.h)
> * [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp)
> * [src/pke/lib/schemerns/rns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp)

## Purpose and Scope

This document explains the core tower management operations in OpenFHE's leveled homomorphic encryption schemes: **modulus reduction** (rescaling) and **level reduction** (tower dropping). These operations are essential for managing the RNS (Residue Number System) tower structure of ciphertexts and controlling noise growth during homomorphic computations.

**Modulus reduction** (`ModReduceInternal`) drops towers from the ciphertext's RNS representation while rescaling the plaintext to maintain correct decryption. **Level reduction** (`LevelReduceInternal`) drops towers without rescaling, used when ciphertexts need to be aligned to the same tower height without changing the encoded plaintext scale.

For information about automatic ciphertext alignment and adjustment logic that uses these primitives, see [Ciphertext Adjustment and Alignment](/pfsongzw/openfhe-development/8.2-ciphertext-adjustment-and-alignment). For scheme-specific scaling techniques and their configuration, see [CKKS Scaling and Rescaling](/pfsongzw/openfhe-development/4.2-ckks-scaling-and-rescaling) and [BGV Parameter Management](/pfsongzw/openfhe-development/6.1-bgv-parameter-management).

---

## RNS Tower Structure

OpenFHE represents ciphertexts using the Residue Number System (RNS), where each ciphertext element is decomposed into multiple "towers" corresponding to different prime moduli. This representation enables efficient arithmetic on large integers by working modulo smaller primes.

```

```

**Key Concepts:**

* Each `DCRTPoly` has multiple towers, each representing the polynomial modulo a prime `qi`
* `sizeQl` = current number of towers in the ciphertext
* `level` = cumulative number of towers dropped from the original modulus chain
* `noiseScaleDeg` = multiplicative depth indicator (noise accumulation level)

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L162-L185](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L162-L185)

 [src/pke/include/schemerns/rns-leveledshe.h L304-L351](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-leveledshe.h#L304-L351)

---

## ModReduceInternal: Rescaling Operation

`ModReduceInternal` performs rescaling by dropping towers from the RNS representation and adjusting the scaling factor to maintain plaintext correctness. This operation is critical after multiplications to control noise growth and manage ciphertext modulus size.

### Operation Flow

```

```

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L162-L185](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L162-L185)

 [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L44-L75](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L44-L75)

### CKKS ModReduceInternalInPlace

CKKS rescaling drops towers and divides the scaling factor by the dropped moduli products. This maintains the approximate plaintext value while reducing the modulus.

**Implementation**: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L162-L185](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L162-L185)

```

```

**Key steps:**

1. For each tower to drop (starting from last):
* Call `DropLastElementAndScale()` with precomputed correction factors
* `GetQlQlInvModqlDivqlModq(diffQl + l)` - scaling correction per remaining tower
* `GetqlInvModq(diffQl + l)` - inverse of dropped modulus
2. Update `noiseScaleDeg`: decremented by `levels / compositeDegree`
3. Update `level`: incremented by `levels`
4. Update `scalingFactor`: divided by product of dropped moduli

**Composite Degree Support**: When using composite scaling (`COMPOSITESCALINGAUTO`/`COMPOSITESCALINGMANUAL`), multiple towers are treated as a single scaling unit, so `noiseScaleDeg` is decremented by `levels / compositeDegree` rather than just `levels`.

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L162-L185](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L162-L185)

### BGV ModReduceInternalInPlace

BGV rescaling involves additional steps to maintain exact plaintext values modulo the plaintext modulus `t`. The operation scales by modular inverses relative to `t`.

**Implementation**: [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L44-L75](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L44-L75)

**Key differences from CKKS:**

* Uses plaintext modulus `t` in all modular operations
* Calls `DCRTPoly::ModReduce()` with precomputed Barrett reduction parameters
* For `FLEXIBLEAUTO`/`FLEXIBLEAUTOEXT`: updates `scalingFactorInt` by multiplying with modular inverses mod `t`
* Decrements `noiseScaleDeg` by `levels` (not adjusted by composite degree)

**Parameters used:**

| Parameter | Purpose |
| --- | --- |
| `GettModqPrecon()` | Barrett precomputation for `t mod qi` |
| `GetNegtInvModq(i)` | `-t^(-1) mod qi` for tower `i` |
| `GetNegtInvModqPrecon(i)` | Barrett precomputation for above |
| `GetqlInvModq(i)` | `qi^(-1) mod qj` for remaining towers |
| `GetqlInvModqPrecon(i)` | Barrett precomputation for above |

Sources: [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L44-L75](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L44-L75)

---

## LevelReduceInternal: Tower Dropping Without Rescaling

`LevelReduceInternal` drops towers from the ciphertext without any rescaling. This is used when ciphertexts need to be aligned to the same tower height for addition/subtraction, but their scaling factors are already compatible.

### CKKS LevelReduceInternalInPlace

CKKS level reduction is straightforward: simply drop the last `levels` towers from each ciphertext element.

**Implementation**: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L191-L195](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L191-L195)

```

```

**Operations:**

* Call `DropLastElements(levels)` on each `DCRTPoly` in the ciphertext
* Increment `level` by `levels`
* **No change** to `scalingFactor` or `noiseScaleDeg`

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L191-L195](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L191-L195)

### BGV LevelReduceInternalInPlace

BGV level reduction is identical to CKKS.

**Implementation**: [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L77-L81](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L77-L81)

```

```

Sources: [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L77-L81](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L77-L81)

---

## Public API and Automatic Behavior

The base `LeveledSHERNS` class provides public wrappers that delegate to the internal implementations based on the scaling technique.

### ModReduce and ModReduceInPlace

```

```

**Implementation**: [src/pke/lib/schemerns/rns-leveledshe.cpp L311-L321](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L311-L321)

```

```

**Key points:**

* Only `FIXEDMANUAL` requires explicit user calls to `ModReduce`
* Other scaling techniques (`FLEXIBLEAUTO`, `FLEXIBLEAUTOEXT`) perform automatic rescaling during operations
* See [CKKS Scaling and Rescaling](/pfsongzw/openfhe-development/4.2-ckks-scaling-and-rescaling) for details on scaling technique differences

Sources: [src/pke/lib/schemerns/rns-leveledshe.cpp L311-L321](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L311-L321)

### LevelReduce and LevelReduceInPlace

```

```

**Implementation**: [src/pke/lib/schemerns/rns-leveledshe.cpp L336-L343](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L336-L343)

**Notes:**

* `NORESCALE` does not support level reduction
* `FIXEDMANUAL` allows explicit level reduction
* `evalKey` parameter is unused (legacy interface)
* Other techniques handle level alignment automatically in adjustment functions

Sources: [src/pke/lib/schemerns/rns-leveledshe.cpp L328-L343](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L328-L343)

---

## Relationship to Scaling Techniques

Different scaling techniques determine when and how modulus/level reduction occurs:

| Scaling Technique | ModReduce Behavior | LevelReduce Behavior | Automatic? |
| --- | --- | --- | --- |
| `FIXEDMANUAL` | Explicit user calls drop towers and rescale | Explicit user calls drop towers | Manual |
| `FIXEDAUTO` | Automatic after operations with depth=2 | Automatic in adjustment | Automatic |
| `FLEXIBLEAUTO` | Automatic after operations with depth=2 | Automatic in adjustment | Automatic |
| `FLEXIBLEAUTOEXT` | Automatic after operations with depth=2 | Automatic in adjustment | Automatic |
| `COMPOSITESCALINGAUTO` | Drops `compositeDegree` towers at once | Drops `compositeDegree` towers at once | Automatic |
| `COMPOSITESCALINGMANUAL` | Explicit but drops `compositeDegree` towers | Explicit but drops `compositeDegree` towers | Manual |
| `NORESCALE` | Not applicable | Not supported | N/A |

### Automatic Rescaling Example (CKKS)

In automatic scaling modes, `ModReduceInternalInPlace` is called automatically during multiplication:

**Implementation**: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L122-L129](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L122-L129)

```

```

**Flow:**

1. Check if scaling technique is not `FIXEDMANUAL`
2. If ciphertext has `noiseScaleDeg == 2` (result of multiplication), automatically rescale
3. Drop `compositeDegree` towers (usually 1, but can be higher for composite scaling)

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L122-L129](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L122-L129)

 [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L138-L145](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L138-L145)

---

## Usage in Homomorphic Operations

### Compress Operation

The `Compress` function uses both `ModReduceInternal` and `LevelReduceInternal` to bring a ciphertext to a target configuration:

**Implementation**: [src/pke/lib/schemerns/rns-leveledshe.cpp L353-L375](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L353-L375)

```

```

**Logic:**

1. Repeatedly call `ModReduceInternalInPlace` until `noiseScaleDeg` reaches target
2. Call `LevelReduceInternalInPlace` to drop remaining towers to reach `towersLeft`
3. Composite scaling requires `towersLeft` to be a multiple of `compositeDegree`

Sources: [src/pke/lib/schemerns/rns-leveledshe.cpp L353-L375](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L353-L375)

### ComposedEvalMult

The `ComposedEvalMult` operation combines multiplication, key switching, and rescaling:

**Implementation**: [src/pke/lib/schemerns/rns-leveledshe.cpp L487-L500](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L487-L500)

```

```

**Sequence:**

1. Perform homomorphic multiplication (creates depth-3 ciphertext)
2. Key switch back to 2 elements (relinearization)
3. Rescale by dropping `lvls` towers (1 for standard, `compositeDegree` for composite)

Sources: [src/pke/lib/schemerns/rns-leveledshe.cpp L487-L500](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L487-L500)

---

## Implementation Class Hierarchy

```

```

**Class responsibilities:**

* `LeveledSHEBase<DCRTPoly>`: Abstract interface for leveled operations
* `LeveledSHERNS`: Provides public API with scaling technique dispatch logic
* `LeveledSHECKKSRNS`: CKKS-specific tower management with floating-point scaling
* `LeveledSHEBGVRNS`: BGV-specific tower management with modular integer scaling
* `LeveledSHEBFVRNS`: BFV-specific implementation (similar to BGV)

Sources: [src/pke/include/schemerns/rns-leveledshe.h L50-L376](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/schemerns/rns-leveledshe.h#L50-L376)

 [src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h L48-L199](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/ckksrns/ckksrns-leveledshe.h#L48-L199)

 [src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h L45-L97](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bgvrns/bgvrns-leveledshe.h#L45-L97)

---

## Summary

**Modulus and level reduction are fundamental operations for managing the RNS tower structure in leveled FHE:**

| Operation | Purpose | Modifies Scaling | Use Case |
| --- | --- | --- | --- |
| `ModReduceInternal` | Drop towers with rescaling | Yes | After multiplication to reduce noise |
| `LevelReduceInternal` | Drop towers without rescaling | No | Align ciphertexts for addition |

**Key implementation details:**

* CKKS uses floating-point `scalingFactor` and precomputed CRT correction factors
* BGV uses modular integer `scalingFactorInt` and operates modulo plaintext modulus `t`
* Composite scaling drops multiple towers as a single unit
* Automatic scaling techniques (`FLEXIBLEAUTO`, `FLEXIBLEAUTOEXT`) trigger rescaling based on `noiseScaleDeg`

**Related operations:**

* `AdjustLevelsInPlace`: Uses `LevelReduceInternal` to align tower counts - see [Ciphertext Adjustment and Alignment](/pfsongzw/openfhe-development/8.2-ciphertext-adjustment-and-alignment)
* `AdjustLevelsAndDepthInPlace`: Complex adjustment combining both operations - see [Ciphertext Adjustment and Alignment](/pfsongzw/openfhe-development/8.2-ciphertext-adjustment-and-alignment)
* `Compress`: Uses both operations to reach target configuration

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp L162-L195](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-leveledshe.cpp#L162-L195)

 [src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp L44-L81](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-leveledshe.cpp#L44-L81)

 [src/pke/lib/schemerns/rns-leveledshe.cpp L311-L392](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-leveledshe.cpp#L311-L392)