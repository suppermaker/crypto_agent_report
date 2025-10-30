# UUPS Proxies

> **Relevant source files**
> * [contracts/finance/README.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/finance/README.adoc)
> * [contracts/mocks/InitializableMock.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/InitializableMock.sol)
> * [contracts/mocks/MultipleInheritanceInitializableMocks.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/MultipleInheritanceInitializableMocks.sol)
> * [contracts/mocks/RegressionImplementation.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/RegressionImplementation.sol)
> * [contracts/mocks/SingleInheritanceInitializableMocks.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/SingleInheritanceInitializableMocks.sol)
> * [contracts/mocks/proxy/UUPSUpgradeableMock.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/proxy/UUPSUpgradeableMock.sol)
> * [contracts/proxy/ERC1967/ERC1967Proxy.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Proxy.sol)
> * [contracts/proxy/ERC1967/ERC1967Utils.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Utils.sol)
> * [contracts/proxy/README.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc)
> * [contracts/proxy/beacon/BeaconProxy.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/beacon/BeaconProxy.sol)
> * [contracts/proxy/transparent/ProxyAdmin.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/ProxyAdmin.sol)
> * [contracts/proxy/transparent/TransparentUpgradeableProxy.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/TransparentUpgradeableProxy.sol)
> * [contracts/proxy/utils/Initializable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/Initializable.sol)
> * [contracts/proxy/utils/UUPSUpgradeable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol)
> * [docs/modules/ROOT/pages/upgradeable.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/upgradeable.adoc)
> * [test/proxy/utils/Initializable.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/proxy/utils/Initializable.test.js)

UUPS (Universal Upgradeable Proxy Standard) is an implementation of the proxy pattern that places upgrade logic in the implementation contract rather than in the proxy itself. This design makes UUPS proxies more gas-efficient for deployment compared to transparent proxies. This document explains how UUPS proxies work, how they differ from transparent proxies, and how to implement them correctly.

For information about transparent proxies, see [Transparent Proxies](/OpenZeppelin/openzeppelin-contracts/5.1-transparent-proxies). For information about beacon proxies, see [Beacon Proxies](/OpenZeppelin/openzeppelin-contracts/5.3-beacon-proxies).

## UUPS vs Transparent Proxies

UUPS proxies differ fundamentally from transparent proxies in where they place the upgrade logic:

```mermaid
flowchart TD

UP["ERC1967Proxy"]
UImpl["Implementation + UUPSUpgradeable"]
UUpgrade["upgradeToAndCall()"]
TP["TransparentUpgradeableProxy"]
TImpl["Implementation"]
TUpgrade["upgradeToAndCall()"]
Admin["ProxyAdmin"]

subgraph subGraph1 ["UUPS Proxy Pattern"]
    UP
    UImpl
    UUpgrade
    UP --> UImpl
    UImpl --> UUpgrade
end

subgraph subGraph0 ["Transparent Proxy Pattern"]
    TP
    TImpl
    TUpgrade
    Admin
    TP --> TImpl
    TP --> TUpgrade
    Admin --> TP
end
```

Key differences:

| Feature | UUPS Proxies | Transparent Proxies |
| --- | --- | --- |
| Upgrade logic location | Implementation contract | Proxy contract |
| Base proxy | ERC1967Proxy | TransparentUpgradeableProxy |
| Deployment gas cost | Lower | Higher |
| Implementation requirements | Must inherit UUPSUpgradeable | No special requirements |
| Admin separation | Not included (must be added) | Built-in via ProxyAdmin |
| Upgradeability removal | Possible | Not possible |

Sources:

* [contracts/proxy/README.adoc L35-L52](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L35-L52)
* [contracts/proxy/utils/UUPSUpgradeable.sol L9-L18](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol#L9-L18)
* [contracts/proxy/transparent/TransparentUpgradeableProxy.sol L22-L46](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/TransparentUpgradeableProxy.sol#L22-L46)

## UUPS Architecture

The UUPS pattern consists of these key components:

```mermaid
classDiagram
    class ERC1967Proxy {
        constructor(address implementation, bytes memory _data)
        _implementation() returns(address)
    }
    class UUPSUpgradeable {
        «abstract»
        address private immutable __self
        upgradeToAndCall(address newImplementation, bytes memory data)
        _authorizeUpgrade(address newImplementation)
        _checkProxy()
        _checkNotDelegated()
        proxiableUUID()
    }
    class YourContract {
        // Your contract functionality
        _authorizeUpgrade(address newImplementation)
        initialize()
    }
    class ERC1967Utils {
        // Other utility functions
        upgradeToAndCall(address newImplementation, bytes memory data)
        getImplementation()
    }
    class Initializable {
        initializer()
        reinitializer(uint64 version)
        onlyInitializing()
        _disableInitializers()
    }
    ERC1967Proxy ..> ERC1967Utils : uses
    UUPSUpgradeable ..> ERC1967Utils : uses
    UUPSUpgradeable <|-- YourContract : inherits
    Initializable <|-- YourContract : inherits
```

1. **ERC1967Proxy**: A lightweight proxy that delegates calls to an implementation address stored at a specific storage slot defined by ERC-1967.
2. **UUPSUpgradeable**: An abstract contract that provides the upgrade mechanism to be included in the implementation contract.
3. **Initializable**: Provides initialization functionality for proxied contracts, replacing constructors.
4. **ERC1967Utils**: Utility library that provides functions for reading and writing to ERC-1967 storage slots.

Sources:

* [contracts/proxy/ERC1967/ERC1967Proxy.sol L9-L40](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Proxy.sol#L9-L40)
* [contracts/proxy/utils/UUPSUpgradeable.sol L19-L145](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol#L19-L145)
* [contracts/proxy/utils/Initializable.sol L6-L55](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/Initializable.sol#L6-L55)
* [contracts/proxy/ERC1967/ERC1967Utils.sol L12-L177](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Utils.sol#L12-L177)

## Implementation Details

### Storage Slots

UUPS proxies use standardized storage slots defined by ERC-1967 to avoid storage collisions between the proxy and implementation contracts:

```
IMPLEMENTATION_SLOT = 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc
```

This slot stores the address of the current implementation contract.

Sources:

* [contracts/proxy/ERC1967/ERC1967Utils.sol L15-L21](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Utils.sol#L15-L21)

### Security Checks

UUPSUpgradeable implements several crucial security checks:

1. **Proxy Check**: Ensures the `upgradeToAndCall` function is only callable through a proxy. ``` ```
2. **UUID Verification**: Verifies that the new implementation is UUPS-compliant by checking its `proxiableUUID`. ``` ```
3. **Authorization Check**: Requires implementations to override the `_authorizeUpgrade` function to add custom access control. ``` ```

Sources:

* [contracts/proxy/utils/UUPSUpgradeable.sol L44-L53](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol#L44-L53)
* [contracts/proxy/utils/UUPSUpgradeable.sol L116-L145](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol#L116-L145)
* [contracts/proxy/utils/UUPSUpgradeable.sol L125](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol#L125-L125)

## Initialization

Since proxied contracts can't use constructors (as the constructor code only runs when deploying the implementation contract, not when the proxy is set up), UUPS implementations use the `Initializable` pattern:

```mermaid
sequenceDiagram
  participant Deployer
  participant ERC1967Proxy
  participant Implementation Contract
  participant ERC1967Utils

  Deployer->>Implementation Contract: Deploy implementation
  Deployer->>ERC1967Proxy: deploy(implementation, initData)
  ERC1967Proxy->>ERC1967Utils: upgradeToAndCall(implementation, initData)
  ERC1967Utils->>Implementation Contract: delegatecall(initData)
  Implementation Contract->>Implementation Contract: initialize() with initializer modifier
  note over Implementation Contract: State is initialized in proxy's storage
```

The `initializer` modifier ensures that initialization functions can only be called once:

```

```

Sources:

* [contracts/proxy/utils/Initializable.sol L94-L132](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/Initializable.sol#L94-L132)
* [contracts/proxy/ERC1967/ERC1967Proxy.sol L15-L28](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Proxy.sol#L15-L28)

## Upgrade Process

The upgrade process in UUPS proxies follows these steps:

```mermaid
sequenceDiagram
  participant Admin
  participant ERC1967Proxy
  participant Current Implementation
  participant New Implementation
  participant ERC1967Utils

  Admin->>Current Implementation: upgradeToAndCall(newImplementation, data)
  note over Current Implementation: Implementation authorizes upgrade
  Current Implementation->>Current Implementation: _authorizeUpgrade(newImplementation)
  Current Implementation->>New Implementation: Check proxiableUUID()
  note over Current Implementation,New Implementation: Verify UUPS compatibility
  Current Implementation->>ERC1967Utils: upgradeToAndCall(newImplementation, data)
  ERC1967Utils->>ERC1967Proxy: Update implementation slot
  note over ERC1967Proxy: Implementation address updated
  ERC1967Utils->>New Implementation: delegatecall(data) (if data provided)
  note over New Implementation: Optional initialization
```

Sources:

* [contracts/proxy/utils/UUPSUpgradeable.sol L80-L89](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol#L80-L89)
* [contracts/proxy/utils/UUPSUpgradeable.sol L116-L145](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol#L116-L145)
* [contracts/proxy/ERC1967/ERC1967Utils.sol L61-L76](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Utils.sol#L61-L76)

## Usage Guide

### Implementing a UUPS Upgradeable Contract

1. Inherit from `UUPSUpgradeable` and implement `_authorizeUpgrade`:

```

```

1. Secure the implementation contract by disabling initializers in its constructor:

```

```

1. Deploy using an ERC1967 Proxy:

```

```

Sources:

* [contracts/proxy/utils/UUPSUpgradeable.sol L116-L125](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol#L116-L125)
* [contracts/proxy/utils/Initializable.sol L39-L54](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/Initializable.sol#L39-L54)
* [contracts/proxy/ERC1967/ERC1967Proxy.sol L15-L28](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Proxy.sol#L15-L28)

### Upgrading a UUPS Contract

To upgrade a UUPS contract, call the `upgradeToAndCall` function on the proxy instance:

```

```

If the new implementation requires initialization:

```

```

Sources:

* [contracts/proxy/utils/UUPSUpgradeable.sol L80-L89](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol#L80-L89)

## Security Considerations

1. **Immutable Self Check**: UUPSUpgradeable uses an immutable variable `__self` to check that upgrade calls are made through the proxy:

```

```

1. **Prevention of Upgrading to Non-UUPS Implementations**: The security check in `_upgradeToAndCallUUPS` prevents upgrading to an implementation that doesn't support the UUPS pattern, which would permanently break upgradeability.
2. **Access Control**: Always implement proper access control in `_authorizeUpgrade` to prevent unauthorized upgrades:

```

```

1. **Initializer Security**: Be careful with initialization to prevent reinitialization attacks: * Use the `initializer` modifier for functions that should only run once * Use `_disableInitializers()` in the constructor of implementation contracts * Use `reinitializer(uint64 version)` for versioned upgrades that require additional initialization
2. **Upgradeability Removal**: Unlike transparent proxies, UUPS proxies can have their upgradeability removed by upgrading to an implementation that: * Inherits from UUPSUpgradeable but reverts in `_authorizeUpgrade` * Does not inherit from UUPSUpgradeable but implements the proxiableUUID function

Sources:

* [contracts/proxy/utils/UUPSUpgradeable.sol L19-L21](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol#L19-L21)
* [contracts/proxy/utils/UUPSUpgradeable.sol L94-L102](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol#L94-L102)
* [contracts/proxy/utils/UUPSUpgradeable.sol L116-L145](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol#L116-L145)
* [contracts/proxy/utils/UUPSUpgradeable.sol L125](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol#L125-L125)
* [contracts/proxy/utils/Initializable.sol L94-L132](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/Initializable.sol#L94-L132)
* [contracts/proxy/utils/Initializable.sol L152-L164](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/Initializable.sol#L152-L164)
* [contracts/proxy/utils/Initializable.sol L192-L203](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/Initializable.sol#L192-L203)
* [contracts/proxy/README.adoc L46-L51](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L46-L51)

## Version Interface

UUPSUpgradeable implements the upgrade interface version "5.0.0", which affects how upgrades are performed:

```

```

With version "5.0.0", only the `upgradeToAndCall` function is available, and empty bytes must be used if no function call is needed during upgrade.

Sources:

* [contracts/proxy/utils/UUPSUpgradeable.sol L31](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol#L31-L31)