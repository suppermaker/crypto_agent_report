# Installation and Usage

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

This document provides a comprehensive guide on how to install and use OpenZeppelin Contracts, a library for secure smart contract development. You'll learn different installation methods, basic usage patterns, and how to integrate the library into your Solidity projects.

For information about specific token implementations, see [Token Standards](/OpenZeppelin/openzeppelin-contracts/2-token-standards), and for permission mechanisms, see [Access Control](/OpenZeppelin/openzeppelin-contracts/3-access-control).

## Installation Methods

OpenZeppelin Contracts can be installed through npm (for Hardhat) or git (for Foundry).

### Hardhat (npm)

```
npm install @openzeppelin/contracts
```

This installs the latest version (currently 5.3.0) and adds it to your project's dependencies.

### Foundry (git)

```
forge install OpenZeppelin/openzeppelin-contracts
```

After installation, add the following line to your `remappings.txt` file:

```
@openzeppelin/contracts/=lib/openzeppelin-contracts/contracts/
```

### Installation Warnings

When installing via git:

* Avoid using the `master` branch, which is a development branch with potential instability
* Use tagged releases for production code for better security guarantees
* Be aware that `forge update` commands will default to the `master` branch
* The current version (5.3.0) requires Solidity ^0.8.20

```mermaid
flowchart TD

NPM["npm install<br>@openzeppelin/contracts"]
GIT["forge install<br>OpenZeppelin/openzeppelin-contracts"]
Hardhat["Hardhat"]
Foundry["Foundry"]
Truffle["Truffle"]
Remix["Remix IDE"]
Contract["Your Smart Contract"]
Test["Tests"]
Deploy["Deployment Scripts"]

NPM --> Hardhat
NPM --> Truffle
GIT --> Foundry
NPM --> Remix
Hardhat --> Contract
Foundry --> Contract
Truffle --> Contract
Remix --> Contract

subgraph subGraph2 ["Project Integration"]
    Contract
    Test
    Deploy
end

subgraph subGraph1 ["Development Environments"]
    Hardhat
    Foundry
    Truffle
    Remix
end

subgraph subGraph0 ["Installation Methods"]
    NPM
    GIT
end
```

Sources: [README.md L15-L44](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md#L15-L44)

 [package.json L1-L5](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/package.json#L1-L5)

## Basic Usage

Once installed, you can import contracts from the library into your Solidity files. OpenZeppelin Contracts are designed to be extended through inheritance, allowing you to build upon existing, secure implementations.

Here's a simple example of creating an ERC721 token:

```javascript
pragma solidity ^0.8.20;

import {ERC721} from "@openzeppelin/contracts/token/ERC721/ERC721.sol";

contract MyCollectible is ERC721 {
    constructor() ERC721("MyCollectible", "MCO") {
    }
    
    function mint(address to, uint256 tokenId) public {
        _mint(to, tokenId);
    }
}
```

### Core Systems Architecture

OpenZeppelin Contracts consists of several interconnected systems:

```mermaid
flowchart TD

TokenStandards["Token Standards<br>(ERC20, ERC721, ERC1155)"]
AccessControl["Access Control<br>(Ownable, AccessControl, AccessManager)"]
Proxy["Proxy Patterns<br>(UUPS, Transparent, Beacon)"]
Utilities["Utilities<br>(Math, Cryptography, Data Structures)"]
Governance["Governance<br>(Governor, TimelockController)"]
Finance["Finance<br>(VestingWallet)"]
VotingExtensions["Voting Extensions<br>(ERC20Votes, Votes)"]

TokenStandards --> VotingExtensions
VotingExtensions --> Governance
AccessControl --> Governance
Proxy --> Governance
Utilities --> Governance

subgraph subGraph1 ["Higher-Level Systems"]
    Governance
    Finance
end

subgraph subGraph0 ["Core Systems"]
    TokenStandards
    AccessControl
    Proxy
    Utilities
    AccessControl --> TokenStandards
    AccessControl --> Proxy
    Proxy --> TokenStandards
    Utilities --> TokenStandards
    Utilities --> AccessControl
    Utilities --> Proxy
end
```

Sources: [contracts/token/ERC20/ERC20.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/ERC20.sol)

 [contracts/token/ERC721/ERC721.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC721/ERC721.sol)

 [contracts/token/ERC1155/ERC1155.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC1155/ERC1155.sol)

 [contracts/access/Ownable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/Ownable.sol)

 [contracts/access/AccessControl.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/AccessControl.sol)

 [contracts/proxy/ERC1967/ERC1967Proxy.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Proxy.sol)

## Extension Pattern

The primary way to use OpenZeppelin Contracts is through the extension pattern. This involves:

1. Importing the base contracts you need
2. Inheriting from them in your contract
3. Configuring them through constructors
4. Adding your own functionality

Below is a diagram showing the inheritance structure of token standards and a typical extension:

```

```

Here's an example of creating a mintable ERC20 token with access control:

```javascript
pragma solidity ^0.8.20;

import {ERC20} from "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import {Ownable} from "@openzeppelin/contracts/access/Ownable.sol";

contract MyToken is ERC20, Ownable {
    constructor(address initialOwner) 
        ERC20("MyToken", "MTK") 
        Ownable(initialOwner) 
    {
    }
    
    function mint(address to, uint256 amount) public onlyOwner {
        _mint(to, amount);
    }
}
```

Sources: [README.md L50-L58](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md#L50-L58)

 [docs/modules/ROOT/pages/extending-contracts.adoc L1-L52](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/extending-contracts.adoc#L1-L52)

## Common Components

### Token Standards

OpenZeppelin implements several token standards:

| Standard | Purpose | Main Contracts |
| --- | --- | --- |
| ERC20 | Fungible tokens | `ERC20`, `ERC20Permit`, `ERC20Votes` |
| ERC721 | Non-fungible tokens | `ERC721`, `ERC721Enumerable`, `ERC721URIStorage` |
| ERC1155 | Multi-token standard | `ERC1155`, `ERC1155Supply` |
| ERC4626 | Tokenized vaults | `ERC4626` |
| ERC6909 | Non-standard multi-token | `ERC6909` |

### Access Control

Different levels of access control are available:

| Mechanism | Complexity | Use Case |
| --- | --- | --- |
| `Ownable` | Simple, single-owner | Basic ownership with transferability |
| `AccessControl` | Role-based | Multiple roles with different permissions |
| `AccessManager` | Advanced, multi-contract | Coordinated permissions across contracts |

### Proxy Patterns

For upgradeable contracts:

| Pattern | Description |
| --- | --- |
| Transparent Proxy | Admin functions handled separately to avoid selector clashing |
| UUPS | Upgrade logic in the implementation for reduced proxy complexity |
| Beacon | Multiple proxies upgraded at once via a central beacon |
| Clones | Minimal proxies for gas-efficient deployment of many instances |

Sources: [docs/modules/ROOT/pages/erc20.adoc L1-L67](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc20.adoc#L1-L67)

 [docs/modules/ROOT/pages/erc721.adoc L1-L58](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc721.adoc#L1-L58)

 [docs/modules/ROOT/pages/erc1155.adoc L1-L119](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc1155.adoc#L1-L119)

 [docs/modules/ROOT/pages/access-control.adoc L1-L225](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L1-L225)

## Security Best Practices

When using OpenZeppelin Contracts:

1. **Don't Modify the Code**: Always use the installed code as-is, without copy-pasting or modifying it
2. **Only What You Need**: The library is designed so only the contracts and functions you use are deployed
3. **Version Compatibility**: For upgradeable contracts, be aware that storage layouts between major versions (e.g., 4.x to 5.x) are incompatible
4. **Security Audits**: Consider a professional audit for critical contracts

## Integration with Development Tools

### Testing with Hardhat

```javascript
const { expect } = require("chai");

describe("MyToken", function () {
  it("Should mint tokens", async function () {
    const [owner] = await ethers.getSigners();
    const MyToken = await ethers.getContractFactory("MyToken");
    const token = await MyToken.deploy(owner.address);
    
    await token.mint(owner.address, 1000);
    expect(await token.balanceOf(owner.address)).to.equal(1000);
  });
});
```

### Testing with Foundry

```javascript
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Test.sol";
import "../src/MyToken.sol";

contract MyTokenTest is Test {
    MyToken token;
    
    function setUp() public {
        token = new MyToken(address(this));
    }
    
    function testMint() public {
        token.mint(address(this), 1000);
        assertEq(token.balanceOf(address(this)), 1000);
    }
}
```

Sources: [package.json L10-L33](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/package.json#L10-L33)

 [README.md L60-L64](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md#L60-L64)

## Version Compatibility

OpenZeppelin Contracts uses semantic versioning to communicate backward compatibility:

* **Major versions** (e.g., 4.x to 5.x): Expect breaking changes in APIs and storage layouts
* **Minor versions** (e.g., 5.2 to 5.3): New features without breaking changes
* **Patch versions** (e.g., 5.3.0 to 5.3.1): Bug fixes and non-breaking improvements

For upgradeable contracts, never upgrade across major versions as storage layouts will be incompatible.

Sources: [README.md L19-L20](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md#L19-L20)

 [CHANGELOG.md L1-L60](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/CHANGELOG.md#L1-L60)

## Conclusion

OpenZeppelin Contracts provides a secure foundation for your smart contract development. By following the extension pattern and best practices outlined in this guide, you can build upon battle-tested code while adding your own functionality.

Remember that security should always be a primary concern in blockchain development. OpenZeppelin Contracts helps with this mission by providing standardized, audited components, but always ensure your custom code follows the same rigorous security standards.

For more detailed information on specific components, refer to the other wiki pages referenced throughout this document.