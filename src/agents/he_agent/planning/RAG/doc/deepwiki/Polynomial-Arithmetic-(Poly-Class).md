# Polynomial Arithmetic (Poly Class)

> **Relevant source files**
> * [algorithms/bfv/poly.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py)

## Purpose and Scope

The `Poly` class provides polynomial arithmetic operations for the BFV encryption scheme. It encapsulates polynomials in the ring Z_q[x]/(x^n + 1) with support for both coefficient (polynomial) and NTT (Number Theoretic Transform) representations. This dual-domain design enables efficient multiplication operations critical to BFV's homomorphic operations.

For details on how the `Poly` class is used within BFV operations, see [BFV Core Implementation](/pfsongzw/HE/2.1-bfv-core-implementation). For information on the NTT transformation algorithms, see [Number Theoretic Transform (NTT)](/pfsongzw/HE/2.3.2-number-theoretic-transform-(ntt)). For the mathematical utilities that generate NTT parameters, see [Helper Utilities](/pfsongzw/HE/2.3.3-helper-utilities).

**Sources:** [algorithms/bfv/poly.py L1-L145](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L1-L145)

---

## Class Structure and Fields

The `Poly` class is defined in [algorithms/bfv/poly.py L6-L144](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L6-L144)

 and maintains the following key fields:

| Field | Type | Purpose |
| --- | --- | --- |
| `n` | int | Polynomial degree (ring dimension) |
| `q` | int | Coefficient modulus |
| `np` | list | NTT parameters: `[w, w_inv, psi, psi_inv]` |
| `F` | list | Polynomial coefficients (length n) |
| `inNTT` | bool | Domain flag: `True` for NTT domain, `False` for coefficient domain |

```mermaid
classDiagram
    class Poly {
        +int n
        +int q
        +list np
        +list F
        +bool inNTT
        +init(n, q, np)
        +randomize(B, domain, type, mu, sigma)
        +add(b) : Poly
        +sub(b) : Poly
        +mul(b) : Poly
        +mod(base) : Poly
        +round() : Poly
        +neg() : Poly
        +eq(b) : bool
        +toNTT() : Poly
        +toPOL() : Poly
        +str() : string
    }
```

**Diagram: Poly Class Structure**

The `np` parameter contains precomputed NTT parameters:

* `np[0]`: `w` - n-th root of unity for forward NTT
* `np[1]`: `w_inv` - inverse of w for inverse NTT
* `np[2]`: `psi` - 2n-th root of unity table for negacyclic convolution
* `np[3]`: `psi_inv` - inverse of psi

**Sources:** [algorithms/bfv/poly.py L6-L12](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L6-L12)

---

## Polynomial Domain Representation

The `Poly` class supports two distinct representations, controlled by the `inNTT` flag:

### Coefficient Domain (Polynomial Domain)

When `inNTT = False`, the polynomial is represented in standard coefficient form:

* `F[i]` represents the coefficient of x^i
* Operations follow standard polynomial arithmetic
* Multiplication requires O(n²) operations or NTT-based optimization

### NTT Domain

When `inNTT = True`, the polynomial is represented in NTT-transformed form:

* `F[i]` represents the i-th component in the NTT domain
* Element-wise multiplication in this domain corresponds to polynomial multiplication in coefficient domain
* Enables O(n log n) multiplication complexity

```
#mermaid-oec1dgpd4s{font-family:ui-sans-serif,-apple-system,system-ui,Segoe UI,Helvetica;font-size:16px;fill:#333;}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#mermaid-oec1dgpd4s .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#mermaid-oec1dgpd4s .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#mermaid-oec1dgpd4s .error-icon{fill:#dddddd;}#mermaid-oec1dgpd4s .error-text{fill:#222222;stroke:#222222;}#mermaid-oec1dgpd4s .edge-thickness-normal{stroke-width:1px;}#mermaid-oec1dgpd4s .edge-thickness-thick{stroke-width:3.5px;}#mermaid-oec1dgpd4s .edge-pattern-solid{stroke-dasharray:0;}#mermaid-oec1dgpd4s .edge-thickness-invisible{stroke-width:0;fill:none;}#mermaid-oec1dgpd4s .edge-pattern-dashed{stroke-dasharray:3;}#mermaid-oec1dgpd4s .edge-pattern-dotted{stroke-dasharray:2;}#mermaid-oec1dgpd4s .marker{fill:#999;stroke:#999;}#mermaid-oec1dgpd4s .marker.cross{stroke:#999;}#mermaid-oec1dgpd4s svg{font-family:ui-sans-serif,-apple-system,system-ui,Segoe UI,Helvetica;font-size:16px;}#mermaid-oec1dgpd4s p{margin:0;}#mermaid-oec1dgpd4s defs #statediagram-barbEnd{fill:#999;stroke:#999;}#mermaid-oec1dgpd4s g.stateGroup text{fill:#dddddd;stroke:none;font-size:10px;}#mermaid-oec1dgpd4s g.stateGroup text{fill:#333;stroke:none;font-size:10px;}#mermaid-oec1dgpd4s g.stateGroup .state-title{font-weight:bolder;fill:#333;}#mermaid-oec1dgpd4s g.stateGroup rect{fill:#ffffff;stroke:#dddddd;}#mermaid-oec1dgpd4s g.stateGroup line{stroke:#999;stroke-width:1;}#mermaid-oec1dgpd4s .transition{stroke:#999;stroke-width:1;fill:none;}#mermaid-oec1dgpd4s .stateGroup .composit{fill:#f4f4f4;border-bottom:1px;}#mermaid-oec1dgpd4s .stateGroup .alt-composit{fill:#e0e0e0;border-bottom:1px;}#mermaid-oec1dgpd4s .state-note{stroke:#e6d280;fill:#fff5ad;}#mermaid-oec1dgpd4s .state-note text{fill:#333;stroke:none;font-size:10px;}#mermaid-oec1dgpd4s .stateLabel .box{stroke:none;stroke-width:0;fill:#ffffff;opacity:0.5;}#mermaid-oec1dgpd4s .edgeLabel .label rect{fill:#ffffff;opacity:0.5;}#mermaid-oec1dgpd4s .edgeLabel{background-color:#ffffff;text-align:center;}#mermaid-oec1dgpd4s .edgeLabel p{background-color:#ffffff;}#mermaid-oec1dgpd4s .edgeLabel rect{opacity:0.5;background-color:#ffffff;fill:#ffffff;}#mermaid-oec1dgpd4s .edgeLabel .label text{fill:#333;}#mermaid-oec1dgpd4s .label div .edgeLabel{color:#333;}#mermaid-oec1dgpd4s .stateLabel text{fill:#333;font-size:10px;font-weight:bold;}#mermaid-oec1dgpd4s .node circle.state-start{fill:#999;stroke:#999;}#mermaid-oec1dgpd4s .node .fork-join{fill:#999;stroke:#999;}#mermaid-oec1dgpd4s .node circle.state-end{fill:#dddddd;stroke:#f4f4f4;stroke-width:1.5;}#mermaid-oec1dgpd4s .end-state-inner{fill:#f4f4f4;stroke-width:1.5;}#mermaid-oec1dgpd4s .node rect{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-oec1dgpd4s .node polygon{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-oec1dgpd4s #statediagram-barbEnd{fill:#999;}#mermaid-oec1dgpd4s .statediagram-cluster rect{fill:#ffffff;stroke:#dddddd;stroke-width:1px;}#mermaid-oec1dgpd4s .cluster-label,#mermaid-oec1dgpd4s .nodeLabel{color:#333;}#mermaid-oec1dgpd4s .statediagram-cluster rect.outer{rx:5px;ry:5px;}#mermaid-oec1dgpd4s .statediagram-state .divider{stroke:#dddddd;}#mermaid-oec1dgpd4s .statediagram-state .title-state{rx:5px;ry:5px;}#mermaid-oec1dgpd4s .statediagram-cluster.statediagram-cluster .inner{fill:#f4f4f4;}#mermaid-oec1dgpd4s .statediagram-cluster.statediagram-cluster-alt .inner{fill:#f8f8f8;}#mermaid-oec1dgpd4s .statediagram-cluster .inner{rx:0;ry:0;}#mermaid-oec1dgpd4s .statediagram-state rect.basic{rx:5px;ry:5px;}#mermaid-oec1dgpd4s .statediagram-state rect.divider{stroke-dasharray:10,10;fill:#f8f8f8;}#mermaid-oec1dgpd4s .note-edge{stroke-dasharray:5;}#mermaid-oec1dgpd4s .statediagram-note rect{fill:#fff5ad;stroke:#e6d280;stroke-width:1px;rx:0;ry:0;}#mermaid-oec1dgpd4s .statediagram-note rect{fill:#fff5ad;stroke:#e6d280;stroke-width:1px;rx:0;ry:0;}#mermaid-oec1dgpd4s .statediagram-note text{fill:#333;}#mermaid-oec1dgpd4s .statediagram-note .nodeLabel{color:#333;}#mermaid-oec1dgpd4s .statediagram .edgeLabel{color:red;}#mermaid-oec1dgpd4s #dependencyStart,#mermaid-oec1dgpd4s #dependencyEnd{fill:#999;stroke:#999;stroke-width:1;}#mermaid-oec1dgpd4s .statediagramTitleText{text-anchor:middle;font-size:18px;fill:#333;}#mermaid-oec1dgpd4s :root{--mermaid-font-family:"trebuchet ms",verdana,arial,sans-serif;}Poly.init()toNTT()toPOL()add, submul (uses NTT internally)add, submul (element-wise)CoefficientNTTinNTT = FalseStandard polynomial forminNTT = TrueTransformed representation
```

**Diagram: Polynomial Domain State Machine**

**Sources:** [algorithms/bfv/poly.py

12](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L12-L12)

 [algorithms/bfv/poly.py L125-L143](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L125-L143)

---

## Initialization and Randomization

### Constructor

The `Poly` constructor [algorithms/bfv/poly.py L7-L12](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L7-L12)

 initializes a zero polynomial:

```
def __init__(self, n, q, np=[0,0,0,0]):
    self.n = n
    self.q = q
    self.np = np  # NTT parameters
    self.F = [0]*n
    self.inNTT = False
```

All coefficients are initialized to zero, and the polynomial starts in coefficient domain.

### Randomization

The `randomize()` method [algorithms/bfv/poly.py L14-L22](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L14-L22)

 generates random polynomial coefficients:

| Parameter | Purpose |
| --- | --- |
| `B` | Bound for coefficient range |
| `domain` | Sets the `inNTT` flag directly |
| `type` | 0 for uniform distribution, 1 for Gaussian |
| `mu`, `sigma` | Mean and standard deviation for Gaussian sampling |

**Uniform sampling** (`type=0`): Coefficients are sampled uniformly from [-(B//2), B//2] and reduced modulo q.

**Gaussian sampling** (`type=1`): Coefficients are sampled from a Gaussian distribution with mean `mu` and standard deviation `sigma`, then reduced modulo q.

**Sources:** [algorithms/bfv/poly.py L14-L22](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L14-L22)

---

## Arithmetic Operations

All arithmetic operations create new `Poly` objects rather than modifying in place. Operations enforce domain compatibility: operands must be in the same domain (both in NTT or both in coefficient form).

### Addition and Subtraction

Addition [algorithms/bfv/poly.py L35-L44](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L35-L44)

 and subtraction [algorithms/bfv/poly.py L46-L55](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L46-L55)

 are element-wise operations that work identically in both domains:

```
c.F[i] = (a.F[i] ± b.F[i]) % q  for all i
```

Both operations verify that:

1. Input domains match (`inNTT` flags are equal)
2. Moduli match (`q` values are equal)

The result inherits the input domain.

**Sources:** [algorithms/bfv/poly.py L35-L55](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L35-L55)

### Negation

The negation operator [algorithms/bfv/poly.py L119-L123](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L119-L123)

 computes the additive inverse:

```
b.F[i] = (-a.F[i]) % q  for all i
```

The operation preserves the domain of the input polynomial.

**Sources:** [algorithms/bfv/poly.py L119-L123](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L119-L123)

### Modular Reduction and Rounding

The modular reduction operator [algorithms/bfv/poly.py L96-L100](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L96-L100)

 applies a modular reduction to all coefficients:

```
b.F[i] = a.F[i] % base  for all i
```

The rounding operator [algorithms/bfv/poly.py L102-L106](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L102-L106)

 applies standard rounding to all coefficients:

```
b.F[i] = round(a.F[i])  for all i
```

Both operations preserve the domain.

**Sources:** [algorithms/bfv/poly.py L96-L106](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L96-L106)

### Equality

The equality operator [algorithms/bfv/poly.py L108-L117](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L108-L117)

 checks if two polynomials are identical by comparing degree, modulus, and all coefficients element-wise.

**Sources:** [algorithms/bfv/poly.py L108-L117](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L108-L117)

---

## Polynomial Multiplication

Multiplication [algorithms/bfv/poly.py L57-L94](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L57-L94)

 is the most complex operation, with two distinct algorithms based on the domain:

### Multiplication in NTT Domain

When both polynomials are in NTT domain (`inNTT = True`), multiplication is a simple element-wise operation:

```
c.F[i] = (a.F[i] * b.F[i]) % q  for all i
```

This is efficient O(n) and corresponds to polynomial multiplication in the coefficient domain due to the properties of NTT.

### Multiplication in Coefficient Domain

When polynomials are in coefficient domain (`inNTT = False`), the implementation uses NTT-based multiplication to achieve O(n log n) complexity. The algorithm follows this sequence:

```mermaid
flowchart TD

Start["Start: a(x) * b(x)"]
Step1["Multiply by psi:a_p[i] = a[i] * psi[i] mod qb_p[i] = b[i] * psi[i] mod q"]
Step2["Forward NTT:a_n = NTT(a_p, w, q)b_n = NTT(b_p, w, q)"]
Step3["Element-wise multiply:ab_n[i] = a_n[i] * b_n[i] mod q"]
Step4["Inverse NTT:ab_p = INTT(ab_n, w_inv, q)"]
Step5["Multiply by psi_inv:result[i] = ab_p[i] * psi_inv[i] mod q"]
End["Return: result(x)"]
note1["psi: 2n-th root of unityEnables negacyclic convolution"]
note2["w: n-th root of unityForward transform"]
note3["Pointwise multiplyO(n) complexity"]
note4["w_inv: inverse rootInverse transform"]
note5["psi_inv: inverse rootFinal normalization"]

    Start --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> End
    Step1 --> note1
    Step2 --> note2
    Step3 --> note3
    Step4 --> note4
    Step5 --> note5
```

**Diagram: NTT-Based Polynomial Multiplication Algorithm**

The key implementation is at [algorithms/bfv/poly.py L73-L92](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L73-L92)

:

1. **Pre-multiply by psi** [algorithms/bfv/poly.py L84-L85](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L84-L85) : Transform to prepare for negacyclic convolution
2. **Forward NTT** [algorithms/bfv/poly.py L86-L87](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L86-L87) : Convert to NTT domain using the `NTT()` function
3. **Element-wise multiplication** [algorithms/bfv/poly.py 88](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L88-L88) : Multiply corresponding components
4. **Inverse NTT** [algorithms/bfv/poly.py 89](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L89-L89) : Convert back to coefficient domain using `INTT()`
5. **Post-multiply by psi_inv** [algorithms/bfv/poly.py 90](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L90-L90) : Normalize result

This approach implements negacyclic polynomial multiplication in the ring Z_q[x]/(x^n + 1), where the irreducible polynomial x^n + 1 defines the quotient ring structure required by BFV.

**Sources:** [algorithms/bfv/poly.py L57-L94](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L57-L94)

---

## Domain Transformation Methods

### toNTT() Method

The `toNTT()` method [algorithms/bfv/poly.py L125-L133](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L125-L133)

 transforms a polynomial from coefficient domain to NTT domain:

* If already in NTT domain (`inNTT = True`): Returns a copy
* If in coefficient domain (`inNTT = False`): Applies the `NTT()` function and sets `inNTT = True`

The transformation uses `self.np[0]` (the w parameter) for the forward NTT.

### toPOL() Method

The `toPOL()` method [algorithms/bfv/poly.py L135-L143](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L135-L143)

 transforms a polynomial from NTT domain to coefficient domain:

* If already in coefficient domain (`inNTT = False`): Returns a copy
* If in NTT domain (`inNTT = True`): Applies the `INTT()` function and sets `inNTT = False`

The transformation uses `self.np[1]` (the w_inv parameter) for the inverse NTT.

Both methods return new `Poly` objects rather than modifying the original.

**Sources:** [algorithms/bfv/poly.py L125-L143](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L125-L143)

---

## Operation Compatibility and Error Handling

The `Poly` class enforces strict compatibility rules for binary operations:

| Operation | Domain Requirement | Modulus Requirement | Error Message |
| --- | --- | --- | --- |
| Addition | Both operands same domain | Both operands same modulus | "Polynomial Addiditon: Inputs must be in the same domain/modulus" |
| Subtraction | Both operands same domain | Both operands same modulus | "Polynomial Subtraction: Inputs must be in the same domain/modulus" |
| Multiplication | Both operands same domain | Both operands same modulus | "Polynomial Multiplication: Inputs must be in the same domain/modulus" |

These checks ensure that operations are mathematically valid and prevent subtle bugs from domain mismatches. The checks are performed at [algorithms/bfv/poly.py L36-L39](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L36-L39)

 [algorithms/bfv/poly.py L47-L50](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L47-L50)

 and [algorithms/bfv/poly.py L58-L61](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L58-L61)

**Sources:** [algorithms/bfv/poly.py L36-L61](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L36-L61)

---

## String Representation

The `__str__()` method [algorithms/bfv/poly.py L24-L33](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L24-L33)

 provides a readable polynomial representation. It displays up to the first 8 terms in standard form:

```
a_0 + a_1*x^1 + a_2*x^2 + ... + a_7*x^7 + ...
```

If the polynomial has more than 8 terms, it appends `" + ..."` to indicate truncation. This provides a quick way to inspect polynomial values during debugging without overwhelming the output.

**Sources:** [algorithms/bfv/poly.py L24-L33](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L24-L33)

---

## Integration with BFV Operations

The `Poly` class is the fundamental building block for BFV encryption operations. Within the BFV scheme:

```mermaid
flowchart TD

BFV["BFV Class"]
SecretKey["Secret Key (sk)Poly with small coefficients"]
PublicKey["Public Key (pk)[pk0, pk1]Poly objects"]
EvalKey["Evaluation Keys (rlk)Poly matrices"]
Plaintext["Plaintext m(x)Poly in coefficient domain"]
Ciphertext["Ciphertext [c0, c1]Poly objects"]
Add["Additionc = a + bPoly.add"]
Sub["Subtractionc = a - bPoly.sub"]
Mul["Multiplicationc = a * bPoly.mul"]

    BFV --> SecretKey
    BFV --> PublicKey
    BFV --> EvalKey
    SecretKey --> Ciphertext
    PublicKey --> Ciphertext
    Ciphertext --> Add
    Ciphertext --> Sub
    Ciphertext --> Mul
    Add --> Ciphertext
    Sub --> Ciphertext
    Mul --> Ciphertext
subgraph Homomorphic_Operations ["Homomorphic Operations"]
    Add
    Sub
    Mul
end

subgraph Encryption ["Encryption"]
    Plaintext
    Ciphertext
    Plaintext --> Ciphertext
end

subgraph Key_Generation ["Key Generation"]
    SecretKey
    PublicKey
    EvalKey
end
```

**Diagram: Poly Class Usage in BFV Operations**

* **Keys**: Secret keys, public keys, and evaluation keys are all represented as `Poly` objects or lists of `Poly` objects
* **Plaintexts**: Encoded messages are stored as `Poly` objects in coefficient domain
* **Ciphertexts**: Encrypted data consists of tuples of `Poly` objects, typically [c0, c1]
* **Homomorphic operations**: BFV's addition, subtraction, and multiplication operations directly use the corresponding `Poly` operators

The domain flag (`inNTT`) allows BFV to optimize certain operations. For example, public keys can be stored in NTT domain to accelerate encryption, which involves polynomial multiplication.

**Sources:** [algorithms/bfv/poly.py L1-L145](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/poly.py#L1-L145)