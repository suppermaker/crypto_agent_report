# Float Encryption Strategy

> **Relevant source files**
> * [algorithms/lightphe/__init__.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py)
> * [algorithms/lightphe/commons/phe_utils.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py)
> * [algorithms/lightphe/models/Tensor.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py)

## Purpose and Scope

This document explains the technical implementation of floating-point number encryption in LightPHE. Homomorphic encryption schemes operate on integers, so floating-point values require special encoding to preserve precision while enabling encrypted operations. This page covers the normalization, fractionization, precision control, and sign handling mechanisms used throughout the codebase.

For information about tensor operations that use these encoded floats, see [Tensor Operations](/pfsongzw/1213/5-tensor-operations). For details on specific cryptosystems that process these encoded values, see [Cryptosystems](/pfsongzw/1213/4-cryptosystems).

---

## The Challenge

Homomorphic encryption schemes fundamentally operate on integers within a modular arithmetic system. When encrypting floating-point numbers like `3.14159`, the system must:

1. Convert the float to an integer representation
2. Preserve sufficient precision for meaningful operations
3. Handle both positive and negative values
4. Support homomorphic operations (addition, multiplication)
5. Allow accurate decryption back to the original float value

The challenge is compounded when performing operations on encrypted floats, as the system must maintain precision throughout multiple homomorphic operations without access to the plaintext values.

**Sources**: [algorithms/lightphe/__init__.py L160-L194](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L160-L194)

 [algorithms/lightphe/commons/phe_utils.py L13-L37](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L13-L37)

---

## The Fraction Encoding Scheme

LightPHE uses a **fraction-based encoding** where each float is represented as a signed rational number with encrypted components:

```mermaid
flowchart TD

subgraph Fraction_Encoding ["Fraction Encoding"]
end

FLOAT["Float Valuee.g., -3.14159"]
SIGN["sign±1"]
ABS_DIV["abs_dividendEncrypted(|numerator|)"]
DIVISOR["divisorEncrypted(10^precision)"]
RESULT["Encrypted Float= sign × abs_dividend / divisor"]

    FLOAT --> SIGN
    FLOAT --> DIV
    FLOAT --> DIVISOR
    SIGN --> RESULT
    DIVISOR --> RESULT
```

### Fraction Class Structure

The `Fraction` class [algorithms/lightphe/models/Tensor.py L20-L49](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L20-L49)

 stores four components:

| Component | Type | Description |
| --- | --- | --- |
| `dividend` | Encrypted int | The signed numerator (may be negative in modular space) |
| `abs_dividend` | Encrypted int | The absolute value of the numerator (always represents positive magnitude) |
| `divisor` | Encrypted int | The denominator (typically `10^precision`) |
| `sign` | Plain int | The sign indicator: `1` for positive, `-1` for negative |

This dual representation (both `dividend` and `abs_dividend`) is necessary because:

* `abs_dividend` enables homomorphic operations that require knowing the magnitude
* `dividend` preserves the signed value for operations where sign matters
* `sign` remains in plaintext for efficient sign handling during operations

**Sources**: [algorithms/lightphe/models/Tensor.py L20-L49](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L20-L49)

 [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L467)

---

## Normalization Process

Before encryption, values are normalized to fit within the cryptosystem's plaintext modulo. The `normalize_input` function [algorithms/lightphe/commons/phe_utils.py L13-L37](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L13-L37)

 handles different input types:

```mermaid
flowchart TD

INPUT["normalize_input(value, modulo)"]
CHECK_INT["value is int?"]
CHECK_FLOAT["value is float?"]
CHECK_SIGN["value >= 0?"]
INT_RESULT["result = value % modulo"]
FRAC_CALL["dividend, divisor = fractionize(value, modulo)"]
MOD_INV["result = (dividend × divisor⁻¹) mod modulo"]
ERROR["ValueError: negative float not implemented"]
RETURN["return result"]
```

### Integer Normalization

For integer inputs:

```
normalized = value % modulo
```

This ensures the value fits within the cryptosystem's plaintext space [algorithms/lightphe/commons/phe_utils.py L25-L26](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L25-L26)

### Float Normalization (Positive Values)

For positive floats [algorithms/lightphe/commons/phe_utils.py L27-L30](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L27-L30)

:

1. Call `fractionize(value, modulo)` to get `(dividend, divisor)`
2. Compute modular multiplicative inverse: `divisor^-1 mod modulo`
3. Return: `(dividend × divisor^-1) mod modulo`

### Unsupported Case

Negative float normalization is not yet implemented in the `normalize_input` function [algorithms/lightphe/commons/phe_utils.py L31-L33](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L31-L33)

 However, negative floats are handled separately in the tensor encryption flow through explicit sign tracking.

**Sources**: [algorithms/lightphe/commons/phe_utils.py L13-L37](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L13-L37)

 [algorithms/lightphe/__init__.py L179-L181](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L179-L181)

---

## Fractionization Algorithm

The `fractionize` function [algorithms/lightphe/commons/phe_utils.py L40-L72](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L40-L72)

 converts a float to an integer-divisor pair:

```mermaid
flowchart TD

START["fractionize(value, modulo, precision)"]
SET_PREC["Set Decimal precision to 50 digits"]
CHECK_PREC["precisionprovided?"]
COUNT_DEC["decimal_places = count digits after '.'scaling_factor = 10^decimal_places"]
SET_SCALE["scaling_factor = 10^precision"]
LOOP_START["while True:"]
COMPUTE["integer_value =int(Decimal(value) × Decimal(scaling_factor)) % modulo"]
CHECK_PREC2["precisionis None?"]
BREAK1["break"]
CHECK_LARGE["scaling_factor >10^precision?"]
DISCARD["Discard excess:integer_value /= excess_factorbreak"]
CHECK_SMALL["scaling_factor <10^(precision-1)?"]
SCALE_UP["value ×= 10scaling_factor ×= 10continue loop"]
BREAK2["break"]
RETURN["return (integer_value, scaling_factor)"]

    BREAK1 --> RETURN
    BREAK2 --> RETURN
    DISCARD --> RETURN
```

### Algorithm Steps

1. **Set High Precision**: Use Python's `Decimal` with 50-digit precision [algorithms/lightphe/commons/phe_utils.py

43](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L43-L43)
2. **Determine Scaling Factor** [algorithms/lightphe/commons/phe_utils.py L45-L49](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L45-L49)

:

* If `precision` is `None`: count actual decimal places, use `10^decimal_places`
* If `precision` is provided: use `10^precision`
3. **Scale and Normalize** [algorithms/lightphe/commons/phe_utils.py L51-L68](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L51-L68)

:

* Multiply: `integer_value = int(Decimal(value) × Decimal(scaling_factor)) % modulo`
* Adjust scaling factor if needed to match target precision
4. **Precision Adjustment Loop**:

* If `scaling_factor > 10^precision`: discard excess precision [algorithms/lightphe/commons/phe_utils.py L57-L62](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L57-L62)
* If `scaling_factor < 10^(precision-1)`: multiply both value and scaling factor by 10 [algorithms/lightphe/commons/phe_utils.py L63-L66](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L63-L66)

### Example

For `value = 3.14159`, `precision = 5`:

* `scaling_factor = 10^5 = 100000`
* `integer_value = int(3.14159 × 100000) = 314159`
* Returns: `(314159, 100000)`

**Sources**: [algorithms/lightphe/commons/phe_utils.py L40-L72](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L40-L72)

---

## Precision Control

The `precision` parameter controls the number of decimal digits preserved during encryption. It affects:

1. **Encoding**: The divisor is set to `10^precision` [algorithms/lightphe/__init__.py

230](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L230-L230)
2. **Scaling**: Float values are multiplied by `10^precision` before encryption [algorithms/lightphe/__init__.py

412](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L412-L412)
3. **Decryption**: The encrypted dividend is divided by `10^precision` [algorithms/lightphe/__init__.py

296](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L296-L296)

### Precision Trade-offs

| Precision | Divisor | Example (π ≈ 3.14159...) | Trade-off |
| --- | --- | --- | --- |
| 2 | 100 | 314 / 100 = 3.14 | Fast, less accurate |
| 5 | 100000 | 314159 / 100000 = 3.14159 | Balanced (default) |
| 10 | 10^10 | 31415926536 / 10^10 | Slow, more accurate |

Higher precision:

* **Advantages**: More accurate representation, better for scientific computing
* **Disadvantages**: Larger encrypted values, slower operations, higher memory usage

The default precision is 5 [algorithms/lightphe/__init__.py

53](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L53-L53)

 suitable for most machine learning and data analysis applications.

**Sources**: [algorithms/lightphe/__init__.py

53](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L53-L53)

 [algorithms/lightphe/__init__.py

230](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L230-L230)

 [algorithms/lightphe/commons/phe_utils.py L40-L72](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L40-L72)

---

## Sign Handling

LightPHE separates the sign from the magnitude to handle negative numbers correctly in modular arithmetic:

```mermaid
flowchart TD

INPUT["Input Float Value"]
CHECK_ZERO["value == 0?"]
CHECK_INT["isinstance(int)?"]
CHECK_FLOAT["isinstance(float)?"]
ZERO_CASE["Use pre-encrypted zerosign = 1"]
INT_POS["value > 0?"]
INT_DIVIDEND["dividend = value × 10^precision"]
INT_ABS_DIV["abs_dividend = dividend"]
INT_SIGN["sign = 1"]
INT_NEG_DIV["dividend = value × 10^precision"]
INT_ABS_CALC["abs_dividend = |value| × 10^precision"]
INT_NEG_SIGN["sign = -1"]
FLOAT_POS["value > 0?"]
FLOAT_FRAC["fractionize(value)"]
FLOAT_ABS["abs_dividend = dividend"]
FLOAT_SIGN["sign = 1"]
FLOAT_NEG_FRAC["fractionize(|value|)"]
FLOAT_NEG_ABS["abs_dividend from |value|"]
FLOAT_NEG_SIGN["sign = -1"]
ENCRYPT["Encrypt dividend, abs_dividend"]
FRACTION["Create Fraction:(dividend, abs_dividend, divisor, sign)"]

    ENCRYPT --> FRACTION
```

### Sign Separation Strategy

1. **Plaintext Sign**: The sign (`+1` or `-1`) is stored as plaintext [algorithms/lightphe/__init__.py

426](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L426-L426)
2. **Absolute Magnitude**: `abs_dividend` always encrypts the absolute value [algorithms/lightphe/__init__.py L414-L420](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L414-L420)
3. **Signed Value**: `dividend` encrypts the value in modular space (may wrap for negatives) [algorithms/lightphe/__init__.py L411-L413](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L411-L413)

### Why Both dividend and abs_dividend?

The dual representation serves different purposes:

* **abs_dividend**: Used for magnitude-based operations where sign doesn't matter (e.g., magnitude comparisons)
* **dividend**: Used for operations that need to preserve modular arithmetic properties
* **sign**: Used for:
* Multiplication: `sign_result = sign_a × sign_b` [algorithms/lightphe/models/Tensor.py

204](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L204-L204)
* Addition: Signs are checked to determine result handling [algorithms/lightphe/models/Tensor.py L326-L347](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L326-L347)
* Decryption: Applied after decrypting magnitude [algorithms/lightphe/__init__.py

296](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L296-L296)

### Sign Multiplication Logic

```mermaid
flowchart TD

A["Fraction Asign = +1"]
B["Fraction Bsign = -1"]
MULT["Multiply:result.sign = (+1) × (-1) = -1"]
RESULT["Result Fractionsign = -1"]

    A --> MULT
    B --> MULT
    MULT --> RESULT
```

**Sources**: [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L467)

 [algorithms/lightphe/models/Tensor.py L200-L209](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L200-L209)

---

## Encryption Flow

The complete encryption flow for a float value:

```mermaid
sequenceDiagram
  participant Client
  participant LightPHE
  participant encrypt_float
  participant phe_utils
  participant Cryptosystem

  Client->LightPHE: encrypt(plaintext=3.14159)
  LightPHE->phe_utils: normalize_input(3.14159, modulo)
  phe_utils-->LightPHE: fractionize(3.14159, modulo)
  LightPHE->Cryptosystem: normalized_value
  Cryptosystem-->LightPHE: encrypt(normalized_value)
  LightPHE-->Client: ciphertext
  LightPHE->encrypt_float: Ciphertext object
  encrypt_float->Cryptosystem: Pre-encrypt divisor = 10^precision
  Cryptosystem-->encrypt_float: Pre-encrypt zero
  encrypt_float->Cryptosystem: encrypt_float(m, divisor_enc, cs, precision, zero_enc)
  Cryptosystem-->encrypt_float: Use pre-encrypted zero
  encrypt_float->phe_utils: dividend = m × 10^precision
  phe_utils-->encrypt_float: Determine sign
  encrypt_float->phe_utils: encrypt(dividend)
  phe_utils-->encrypt_float: encrypted_dividend
  encrypt_float->Cryptosystem: encrypt(abs_dividend)
  Cryptosystem-->encrypt_float: encrypted_abs_dividend
  encrypt_float->Cryptosystem: fractionize(m, modulo, precision)
  Cryptosystem-->encrypt_float: (dividend, _)
  encrypt_float-->LightPHE: fractionize(|m|, modulo, precision)
  LightPHE-->Client: (abs_dividend, _)
```

### Step-by-Step Process

For a tensor of floats [algorithms/lightphe/__init__.py L218-L272](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L218-L272)

:

1. **Pre-computation** [algorithms/lightphe/__init__.py L229-L230](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L229-L230)

:

* Encrypt `0` (used for zero values in tensor)
* Encrypt `10^precision` (shared divisor)
2. **Parallel Encryption** [algorithms/lightphe/__init__.py L232-L249](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L232-L249)

:

* Create worker pool with `min(len(tensor), 2 × cpu_count)` workers
* Apply `encrypt_float` to each element asynchronously
3. **Per-Element Encryption** [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L467)

:

* **Zero case** [algorithms/lightphe/__init__.py L402-L409](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L402-L409)

: Use pre-encrypted zero directly
* **Integer case** [algorithms/lightphe/__init__.py L410-L427](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L410-L427)

:
* Scale by `10^precision`
* Encrypt both signed and absolute values
* **Float case** [algorithms/lightphe/__init__.py L428-L459](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L428-L459)

:
* Call `fractionize` for value and absolute value
* Encrypt both dividends
4. **Assembly** [algorithms/lightphe/__init__.py L268-L272](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L268-L272)

:

* Collect all `Fraction` objects
* Create `EncryptedTensor` with cryptosystem reference

**Sources**: [algorithms/lightphe/__init__.py L218-L272](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L218-L272)

 [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L467)

---

## Decryption Flow

Reversing the encryption process to recover the original float:

```mermaid
flowchart TD

subgraph Per_Fraction ["Per Fraction"]
end

ENCRYPTED["EncryptedTensor(List of Fractions)"]
FRACTION["Fraction:dividend, abs_dividend,divisor, sign"]
DEC_ABS["Decrypt abs_dividend→ abs_dividend_plain"]
DEC_DIV["Decrypt divisor→ divisor_plain"]
COMPUTE["plaintext = sign ×(abs_dividend_plain / divisor_plain)"]
RESULT["Plain Tensor(List of floats)"]

    ENCRYPTED --> FRACTION
    FRACTION --> COMPUTE
    COMPUTE --> RESULT
```

### Decryption Algorithm

The `__decrypt_tensors` method [algorithms/lightphe/__init__.py L274-L299](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L274-L299)

 performs these steps for each `Fraction`:

1. **Extract Components**:

* `sign` (already plaintext) [algorithms/lightphe/__init__.py

289](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L289-L289)
* `c.abs_dividend` (encrypted)
* `c.divisor` (encrypted)
2. **Decrypt** [algorithms/lightphe/__init__.py L290-L294](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L290-L294)

:

* `abs_dividend_plain = cs.decrypt(c.abs_dividend)`
* `divisor_plain = cs.decrypt(c.divisor)`
3. **Reconstruct Float** [algorithms/lightphe/__init__.py

296](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L296-L296)

:

* `m = sign × (abs_dividend_plain / divisor_plain)`
4. **Append to Result** [algorithms/lightphe/__init__.py

298](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L298-L298)

### Example

Given an encrypted representation of `-3.14159` with `precision=5`:

* `sign = -1`
* `abs_dividend_plain = decrypt(encrypted_dividend) = 314159`
* `divisor_plain = decrypt(encrypted_divisor) = 100000`
* Result: `-1 × (314159 / 100000) = -3.14159`

**Sources**: [algorithms/lightphe/__init__.py L274-L299](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L274-L299)

---

## Special Cases

### Zero Values

Zero is extremely common in sparse data (e.g., neural network embeddings). Optimization [algorithms/lightphe/__init__.py L402-L409](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L402-L409)

:

1. Pre-encrypt `0` once [algorithms/lightphe/__init__.py

229](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L229-L229)
2. Reuse for all zero values in the tensor
3. Create `Fraction` with all components as encrypted zero and `sign=1`

This significantly speeds up encryption of sparse tensors.

### Integer Values

For integer inputs [algorithms/lightphe/__init__.py L410-L427](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L410-L427)

:

1. No fractionization needed
2. Multiply directly by `10^precision`
3. Apply modulo: `(value % plaintext_modulo) × 10^precision`
4. Handle sign by encrypting both `value × 10^precision` and `|value| × 10^precision`

### Large Values

When a value exceeds the plaintext modulo [algorithms/lightphe/__init__.py L432-L443](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L432-L443)

:

```
value_normalized = value % plaintext_modulo if value > plaintext_modulo else value
dividend, _ = phe_utils.fractionize(value_normalized, modulo, precision)
```

The modulo operation ensures the value fits within the cryptosystem's range before fractionization.

### Element-wise Multiplication with Plain Tensors

When multiplying an encrypted tensor by a plaintext tensor [algorithms/lightphe/models/Tensor.py L228-L237](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L228-L237)

:

1. For each plaintext value `beta`, call `fractionize(beta, modulo, precision)`
2. Obtain `(c_abs_dividend, c_divisor)` for the plaintext
3. Perform homomorphic scalar multiplication on encrypted values
4. Update divisor: `new_divisor = encrypted_divisor × c_divisor`

This allows mixed-mode operations where one operand is encrypted and the other is plaintext.

**Sources**: [algorithms/lightphe/__init__.py L402-L459](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L402-L459)

 [algorithms/lightphe/models/Tensor.py L228-L259](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L228-L259)

---

## Limitations and Future Work

### Current Limitations

1. **Negative Float Normalization**: The `normalize_input` function does not support negative floats as single ciphertext values [algorithms/lightphe/commons/phe_utils.py L31-L33](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L31-L33)

 Negative floats are only supported in tensor encryption through explicit sign tracking.
2. **Sign Ambiguity in Addition**: When adding two encrypted fractions with different signs, the result's sign cannot be determined without decryption [algorithms/lightphe/models/Tensor.py L336-L340](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L336-L340)

:

```
if alpha_tensor.sign != beta_tensor.sign:
    logger.warn("Result's sign cannot be determined in PHE. Result will be shown as positive.")
```
3. **Precision Loss**: Multiple operations can accumulate rounding errors, especially when divisors are multiplied [algorithms/lightphe/models/Tensor.py L196-L198](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L196-L198)

### Design Considerations

The float encryption strategy balances several concerns:

| Aspect | Design Choice | Rationale |
| --- | --- | --- |
| Encoding | Fraction-based (dividend/divisor) | Preserves precision, enables homomorphic division approximation |
| Sign Storage | Plaintext sign + encrypted magnitude | Efficient sign handling, clear sign multiplication rules |
| Dual Dividend | Both `dividend` and `abs_dividend` | Supports different operation types without re-encryption |
| Precision | Configurable, default 5 | Balances accuracy vs. performance |
| Pre-computation | Encrypt `0` and `10^precision` once | Amortizes cost for tensor operations |

**Sources**: [algorithms/lightphe/commons/phe_utils.py L31-L33](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L31-L33)

 [algorithms/lightphe/models/Tensor.py L336-L347](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L336-L347)

---

## Summary Table

| Operation | Function/Method | Key Steps |
| --- | --- | --- |
| **Normalize Integer** | `normalize_input()` | `value % modulo` |
| **Normalize Float** | `normalize_input()` | Fractionize, then `(dividend × divisor^-1) % modulo` |
| **Fractionize** | `fractionize()` | Scale by `10^precision`, handle precision adjustments |
| **Encrypt Float** | `encrypt_float()` | Fractionize, separate sign, encrypt dividend and abs_dividend |
| **Decrypt Float** | `__decrypt_tensors()` | Decrypt abs_dividend and divisor, apply sign: `sign × abs_dividend / divisor` |
| **Pre-compute** | `__encrypt_tensors()` | Encrypt `0` and `10^precision` for reuse |

**Sources**: [algorithms/lightphe/commons/phe_utils.py L13-L72](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L13-L72)

 [algorithms/lightphe/__init__.py L218-L299](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L218-L299)

 [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L467)