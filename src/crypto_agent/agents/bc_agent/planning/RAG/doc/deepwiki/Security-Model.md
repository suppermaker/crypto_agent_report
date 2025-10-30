# Security Model

> **Relevant source files**
> * [.changeset/mighty-melons-cheer.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/.changeset/mighty-melons-cheer.md)
> * [.github/workflows/checks.yml](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/.github/workflows/checks.yml)
> * [README.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md)
> * [RELEASING.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/RELEASING.md)
> * [SECURITY.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/SECURITY.md)
> * [audits/2017-03.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/audits/2017-03.md)
> * [certora/README.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/README.md)
> * [certora/specs/AccessControlDefaultAdminRules.spec](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/specs/AccessControlDefaultAdminRules.spec)
> * [certora/specs/ERC20FlashMint.spec](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/specs/ERC20FlashMint.spec)
> * [contracts/finance/VestingWalletCliff.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/finance/VestingWalletCliff.sol)
> * [contracts/governance/extensions/GovernorCountingFractional.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorCountingFractional.sol)
> * [contracts/utils/cryptography/P256.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/P256.sol)
> * [contracts/utils/cryptography/RSA.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/RSA.sol)
> * [contracts/utils/structs/CircularBuffer.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/CircularBuffer.sol)
> * [docs/modules/ROOT/pages/access-control.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc)
> * [docs/modules/ROOT/pages/erc1155.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc1155.adoc)
> * [docs/modules/ROOT/pages/erc20-supply.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc20-supply.adoc)
> * [docs/modules/ROOT/pages/erc20.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc20.adoc)
> * [docs/modules/ROOT/pages/erc4626.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc4626.adoc)
> * [docs/modules/ROOT/pages/erc721.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc721.adoc)
> * [docs/modules/ROOT/pages/extending-contracts.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/extending-contracts.adoc)
> * [docs/modules/ROOT/pages/governance.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc)
> * [docs/modules/ROOT/pages/index.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/index.adoc)
> * [hardhat.config.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/hardhat.config.js)
> * [test/utils/cryptography/P256.t.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/cryptography/P256.t.sol)
> * [test/utils/cryptography/P256.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/cryptography/P256.test.js)
> * [test/utils/structs/CircularBuffer.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/structs/CircularBuffer.test.js)

This page describes how OpenZeppelin Contracts provides a secure foundation for smart contract development, including the security practices employed in developing the library and security features it offers. For information on access control specifically, see [Access Control](/OpenZeppelin/openzeppelin-contracts/3-access-control).

## Security Approach

OpenZeppelin Contracts is maintained with a primary goal of providing secure and reliable smart contract components for the Ethereum ecosystem. Security is addressed through a multi-layered approach:

1. **Risk Management** - Identifying and mitigating potential security risks through careful design and implementation
2. **Engineering Practices** - Following strict development guidelines to prevent vulnerabilities
3. **Community Feedback** - Leveraging community review and feedback to identify issues
4. **Formal Verification** - Using mathematical proofs to verify contract behavior
5. **Incident Preparedness** - Having a well-defined process for handling security incidents

```mermaid
flowchart TD

RM["Risk Management"]
EP["Engineering Practices"]
CF["Community Feedback"]
FV["Formal Verification"]
IP["Incident Preparedness"]
Security["Secure Contract Library"]
UserSecurity["User Contract Security"]

RM --> Security
EP --> Security
CF --> Security
FV --> Security
IP --> Security
Security --> UserSecurity

subgraph subGraph0 ["Security Model"]
    RM
    EP
    CF
    FV
    IP
end
```

Sources: [README.md L81-L95](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md#L81-L95)

 [SECURITY.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/SECURITY.md)

## Security Processes

OpenZeppelin Contracts employs multiple security processes to ensure the quality and reliability of the code:

### Testing Strategy

The codebase is extensively tested, with both unit tests and integration tests to verify correctness and security. These include:

1. **Regular Solidity tests** - Testing contract behavior in typical scenarios
2. **Edge case tests** - Verifying behavior in abnormal or extreme conditions
3. **Inheritance tests** - Ensuring correct behavior when contracts are extended
4. **Gas reports** - Monitoring performance and gas consumption

All changes undergo comprehensive testing through automated CI/CD pipelines.

```mermaid
flowchart TD

Lint["Linting Checks"]
Tests["Unit & Integration Tests"]
Inheritance["Inheritance Graph Checks"]
Pragma["Pragma Consistency Checks"]
Generation["Generated Contract Checks"]
Gas["Gas Usage Comparison"]
Storage["Storage Layout Verification"]
Foundry["Foundry Tests"]
Coverage["Code Coverage"]
Harnesses["Testing Harnesses"]
Slither["Slither Analysis"]
CodeSpell["Spelling Checks"]
QA["Quality Assurance"]

Lint --> QA
Tests --> QA
Inheritance --> QA
Pragma --> QA
Generation --> QA
Gas --> QA
Storage --> QA
Foundry --> QA
Coverage --> QA
Harnesses --> QA
Slither --> QA
CodeSpell --> QA

subgraph subGraph0 ["Testing Pipeline"]
    Lint
    Tests
    Inheritance
    Pragma
    Generation
    Gas
    Storage
    Foundry
    Coverage
    Harnesses
    Slither
    CodeSpell
end
```

Sources: [.github/workflows/checks.yml L1-L133](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/.github/workflows/checks.yml#L1-L133)

 [hardhat.config.js L1-L124](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/hardhat.config.js#L1-L124)

### Formal Verification

To ensure that contracts behave as intended, OpenZeppelin uses formal verification with the Certora Verification Tool (CVT). This tool mathematically proves that contracts adhere to their specifications and prevents issues like:

* Reentrancy vulnerabilities
* Access control flaws
* Arithmetic errors
* Logical consistency issues

```mermaid
flowchart TD

Specs["Specification Writing"]
Harness["Contract Harness Creation"]
Patching["Contract Patching"]
Verify["Verification Run"]
Analysis["Result Analysis"]
Fix["Issue Fixing"]

subgraph subGraph0 ["Formal Verification Process"]
    Specs
    Harness
    Patching
    Verify
    Analysis
    Fix
    Specs --> Harness
    Harness --> Patching
    Patching --> Verify
    Verify --> Analysis
    Analysis --> Fix
    Fix --> Specs
end
```

Sources: [certora/README.md L1-L60](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/README.md#L1-L60)

 [certora/specs/AccessControlDefaultAdminRules.spec L1-L217](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/specs/AccessControlDefaultAdminRules.spec#L1-L217)

 [certora/specs/ERC20FlashMint.spec L1-L56](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/specs/ERC20FlashMint.spec#L1-L56)

### Audits

OpenZeppelin Contracts undergoes regular security audits by third-party security firms. These audits provide an external perspective on the security of the codebase. Audit reports are stored in the repository for transparency.

Sources: [README.md L91](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md#L91-L91)

 [audits/2017-03.md L1-L143](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/audits/2017-03.md#L1-L143)

## Vulnerability Management

### Reporting Security Issues

Security vulnerabilities should be reported through the bug bounty program on Immunefi or by email to [security@openzeppelin.com](mailto:security@openzeppelin.com). This ensures vulnerabilities are addressed properly and responsibly.

### Bug Bounty Program

To incentivize responsible disclosure of security vulnerabilities, OpenZeppelin maintains a bug bounty program on Immunefi. Researchers who discover and responsibly report vulnerabilities are eligible for rewards.

### Security Patches

When security vulnerabilities are discovered, OpenZeppelin follows a defined process:

1. Vulnerabilities are assessed for severity and impact
2. Patches are developed and tested privately
3. Advisories are published alongside fixes
4. Patches are released according to the support policy

The support policy defines which versions receive security patches:

| Version | Critical security fixes | Other security fixes |
| --- | --- | --- |
| 5.x | ✅ | ✅ |
| 4.9 | ✅ | ❌ |
| 3.4 | ✅ | ❌ |
| 2.5 | ❌ | ❌ |
| < 2.0 | ❌ | ❌ |

Sources: [SECURITY.md L1-L43](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/SECURITY.md#L1-L43)

 [README.md L81-L95](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md#L81-L95)

## Security Features

OpenZeppelin Contracts includes various security features and patterns to help developers build secure applications:

### Built-in Security Mechanisms

```mermaid
flowchart TD

AC["Access Control"]
PX["Proxy Patterns"]
CI["Contract Inheritance"]
MM["Math Libraries"]
CS["Cryptography"]
RE["Reentrancy Guards"]
Ownable["Ownable"]
AccessControl["AccessControl"]
AccessManager["AccessManager"]
Transparent["TransparentUpgradeableProxy"]
UUPS["UUPSUpgradeable"]
Beacon["BeaconProxy"]
Clones["Minimal Proxies"]
SafeMath["Safe Math Operations"]
SafeCast["Safe Type Casting"]
ECDSA["ECDSA Signatures"]
P256["P256 Curve"]
RSA["RSA Verification"]
MerkleProof["Merkle Proofs"]

AC --> Ownable
AC --> AccessControl
AC --> AccessManager
PX --> Transparent
PX --> UUPS
PX --> Beacon
PX --> Clones
MM --> SafeMath
MM --> SafeCast
CS --> ECDSA
CS --> P256
CS --> RSA
CS --> MerkleProof

subgraph Cryptography ["Cryptography"]
    ECDSA
    P256
    RSA
    MerkleProof
end

subgraph subGraph3 ["Math Libraries"]
    SafeMath
    SafeCast
end

subgraph subGraph2 ["Proxy Patterns"]
    Transparent
    UUPS
    Beacon
    Clones
end

subgraph subGraph1 ["Access Control"]
    Ownable
    AccessControl
    AccessManager
end

subgraph subGraph0 ["Security Features"]
    AC
    PX
    CI
    MM
    CS
    RE
end
```

Sources: [docs/modules/ROOT/pages/access-control.adoc L1-L288](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L1-L288)

 [contracts/utils/cryptography/P256.sol L1-L408](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/P256.sol#L1-L408)

 [contracts/utils/cryptography/RSA.sol L1-L155](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/cryptography/RSA.sol#L1-L155)

### Secure-by-Default Designs

OpenZeppelin Contracts is designed with security in mind, providing:

1. **Standardized interfaces** - Well-designed and widely-reviewed interfaces for common functionality
2. **Secure implementations** - Implementations that follow best practices and resist known attack vectors
3. **Defensive programming** - Code that anticipates and handles potential issues
4. **Checked math** - Protection against arithmetic overflows and underflows
5. **Gas optimization** - Efficient implementations that reduce gas costs without compromising security

### Authentication and Access Control

The library provides multiple access control mechanisms to secure contract functionality:

1. **Ownable** - Simple ownership model with single-account administrative rights
2. **AccessControl** - Role-based access control for complex permission requirements
3. **AccessManager** - Centralized permission management for a system of contracts

### Time-Delayed Operations

Time delays can be implemented for sensitive operations to give users time to respond to changes:

1. **TimelockController** - A contract that enforces delays on administrative actions
2. **GovernorTimelockControl** - Governance with time-delayed execution
3. **AccessControlDefaultAdminRules** - Rules for default admin transfer with minimum delays

Sources: [docs/modules/ROOT/pages/access-control.adoc L107-L139](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L107-L139)

 [docs/modules/ROOT/pages/governance.adoc L83-L95](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc#L83-L95)

## Best Practices for Users

While OpenZeppelin Contracts aims to provide secure building blocks, users must still follow best practices:

1. **Don't modify the code** - Using the code as-is without modifications helps maintain its security properties
2. **Conduct audits** - Have your smart contracts audited by security professionals
3. **Test thoroughly** - Implement comprehensive tests covering normal and edge cases
4. **Understand the contracts** - Familiarize yourself with how the contracts work before using them
5. **Follow secure upgrade patterns** - If using upgradeable contracts, follow recommended upgrade patterns
6. **Monitor for vulnerabilities** - Set up vulnerability alerts (e.g., using Dependabot)
7. **Include security contact information** - Add your security contact in the NatSpec comments using `@custom:security-contact`

```mermaid
flowchart TD

Planning["Security Planning"]
Implementation["Secure Implementation"]
Testing["Comprehensive Testing"]
Monitoring["Monitoring & Maintenance"]
RiskAssessment["Risk Assessment"]
ArchitectureReview["Architecture Review"]
OZ["Use Unmodified OZ Contracts"]
Patterns["Follow Security Patterns"]
FormalSpec["Write Formal Specifications"]
UnitTests["Unit Tests"]
IntegrationTests["Integration Tests"]
Audit["Security Audit"]
FormalVerification["Formal Verification"]
Alerts["Vulnerability Alerts"]
Updates["Timely Updates"]
Incident["Incident Response Plan"]

Planning --> RiskAssessment
Planning --> ArchitectureReview
Implementation --> OZ
Implementation --> Patterns
Implementation --> FormalSpec
Testing --> UnitTests
Testing --> IntegrationTests
Testing --> Audit
Testing --> FormalVerification
Monitoring --> Alerts
Monitoring --> Updates
Monitoring --> Incident

subgraph subGraph0 ["User Security Responsibilities"]
    Planning
    Implementation
    Testing
    Monitoring
end
```

Sources: [README.md L61-L63](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md#L61-L63)

 [README.md L81-L95](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md#L81-L95)

 [SECURITY.md L17-L23](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/SECURITY.md#L17-L23)

## Limitations and Risk Disclaimer

OpenZeppelin Contracts has certain limitations:

1. **No substitute for audits** - Using OpenZeppelin Contracts does not eliminate the need for a security audit
2. **Customization risks** - Modifying contracts may introduce vulnerabilities
3. **Evolving technology** - Smart contract technology is still evolving, and best practices change
4. **No warranties** - The MIT License disclaims all warranties and limits liability
5. **Nascent field** - Smart contracts carry a high level of technical risk and uncertainty

Users are responsible for any use of OpenZeppelin Contracts and assume all risks associated with such use.

Sources: [README.md L93-L95](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md#L93-L95)

 [SECURITY.md L41-L43](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/SECURITY.md#L41-L43)

## Version Security

OpenZeppelin Contracts uses semantic versioning to communicate backwards compatibility. For upgradeable contracts, the storage layout of different major versions should be assumed incompatible (e.g., it's unsafe to upgrade from 4.9.3 to 5.0.0).

When installing via git, it's important not to use the `master` branch, which is a development branch. Instead, use tagged releases, which undergo security measures that the `master` branch does not guarantee.

Sources: [README.md L19-L20](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md#L19-L20)

 [README.md L34-L38](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md#L34-L38)