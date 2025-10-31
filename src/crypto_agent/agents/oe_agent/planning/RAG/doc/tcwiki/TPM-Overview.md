# TPM (Trusted Platform Module) Overview

## Introduction
TPM is a hardware-based security chip that provides cryptographic functions and secure storage capabilities. TPM 2.0 is the latest specification providing enhanced security features.

## Core Concepts

### Platform Configuration Registers (PCRs)
- Tamper-evident storage locations
- Extended with measurement values during boot
- Used for attestation and sealing operations

### Hierarchies
- **Platform Hierarchy**: Controlled by platform firmware
- **Storage Hierarchy**: For persistent key storage
- **Endorsement Hierarchy**: For identity and attestation

### Key Features
1. **Secure Key Generation**: Hardware-based random number generation
2. **Cryptographic Operations**: RSA, ECC, symmetric encryption
3. **Attestation**: Remote verification of platform state
4. **Sealed Storage**: Data encrypted to specific platform state

## Common Use Cases
- Platform boot integrity verification
- Secure key storage and management
- Remote attestation protocols
- BitLocker and similar encryption systems

## TPM 2.0 vs TPM 1.2
- Improved cryptographic agility
- Multiple authorization methods
- Better performance and scalability
- Enhanced policy-based authorization