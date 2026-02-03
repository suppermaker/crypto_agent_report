# Zero-Knowledge Proofs

> **Relevant source files**
> * [tfhe-zk-pok/benches/pke_v1.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/benches/pke_v1.rs)
> * [tfhe-zk-pok/benches/pke_v2.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/benches/pke_v2.rs)
> * [tfhe-zk-pok/benches/utils.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/benches/utils.rs)
> * [tfhe-zk-pok/src/backward_compatibility/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/backward_compatibility/mod.rs)
> * [tfhe-zk-pok/src/curve_api.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/curve_api.rs)
> * [tfhe-zk-pok/src/curve_api/bls12_381.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/curve_api/bls12_381.rs)
> * [tfhe-zk-pok/src/curve_api/bls12_446.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/curve_api/bls12_446.rs)
> * [tfhe-zk-pok/src/four_squares.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/four_squares.rs)
> * [tfhe-zk-pok/src/lib.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/lib.rs)
> * [tfhe-zk-pok/src/proofs/binary.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/binary.rs)
> * [tfhe-zk-pok/src/proofs/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/mod.rs)
> * [tfhe-zk-pok/src/proofs/pke.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke.rs)
> * [tfhe-zk-pok/src/proofs/range.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/range.rs)
> * [tfhe-zk-pok/src/proofs/rlwe.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/rlwe.rs)
> * [tfhe-zk-pok/src/serialization.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/serialization.rs)
> * [tfhe/src/zk/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/zk/mod.rs)

This document covers the zero-knowledge proof system implemented in the `tfhe-zk-pok` crate, which provides verifiable compact public key encryption for TFHE. The system enables proving that compact ciphertexts were correctly formed without revealing the underlying plaintexts or secret keys.

For detailed implementation of the ZK-PoK protocols, see [ZK-PoK Implementation](/zama-ai/tfhe-rs/5.1-zk-pok-implementation).

## System Architecture

The zero-knowledge proof system consists of two main proof schemes (V1 and V2), elliptic curve abstractions, and integration components that connect with TFHE's compact ciphertext functionality.

```mermaid
flowchart TD

subgraph Proof_Components ["Proof Components"]
end

subgraph Curve_Implementations ["Curve Implementations"]
end

subgraph ZKPoK_Core_tfhezkpok ["ZK-PoK Core (tfhe-zk-pok)"]
end

subgraph TFHE_Integration_Layer ["TFHE Integration Layer"]
end

TFHE_ZK["tfhe::zk::mod"]
COMPACT_PKE_CRS["CompactPkeCrs"]
COMPACT_PKE_PROOF["CompactPkeProof"]
ZK_COMPUTE_LOAD["ZkComputeLoad"]
PROOFS_MOD["proofs::mod"]
PKE_V1["proofs::pke"]
PKE_V2["proofs::pke_v2"]
CURVE_API["curve_api"]
SERIALIZATION["serialization"]
BLS12_381["curve_api::bls12_381"]
BLS12_446["curve_api::bls12_446"]
CURVE_TRAITS["Curve + FieldOps + CurveGroupOps"]
PUBLIC_PARAMS_V1["pke::PublicParams"]
PUBLIC_PARAMS_V2["pke_v2::PublicParams"]
PROOF_V1["pke::Proof"]
PROOF_V2["pke_v2::Proof"]
PUBLIC_COMMIT["PublicCommit"]
PRIVATE_COMMIT["PrivateCommit"]
```

**Sources:** [tfhe/src/zk/mod.rs L1-L50](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/zk/mod.rs#L1-L50)

 [tfhe-zk-pok/src/proofs/mod.rs L1-L50](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/mod.rs#L1-L50)

 [tfhe-zk-pok/src/curve_api.rs L1-L50](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/curve_api.rs#L1-L50)

## Proof Schemes Overview

The system implements two zero-knowledge proof schemes for compact PKE, with V2 being the recommended version due to improved efficiency.

| Aspect | PKE V1 | PKE V2 |
| --- | --- | --- |
| **Efficiency** | Less efficient | More efficient (recommended) |
| **Bound Type** | Power-of-two bounds | Choice of CS or GHL bounds |
| **CRS Size** | Larger | Optimized |
| **Verification** | Standard | Supports pre-computation modes |

```mermaid
flowchart TD

subgraph Input_Data ["Input Data"]
end

subgraph Verification_Flow ["Verification Flow"]
end

subgraph Proof_Generation_Flow ["Proof Generation Flow"]
end

CRS["Common Reference String(PublicParams)"]
COMMIT["commit()"]
PROVE["prove()"]
PROOF["Proof Structure"]
PROOF_INPUT["Proof + PublicCommit"]
VERIFY["verify()"]
RESULT["ZkVerificationOutcome"]
PLAINTEXTS["Plaintexts (m)"]
RANDOMNESS["Encryption Randomness (r, e1, e2)"]
CIPHERTEXT["Compact Ciphertext (c1, c2)"]

    PLAINTEXTS --> COMMIT
    RANDOMNESS --> COMMIT
    CRS --> COMMIT
    COMMIT --> PROVE
    PROVE --> PROOF
    PROOF --> PROOF
    VERIFY --> RESULT
```

**Sources:** [tfhe-zk-pok/src/proofs/pke.rs L545-L560](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke.rs#L545-L560)

 [tfhe-zk-pok/src/proofs/pke_v2.rs L1-L50](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke_v2.rs#L1-L50)

 [tfhe/src/zk/mod.rs L175-L180](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/zk/mod.rs#L175-L180)

## Common Reference String (CRS)

The CRS contains the public parameters required for both proof generation and verification. It must be generated once and shared between all parties.

```mermaid
flowchart TD

subgraph Usage ["Usage"]
end

subgraph CRS_Components ["CRS Components"]
end

subgraph CRS_Generation ["CRS Generation"]
end

PARAMS["TFHE Parameters• LWE dimension• Noise distribution• Modulus parameters"]
CRS_GEN_V1["crs_gen() V1"]
CRS_GEN_V2_CS["crs_gen_cs() V2"]
CRS_GEN_V2_GHL["crs_gen_ghl() V2"]
GROUP_ELEMENTS["GroupElements• g_list (G1 points)• g_hat_list (G2 points)"]
DOMAIN_SEPARATORS["Domain Separators• hash, hash_t, hash_agg• hash_lmap, hash_z, etc."]
SCHEME_PARAMS["Scheme Parameters• d, k, n, big_d• noise bounds• modulus values"]
PROVE_FUNC["prove()"]
VERIFY_FUNC["verify()"]
SERIALIZATION_SUPPORT["Serialization• Compression• Backward compatibility"]
```

**Sources:** [tfhe-zk-pok/src/proofs/pke.rs L487-L512](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke.rs#L487-L512)

 [tfhe/src/zk/mod.rs L291-L344](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/zk/mod.rs#L291-L344)

 [tfhe-zk-pok/src/proofs/mod.rs L70-L143](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/mod.rs#L70-L143)

## Curve Abstraction Layer

The system supports multiple elliptic curves through a generic abstraction layer, with BLS12-446 being the default choice for better security margins.

```mermaid
flowchart TD

subgraph Operations ["Operations"]
end

subgraph Curve_Implementations ["Curve Implementations"]
end

subgraph Curve_Trait_Hierarchy ["Curve Trait Hierarchy"]
end

CURVE_TRAIT["Curve trait"]
FIELD_OPS["FieldOps trait• from_u64/u128• hash functions• polynomial operations"]
CURVE_GROUP_OPS["CurveGroupOps trait• scalar multiplication• multi_mul_scalar (MSM)• point validation"]
PAIRING_GROUP_OPS["PairingGroupOps trait• pairing computation"]
BLS12_381_IMPL["Bls12_381• G1, G2, Gt, Zp• Standard security"]
BLS12_446_IMPL["Bls12_446• G1, G2, Gt, Zp• Higher security (default)"]
MSM["Multi-Scalar Multiplication• Parallel implementation• Thread pool optimization"]
SERIALIZATION_CURVES["Point Compression• Compressed/Uncompressed• Validation"]
PAIRING_OPS["Pairing Operations• e(G1, G2) -> Gt• Zero handling"]
```

**Sources:** [tfhe-zk-pok/src/curve_api.rs L155-L465](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/curve_api.rs#L155-L465)

 [tfhe-zk-pok/src/curve_api/bls12_446.rs L1-L50](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/curve_api/bls12_446.rs#L1-L50)

 [tfhe-zk-pok/src/curve_api/bls12_381.rs L1-L50](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/curve_api/bls12_381.rs#L1-L50)

## Integration with TFHE Compact Ciphertexts

The zero-knowledge proof system integrates with TFHE's compact ciphertext functionality to provide verifiable encryption.

```mermaid
flowchart TD

subgraph Proof_Generation_Process ["Proof Generation Process"]
end

subgraph ZK_Integration ["ZK Integration"]
end

subgraph TFHE_Compact_PKE ["TFHE Compact PKE"]
end

COMPACT_LIST["CompactCiphertextList"]
PROVEN_COMPACT_LIST["ProvenCompactCiphertextList"]
PUBLIC_KEY["CompactPublicKey"]
COMPACT_PKE_CRS["CompactPkeCrs• PkeV1(ZkCompactPkeV1PublicParams)• PkeV2(ZkCompactPkeV2PublicParams)"]
COMPACT_PKE_PROOF["CompactPkeProof• PkeV1(ProofV1)• PkeV2(ProofV2)"]
ZK_VERIFICATION["ZkVerificationOutcome• Valid• Invalid"]
EXTRACT_COMMIT["Extract PublicCommitfrom ciphertext"]
EXTRACT_WITNESS["Extract PrivateCommitfrom encryption process"]
CALL_PROVE["Call prove() function"]
```

**Sources:** [tfhe/src/zk/mod.rs L32-L57](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/zk/mod.rs#L32-L57)

 [tfhe/src/zk/mod.rs L189-L214](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/zk/mod.rs#L189-L214)

 [tfhe/src/zk/backward_compatibility.rs L1-L50](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/zk/backward_compatibility.rs#L1-L50)

## Performance Optimization Features

The implementation includes several performance optimizations, particularly for verification workloads and multi-threaded environments.

| Component | Optimization | Implementation |
| --- | --- | --- |
| **Verification** | Thread pool limiting | `VERIF_MAX_THREADS_COUNT = 32` |
| **MSM Operations** | Parallel processing | Rayon-based chunking |
| **Compute Load** | Prover/Verifier modes | `ComputeLoad::Proof` vs `ComputeLoad::Verify` |
| **Serialization** | Point compression | Compressed affine coordinates |

```mermaid
flowchart TD

subgraph Implementation_Details ["Implementation Details"]
end

subgraph Performance_Features ["Performance Features"]
end

THREAD_POOLS["Verification Thread Pools• Max 32 threads per pool• Multiple pools for parallel verification"]
COMPUTE_MODES["Compute Load Distribution• ComputeLoad::Proof (prover-heavy)• ComputeLoad::Verify (verifier-heavy)"]
MSM_OPTIMIZATION["MSM Optimizations• Parallel chunking• WASM-specific implementations"]
POOL_SELECTION["run_in_pool()• Least loaded pool selection• Fallback to main threadpool"]
LOAD_FIELDS["ComputeLoadProofFields• Pre-computed c_hat_t• Pre-computed c_h, pi_kzg"]
CHUNKED_MSM["Multi-threaded MSM• bases.par_iter().chunks()• scalars.par_iter().chunks()"]
```

**Sources:** [tfhe-zk-pok/src/proofs/mod.rs L332-L406](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/mod.rs#L332-L406)

 [tfhe-zk-pok/src/proofs/pke.rs L320-L331](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke.rs#L320-L331)

 [tfhe-zk-pok/src/curve_api/bls12_446.rs L537-L550](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/curve_api/bls12_446.rs#L537-L550)