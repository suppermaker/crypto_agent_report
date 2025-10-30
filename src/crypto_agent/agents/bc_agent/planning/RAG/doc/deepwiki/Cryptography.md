# Cryptography

> **Relevant source files**
> * [.changeset/mighty-melons-cheer.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/.changeset/mighty-melons-cheer.md)
> * [.github/workflows/checks.yml](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/.github/workflows/checks.yml)
> * [contracts/finance/VestingWalletCliff.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/finance/VestingWalletCliff.sol)
> * [contracts/governance/extensions/GovernorCountingFractional.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorCountingFractional.sol)
> * [contracts/mocks/MerkleProofCustomHashMock.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/MerkleProofCustomHashMock.sol)
> * [contracts/utils/cryptography/MerkleProof.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/MerkleProof.sol)
> * [contracts/utils/cryptography/P256.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/P256.sol)
> * [contracts/utils/cryptography/RSA.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/RSA.sol)
> * [contracts/utils/structs/CircularBuffer.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/CircularBuffer.sol)
> * [hardhat.config.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/hardhat.config.js)
> * [scripts/generate/templates/MerkleProof.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/scripts/generate/templates/MerkleProof.js)
> * [scripts/generate/templates/MerkleProof.opts.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/scripts/generate/templates/MerkleProof.opts.js)
> * [test/utils/cryptography/MerkleProof.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/cryptography/MerkleProof.test.js)
> * [test/utils/cryptography/P256.t.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/cryptography/P256.t.sol)
> * [test/utils/cryptography/P256.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/cryptography/P256.test.js)
> * [test/utils/structs/CircularBuffer.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/structs/CircularBuffer.test.js)

This page documents the cryptographic utilities provided by OpenZeppelin Contracts. These utilities help developers implement secure cryptographic operations in smart contracts, including Merkle tree proof verification, P256 (secp256r1) signature verification, and RSA signature verification. These components are designed to be gas-efficient, secure, and easy to integrate into smart contract applications.

## Overview

The OpenZeppelin Contracts library includes the following cryptographic utilities:

```mermaid
flowchart TD

MerkleProof["MerkleProof<br>Merkle Tree Verification"]
P256["P256<br>secp256r1 Curve Operations"]
RSA["RSA<br>PKCS#1 v1.5 Verification"]
Hashes["Hashes<br>Hash Functions"]
VerifyProofs["Merkle Proof Verification"]
VerifySignatures["Signature Verification"]
RecoverKeys["Public Key Recovery"]

MerkleProof --> VerifyProofs
P256 --> VerifySignatures
P256 --> RecoverKeys
RSA --> VerifySignatures

subgraph subGraph1 ["Key Operations"]
    VerifyProofs
    VerifySignatures
    RecoverKeys
end

subgraph subGraph0 ["OpenZeppelin Cryptography Utilities"]
    MerkleProof
    P256
    RSA
    Hashes
    Hashes --> MerkleProof
end
```

Sources: [contracts/utils/cryptography/MerkleProof.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/MerkleProof.sol)

 [contracts/utils/cryptography/P256.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/P256.sol)

 [contracts/utils/cryptography/RSA.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/RSA.sol)

## MerkleProof

The `MerkleProof` library provides functions for verifying Merkle tree proofs. These proofs allow efficient verification that a specific value is part of a larger set without storing the entire set on-chain.

### Key Features

* Standard proof verification for single leaves
* Multi-proof verification for multiple leaves
* Support for custom hashing functions
* Memory and calldata optimized versions

```mermaid
flowchart TD

verify["verify()"]
processProof["processProof()"]
verifyCalldata["verifyCalldata()"]
processProofCalldata["processProofCalldata()"]
multiProofVerify["multiProofVerify()"]
processMultiProof["processMultiProof()"]
multiProofVerifyCalldata["multiProofVerifyCalldata()"]
processMultiProofCalldata["processMultiProofCalldata()"]
leaf["Leaf Node"]
proof["Proof (Sibling Hashes)"]
root["Merkle Root"]
validate["Validate"]

leaf --> processProof
proof --> processProof
processProof --> root

subgraph subGraph1 ["Proof Verification Flow"]
    leaf
    proof
    root
    validate
    root --> validate
end

subgraph subGraph0 ["MerkleProof Functions"]
    verify
    processProof
    verifyCalldata
    processProofCalldata
    multiProofVerify
    processMultiProof
    multiProofVerifyCalldata
    processMultiProofCalldata
end
```

Sources: [contracts/utils/cryptography/MerkleProof.sol L31-L514](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/MerkleProof.sol#L31-L514)

### Usage

The library offers several functions for verifying Merkle proofs:

1. **Basic Verification**: ``` ```
2. **Calldata Optimization** (for external calls): ``` ```
3. **Multi-proof Verification** (verify multiple leaves at once): ``` ```
4. **Custom Hash Functions**: ``` ```

### Verification Process

The verification process rebuilds the Merkle root from the leaf and proof:

```mermaid
sequenceDiagram
  participant Contract
  participant MerkleProof.processProof()
  participant Hashes.commutativeKeccak256()

  Contract->>MerkleProof.processProof(): Process proof with leaf
  note over MerkleProof.processProof(): Initialize computedHash = leaf
  loop [For each element in proof]
    MerkleProof.processProof()->>Hashes.commutativeKeccak256(): Hash(computedHash, proofElement)
    Hashes.commutativeKeccak256()-->>MerkleProof.processProof(): Return combined hash
    note over MerkleProof.processProof(): Update computedHash
  end
  MerkleProof.processProof()-->>Contract: Return final computedHash
  note over Contract: Verify computedHash == root
```

Sources: [contracts/utils/cryptography/MerkleProof.sol L45-L63](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/MerkleProof.sol#L45-L63)

 [contracts/utils/cryptography/MerkleProof.sol L110-L128](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/MerkleProof.sol#L110-L128)

### Security Considerations

* **Leaf Size**: Avoid using leaf values that are 64 bytes long prior to hashing, or use a hash function other than keccak256 for hashing leaves.
* **Hashing Function**: The library supports commutative hash functions (where `H(a, b) == H(b, a)`).
* **Memory Safety**: Be cautious when using custom hash functions that access memory unsafely.
* **Tree Structure**: For multi-proofs, the tree must be complete (but not necessarily perfect), and leaves must be in the correct order.

Sources: [contracts/utils/cryptography/MerkleProof.sol L9-L30](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/MerkleProof.sol#L9-L30)

 [contracts/utils/cryptography/MerkleProof.sol L195-L202](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/MerkleProof.sol#L195-L202)

## P256

The `P256` library implements verification and recovery functions for the secp256r1 (also known as P256) elliptic curve. This is a NIST standard curve with wide support in modern devices and cryptographic standards, including Apple's Secure Enclave, Android's Keystore, and FIDO2 authentication protocols.

### Key Components

```mermaid
flowchart TD

verify["verify() - Verify signature"]
verifyNative["verifyNative() - Use RIP-7212 precompile"]
verifySolidity["verifySolidity() - Pure Solidity implementation"]
recovery["recovery() - Recover public key"]
isValidPublicKey["isValidPublicKey() - Check point on curve"]
JPoint["JPoint struct - Jacobian coordinates"]
Constants["Curve constants - GX, GY, P, N, A, B"]
JacobianOps["Jacobian point operations"]
PrecomputedPoints["Precomputed points table"]

verifySolidity --> PrecomputedPoints
verifySolidity --> JacobianOps
recovery --> JacobianOps
recovery --> PrecomputedPoints

subgraph subGraph1 ["Implementation Details"]
    JPoint
    Constants
    JacobianOps
    PrecomputedPoints
end

subgraph subGraph0 ["P256 Library"]
    verify
    verifyNative
    verifySolidity
    recovery
    isValidPublicKey
    verify --> verifyNative
    verify --> verifySolidity
end
```

Sources: [contracts/utils/cryptography/P256.sol L21-L408](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/P256.sol#L21-L408)

### Signature Verification

The library provides functions to verify secp256r1 signatures:

1. **Hybrid Verification** (tries precompile first, falls back to Solidity): ``` ```
2. **Native Verification** (requires RIP-7212 precompile): ``` ```
3. **Pure Solidity Verification** (works on all chains): ``` ```

```mermaid
flowchart TD

Start["P256.verify(h, r, s, qx, qy)"]
TryNative["_tryVerifyNative(h, r, s, qx, qy)"]
CheckSignature["_isProperSignature(r, s)"]
CheckPubKey["isValidPublicKey(qx, qy)"]
UseNative["Use RIP-7212 precompile"]
UseSolidity["verifySolidity(h, r, s, qx, qy)"]
Precompute["_preComputeJacobianPoints(qx, qy)"]
ScalarMult["_jMultShamir(points, u1, u2)"]
ReturnResult["Return (x % N) == r"]

Start --> TryNative
TryNative --> CheckSignature
TryNative --> CheckPubKey
TryNative --> UseNative
TryNative --> UseSolidity
UseSolidity --> Precompute
Precompute --> ScalarMult
ScalarMult --> ReturnResult
```

Sources: [contracts/utils/cryptography/P256.sol L58-L151](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/P256.sol#L58-L151)

 [test/utils/cryptography/P256.test.js L32-L182](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/cryptography/P256.test.js#L32-L182)

### Public Key Recovery

The library can recover a public key from a signature:

```

```

This functionality is useful for verifying that a signature came from a specific public key without requiring the sender to provide their public key.

### Technical Implementation

The P256 library implements:

1. **Jacobian Coordinate System**: Uses Jacobian coordinates for efficient elliptic curve operations.
2. **Precomputed Points**: Optimizes computation with precomputed points.
3. **Shamir's Trick**: Improves performance of scalar multiplication.
4. **RIP-7212 Precompile**: Uses the precompile when available for better gas efficiency.

### Security Considerations

* **Signature Malleability**: The library only accepts signatures with `s` values in the lower half of the curve order (i.e., `s <= N/2`).
* **Recovery Parameter**: For recovery, the `v` value must be 0 or 1.
* **Curve Validation**: The library verifies that public key points are valid points on the curve.

Sources: [contracts/utils/cryptography/P256.sol L187-L203](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/P256.sol#L187-L203)

 [test/utils/cryptography/P256.t.sol L11-L66](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/cryptography/P256.t.sol#L11-L66)

## RSA

The `RSA` library provides PKCS#1 v1.5 signature verification according to RFC8017. This implementation supports validation of RSA signatures using SHA-256 hashing.

### Features and Usage

The library offers two main functions:

1. **Verify Signature with Data**: ``` ```
2. **Verify Signature with Precomputed Hash**: ``` ```

```mermaid
flowchart TD

Start["RSA.pkcs1Sha256(digest, s, e, n)"]
CheckLength["Check length >= 0x100<br>(Enforce 2048 bits minimum)"]
VerifyS["Verify s < n<br>(Prevent signature malleability)"]
ModExp["buffer = Math.modExp(s, e, n)<br>(RSA verification operation)"]
CheckEncoding["Check PKCS#1 v1.5 encoding format"]
ReturnResult["Return verification result"]

Start --> CheckLength
CheckLength --> VerifyS
VerifyS --> ModExp
ModExp --> CheckEncoding
CheckEncoding --> ReturnResult
```

Sources: [contracts/utils/cryptography/RSA.sol L18-L154](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/RSA.sol#L18-L154)

### Verification Process

The PKCS#1 v1.5 verification process:

1. Checks minimum key length (2048 bits)
2. Verifies that the signature is less than the modulus
3. Performs the modular exponentiation
4. Validates the PKCS#1 v1.5 padding format
5. Verifies that the recovered hash matches the expected digest

### Security Considerations

* **Minimum Key Size**: The library enforces a minimum key size of 2048 bits.
* **Signature Range**: Verifies that `s < n` to prevent signature malleability.
* **Padding Validation**: Checks PKCS#1 v1.5 padding to prevent chosen-ciphertext attacks.
* **Replay Protection**: The library doesn't prevent signature replay attacks; consider including a nonce or unique identifier in messages.
* **Exponent Value**: NIST recommends using an exponent of 65537 (or higher).

Sources: [contracts/utils/cryptography/RSA.sol L34-L45](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/RSA.sol#L34-L45)

 [contracts/utils/cryptography/RSA.sol L52-L143](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/RSA.sol#L52-L143)

## Integration with Other Systems

OpenZeppelin's cryptography utilities are designed to work seamlessly with other components of the library:

### MerkleProof Integration

* **Token Airdrops**: Efficiently distribute tokens to a large number of addresses while only storing a single Merkle root on-chain.
* **Access Control Systems**: Verify membership in permission groups without storing all members on-chain.

### P256 Integration

* **Web Authentication**: Authenticate users with Web Authentication (WebAuthn) and FIDO2 hardware security keys.
* **Bridge Verification**: Verify signatures from non-Ethereum systems that use the P256 curve.

### RSA Integration

* **TLS Certificate Verification**: Verify certificates from traditional PKI systems.
* **Off-chain Services Integration**: Authenticate messages from centralized services that use RSA signatures.

## Comparison of Cryptographic Options

| Utility | Primary Use Case | Advantages | Limitations |
| --- | --- | --- | --- |
| MerkleProof | Proving inclusion in a set | Gas-efficient for large sets; off-chain processing | Requires pre-computing the tree off-chain |
| P256 | Verify signatures from non-Ethereum devices | Compatible with WebAuthn, Apple, Android; RIP-7212 support | More complex than secp256k1 operations |
| RSA | Verify signatures from traditional systems | Compatible with existing PKI and certificates | Larger key sizes; more expensive verification |

Sources: [hardhat.config.js L1-L124](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/hardhat.config.js#L1-L124)

 [contracts/utils/cryptography/MerkleProof.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/MerkleProof.sol)

 [contracts/utils/cryptography/P256.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/P256.sol)

 [contracts/utils/cryptography/RSA.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/RSA.sol)