# zk-SNARK 编程基础

zk-SNARK（零知识简洁非交互式知识证明）是一种允许证明者在不透露任何额外信息的情况下向验证者证明其知道某个秘密的密码学技术。PySNARK 是一个 Python 库，它允许开发者直接在 Python 中编写 zk-SNARK 程序，而无需手动构建底层约束系统。它支持多种后端（如 libsnark、snarkjs、qaptools 和 zkinterface），并提供了一种简单的方式来生成和验证 zk-SNARK 证明。

通过使用 `@snark` 装饰器，PySNARK 可以将 Python 函数转换为 zk-SNARK 约束系统，并自动生成证明和验证密钥。PySNARK 的设计目标是简化 zk-SNARK 的使用流程，使开发者能够专注于业务逻辑的实现，而不必关心底层密码学的复杂性。

## 核心概念

### `@snark` 装饰器

`@snark` 是 PySNARK 提供的核心装饰器，用于将 Python 函数转换为 zk-SNARK 约束系统。该装饰器会记录函数执行过程中产生的所有操作，并将其转换为 Rank-1 约束系统（R1CS）。

```python
from pysnark.runtime import snark

@snark
def cube(x):
    return x * x * x
```

在上面的例子中，`cube` 函数被装饰为 zk-SNARK 程序。当函数被调用时，PySNARK 会生成相应的约束系统、证明和验证密钥，并将结果写入文件。

Sources: [examples/cube.py](), [pysnark/runtime.py]()

### 后端支持

PySNARK 支持多种后端来执行 zk-SNARK 计算，包括：

- `libsnark`: 使用 libsnark 库生成 Pinocchio 或 Groth16 证明
- `qaptools`: 使用 QAPTools 工具链
- `snarkjs`: 作为 circom 的替代方案
- `zkinterface`: 支持 bulletproofs 和 bellman

后端可以通过环境变量 `PYSNARK_BACKEND` 设置。例如，使用 `libsnarkgg` 后端生成 Groth16 证明：

```bash
PYSNARK_BACKEND=libsnarkgg python3 cube.py 33
```

Sources: [pysnark/runtime.py](), [pysnark/libsnark/backend.py](), [pysnark/snarkjsbackend.py]()

### 证明生成与验证

PySNARK 支持自动生成 zk-SNARK 证明，并提供验证机制。在 libsnark 后端中，证明生成过程涉及以下几个步骤：

1. **密钥生成**：如果尚未存在密钥，则生成评估密钥（`pysnark_ek`）和验证密钥（`pysnark_vk`）。
2. **约束系统构建**：根据函数执行路径构建 Rank-1 约束系统。
3. **证明生成**：使用评估密钥生成证明（`pysnark_log`）。
4. **验证**：使用验证密钥验证证明的正确性。

流程图如下：

```mermaid
graph TD
    A[函数调用] --> B{密钥存在?}
    B -->|是| C[使用现有密钥]
    B -->|否| D[生成新密钥]
    C --> E[构建约束系统]
    D --> E
    E --> F[生成证明]
    F --> G[验证证明]
```

Sources: [pysnark/libsnark/backend.py](), [examples/cube.py]()

### 输入输出管理

PySNARK 使用 `PrivVal` 和 `PubVal` 类型来区分私有和公共输入。`PrivVal` 表示只有证明者知道的值，而 `PubVal` 表示公开值。

```python
from pysnark.runtime import PrivVal, PubVal

x = PrivVal(3)  # 私有输入
y = PubVal(4)  # 公共输入
```

在 zk-SNARK 中，只有 `PubVal` 值会被写入验证密钥和证明中，而 `PrivVal` 值仅用于计算，不会暴露给验证者。

Sources: [pysnark/runtime.py]()

### 分支与循环支持

PySNARK 支持条件分支（`if`）、循环（`while` 和 `for`）等控制结构，通过 `if_then_else`、`guarded`、`_if`、`_ifelse`、`_elseif`、`_else` 等函数实现。

```python
from pysnark.branching import if_then_else, _if, _ifelse

x = PrivVal(10)

result = if_then_else(x < 8, lambda: x.to_bits(3)[0], lambda: PrivVal(33))
```

在上面的例子中，`if_then_else` 函数用于根据条件选择不同的计算路径。PySNARK 会将这些条件分支转换为 R1CS 约束。

Sources: [examples/test.py](), [pysnark/branching.py]()

### 与 snarkjs 集成

PySNARK 可以与 snarkjs 集成，作为 circom 的替代方案。它会生成 `circuit.r1cs` 和 `witness.wtns` 文件，分别表示约束系统和见证值。

```bash
PYSNARK_BACKEND=snarkjs python3 cube.py 33
```

生成的文件可以用于 snarkjs 的后续流程，如可信设置、证明生成和验证：

```bash
snarkjs powersoftau new bn128 12 pot.ptau -v
snarkjs powersoftau prepare phase2 pot.ptau pott.ptau -v
snarkjs zkey new circuit.r1cs pott.ptau circuit.zkey
snarkjs zkey export verificationkey circuit.zkey verification_key.json
snarkjs groth16 prove circuit.zkey witness.wtns proof.json public.json
snarkjs groth16 verify verification_key.json public.json proof.json
```

Sources: [pysnark/snarkjsbackend.py](), [examples/cube.py]()

## 总结

PySNARK 是一个强大的工具，允许开发者在 Python 中直接编写 zk-SNARK 程序。它通过 `@snark` 装饰器将函数转换为 R1CS，并支持多种后端（如 libsnark、snarkjs、qaptools 和 zkinterface）来生成和验证证明。PySNARK 还支持条件分支和循环结构，使得编写复杂的 zk-SNARK 程序变得更加直观和便捷。通过与 snarkjs 的集成，PySNARK 可以无缝对接现有的 zk-SNARK 工具链，进一步扩展其应用场景。

---

<a id='page-6'></a>

## 支持的后端系统

### Related Pages

Related topics: [zk-SNARK 编程基础](#page-5)

<details>
<summary>Relevant source files</summary>

- [pysnark/libsnark/backend.py](https://github.com/meilof/pysnark/blob/main/pysnark/libsnark/backend.py)
- [pysnark/snarkjsbackend.py](https://github.com/meilof/pysnark/blob/main/pysnark/snarkjsbackend.py)
- [pysnark/qaptools/backend.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/backend.py)
- [pysnark/zkinterface/backend.py](https://github.com/meilof/pysnark/blob/main/pysnark/zkinterface/backend.py)
- [pysnark/runtime.py](https://github.com/meilof/pysnark/blob/main/pysnark/runtime.py)
</details>