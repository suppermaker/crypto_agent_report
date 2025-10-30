# Governor

> **Relevant source files**
> * [contracts/governance/Governor.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol)
> * [contracts/governance/IGovernor.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/IGovernor.sol)
> * [contracts/governance/README.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/README.adoc)
> * [contracts/governance/extensions/GovernorCountingSimple.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorCountingSimple.sol)
> * [test/governance/Governor.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/Governor.test.js)
> * [test/governance/extensions/GovernorERC721.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/extensions/GovernorERC721.test.js)
> * [test/governance/extensions/GovernorPreventLateQuorum.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/extensions/GovernorPreventLateQuorum.test.js)
> * [test/governance/extensions/GovernorStorage.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/extensions/GovernorStorage.test.js)
> * [test/governance/extensions/GovernorTimelockCompound.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/extensions/GovernorTimelockCompound.test.js)
> * [test/governance/extensions/GovernorTimelockControl.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/extensions/GovernorTimelockControl.test.js)
> * [test/governance/extensions/GovernorVotesQuorumFraction.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/extensions/GovernorVotesQuorumFraction.test.js)
> * [test/governance/extensions/GovernorWithParams.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/extensions/GovernorWithParams.test.js)
> * [test/helpers/governance.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/helpers/governance.js)
> * [test/utils/introspection/SupportsInterface.behavior.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/introspection/SupportsInterface.behavior.js)

The Governor module is the core contract of OpenZeppelin's on-chain governance system. It provides a flexible and modular framework for creating decentralized governance mechanisms similar to Compound's Governor Alpha and Bravo, with enhanced customization capabilities.

This page covers the Governor core contract and the governance process it implements. For information about timelocks, see [TimelockController](/OpenZeppelin/openzeppelin-contracts/4.2-timelockcontroller), and for information about voting power, see [Votes and Delegation](/OpenZeppelin/openzeppelin-contracts/4.3-votes-and-delegation).

## Overview

The Governor contract implements an on-chain voting protocol where token holders can propose, vote on, and execute governance actions. It is designed as a highly modular system with several extension points that allow for customization of voting mechanisms, quorum calculation, proposal execution flows, and more.

```mermaid
classDiagram
    class Governor {
        +propose()
        +queue()
        +execute()
        +castVote()
        +state()
        #_quorumReached()
        #_voteSucceeded()
        #_countVote()
        #_getVotes()
        #_executeOperations()
    }
    class IGovernor {
        «interface»
        +name()
        +COUNTING_MODE()
        +proposalDeadline()
        +proposalSnapshot()
        +quorum()
        +getVotes()
        +hasVoted()
    }
    class VotingModules {
        «abstract»
        +GovernorVotes
        +GovernorVotesQuorumFraction
    }
    class CountingModules {
        «abstract»
        +GovernorCountingSimple
        +GovernorCountingFractional
    }
    class TimelockModules {
        «abstract»
        +GovernorTimelockControl
        +GovernorTimelockCompound
        +GovernorTimelockAccess
    }
    class ExtensionModules {
        «abstract»
        +GovernorSettings
        +GovernorStorage
        +GovernorPreventLateQuorum
    }
    IGovernor <|-- Governor
    Governor <|-- VotingModules
    Governor <|-- CountingModules
    Governor <|-- TimelockModules
    Governor <|-- ExtensionModules
```

Sources: [contracts/governance/Governor.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol)

 [contracts/governance/README.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/README.adoc)

 [contracts/governance/IGovernor.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/IGovernor.sol)

## Governance Architecture

The Governor system is built on a modular architecture where the core contract implements the basic governance functionality, and specialized modules can be added to customize behavior:

```mermaid
flowchart TD

CoreContract["Governor Contract"]
ProposalLifecycle["Proposal Lifecycle"]
Execution["Execution Logic"]
VotesModule["Votes Module<br>Determines voting power source"]
CountingModule["Counting Module<br>Determines how votes are counted"]
TimelockModule["Timelock Module<br>Adds execution delay"]
SettingsModule["Settings Module<br>Configurable parameters"]
StorageModule["Storage Module<br>On-chain proposal storage"]
PreventLateQuorumModule["Prevent Late Quorum<br>Extends voting on late quorum"]
ERC20Votes["ERC20Votes"]
ERC721Votes["ERC721Votes"]
TimelockController["TimelockController"]

CoreContract --> VotesModule
CoreContract --> CountingModule
CoreContract --> TimelockModule
CoreContract --> SettingsModule
CoreContract --> StorageModule
CoreContract --> PreventLateQuorumModule
VotesModule --> ERC20Votes
VotesModule --> ERC721Votes
TimelockModule --> TimelockController

subgraph subGraph2 ["External Contracts"]
    ERC20Votes
    ERC721Votes
    TimelockController
end

subgraph subGraph1 ["Extension Modules"]
    VotesModule
    CountingModule
    TimelockModule
    SettingsModule
    StorageModule
    PreventLateQuorumModule
end

subgraph subGraph0 ["Governor Core"]
    CoreContract
    ProposalLifecycle
    Execution
    CoreContract --> ProposalLifecycle
    CoreContract --> Execution
end
```

Sources: [contracts/governance/README.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/README.adoc)

 [contracts/governance/Governor.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol)

## Core Components

### ProposalCore Structure

The Governor maintains a mapping of proposal IDs to `ProposalCore` structures, which track essential information for each proposal:

```
struct ProposalCore {
    address proposer;
    uint48 voteStart;
    uint32 voteDuration;
    bool executed;
    bool canceled;
    uint48 etaSeconds;
}
```

This structure tracks who created the proposal, when voting starts, the voting period duration, whether the proposal has been executed or canceled, and the estimated time of arrival (ETA) for timelock-based execution.

Sources: [contracts/governance/Governor.sol L38-L46](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L38-L46)

### Proposal States

Proposals in the Governor system follow a state machine with the following states:

```mermaid
stateDiagram-v2
    [*] --> Pending : "propose()"
    Pending --> Active : "After votingDelay"
    Active --> Defeated : "execute()"
    Active --> Succeeded : "votingPeriod endsquorumReached() && voteSucceeded()"
    Succeeded --> Executed : "execute()(after timelock delay)"
    Succeeded --> Queued : "queue()(if timelock used)"
    Queued --> Executed : "execute()(after timelock delay)"
    Queued --> Expired : "After timelock grace period"
    Pending --> Canceled : "cancel()"
    Active --> Canceled : "cancel()"
    Succeeded --> Canceled : "cancel()"
    Queued --> Canceled : "cancel()"
    Executed --> [*] : "execute()(after timelock delay)"
    Defeated --> [*]
    Canceled --> [*] : "After timelock grace period"
    Expired --> [*] : "execute()(after timelock delay)"
```

Sources: [contracts/governance/IGovernor.sol L16-L25](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/IGovernor.sol#L16-L25)

 [contracts/governance/Governor.sol L151-L187](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L151-L187)

## Governance Process

### 1. Proposal Creation

Proposals are created using the `propose` function. A proposal consists of:

* An array of target addresses
* Associated values (in wei)
* Function call data for each target
* A proposal description

```javascript
function propose(
    address[] memory targets,
    uint256[] memory values,
    bytes[] memory calldatas,
    string memory description
) returns (uint256 proposalId)
```

The proposal ID is generated by hashing these parameters, making it unique for each distinct proposal.

Sources: [contracts/governance/Governor.sol L296-L319](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L296-L319)

 [contracts/governance/Governor.sol L127-L134](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L127-L134)

### 2. Voting Process

After a proposal is created, it enters a waiting period defined by `votingDelay`. Once this period passes, the proposal becomes active and voting begins.

Voters can cast votes using several methods:

* `castVote`: Basic voting
* `castVoteWithReason`: Voting with a reason string
* `castVoteWithReasonAndParams`: Voting with reason and custom parameters
* `castVoteBySig`: Vote using an off-chain signature (gas-efficient)

Vote types are typically:

* 0 = Against
* 1 = For
* 2 = Abstain

Sources: [contracts/governance/Governor.sol L542-L628](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L542-L628)

 [contracts/governance/extensions/GovernorCountingSimple.sol L15-L19](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorCountingSimple.sol#L15-L19)

### 3. Queuing (Optional)

If a timelock extension is used, successful proposals must be queued before execution. Queuing schedules the proposal actions in the timelock contract:

```javascript
function queue(
    address[] memory targets,
    uint256[] memory values,
    bytes[] memory calldatas,
    bytes32 descriptionHash
) returns (uint256 proposalId)
```

Sources: [contracts/governance/Governor.sol L368-L388](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L368-L388)

### 4. Execution

Once a proposal has passed (and been queued if required), it can be executed:

```javascript
function execute(
    address[] memory targets,
    uint256[] memory values,
    bytes[] memory calldatas,
    bytes32 descriptionHash
) payable returns (uint256 proposalId)
```

The execute function processes each target call in sequence. If any call fails, the entire execution reverts.

Sources: [contracts/governance/Governor.sol L416-L451](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L416-L451)

## Extension System

The Governor contract is designed to be extended through inheritance. Several key functions are marked as `virtual` and must be implemented by derived contracts:

### Required Implementations

```javascript
// Voting configuration
function votingDelay() public view virtual returns (uint256);
function votingPeriod() public view virtual returns (uint256);
function quorum(uint256 timepoint) public view virtual returns (uint256);

// Votes counting
function _quorumReached(uint256 proposalId) internal view virtual returns (bool);
function _voteSucceeded(uint256 proposalId) internal view virtual returns (bool);
function _countVote(...) internal virtual returns (uint256);
function _getVotes(...) internal view virtual returns (uint256);
```

Sources: [contracts/governance/Governor.sol L251-L261](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L251-L261)

 [contracts/governance/Governor.sol L827-L838](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L827-L838)

### Available Extensions

OpenZeppelin provides several ready-to-use extensions:

#### Voting Modules

* **GovernorVotes**: Gets voting power from an `IVotes` contract (like ERC20Votes)
* **GovernorVotesQuorumFraction**: Sets quorum as a fraction of total token supply

#### Counting Modules

* **GovernorCountingSimple**: Simple yes/no/abstain voting
* **GovernorCountingFractional**: Allows voters to split their voting power
* **GovernorCountingOverridable**: Allows vote overriding during voting period

#### Timelock Extensions

* **GovernorTimelockControl**: Integrates with TimelockController
* **GovernorTimelockCompound**: Works with Compound's Timelock
* **GovernorTimelockAccess**: Connects with AccessManager for permission control

#### Other Extensions

* **GovernorSettings**: Manages governance parameters
* **GovernorPreventLateQuorum**: Extends deadline if quorum is reached late
* **GovernorStorage**: Stores proposal details on-chain
* **GovernorProposalGuardian**: Adds proposal cancellation capabilities

Sources: [contracts/governance/README.adoc L22-L56](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/README.adoc#L22-L56)

## Security Features

### Frontrunning Protection

The Governor includes built-in frontrunning protection. Proposal descriptions can include a suffix pattern (`#proposer=0x...`) that restricts who can submit the proposal:

```javascript
function _isValidDescriptionForProposer(
    address proposer,
    string memory description
) internal view virtual returns (bool)
```

This prevents attackers from copying and submitting someone else's proposal before they can.

Sources: [contracts/governance/Governor.sol L779-L802](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L779-L802)

### onlyGovernance Modifier

Functions that should only be called through governance use the `onlyGovernance` modifier:

```
modifier onlyGovernance() {
    _checkGovernance();
    _;
}
```

This ensures critical functions can only be executed through the governance process itself, not directly by external callers.

Sources: [contracts/governance/Governor.sol L68-L71](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L68-L71)

## Proposal Data Management

### Proposal Creation and Identification

Proposals are uniquely identified by a hash of their components:

```javascript
function hashProposal(
    address[] memory targets,
    uint256[] memory values,
    bytes[] memory calldatas,
    bytes32 descriptionHash
) returns (uint256)
```

Sources: [contracts/governance/Governor.sol L127-L134](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L127-L134)

### Proposal State Tracking

The contract provides functions to query a proposal's current state:

```javascript
function state(uint256 proposalId) returns (ProposalState)
```

And various timestamps related to the proposal:

```javascript
function proposalSnapshot(uint256 proposalId) returns (uint256)
function proposalDeadline(uint256 proposalId) returns (uint256) 
function proposalEta(uint256 proposalId) returns (uint256)
```

Sources: [contracts/governance/Governor.sol L151-L187](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L151-L187)

 [contracts/governance/Governor.sol L199-L223](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L199-L223)

## ERC-6372 Support

Governor implements the ERC-6372 standard for time, which provides a standardized way of keeping track of time in governance systems.

```javascript
function clock() public view virtual returns (uint48);
function CLOCK_MODE() public view virtual returns (string memory);
```

This allows the contract to support both block number-based and timestamp-based timing mechanisms.

Sources: [contracts/governance/Governor.sol L817-L823](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L817-L823)

## Token Receiving Capabilities

Governor implements token receiving interfaces (ERC721Receiver, ERC1155Receiver) to allow it to receive NFTs, but these are disabled if the executor isn't the Governor itself (like when using a timelock).

```javascript
function onERC721Received(...) returns (bytes4)
function onERC1155Received(...) returns (bytes4)
function onERC1155BatchReceived(...) returns (bytes4)
```

Sources: [contracts/governance/Governor.sol L697-L730](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L697-L730)

## Implementation Table

The following table summarizes the key components that must be implemented when creating a Governor contract:

| Function | Purpose | Notes |
| --- | --- | --- |
| `votingDelay()` | Delay before voting starts | In ERC-6372 clock units |
| `votingPeriod()` | Duration of voting | In ERC-6372 clock units |
| `quorum(uint256)` | Minimum votes for proposal to pass | Can vary over time |
| `_quorumReached(uint256)` | Check if quorum is reached | Implemented by counting module |
| `_voteSucceeded(uint256)` | Check if proposal succeeded | Implemented by counting module |
| `_countVote(...)` | Register and count a vote | Implemented by counting module |
| `_getVotes(...)` | Get voter's voting weight | Implemented by votes module |
| `clock()` | Current timepoint | Implements ERC-6372 |
| `CLOCK_MODE()` | Description of clock units | Implements ERC-6372 |

Sources: [contracts/governance/Governor.sol L19-L27](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L19-L27)

 [contracts/governance/README.adoc L57-L62](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/README.adoc#L57-L62)

## Usage Recommendations

1. **Modular Construction**: Build your Governor by adding only the extensions you need
2. **Security First**: Always include proper access controls and testing
3. **Parameter Tuning**: Adjust voting delays and periods to suit your community
4. **Timelock Consideration**: For significant changes, use a timelock extension
5. **Upgradeability**: Consider using the upgradeability pattern for future improvements

Sources: [contracts/governance/README.adoc L10-L17](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/README.adoc#L10-L17)