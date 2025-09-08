# Arithmetic Secret Sharing (ASS)

> **Relevant source files**
> * [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py)
> * [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb)
> * [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb)

Arithmetic Secret Sharing (ASS) is a two-party secret sharing scheme implemented in NssMPClib for secure semi-honest computation. The `ArithmeticSecretSharing` class provides a complete framework for sharing values between two parties and performing secure operations on shared data without revealing the underlying values.

ASS is designed for the semi-honest two-party setting where each party follows the protocol correctly but may try to learn additional information from the messages received. For the three-party honest majority setting, see [Replicated Secret Sharing (RSS)](/XidianNSS/NssMPClib/3.2-replicated-secret-sharing-(rss)).

Sources: [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py L14-L28](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L14-L28)

 [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L7-L9](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L7-L9)

## Secret Sharing Mechanism

In Arithmetic Secret Sharing, a value x is split into two random shares x₀ and x₁ such that x = x₀ + x₁. The sharing process:

1. The party with the original data generates a random value x₀
2. Calculates x₁ = x - x₀
3. Keeps one share and sends the other to the second party

This way, each individual share appears random and reveals nothing about the original value x, but when combined, they reconstruct the exact original value.

```mermaid
flowchart TD

Original["Original Value x"]
Share0["Share x₀"]
Share1["Share x₁"]
Party0["Server"]
Party1["Client"]
Reconstruct["Reconstructed Value x"]

subgraph subGraph0 ["Secret Sharing Process"]
    Original
    Share0
    Share1
    Party0
    Party1
    Reconstruct
    Original --> Share0
    Original --> Share1
    Share0 --> Party0
    Share1 --> Party1
    Party0 --> Reconstruct
    Party1 --> Reconstruct
end
```

Sources: [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py L533-L556](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L533-L556)

 [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L118-L121](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L118-L121)

## Implementation Structure

The Arithmetic Secret Sharing implementation consists of a class that provides methods for creating, manipulating, and operating on shared values.

### Class Hierarchy

```mermaid
classDiagram
    class SecretSharingBase {
        +item : RingTensor
        +dtype : str
        +scale : int
        +shape : tuple
        +device : str
        +T : property
        +sum(dim) : : SecretSharingBase
        +mean(dim) : : SecretSharingBase
        +view(*shape) : : SecretSharingBase
        +transpose(dim0, dim1) : : SecretSharingBase
    }
    class ArithmeticSecretSharing {
        +ring_tensor : RingTensor
        +getitem(item) : : ArithmeticSecretSharing
        +setitem(key, value) : : None
        +add(other) : : ArithmeticSecretSharing
        +mul(other) : : ArithmeticSecretSharing
        +matmul(other) : : ArithmeticSecretSharing
        +truediv(other) : : ArithmeticSecretSharing
        +eq(other) : : ArithmeticSecretSharing
        +ge(other) : : ArithmeticSecretSharing
        +share(tensor, num_of_party) : : List[ArithmeticSecretSharing]
        +restore() : : RingTensor
        +restore_from_shares(share_0, share_1) : : RingTensor
        +exp(x) : : ArithmeticSecretSharing
        +rsqrt(x) : : ArithmeticSecretSharing
        +tanh(x) : : ArithmeticSecretSharing
    }
    SecretSharingBase <|-- ArithmeticSecretSharing
```

Sources: [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py L14](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L14-L14)

 [NssMPC/crypto/primitives/arithmetic_secret_sharing/_arithmetic_base.py L9](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/_arithmetic_base.py#L9-L9)

 [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py L40-L541](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L40-L541)

### System Architecture

```mermaid
flowchart TD

RingTensor["RingTensor<br>Ring arithmetic operations"]
PartyRuntime["PartyRuntime<br>Execution context"]
SecretSharingBase["SecretSharingBase<br>Common interface + auto_delegate"]
ArithmeticSecretSharing["ArithmeticSecretSharing<br>Two-party secret sharing"]
beaver_mul["beaver_mul<br>Secure multiplication"]
secure_matmul["secure_matmul<br>Secure matrix multiplication"]
secure_div["secure_div<br>Secure division"]
secure_eq["secure_eq<br>Secure equality"]
secure_ge["secure_ge<br>Secure comparison"]
secure_exp["secure_exp<br>Secure exponential"]
secure_reciprocal_sqrt["secure_reciprocal_sqrt<br>Secure reciprocal sqrt"]
secure_tanh["secure_tanh<br>Secure hyperbolic tangent"]
truncate["truncate<br>Fixed-point truncation"]
SemiHonestCS["SemiHonestCS<br>Client-server model"]

RingTensor --> SecretSharingBase
SecretSharingBase --> ArithmeticSecretSharing
PartyRuntime --> ArithmeticSecretSharing
ArithmeticSecretSharing --> beaver_mul
ArithmeticSecretSharing --> secure_matmul
ArithmeticSecretSharing --> secure_div
ArithmeticSecretSharing --> secure_eq
ArithmeticSecretSharing --> secure_ge
ArithmeticSecretSharing --> secure_exp
ArithmeticSecretSharing --> secure_reciprocal_sqrt
ArithmeticSecretSharing --> secure_tanh
ArithmeticSecretSharing --> truncate
SemiHonestCS --> ArithmeticSecretSharing

subgraph subGraph4 ["Party Management"]
    SemiHonestCS
end

subgraph subGraph3 ["Protocol Functions"]
    beaver_mul
    secure_matmul
    secure_div
    secure_eq
    secure_ge
    secure_exp
    secure_reciprocal_sqrt
    secure_tanh
    truncate
end

subgraph subGraph2 ["ASS Implementation"]
    ArithmeticSecretSharing
end

subgraph subGraph1 ["Base Classes"]
    SecretSharingBase
end

subgraph subGraph0 ["Foundation Layer"]
    RingTensor
    PartyRuntime
end
```

Sources: [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py L7-L11](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L7-L11)

 [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py L10-L11](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L10-L11)

 [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L22-L27](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L22-L27)

## Key Operations

### Creating and Reconstructing Shared Values

To use Arithmetic Secret Sharing:

1. **Create a RingTensor** from original data
2. **Share** the RingTensor between parties
3. **Create ASS objects** from these shares on each party
4. **Perform operations** on the shared data
5. **Reconstruct** the result

```markdown
# Creating shares
x = RingTensor.convert_to_ring(tensor_data)
shares = ArithmeticSecretSharing.share(x, 2)  # Returns [share0, share1]

# Creating ASS objects
shared_x_server = ArithmeticSecretSharing(shares[0], server)
shared_x_client = ArithmeticSecretSharing(shares[1], client)

# Reconstructing
result = shared_x_server.restore()  # Requires communication with client
real_result = result.convert_to_real_field()
```

Sources: [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py L517-L556](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L517-L556)

 [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L176-L185](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L176-L185)

 [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L260-L277](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L260-L277)

### Supported Operations

The `ArithmeticSecretSharing` class supports various operations on shared values:

| Operation Type | Operations | Implementation | Communication Required |
| --- | --- | --- | --- |
| Basic Arithmetic | Addition, Subtraction | Local operations | No |
|  | Multiplication | Beaver triples protocol | Yes |
|  | Division | Secure division protocol | Yes |
| Matrix Operations | Matrix multiplication | Matrix Beaver triples | Yes |
| Comparison | ==, >=, >, <=, < | Function Secret Sharing | Yes |
| Non-linear Functions | exp, rsqrt, tanh | Specialized protocols | Yes |
| Tensor Manipulation | cat, stack, gather, roll, rotate | Local operations | No |

Sources: [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py L93-L501](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L93-L501)

#### Addition and Subtraction

Addition and subtraction are performed locally without communication:

```markdown
# Addition
result = shared_x + shared_y

# Subtraction
result = shared_x - shared_y
```

The operations are executed by each party on their respective shares.

Sources: [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py L93-L124](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L93-L124)

 [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py L125-L156](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L125-L156)

#### Multiplication

Multiplication between shared values uses the `beaver_mul` protocol, which requires pre-generated Beaver triples:

```markdown
# Secure multiplication between shared values
result = shared_x * shared_y  # Calls beaver_mul(self, other)

# Multiplication with constants (local operation)
result = shared_x * 5  # Local multiplication of shares
```

The `__mul__` method handles different cases:

* **Shared × Shared**: Uses `beaver_mul` protocol with communication
* **Shared × RingTensor**: Local multiplication `RingTensor.mul(self.item, other)`
* **Shared × int/float**: Local scalar multiplication

The result is scaled down by `self.scale` to maintain fixed-point precision.

Sources: [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py L140-L167](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L140-L167)

 [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py L155-L156](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L155-L156)

 [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L403-L422](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L403-L422)

#### Comparison Operations

The ASS class implements secure comparison operations using cryptographic protocols:

```python
# Equality check
eq_result = shared_x == shared_y  # Calls secure_eq protocol

# Greater than or equal 
ge_result = shared_x >= shared_y  # Calls secure_ge protocol

# Other comparisons (derived from >= and ==)
lt_result = shared_x < shared_y   # Implemented as -(ge - 1)
le_result = shared_x <= shared_y  # Implemented as -self >= -other
gt_result = shared_x > shared_y   # Implemented as -(le - 1)
```

All comparison methods return `ArithmeticSecretSharing` objects containing 1 for true, 0 for false. The implementation uses:

* **`__eq__`**: Calls `secure_eq` protocol [line 275-283](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/line 275-283)
* **`__ge__`**: Calls `secure_ge` protocol [line 285-306](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/line 285-306)
* **Other comparisons**: Algebraic combinations of `__ge__` [lines 308-347](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/lines 308-347)

Sources: [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py L262-L347](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L262-L347)

 [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py L275-L276](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L275-L276)

 [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L505-L651](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L505-L651)

## Protocol Flow in ASS Computation

ASS Protocol Execution Flow

```

```

Sources: [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L61-L90](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L61-L90)

 [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L151-L179](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L151-L179)

 [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L261-L278](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L261-L278)

 [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py L502-L514](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L502-L514)

## Communication Protocol Example

Communication Sequence for ASS Operations

```

```

Sources: [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L68-L90](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L68-L90)

 [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L151-L179](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L151-L179)

 [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py L512-L514](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L512-L514)

 [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L261-L278](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L261-L278)

## Security Properties

The ASS implementation in NssMPClib provides:

1. **Input Privacy**: Each party's input remains hidden from the other party
2. **Semi-honest Security**: Protection against parties that follow the protocol but try to learn additional information
3. **Correctness**: The computation produces the same result as if performed on the original, non-shared data

The security relies on:

* The randomness of the shares
* The security of the underlying communication channel
* The pre-generated auxiliary data used in protocols

Sources: [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py L7-L20](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L7-L20)

 [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L7-L9](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L7-L9)

## References

* For details on the RingTensor data structure, see [RingTensor](/XidianNSS/NssMPClib/2.1-ringtensor)
* For information about the semi-honest party model, see [Semi-Honest Client-Server Model](/XidianNSS/NssMPClib/5.1-party-base-classes)
* For auxiliary parameters used in secure computation protocols, see [Auxiliary Parameter System](/XidianNSS/NssMPClib/6-auxiliary-parameter-system)
* For an alternative sharing scheme for three parties, see [Replicated Secret Sharing (RSS)](/XidianNSS/NssMPClib/3.2-replicated-secret-sharing-(rss))