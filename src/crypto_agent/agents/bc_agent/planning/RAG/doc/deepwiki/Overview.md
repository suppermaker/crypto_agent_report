# Overview

> **Relevant source files**
> * [CHANGELOG.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/CHANGELOG.md)
> * [README.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md)
> * [RELEASING.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/RELEASING.md)
> * [SECURITY.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/SECURITY.md)
> * [audits/2017-03.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/audits/2017-03.md)
> * [certora/README.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/README.md)
> * [certora/specs/AccessControlDefaultAdminRules.spec](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/specs/AccessControlDefaultAdminRules.spec)
> * [certora/specs/ERC20FlashMint.spec](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/specs/ERC20FlashMint.spec)
> * [contracts/package.json](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/package.json)
> * [docs/modules/ROOT/pages/access-control.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc)
> * [docs/modules/ROOT/pages/erc1155.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc1155.adoc)
> * [docs/modules/ROOT/pages/erc20-supply.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc20-supply.adoc)
> * [docs/modules/ROOT/pages/erc20.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc20.adoc)
> * [docs/modules/ROOT/pages/erc4626.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc4626.adoc)
> * [docs/modules/ROOT/pages/erc721.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc721.adoc)
> * [docs/modules/ROOT/pages/extending-contracts.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/extending-contracts.adoc)
> * [docs/modules/ROOT/pages/governance.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc)
> * [docs/modules/ROOT/pages/index.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/index.adoc)
> * [package-lock.json](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/package-lock.json)
> * [package.json](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/package.json)

This document introduces the OpenZeppelin Contracts library, a comprehensive collection of secure smart contract components for Ethereum and other EVM-compatible blockchains. This page provides a high-level understanding of the library's purpose, architecture, and main components before diving into specific details covered in other sections of the documentation.

For installation instructions, see [Installation and Usage](/OpenZeppelin/openzeppelin-contracts/1.1-installation-and-usage). For security considerations, see [Security Model](/OpenZeppelin/openzeppelin-contracts/1.2-security-model).

## Purpose and Design Philosophy

OpenZeppelin Contracts is a library designed to serve as a secure foundation for smart contract development. It provides:

1. **Standard Implementations**: Battle-tested implementations of token standards like ERC20, ERC721, and ERC1155
2. **Access Control**: Flexible permission systems ranging from simple ownership to complex role-based structures
3. **Proxy Patterns**: Upgradeability solutions to evolve contracts after deployment
4. **Governance**: Tools for on-chain decision-making and management of protocols
5. **Utilities**: Reusable components for common operations, security patterns, and data structures

The library is built with security as its primary focus, following best practices and incorporating lessons learned from security audits and production deployments. It emphasizes modularity, allowing developers to compose different components to suit their specific needs.

## Architecture Overview

OpenZeppelin Contracts is organized into several interconnected systems that work together to provide a comprehensive framework for smart contract development:

```

```

Sources: [package.json L1-L104](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/package.json#L1-L104)

 [README.md L1-L108](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md#L1-L108)

### Token Standards

The token implementations follow a modular design with core functionality separated from extensions:

```

```

Sources: [docs/modules/ROOT/pages/erc20.adoc L1-L70](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc20.adoc#L1-L70)

 [docs/modules/ROOT/pages/erc721.adoc L1-L59](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc721.adoc#L1-L59)

 [docs/modules/ROOT/pages/erc1155.adoc L1-L119](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc1155.adoc#L1-L119)

### Access Control

The library provides multiple approaches to access control, from simple to sophisticated:

```

```

Sources: [docs/modules/ROOT/pages/access-control.adoc L1-L228](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L1-L228)

### Governance

The governance system enables on-chain decision-making through a modular and extensible architecture:

```

```

Sources: [docs/modules/ROOT/pages/governance.adoc L1-L240](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc#L1-L240)

### Proxy Patterns

The upgradeability solutions include various proxy patterns for different use cases:

```

```

Sources: [CHANGELOG.md L306-L309](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/CHANGELOG.md#L306-L309)

 [CHANGELOG.md L88-L90](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/CHANGELOG.md#L88-L90)

## Key Utility Libraries

OpenZeppelin Contracts includes numerous utility libraries that provide common functionality:

```

```

Sources: [CHANGELOG.md L160-L176](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/CHANGELOG.md#L160-L176)

 [CHANGELOG.md L184-L188](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/CHANGELOG.md#L184-L188)

 [CHANGELOG.md L192-L199](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/CHANGELOG.md#L192-L199)

## Library Usage Pattern

OpenZeppelin Contracts are primarily used through inheritance, where your contract extends the functionality provided by the library:

```

```

This inheritance pattern allows you to:

* Reuse secure, tested code
* Extend functionality by adding your own methods
* Override specific behaviors when needed
* Compose multiple contracts together

Sources: [README.md L47-L59](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md#L47-L59)

 [docs/modules/ROOT/pages/extending-contracts.adoc L1-L52](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/extending-contracts.adoc#L1-L52)

## Versioning and Compatibility

OpenZeppelin Contracts uses semantic versioning (SemVer) to communicate compatibility:

* **Major versions** (e.g., 5.0.0): May contain breaking changes in API and storage layout
* **Minor versions** (e.g., 5.1.0): Add functionality in a backward-compatible manner
* **Patch versions** (e.g., 5.0.1): Backward-compatible bug fixes

For upgradeable contracts, storage layout compatibility is especially important. Storage layouts between different major versions should be considered incompatible (e.g., upgrading from 4.x to 5.x).

Sources: [README.md L19-L20](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md#L19-L20)

 [SECURITY.md L25-L37](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/SECURITY.md#L25-L37)

## Next Steps

This overview has provided a high-level introduction to OpenZeppelin Contracts. For more detailed information:

* See [Installation and Usage](/OpenZeppelin/openzeppelin-contracts/1.1-installation-and-usage) for detailed setup instructions
* Explore [Token Standards](/OpenZeppelin/openzeppelin-contracts/2-token-standards) for detailed documentation on ERC20, ERC721, and ERC1155
* Learn about [Access Control](/OpenZeppelin/openzeppelin-contracts/3-access-control) options for securing your contracts
* Understand [Governance](/OpenZeppelin/openzeppelin-contracts/4-governance) for building decentralized decision-making systems
* Investigate [Proxy Patterns](/OpenZeppelin/openzeppelin-contracts/5-proxy-patterns) for implementing upgradeable contracts
* Browse [Utilities](/OpenZeppelin/openzeppelin-contracts/6-utilities) for reusable components and security tools