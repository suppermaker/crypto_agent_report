# Intel SGX (Software Guard Extensions) Overview

## Introduction
Intel SGX is a set of CPU instructions that enables user-level code to allocate private regions of memory, called enclaves, which are protected from processes running at higher privilege levels.

## Core Concepts

### Enclaves
- Secure execution environment
- Protected from operating system and hypervisor
- Isolated memory regions with hardware-enforced access controls

### Attestation
- **Local Attestation**: Verification between enclaves on same platform
- **Remote Attestation**: Verification by remote party using quotes

### Memory Protection
- **EPC (Enclave Page Cache)**: Special memory regions for enclaves
- **MEE (Memory Encryption Engine)**: Hardware-based memory encryption

## Key Features
1. **Code Protection**: Application code runs in protected environment
2. **Data Protection**: Sensitive data encrypted in memory
3. **Attestation**: Cryptographic proof of enclave integrity
4. **Sealing**: Persistent storage of enclave secrets

## SGX Programming Model
- **Trusted**: Code running inside enclave
- **Untrusted**: Code running outside enclave
- **ECALL**: Calls from untrusted to trusted code
- **OCALL**: Calls from trusted to untrusted code

## Limitations and Considerations
- Limited EPC memory size
- Performance overhead for enclave transitions
- Side-channel attack considerations
- Limited system call availability within enclaves