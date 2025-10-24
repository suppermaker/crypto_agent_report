# NTRU Key Generation and Decryption

> **Relevant source files**
> * [algorithms/ntru/NTRUdecrypt.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py)
> * [algorithms/ntru/NTRUutil.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py)

## Purpose and Scope

This document describes the NTRU key generation and decryption mechanisms implemented in the `NTRUdecrypt` class. It covers the generation of public and private key pairs based on polynomial rings, the mathematical operations required for polynomial inversion, file-based key storage and retrieval, and the decryption algorithm for both single blocks and full strings.

For NTRU encryption operations, see [NTRU Encryption](/pfsongzw/py-he/2.2-ntru-encryption). For detailed documentation of polynomial utility functions, see [NTRU Polynomial Utilities](/pfsongzw/py-he/2.3-ntru-polynomial-utilities).

---

## NTRUdecrypt Class Structure

The `NTRUdecrypt` class manages the complete lifecycle of NTRU keys and provides decryption capabilities. It stores both public parameters and private key material.

```mermaid
classDiagram
    class NTRUdecrypt {
        +int N
        +int p
        +int q
        +int df
        +int dg
        +int dr
        +ndarray f
        +ndarray fp
        +ndarray fq
        +ndarray g
        +ndarray h
        +ndarray I
        +str M
        +init(N, p, q, df, dg, d)
        +setNpq(N, p, q, df, dg, d)
        +genfg()
        +invf()
        +genh()
        +genPubPriv(keyfileName)
        +writePub(filename)
        +writePriv(filename)
        +readPub(filename)
        +readPriv(filename)
        +decrypt(e)
        +decryptString(E)
    }
    class PublicParameters {
        +int N "polynomial ring order"
        +int p "small modulus"
        +int q "large modulus"
        +int dr "random polynomial degree"
    }
    class PrivateKey {
        +ndarray f "private polynomial"
        +ndarray fp "f inverse mod p"
        +ndarray fq "f inverse mod q"
        +ndarray g "private polynomial"
        +int df "degree of f"
        +int dg "degree of g"
    }
    class PublicKey {
        +ndarray h "h = pfqg mod(X^N-1, q) : "
    }
    PublicParameters *-- NTRUdecrypt
    PrivateKey *-- NTRUdecrypt
    PublicKey *-- NTRUdecrypt
```

**Sources:** [algorithms/ntru/NTRUdecrypt.py L7-L52](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L7-L52)

---

## NTRU Parameters and Security Requirements

The NTRU cryptosystem operates in the polynomial ring `Z[X]/(X^N - 1)` with specific parameter constraints for security.

| Parameter | Symbol | Default Value | Constraint | Purpose |
| --- | --- | --- | --- | --- |
| Ring Order | `N` | 503 | Must be prime | Defines polynomial degree |
| Small Modulus | `p` | 3 | Coprime to `q`, `8p ≤ q` | Modulus for `fp` inverse |
| Large Modulus | `q` | 256 | Power of 2, coprime to `p` | Modulus for `fq` inverse |
| f Degree | `df` | 61 | `2*df ≤ N` | Number of ±1 coefficients in `f` |
| g Degree | `dg` | 20 | `2*dg ≤ N` | Number of ±1 coefficients in `g` |
| Random Degree | `dr` | 18 | `2*dr ≤ N` | Number of ±1 coefficients in blinding polynomial |

The `setNpq()` method validates these constraints:

```mermaid
flowchart TD

Start["setNpq(N, p, q, df, dg, d)"]
CheckN["N provided?"]
PrimeCheck["checkPrime(N)"]
ErrorN["Exit: N not prime"]
ValidateDegrees["Validate 2df ≤ N2dg ≤ N2*dr ≤ N"]
ErrorDegree["Exit: degree too large"]
UpdateN["Update self.NInitialize polynomial arrays"]
CheckPQ["p and q provided?"]
ErrorPQ["Exit: Must set p and q together"]
Validate8P["Check 8*p ≤ q"]
Error8P["Exit: Require 8p ≤ q"]
CheckCoprime["gcd(p, q) == 1"]
ErrorCoprime["Exit: p and q not coprime"]
UpdatePQ["Update self.p and self.q"]
UpdateDegrees["Update df, dg, dr if provided"]
End["Complete"]

    Start -->|Yes| CheckN
    CheckN -->|Yes| PrimeCheck
    PrimeCheck -->|Not Prime| ErrorN
    PrimeCheck -->|Prime| ValidateDegrees
    ValidateDegrees -->|Invalid| ErrorDegree
    ValidateDegrees -->|Valid| UpdateN
    CheckN --> CheckPQ
    UpdateN -->|Valid| CheckPQ
    CheckPQ -->|Only one| ErrorPQ
    CheckPQ -->|Both| Validate8P
    Validate8P -->|False| Error8P
    Validate8P -->|True| CheckCoprime
    CheckCoprime -->|False| ErrorCoprime
    CheckCoprime -->|True| UpdatePQ
    CheckPQ --> UpdateDegrees
    UpdatePQ -->|True| UpdateDegrees
    UpdateDegrees -->|True| End
```

**Sources:** [algorithms/ntru/NTRUdecrypt.py L54-L127](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L54-L127)

---

## Key Generation Workflow

The key generation process creates a valid public-private key pair through polynomial generation and inversion.

```mermaid
flowchart TD

Start["genPubPriv(keyfileName)"]
GenFG["genfg()"]
GenG["Generate g:genRand10(N, dg, dg)"]
InitAttempts["Initialize attempt countermaxTries = 100"]
GenF["Generate f:genRand10(N, df, df-1)"]
InvF["invf():Compute fp and fq"]
InvP["poly_inv(f, I, p)"]
InvQ["poly_inv(f, I, q)"]
CheckInv["Both inversesexist?"]
IncCounter["Increment attempt counter"]
MaxCheck["attempts <maxTries?"]
ErrorInv["Exit: Cannot generaterequired inverses"]
Pad["Pad fp and fq withleading zeros to length N"]
GenH["genh()"]
CalcH["h = (pfqg) mod (X^N-1, q)"]
WritePub["writePub(keyfileName)"]
WritePriv["writePriv(keyfileName)"]
End["Complete"]

    Start --> GenFG
    GenFG --> GenG
    GenG --> InitAttempts
    InitAttempts --> GenF
    GenF --> InvF
    InvF --> InvP
    InvP --> InvQ
    InvQ --> CheckInv
    CheckInv -->|No| IncCounter
    IncCounter -->|No| MaxCheck
    MaxCheck -->|No| GenF
    MaxCheck -->|No| ErrorInv
    CheckInv -->|Yes| Pad
    Pad -->|Yes| GenH
    GenH --> CalcH
    CalcH --> WritePub
    WritePub --> WritePriv
    WritePriv --> End
```

### Polynomial Generation

The `genfg()` method generates the private polynomials `f` and `g`:

* **g polynomial**: Generated once with `dg` coefficients of +1 and `dg` coefficients of -1, remaining coefficients are 0. No invertibility requirement.
* **f polynomial**: Generated with `df` coefficients of +1 and `df-1` coefficients of -1 (note: asymmetric). Must be invertible modulo both `p` and `q`. The method attempts up to 100 generations to find an invertible `f`.

### Polynomial Inversion

The `invf()` method computes two inverses of the `f` polynomial:

* **fp**: inverse of `f` modulo `p` in the ring `Z_p[X]/(X^N - 1)`
* **fq**: inverse of `f` modulo `q` in the ring `Z_q[X]/(X^N - 1)`

This uses the `poly_inv()` function from `NTRUutil`, which handles both prime moduli (using direct Galois field inversion) and power-of-2 moduli (using Hensel lifting from GF(2)).

### Public Key Derivation

The `genh()` method computes the public key using the formula:

```
h = p * fq * g mod (X^N - 1, q)
```

This is computed using sympy's polynomial arithmetic with truncation modulo `q` and reduction modulo the ideal `(X^N - 1)`.

**Sources:** [algorithms/ntru/NTRUdecrypt.py L150-L175](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L150-L175)

 [algorithms/ntru/NTRUdecrypt.py L129-L148](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L129-L148)

 [algorithms/ntru/NTRUdecrypt.py L232-L240](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L232-L240)

 [algorithms/ntru/NTRUutil.py L33-L83](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L33-L83)

---

## Key File Format

NTRU keys are stored in text files with a header-data structure.

### Public Key File Format (.pub)

```
# p ::: 3
# q ::: 256
# N ::: 503
# d ::: 18
# h :::
h[0] h[1] h[2] ... h[N-1]
```

The public key file contains:

* Public parameters: `p`, `q`, `N`, `d` (dr)
* Public key polynomial `h` as space-separated coefficients

### Private Key File Format (.priv)

```
# p ::: 3
# q ::: 256
# N ::: 503
# df ::: 61
# dg ::: 20
# d ::: 18
# f/fp/fq/g :::
f[0] f[1] ... f[N-1]
fp[0] fp[1] ... fp[N-1]
fq[0] fq[1] ... fq[N-1]
g[0] g[1] ... g[N-1]
```

The private key file contains:

* Public parameters and degree constraints
* Four polynomial arrays: `f`, `fp`, `fq`, `g` (each on a separate line)

```mermaid
flowchart TD

RP1["readPub(filename)"]
RP2["Parse header lines:p, q, N, dr"]
RP3["Parse h array fromlast header line"]
RP4["Initialize I polynomial"]
RR1["readPriv(filename)"]
RR2["Parse header lines:p, q, N, df, dg, dr"]
RR3["Parse f, fp, fq, g arraysfrom subsequent lines"]
RR4["Initialize I polynomial"]
WP1["writePub(filename)"]
WP2["Format header:p, q, N, d"]
WP3["np.savetxt(filename.pub,h, newline=' ')"]
WR1["writePriv(filename)"]
WR2["Format header:p, q, N, df, dg, d"]
WR3["np.savetxt(filename.priv,(f,fp,fq,g), newline='')"]

    RP3 --> RP4
    RR3 --> RR4
subgraph Key_Reading ["Key Reading"]
    RP4
    RR4
end

subgraph Key_Writing ["Key Writing"]
    RP1
    RP2
    RP3
    RR1
    RR2
    RR3
    WP1
    WP2
    WP3
    WR1
    WR2
    WR3
    RP1 --> RP2
    RP2 --> RP3
    RR1 --> RR2
    RR2 --> RR3
    WP1 --> WP2
    WP2 --> WP3
    WR1 --> WR2
    WR2 --> WR3
end
```

**Sources:** [algorithms/ntru/NTRUdecrypt.py L177-L230](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L177-L230)

---

## Decryption Algorithm

The NTRU decryption process reverses the encryption to recover the plaintext message.

### Single Block Decryption

The `decrypt(e)` method decrypts a single polynomial block of degree less than `N`:

```mermaid
flowchart TD

Start["decrypt(e)"]
ValidateLen["len(e) > N?"]
Error["Exit: Encrypted messagehas degree > N"]
StepA["a = (f * e) mod (X^N-1, q)"]
StepB["b = a mod p"]
StepC["c = (fp * b) mod (X^N-1, p)"]
Return["Return c as ndarray"]

    Start --> ValidateLen
    ValidateLen -->|Yes| Error
    ValidateLen -->|No| StepA
    StepA -->|No| StepB
    StepB -->|No| StepC
    StepC --> Return
```

The decryption formula follows the standard NTRU decryption algorithm:

1. **Step a**: Multiply encrypted message `e` by private polynomial `f`, reduce modulo `(X^N - 1)` and modulo `q`
2. **Step b**: Reduce result modulo `p` (this removes the blinding factor)
3. **Step c**: Multiply by `fp` (inverse of `f` mod `p`), reduce modulo `(X^N - 1)` and modulo `p` to recover plaintext

### String Decryption

The `decryptString(E)` method decrypts a full encrypted string by processing it in blocks:

```mermaid
flowchart TD

Start["decryptString(E)"]
Convert["Convert string to numpy array:Me = np.fromstring(E, dtype=int, sep=' ')"]
ValidateMod["len(Me) mod N== 0?"]
Error["Exit: Input string notinteger multiple of N"]
InitArray["Initialize empty array:Marr = np.array([], dtype=int)"]
LoopStart["For each block Din range(len(Me)//N)"]
ExtractBlock["Extract block:Me[D*N:(D+1)*N]"]
DecryptBlock["m = decrypt(block)"]
Pad["Pad m to length N:padArr(m, N)"]
Append["Concatenate to Marr"]
BitToStr["Convert to string:self.M = bit2str(Marr)"]
End["Complete"]

    Start --> Convert
    Convert --> ValidateMod
    ValidateMod -->|No| Error
    ValidateMod -->|Yes| InitArray
    InitArray -->|Yes| LoopStart
    LoopStart -->|Complete| ExtractBlock
    ExtractBlock --> DecryptBlock
    DecryptBlock --> Pad
    Pad --> Append
    Append --> LoopStart
    LoopStart -->|Complete| BitToStr
    BitToStr -->|Complete| End
```

The process:

1. Converts the input string to a numpy integer array (space-separated coefficients)
2. Validates that the array length is a multiple of `N` (ensures complete blocks)
3. Iterates through each `N`-coefficient block
4. Decrypts each block using `decrypt()`
5. Pads decrypted blocks to length `N` using `padArr()`
6. Concatenates all decrypted blocks
7. Converts the final binary array to a string using `bit2str()`

**Sources:** [algorithms/ntru/NTRUdecrypt.py L243-L277](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L243-L277)

 [algorithms/ntru/NTRUutil.py L180-L211](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L180-L211)

---

## Polynomial Ring Operations

The NTRU system operates in the quotient ring `Z[X]/(X^N - 1)`, represented by the ideal polynomial `I`:

```
I = X^N - 1  # Represented as array: [-1, 0, 0, ..., 0, 1] of length N+1
```

This ideal is stored as a class member:

```
self.I = np.zeros((self.N+1,), dtype=int)
self.I[self.N] = -1  # Coefficient of X^N
self.I[0] = 1        # Constant term
```

All polynomial multiplications in NTRU are reduced modulo this ideal, which causes `X^N` to wrap around to `1`, creating a cyclic structure.

### Polynomial Inversion in Galois Fields

The `poly_inv()` function from `NTRUutil` computes polynomial inverses in `Z/poly_mod[X]/poly_I`:

```mermaid
flowchart TD

Start["poly_inv(poly_in, poly_I, poly_mod)"]
CheckMod["poly_modis prime?"]
DirectInv["Use sympy.invert() inGF(poly_mod, symmetric=False)"]
Verify["Verify: (inv * poly_in) mod poly_Itrunc poly_mod == 1"]
CheckPow2["poly_mod ispower of 2?"]
ReturnEmpty["Return empty array:cannot invert"]
Hensel["Hensel Lifting Algorithm"]
HenselBase["inv = invert in GF(2)"]
HenselLoop["For a in range(1, log2(poly_mod)):"]
HenselStep["inv = (2inv - poly_ininv^2)mod poly_I, trunc poly_mod"]
VerifyOK["Valid?"]
ErrorInv["Exit: Error in polynomial inverse"]
Pad["Pad with leading zeros tolength Npoly_I - 1"]
ReturnInv["Return inverse as ndarray"]

    Start -->|No| CheckMod
    CheckMod -->|No| DirectInv
    DirectInv -->|Complete| Verify
    CheckMod -->|No| CheckPow2
    CheckPow2 -->|No| ReturnEmpty
    CheckPow2 -->|Yes| Hensel
    Hensel -->|Yes| HenselBase
    HenselBase -->|Yes| HenselLoop
    HenselLoop -->|Complete| HenselStep
    HenselStep -->|Complete| HenselLoop
    HenselLoop -->|Complete| Verify
    Verify -->|Complete| VerifyOK
    VerifyOK -->|No| ErrorInv
    VerifyOK -->|Yes| Pad
    Pad -->|Yes| ReturnInv
```

For prime moduli (like `p=3`), the function uses sympy's direct Galois field inversion. For power-of-2 moduli (like `q=256`), it uses Hensel lifting starting from the inverse in GF(2) and iteratively refining it.

**Sources:** [algorithms/ntru/NTRUutil.py L33-L83](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L33-L83)

 [algorithms/ntru/NTRUdecrypt.py L45-L48](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L45-L48)

---

## Random Polynomial Generation

The `genRand10()` function generates polynomials with a specified number of `+1` and `-1` coefficients:

```mermaid
flowchart TD

Start["genRand10(L, P, M)"]
Validate["P + M > L?"]
Error["Exit: Asking for P+M>L"]
Init["Create zero arrayof length L"]
FillP["Fill first P positionswith +1"]
FillM["Fill next M positionswith -1"]
Shuffle["np.random.shuffle(R)"]
Return["Return randomized array"]

    Start -->|Yes| Validate
    Validate -->|Yes| Error
    Validate -->|No| Init
    Init --> FillP
    FillP --> FillM
    FillM --> Shuffle
    Shuffle --> Return
```

This function is critical for generating the private polynomials `f`, `g`, and the encryption blinding polynomial `r`:

* `f` is generated with `df` ones and `df-1` negative ones
* `g` is generated with `dg` ones and `dg` negative ones
* Remaining coefficients are zero
* The array is shuffled to randomize coefficient positions

**Sources:** [algorithms/ntru/NTRUutil.py L96-L136](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L96-L136)

---

## Data Type Conversions

The NTRU implementation includes utility functions for converting between strings, binary arrays, and polynomial representations:

| Function | Input | Output | Purpose |
| --- | --- | --- | --- |
| `str2bit(st)` | String | Binary ndarray | Convert string to binary for encryption |
| `bit2str(bi)` | Binary ndarray | String | Convert decrypted binary to string |
| `arr2str(ar)` | ndarray | String | Format array as space-separated string |
| `padArr(A_in, A_out_size)` | ndarray | Padded ndarray | Add leading zeros to array |

These conversions enable NTRU to encrypt arbitrary text data by converting strings to binary polynomial coefficients and back.

**Sources:** [algorithms/ntru/NTRUutil.py L139-L212](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L139-L212)

---

## Usage Example Flow

[ERROR_PROCESSING_ELEMENT: PRE]

**Sources:** [algorithms/ntru/NTRUdecrypt.py L7-L277](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L7-L277)