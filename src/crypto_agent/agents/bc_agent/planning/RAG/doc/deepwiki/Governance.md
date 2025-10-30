# Governance

> **Relevant source files**
> * [README.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/README.md)
> * [RELEASING.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/RELEASING.md)
> * [SECURITY.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/SECURITY.md)
> * [audits/2017-03.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/audits/2017-03.md)
> * [certora/README.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/README.md)
> * [certora/specs/AccessControlDefaultAdminRules.spec](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/specs/AccessControlDefaultAdminRules.spec)
> * [certora/specs/ERC20FlashMint.spec](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/certora/specs/ERC20FlashMint.spec)
> * [contracts/governance/Governor.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol)
> * [contracts/governance/IGovernor.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/IGovernor.sol)
> * [contracts/governance/README.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/README.adoc)
> * [contracts/governance/extensions/GovernorCountingSimple.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorCountingSimple.sol)
> * [docs/modules/ROOT/pages/access-control.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc)
> * [docs/modules/ROOT/pages/erc1155.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc1155.adoc)
> * [docs/modules/ROOT/pages/erc20-supply.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc20-supply.adoc)
> * [docs/modules/ROOT/pages/erc20.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc20.adoc)
> * [docs/modules/ROOT/pages/erc4626.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc4626.adoc)
> * [docs/modules/ROOT/pages/erc721.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/erc721.adoc)
> * [docs/modules/ROOT/pages/extending-contracts.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/extending-contracts.adoc)
> * [docs/modules/ROOT/pages/governance.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc)
> * [docs/modules/ROOT/pages/index.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/index.adoc)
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

This page describes OpenZeppelin's governance system, which enables decentralized decision-making through on-chain voting and proposal execution. The governance framework allows token holders to propose, vote on, and implement changes to smart contracts or protocol parameters without requiring centralized control.

For information about access control and permission systems, see [Access Control](/OpenZeppelin/openzeppelin-contracts/3-access-control). For details on specific governance extensions, see the relevant sub-pages: [Governor](/OpenZeppelin/openzeppelin-contracts/4.1-governor), [TimelockController](/OpenZeppelin/openzeppelin-contracts/4.2-timelockcontroller), and [Votes and Delegation](/OpenZeppelin/openzeppelin-contracts/4.3-votes-and-delegation).

## Core Concepts

Governance in OpenZeppelin Contracts provides a modular system for implementing on-chain voting protocols similar to Compound's Governor Alpha and Bravo, with enhanced flexibility and security features. The governance system consists of three main components:

1. **Governor Contract**: The core contract that handles proposals, voting, and execution
2. **Votes Source**: Determines how voting power is calculated (usually from token holdings)
3. **Timelock**: An optional component that enforces a delay between approval and execution

```mermaid
flowchart TD

Governor["Governor<br>(Core Logic)"]
VotingModule["Voting Module<br>(e.g., GovernorVotes)"]
CountingModule["Counting Module<br>(e.g., GovernorCountingSimple)"]
TimelockModule["Timelock Module<br>(Optional)"]
TokenContract["Token Contract<br>(ERC20Votes, ERC721Votes)"]
TimelockController["TimelockController"]
ManagedContracts["Managed Contracts"]

VotingModule --> TokenContract
TimelockModule --> TimelockController

subgraph subGraph1 ["External Components"]
    TokenContract
    TimelockController
    ManagedContracts
    TimelockController --> ManagedContracts
end

subgraph subGraph0 ["Governance System"]
    Governor
    VotingModule
    CountingModule
    TimelockModule
    Governor --> VotingModule
    Governor --> CountingModule
    Governor --> TimelockModule
end
```

Sources: [contracts/governance/README.adoc L9-L23](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/README.adoc#L9-L23)

 [docs/modules/ROOT/pages/governance.adoc L8-L11](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc#L8-L11)

## Governor Architecture

The Governor contract uses a modular architecture that allows customizing different aspects of the governance system through extension contracts:

```mermaid
classDiagram
    class IGovernor {
        «interface»
        +propose()
        +castVote()
        +execute()
        +getVotes()
        +state()
    }
    class Governor {
        «abstract»
        #_quorumReached()
        #_voteSucceeded()
        #_countVote()
        #_getVotes()
        +votingDelay()
        +votingPeriod()
        +quorum()
    }
    class GovernorVotes {
        -_token: IVotes
        #_getVotes()
    }
    class GovernorCountingSimple {
        -_proposalVotes: mapping
        #_quorumReached()
        #_voteSucceeded()
        #_countVote()
    }
    class GovernorTimelockControl {
        -_timelock: TimelockController
        #_queueOperations()
        #_executeOperations()
    }
    class ConcreteGovernor {
        +votingDelay()
        +votingPeriod()
        +quorum()
    }
    IGovernor <|-- Governor
    Governor <|-- GovernorVotes
    Governor <|-- GovernorCountingSimple
    Governor <|-- GovernorTimelockControl
    GovernorVotes <|-- ConcreteGovernor
    GovernorCountingSimple <|-- ConcreteGovernor
    GovernorTimelockControl <|-- ConcreteGovernor
```

Sources: [contracts/governance/Governor.sol L19-L27](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L19-L27)

 [contracts/governance/README.adoc L9-L61](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/README.adoc#L9-L61)

The modular system requires implementing several key functions:

* `votingDelay()`: Time between proposal creation and the start of voting
* `votingPeriod()`: Duration of the voting period
* `quorum()`: Minimum number of votes required for a proposal to be successful

You must choose specific modules for:

1. **Votes**: Determines how voting power is calculated * `GovernorVotes`: Gets voting power from an `IVotes` compatible token * `GovernorVotesQuorumFraction`: Sets quorum as a fraction of total token supply
2. **Counting**: Defines valid voting options and how votes are tallied * `GovernorCountingSimple`: Basic 3-option voting (For, Against, Abstain) * `GovernorCountingFractional`: Allows splitting voting power across options * `GovernorCountingOverridable`: Permits delegates to override votes
3. **Timelock**: Adds a delay between approval and execution * `GovernorTimelockControl`: Connects with a `TimelockController` * `GovernorTimelockCompound`: Works with Compound's Timelock * `GovernorTimelockAccess`: Integrates with `AccessManager`

Sources: [contracts/governance/README.adoc L19-L57](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/README.adoc#L19-L57)

 [docs/modules/ROOT/pages/governance.adoc L60-L61](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc#L60-L61)

## Proposal Lifecycle

A governance proposal follows a specific lifecycle, with different states and transitions:

```mermaid
stateDiagram-v2
    [*] --> Pending : "propose()"
    Pending --> Active : "After votingDelay"
    Active --> Defeated : "queue()(if using timelock)"
    Active --> Succeeded : "Quorum reachedand majority For"
    Succeeded --> Queued : "queue()(if using timelock)"
    Succeeded --> Executed : "execute()(if not using timelock)"
    Queued --> Executed : "Execution window passed"
    Queued --> Expired : "Execution window passed"
    Active --> Canceled : "cancel()"
    Pending --> Canceled : "cancel()"
    Succeeded --> Canceled : "cancel()"
    Queued --> Canceled : "cancel()"
    Executed --> [*] : "cancel()"
    Defeated --> [*] : "execute()(after timelock delay)"
    Canceled --> [*] : "cancel()"
    Expired --> [*] : "Execution window passed"
```

Sources: [contracts/governance/IGovernor.sol L16-L25](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/IGovernor.sol#L16-L25)

 [contracts/governance/Governor.sol L151-L188](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L151-L188)

### Creating a Proposal

A proposal consists of a sequence of actions that the Governor contract will perform if it passes. Each action includes:

* A target address
* Calldata encoding a function call
* ETH value to send

Proposals are created with the `propose` function:

```javascript
function propose(
    address[] memory targets,
    uint256[] memory values,
    bytes[] memory calldatas,
    string memory description
) public returns (uint256)
```

Sources: [contracts/governance/Governor.sol L296-L301](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L296-L301)

 [docs/modules/ROOT/pages/governance.adoc L99-L101](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc#L99-L101)

### Voting Process

During the voting period, token holders (or their delegates) can cast votes using one of several methods:

1. `castVote`: Basic vote submission
2. `castVoteWithReason`: Adds a string reason
3. `castVoteWithReasonAndParams`: Adds custom parameters
4. `castVoteBySig` and `castVoteWithReasonAndParamsBySig`: Vote using a signature (off-chain)

The `GovernorCountingSimple` module supports three voting options:

* 0: Against
* 1: For
* 2: Abstain

Sources: [contracts/governance/Governor.sol L539-L628](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L539-L628)

 [contracts/governance/extensions/GovernorCountingSimple.sol L15-L19](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorCountingSimple.sol#L15-L19)

### Execution

If a proposal passes, it can be executed. With a timelock, it must first be queued:

1. **Queue**: Schedules the proposal for execution after a delay
2. **Execute**: Runs the proposal's actions

```javascript
function execute(
    address[] memory targets,
    uint256[] memory values,
    bytes[] memory calldatas,
    bytes32 descriptionHash
) public payable returns (uint256)
```

Sources: [contracts/governance/Governor.sol L416-L422](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L416-L422)

 [docs/modules/ROOT/pages/governance.adoc L143-L146](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc#L143-L146)

## Timelock Controller

The `TimelockController` adds a delay between when a proposal passes and when it can be executed. This gives users time to exit the system if they disagree with a decision. The timelock holds all assets and permissions required for governance actions.

Key roles in the `TimelockController`:

* **Proposer**: Can schedule (and cancel) operations
* **Executor**: Can execute operations once the timelock expires
* **Admin**: Manages proposers and executors

```mermaid
flowchart TD

Governor["Governor"]
TimelockedGovernor["GovernorTimelockControl"]
Timelock["TimelockController"]
Proposer["Proposer Role"]
Executor["Executor Role"]
Admin["Admin Role"]
Treasury["Treasury"]
Upgrades["Contract Upgrades"]
Parameters["Protocol Parameters"]

TimelockedGovernor --> Timelock
Timelock --> Treasury
Timelock --> Upgrades
Timelock --> Parameters

subgraph subGraph3 ["Protected Assets & Functions"]
    Treasury
    Upgrades
    Parameters
end

subgraph subGraph2 ["Timelock System"]
    Timelock
    Timelock --> Proposer
    Timelock --> Executor
    Timelock --> Admin

subgraph Roles ["Roles"]
    Proposer
    Executor
    Admin
end
end

subgraph subGraph0 ["Governance System"]
    Governor
    TimelockedGovernor
    Governor --> TimelockedGovernor
end
```

Sources: [docs/modules/ROOT/pages/governance.adoc L84-L86](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc#L84-L86)

 [docs/modules/ROOT/pages/access-control.adoc L106-L112](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L106-L112)

## Voting Power

Voting power is typically derived from token holdings using contracts that implement the `IVotes` interface, including:

* `ERC20Votes`: Extends ERC20 with voting capabilities
* `ERC721Votes`: Provides voting for NFT holders
* `VotesExtended`: Enhances voting with additional capabilities

These contracts track historical balances using snapshots, allowing governance to determine voting power at specific points in time to prevent double voting or manipulation.

Sources: [contracts/governance/README.adoc L104-L107](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/README.adoc#L104-L107)

 [docs/modules/ROOT/pages/governance.adoc L41-L58](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc#L41-L58)

## Clock Modes

Since v4.9, the governance system supports two clock modes:

1. **Block numbers**: Traditional approach to time tracking
2. **Timestamps**: Alternative for L2 chains or environments with inconsistent block times

The clock mode is determined by the token contract through the `IERC6372` interface, and the Governor automatically adapts to the same mode.

```javascript
// Block number mode
function clock() public view virtual override returns (uint48) {
    return uint48(block.number);
}

// Timestamp mode
function clock() public view virtual override returns (uint48) {
    return uint48(block.timestamp);
}
```

Sources: [docs/modules/ROOT/pages/governance.adoc L179-L195](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc#L179-L195)

 [docs/modules/ROOT/pages/governance.adoc L219-L225](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc#L219-L225)

## Practical Example

A typical minimal governance setup might look like:

```javascript
contract MyGovernor is
    Governor,
    GovernorVotes,
    GovernorVotesQuorumFraction,
    GovernorTimelockControl,
    GovernorCountingSimple
{
    constructor(
        IVotes _token,
        TimelockController _timelock
    )
        Governor("MyGovernor")
        GovernorVotes(_token)
        GovernorVotesQuorumFraction(4) // 4% quorum
        GovernorTimelockControl(_timelock)
    {}

    function votingDelay() public pure override returns (uint256) {
        return 1 days; // 1 day delay before voting starts
    }

    function votingPeriod() public pure override returns (uint256) {
        return 1 weeks; // 1 week voting period
    }

    function proposalThreshold() public pure override returns (uint256) {
        return 0; // No threshold for creating proposals
    }
}
```

Sources: [docs/modules/ROOT/pages/governance.adoc L80-L83](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc#L80-L83)

 [docs/modules/ROOT/pages/governance.adoc L211-L230](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc#L211-L230)

## Integration with Access Control

Governance systems typically control other contracts through one of these methods:

1. **TimelockController as Admin**: The timelock becomes the admin or owner of other contracts
2. **AccessControl Integration**: The governance system uses `AccessControl` or `AccessManager` for fine-grained permissions

For effective governance, it's important to ensure that the governance system has the necessary permissions to execute the actions defined in proposals.

Sources: [docs/modules/ROOT/pages/access-control.adoc L106-L112](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L106-L112)

 [docs/modules/ROOT/pages/governance.adoc L87-L88](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc#L87-L88)

## Security Considerations

When implementing governance, keep these security aspects in mind:

1. **Timelock Delays**: Ensure sufficient delay to allow users to exit if they disagree with a decision
2. **Quorum Requirements**: Set appropriate minimum participation thresholds
3. **Vote Delegation**: Consider how vote delegation affects the distribution of power
4. **Proposal Thresholds**: Determine who can submit proposals and any requirements for doing so
5. **Multi-Step Governance**: For critical operations, consider using multiple votes or approvals

Sources: [docs/modules/ROOT/pages/governance.adoc L84-L86](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc#L84-L86)

 [docs/modules/ROOT/pages/access-control.adoc L108](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/access-control.adoc#L108-L108)

## Tooling and Integration

The OpenZeppelin governance system is designed to work with external tools and services:

* **Tally**: A full-featured application for on-chain governance
* **Defender**: OpenZeppelin's transaction management platform
* **Custom UIs**: The system can be integrated with custom frontends

Sources: [docs/modules/ROOT/pages/governance.adoc L31-L36](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc#L31-L36)

## Backwards Compatibility

OpenZeppelin's Governor system was designed with compatibility in mind:

* `ERC20Votes` and `ERC20VotesComp` share the same events for compatibility
* Numerous compatibility modules bridge with existing systems like Compound's GovernorBravo
* New implementations can migrate from existing governance systems

Sources: [docs/modules/ROOT/pages/governance.adoc L15-L16](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc#L15-L16)

 [docs/modules/ROOT/pages/governance.adoc L28-L30](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/governance.adoc#L28-L30)