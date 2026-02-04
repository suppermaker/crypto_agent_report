# ZK-PoK Implementation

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

This page documents the zero-knowledge proof protocols, curve abstractions, and CRS generation for PKE proofs in the TFHE-rs ZK-PoK system. The implementation provides cryptographic mechanisms to prove the correctness of TFHE encryptions without revealing plaintext data or secret keys.

The system primarily focuses on PKE (Public Key Encryption) proofs that demonstrate ciphertexts are well-formed according to the TFHE encryption scheme with noise bounded within acceptable limits.

## Zero-Knowledge Proof Protocols

The core ZK-PoK implementation centers around proving knowledge of valid TFHE encryptions. The protocol follows a three-phase structure: commitment, proof generation, and verification.

### PKE Proof Protocol Structure

```mermaid
flowchart TD

subgraph Cryptographic_Elements ["Cryptographic Elements"]
end

subgraph Data_Structures ["Data Structures"]
end

subgraph Protocol_Components ["Protocol Components"]
end

crs_gen["crs_gen()"]
commit["commit()"]
prove["prove()"]
verify["verify()"]
PublicParams["PublicParams<G>"]
PublicCommit["PublicCommit<G>"]
PrivateCommit["PrivateCommit<G>"]
Proof["Proof<G>"]
GroupElements["GroupElements<G>"]
g_list["g_list: Vec<G1Affine>"]
g_hat_list["g_hat_list: Vec<G2Affine>"]
domain_separators["PKEv1DomainSeparators"]

    PublicParams --> GroupElements
    commit --> PublicCommit
    commit --> PrivateCommit
    prove --> Proof
    PublicParams --> commit
    PublicParams --> prove
    PublicParams --> verify
```

The protocol proves that ciphertext vectors `(c1, c2)` are valid TFHE encryptions of messages `m` with bounded noise `e1, e2`.

Sources:

* [tfhe-zk-pok/src/proofs/pke.rs L487-L512](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke.rs#L487-L512)
* [tfhe-zk-pok/src/proofs/pke.rs L514-L543](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke.rs#L514-L543)
* [tfhe-zk-pok/src/proofs/mod.rs L69-L79](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/mod.rs#L69-L79)

### Proof Construction Algorithm

The `prove` function implements the core ZK-PoK protocol using polynomial commitments and Fiat-Shamir heuristic:

```mermaid
flowchart TD

subgraph Polynomial_Construction ["Polynomial Construction"]
end

subgraph Commitment_Phase ["Commitment Phase"]
end

subgraph Input_Processing ["Input Processing"]
end

witness_extraction["Extract witness: r, e1, m, e2"]
compute_r1["compute_r1(e1, c1, a, r)"]
compute_r2["compute_r2(e2, c2, m, b, r)"]
bit_decomposition["Bit decomposition of witness"]
c_hat_computation["c_hat = g_hat^γ + Σ g_hat_list[j]^w[j]"]
challenge_y["y ← Hash(sid, metadata, x_bytes, c_hat)"]
poly_operations["Polynomial multiplication and arithmetic"]
compute_a_theta["compute_a_theta(theta0, d, a, k, b, ...)"]
pi_computation["pi = g^poly[0] + Σ g_list[i]^poly[i]"]
```

The proof demonstrates knowledge of:

* Secret randomness `r` used in encryption
* Error terms `e1, e2` with bounded magnitude
* Messages `m` satisfying encoding constraints

Sources:

* [tfhe-zk-pok/src/proofs/pke.rs L545-L925](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke.rs#L545-L925)
* [tfhe-zk-pok/src/proofs/pke.rs L927-L1041](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke.rs#L927-L1041)
* [tfhe-zk-pok/src/proofs/pke.rs L186-L267](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke.rs#L186-L267)

## CRS Generation for PKE Proofs

The Common Reference String (CRS) establishes the public parameters for the ZK-PoK system. The `PublicParams` struct contains cryptographic group elements and protocol parameters.

### CRS Parameter Structure

```mermaid
classDiagram
    class PublicParams {
        +g_lists: GroupElements<G>
        +big_d: usize
        +n: usize
        +d: usize
        +k: usize
        +b: u64
        +b_r: u64
        +q: u64
        +t: u64
        +msbs_zero_padding_bit_count: u64
        +sid: Sid
        +domain_separators: PKEv1DomainSeparators
        +is_usable() : bool
        +exclusive_max_noise() : u64
    }
    class GroupElements {
        +g_list: OneBased<Vec<G1Affine>>
        +g_hat_list: OneBased<Vec<G2Affine>>
        +message_len: usize
        +is_valid(n: usize) : bool
    }
    class PKEv1DomainSeparators {
        +hash: [u8; HASH_DS_LEN_BYTES]
        +hash_t: [u8; HASH_DS_LEN_BYTES]
        +hash_agg: [u8; HASH_DS_LEN_BYTES]
        +hash_lmap: [u8; HASH_DS_LEN_BYTES]
        +hash_z: [u8; HASH_DS_LEN_BYTES]
        +hash_w: [u8; HASH_DS_LEN_BYTES]
        +hash_gamma: [u8; HASH_DS_LEN_BYTES]
    }
    PublicParams --> GroupElements
    PublicParams --> PKEv1DomainSeparators
```

Key parameters:

* `d`: LWE dimension for the encryption scheme
* `k`: Maximum number of ciphertexts in compact lists
* `b`: Noise bound for the proof system
* `q`: Ciphertext modulus (encoded, 0 means 2^64)
* `t`: Plaintext modulus with MSB padding
* `big_d`: Total polynomial degree for commitments

Sources:

* [tfhe-zk-pok/src/proofs/pke.rs L32-L46](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke.rs#L32-L46)
* [tfhe-zk-pok/src/proofs/mod.rs L75-L79](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/mod.rs#L75-L79)
* [tfhe-zk-pok/src/proofs/pke.rs L48-L116](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke.rs#L48-L116)

### CRS Generation Process

The `crs_gen` function creates structured randomness for the proof system using elliptic curve group elements:

```mermaid
flowchart TD

subgraph Domain_Separator_Generation ["Domain Separator Generation"]
end

subgraph Group_Element_Generation ["Group Element Generation"]
end

subgraph Parameter_Computation ["Parameter Computation"]
end

compute_crs_params["compute_crs_params(d, k, b, q, t, msbs_zero_padding_bit_count)"]
calculate_b_r["b_r = d/2 + 1"]
calculate_big_d["big_d = d + klog2(t_eff) + (d+k)(2 + log2(b) + log2(b_r))"]
calculate_n["n = big_d + 1"]
generate_alpha["α ← random field element"]
create_g_list["g_list[i] = g^(α^i) for i = 1..2n"]
create_g_hat_list["g_hat_list[i] = g_hat^(α^i) for i = 1..n"]
puncture_g_list["g_list[n+1] = 0 (punctured element)"]
generate_sid["sid ← random 128-bit identifier"]
generate_hash_ds["hash_* ← random domain separators"]
create_separators["PKEv1DomainSeparators::new(rng)"]
```

The group elements form a structured reference string where `g_list[n+1] = 0` creates a "punctured" element essential for the zero-knowledge property.

Sources:

* [tfhe-zk-pok/src/proofs/pke.rs L487-L512](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke.rs#L487-L512)
* [tfhe-zk-pok/src/proofs/pke.rs L465-L485](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke.rs#L465-L485)
* [tfhe-zk-pok/src/proofs/mod.rs L82-L112](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/mod.rs#L82-L112)

## Curve Abstractions

The ZK-PoK system abstracts elliptic curve operations through a trait hierarchy that supports multiple pairing-friendly curves.

### Curve Trait System

```mermaid
classDiagram
    class Curve {
        «trait»
        +type Zp: FieldOps
        +type G1: CurveGroupOps<Zp>
        +type G2: CurveGroupOps<Zp>
        +type Gt: PairingGroupOps<Zp, G1, G2>
    }
    class FieldOps {
        «trait»
        +ZERO: Self
        +ONE: Self
        +from_u64(n: u64) : Self
        +from_i64(n: i64) : Self
        +from_u128(n: u128) : Self
        +rand(rng: &mut RngCore) : Self
        +hash(values: &mut [Self], data: &[&[u8]])
        +poly_mul(p: &[Self], q: &[Self]) : Vec<Self>
    }
    class CurveGroupOps {
        «trait»
        +ZERO: Self
        +GENERATOR: Self
        +type Affine
        +mul_scalar(self, scalar: Zp) : Self
        +multi_mul_scalar(bases: &[Affine], scalars: &[Zp]) : Self
        +validate_projective(&self) : bool
        +validate_affine(affine: &Affine) : bool
    }
    class PairingGroupOps {
        «trait»
        +mul_scalar(self, scalar: Zp) : Self
        +pairing(x: G1, y: G2) : Self
    }
    Curve --> FieldOps
    Curve --> CurveGroupOps
    Curve --> PairingGroupOps
```

### Concrete Curve Implementations

The system provides two pairing-friendly curve implementations:

```mermaid
flowchart TD

subgraph Core_Operations ["Core Operations"]
end

subgraph BLS12446_Implementation ["BLS12-446 Implementation"]
end

subgraph BLS12381_Implementation ["BLS12-381 Implementation"]
end

Bls12_381["Bls12_381"]
Zp_381["bls12_381::Zp"]
G1_381["bls12_381::G1"]
G2_381["bls12_381::G2"]
Gt_381["bls12_381::Gt"]
Bls12_446["Bls12_446"]
Zp_446["bls12_446::Zp"]
G1_446["bls12_446::G1"]
G2_446["bls12_446::G2"]
Gt_446["bls12_446::Gt"]
multi_mul_scalar["multi_mul_scalar()"]
pairing_computation["pairing()"]
hash_to_field["hash()"]
validate_points["validate_affine()"]
```

**BLS12-381**: Standard 128-bit security curve with efficient pairing operations
**BLS12-446**: Higher security level curve for applications requiring stronger guarantees

Critical operations include:

* `multi_mul_scalar`: Batch scalar multiplication for commitment operations
* `pairing`: Bilinear map computation for proof verification
* `validate_affine`: Point validation to prevent invalid curve attacks

Sources:

* [tfhe-zk-pok/src/curve_api.rs L155-L160](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/curve_api.rs#L155-L160)
* [tfhe-zk-pok/src/curve_api.rs L30-L87](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/curve_api.rs#L30-L87)
* [tfhe-zk-pok/src/curve_api.rs L89-L124](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/curve_api.rs#L89-L124)
* [tfhe-zk-pok/src/curve_api/bls12_381.rs L449-L465](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/curve_api/bls12_381.rs#L449-L465)
* [tfhe-zk-pok/src/curve_api/bls12_446.rs L449-L465](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/curve_api/bls12_446.rs#L449-L465)

## Protocol Implementation Details

### Proof Structure and Validation

The `Proof` struct contains the cryptographic evidence for valid encryption:

```mermaid
classDiagram
    class Proof {
        +c_hat: G2
        +c_y: G1
        +pi: G1
        +compute_load_proof_fields: Option<ComputeLoadProofFields>
        +is_usable() : bool
    }
    class ComputeLoadProofFields {
        +c_hat_t: G2
        +c_h: G1
        +pi_kzg: G1
    }
    class ComputeLoad {
        «enum»
        Proof
        Verify
    }
    Proof --> ComputeLoadProofFields : "determines inclusion"
    ComputeLoad --> ComputeLoadProofFields
```

**Proof Components**:

* `c_hat`: G2 commitment to witness bits
* `c_y`: G1 commitment for linear combination
* `pi`: Main proof element from polynomial evaluation
* `compute_load_proof_fields`: Optional precomputed verification aids

**Validation**: The `is_usable()` method checks that all group elements are valid curve points in the correct subgroup, preventing invalid curve attacks.

### Hash-Based Challenge Generation

The protocol uses the Fiat-Shamir heuristic to generate non-interactive challenges:

```mermaid
flowchart TD

subgraph Domain_Separators ["Domain Separators"]
end

subgraph Challenge_Generation ["Challenge Generation"]
end

challenge_y["y ← Hash(hash, sid, metadata, x_bytes, c_hat)"]
challenge_theta["θ ← Hash(hash_lmap, sid, metadata, x_bytes, c_hat, c_y)"]
challenge_t["t ← Hash(hash_t, sid, metadata, y_bytes, x_bytes, c_hat, c_y)"]
challenge_delta["δ ← Hash(hash_agg, sid, metadata, x_bytes, c_hat, c_y)"]
hash_separators["PKEv1DomainSeparators"]
hash_main["hash: [u8; 8]"]
hash_lmap["hash_lmap: [u8; 8]"]
hash_t_sep["hash_t: [u8; 8]"]
hash_agg["hash_agg: [u8; 8]"]
```

Domain separators prevent challenge reuse across different protocol phases, ensuring security of the Fiat-Shamir transformation.

### Compute Load Optimization

The `ComputeLoad` enum balances prover vs verifier computational cost:

| Mode | Prover Work | Verifier Work | Proof Size | Use Case |
| --- | --- | --- | --- | --- |
| `ComputeLoad::Proof` | Higher | Lower | Larger | Server proving to many clients |
| `ComputeLoad::Verify` | Lower | Higher | Smaller | Bandwidth-constrained scenarios |

When `ComputeLoad::Proof` is selected, the prover precomputes `c_hat_t`, `c_h`, and `pi_kzg` elements to accelerate verification.

Sources:

* [tfhe-zk-pok/src/proofs/pke.rs L275-L286](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke.rs#L275-L286)
* [tfhe-zk-pok/src/proofs/pke.rs L319-L331](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke.rs#L319-L331)
* [tfhe-zk-pok/src/proofs/mod.rs L22-L26](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/mod.rs#L22-L26)
* [tfhe-zk-pok/src/proofs/pke.rs L800-L925](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke.rs#L800-L925)

## Integration with TFHE

The ZK-PoK system integrates with the broader TFHE-rs library primarily through the Compact Ciphertext List system, which allows for efficient storage and communication of encrypted data with proofs of correctness.

### Workflow Integration

```mermaid
sequenceDiagram
  participant User
  participant CCLBuilder__CompactCiphertextListBuilder__ as "CCLBuilder["CompactCiphertextListBuilder"]"
  participant PCCL__ProvenCompactCiphertextList__ as "PCCL["ProvenCompactCiphertextList"]"
  participant Verifier__Verifier__ as "Verifier["Verifier"]"
  participant CCLBuilder
  participant PCCL
  participant Verifier

  User->CCLBuilder: Create builder with public key
  User->CCLBuilder: Add plaintexts
  CCLBuilder->PCCL: Encrypt plaintexts
  User->Verifier: Generate ZK proof
  Note over Verifier: If verification succeeds
```

The ZK-PoK system allows verifying that:

1. The encryptions were performed correctly
2. The noise in the ciphertexts is within the specified bounds
3. The ciphertexts are well-formed according to the TFHE scheme

This ensures that anyone receiving TFHE ciphertexts can verify their correctness before using them in homomorphic computations, which is crucial for applications where malicious inputs could compromise security.

Sources:

* [tfhe-zk-pok/src/proofs/pke_v2.rs L692-L707](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke_v2.rs#L692-L707)

 - prove function
* [tfhe-zk-pok/src/proofs/pke_v2.rs L962-L993](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke_v2.rs#L962-L993)

 - verify function

## Compute Load Options

The ZK-PoK system provides two options for balancing computational load between the prover and verifier:

```mermaid
flowchart TD

ComputeLoad["ComputeLoad Enum"]
Proof["Proof-centric"]
Verify["Verify-centric"]
ComputeLoadProofFields["ComputeLoadProofFields"]
NullFields["None"]
FullProof["Complete Proof"]
MinimalProof["Minimal Proof"]
Verifier["Verifier"]

    ComputeLoad --> Proof
    ComputeLoad --> Verify
    Proof --> ComputeLoadProofFields
    Verify --> NullFields
    ComputeLoadProofFields --> FullProof
    NullFields --> MinimalProof
    FullProof --> Verifier
    MinimalProof --> Verifier
```

The `ComputeLoad` enum determines whether certain verification fields are precomputed by the prover:

```
pub enum ComputeLoad {
    Proof,  // More computation on prover side
    Verify, // More computation on verifier side
}
```

When set to `Proof`, additional fields are included in the proof to make verification faster. When set to `Verify`, these fields are omitted, making the proof smaller but requiring more computation during verification.

Sources:

* [tfhe-zk-pok/src/proofs/mod.rs L21-L31](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/mod.rs#L21-L31)

 - ComputeLoad enum
* [tfhe-zk-pok/src/proofs/pke_v2.rs L302-L307](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke_v2.rs#L302-L307)

 - ComputeLoadProofFields struct

## Bound Types

The ZK-PoK system supports two types of bounds for noise parameters:

```
pub enum Bound {
    GHL, // Gama-Hiranandani-Libert bound
    CS,  // Cauchy-Schwarz bound
}
```

* **GHL (Gama-Hiranandani-Libert)**: Tighter bounds based on a heuristic approach
* **CS (Cauchy-Schwarz)**: More conservative bounds based on the Cauchy-Schwarz inequality

The bound type affects how the CRS parameters are calculated and the security guarantees of the resulting proofs.

Source:

* [tfhe-zk-pok/src/proofs/pke_v2.rs L481-L486](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe-zk-pok/src/proofs/pke_v2.rs#L481-L486)

 - Bound enum