# Security

> **Relevant source files**
> * [contracts/mocks/CallReceiverMock.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/CallReceiverMock.sol)
> * [contracts/mocks/EtherReceiverMock.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/EtherReceiverMock.sol)
> * [contracts/utils/Address.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/Address.sol)
> * [contracts/utils/ReentrancyGuard.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/ReentrancyGuard.sol)
> * [test/utils/Address.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/Address.test.js)

This page documents the security utilities provided in the OpenZeppelin Contracts library. These utilities help developers implement secure smart contract patterns and avoid common security vulnerabilities.

The security utilities in this section focus on safe interactions with external contracts and protection against reentrancy attacks. For information about broader security practices in OpenZeppelin Contracts, see [Security Model](/OpenZeppelin/openzeppelin-contracts/1.2-security-model).

## Address Library

The `Address` library provides a collection of functions for safer interactions with Ethereum addresses, particularly when transferring ETH or making low-level calls to other contracts.

### Security Features

**Safe ETH Transfer**

The `sendValue` function provides a safer alternative to Solidity's built-in `transfer` function:

```javascript
function sendValue(address payable recipient, uint256 amount) internal
```

This function:

* Checks if the contract has sufficient balance before sending
* Uses `call` to forward all available gas (unlike `transfer` which is limited to 2300 gas)
* Propagates any errors from the recipient contract

**Safe Contract Interactions**

The library offers safer alternatives to raw low-level calls:

```javascript
function functionCall(address target, bytes memory data) internal returns (bytes memory)
function functionCallWithValue(address target, bytes memory data, uint256 value) internal returns (bytes memory)
function functionStaticCall(address target, bytes memory data) internal view returns (bytes memory)
function functionDelegateCall(address target, bytes memory data) internal returns (bytes memory)
```

These functions:

* Verify the target address contains code (is a contract)
* Handle error propagation properly when calls fail
* Return decoded results for easier processing

**Error Handling**

The library includes utilities for proper handling of low-level call results:

```javascript
function verifyCallResult(bool success, bytes memory returndata) internal pure returns (bytes memory)
function verifyCallResultFromTarget(address target, bool success, bytes memory returndata) internal view returns (bytes memory)
```

### Address Library Architecture

```mermaid
flowchart TD

A["Address Library"]
B["Safe ETH Transfer"]
C["Safe Contract Interactions"]
D["Error Handling"]
B1["sendValue()"]
C1["functionCall()"]
C2["functionCallWithValue()"]
C3["functionStaticCall()"]
C4["functionDelegateCall()"]
D1["verifyCallResult()"]
D2["verifyCallResultFromTarget()"]
BE1["Checks balance sufficiency"]
BE2["Uses .call{value: amount}"]
BE3["Propagates errors"]
CE1["Verifies target is contract"]
CE2["Bubbles up revert reason"]
CE3["Returns function output"]
DE1["Handles returndata"]
DE2["Checks contract existence"]

A --> B
A --> C
A --> D
B --> B1
C --> C1
C --> C2
C --> C3
C --> C4
D --> D1
D --> D2
B1 --> BE1
B1 --> BE2
B1 --> BE3
C1 --> CE1
C1 --> CE2
C1 --> CE3
D1 --> DE1
D2 --> DE2
```

Sources: [contracts/utils/Address.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/Address.sol)

## ReentrancyGuard

`ReentrancyGuard` is a contract module that helps prevent reentrancy attacks, which occur when a function is called recursively before the first invocation is complete.

### How It Works

The `ReentrancyGuard` contract uses a simple state machine pattern to track function execution status:

1. A state variable `_status` is initialized to `NOT_ENTERED` (value 1) in the constructor
2. Before function execution, the status is checked and changed to `ENTERED` (value 2)
3. After function execution, the status is restored to `NOT_ENTERED`
4. Any attempt to reenter a guarded function while in the `ENTERED` state will revert

### Usage Pattern

To protect a function from reentrancy, simply add the `nonReentrant` modifier:

```javascript
function withdraw() external nonReentrant {
    // This function is now protected from reentrancy
}
```

Important implementation notes:

* ReentrancyGuard uses non-zero values for states to optimize gas (changing between non-zero values costs less gas than changing from zero)
* Functions marked as `nonReentrant` cannot call each other (they will revert)
* For complex interactions, consider making protected functions `private` and exposing `external` entry points with the `nonReentrant` modifier

### ReentrancyGuard State Machine

```mermaid
stateDiagram-v2
    [*] --> Status = 1 (NOT_ENTERED) : "constructor()"
    Status = 1 (NOT_ENTERED) --> Status = 2 (ENTERED) : "_nonReentrantBefore()"
    Status = 2 (ENTERED) --> Status = 1 (NOT_ENTERED) : "_nonReentrantAfter()"
```

### Reentrancy Attack Prevention Flow

```mermaid
sequenceDiagram
  participant User
  participant Protected Contract
  participant Malicious Contract

  User->>Protected Contract: function withdraw() nonReentrant
  Protected Contract->>Protected Contract: _nonReentrantBefore() sets _status = ENTERED
  Protected Contract->>Protected Contract: Update internal state (balance = 0)
  Protected Contract->>Malicious Contract: Send ETH using Address.sendValue()
  Malicious Contract->>Protected Contract: Callback attempts to call withdraw() again
  Protected Contract->>Protected Contract: _nonReentrantBefore() checks _status
  Protected Contract-->>Malicious Contract: Reverts with ReentrancyGuardReentrantCall
  Protected Contract->>Protected Contract: _nonReentrantAfter() resets _status = NOT_ENTERED
  Protected Contract-->>User: Return successfully
```

Sources: [contracts/utils/ReentrancyGuard.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/ReentrancyGuard.sol)

## Security Best Practices

### Checks-Effects-Interactions Pattern

Both security utilities work best when combined with the Checks-Effects-Interactions pattern:

1. **Checks**: Validate conditions and requirements
2. **Effects**: Update the contract's internal state
3. **Interactions**: Make external calls to other contracts

Following this pattern minimizes the risk of reentrancy vulnerabilities.

### When to Use Address Library

| Function | When to Use |
| --- | --- |
| `sendValue` | When transferring ETH without the 2300 gas limitation of `transfer()` |
| `functionCall` | For safer external contract calls with proper error handling |
| `functionCallWithValue` | When calling external contracts while also sending ETH |
| `functionStaticCall` | When making read-only calls to external contracts |
| `functionDelegateCall` | When executing code in the context of the calling contract (advanced) |

### When to Use ReentrancyGuard

| Scenario | Recommendation |
| --- | --- |
| Functions that transfer ETH | Apply `nonReentrant` modifier |
| Functions that call external contracts | Apply `nonReentrant` modifier |
| Multiple functions that call each other | Restructure code (functions with `nonReentrant` cannot call each other) |
| Performance-critical functions with no external calls | May skip `nonReentrant` for gas optimization |

### Implementation Examples

The `Address.sendValue` function provides a safe pattern for sending ETH:

[contracts/utils/Address.sol L33-L42](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/Address.sol#L33-L42)

The `ReentrancyGuard` contract uses a state machine with the `nonReentrant` modifier:

[contracts/utils/ReentrancyGuard.sol L58-L62](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/ReentrancyGuard.sol#L58-L62)

Sources: [contracts/utils/Address.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/Address.sol)

 [contracts/utils/ReentrancyGuard.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/ReentrancyGuard.sol)

## Testing and Verification

OpenZeppelin's security utilities are extensively tested to ensure their effectiveness. The test suite includes:

* Tests for proper error handling in `Address` library functions
* Tests for successful ETH transfers with `sendValue`
* Tests for safe contract interactions with the various `functionCall` methods
* Tests for reentrancy protection with the `nonReentrant` modifier

The thorough tests verify that these utilities behave as expected under various conditions, including edge cases where security vulnerabilities might otherwise arise.

Sources: [test/utils/Address.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/Address.test.js)

 [contracts/mocks/CallReceiverMock.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/CallReceiverMock.sol)

 [contracts/mocks/EtherReceiverMock.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/EtherReceiverMock.sol)