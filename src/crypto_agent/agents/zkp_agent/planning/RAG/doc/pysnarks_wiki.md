# Wiki Documentation for https://github.com/meilof/pysnark

Generated on: 2025-09-16 20:19:08

## Table of Contents

- [项目简介](#page-1)
- [许可证与使用条款](#page-2)
- [系统架构设计](#page-3)
- [模块与组件关系](#page-4)
- [zk-SNARK 编程基础](#page-5)
- [支持的后端系统](#page-6)
- [数据流与约束系统](#page-7)
- [证明生成与验证流程](#page-8)
- [部署与运行环境配置](#page-9)
- [示例与测试用例](#page-10)

<a id='page-1'></a>

## 项目简介

### Related Pages

Related topics: [许可证与使用条款](#page-2)

<details>
<summary>Relevant source files</summary>

- [README.md](https://github.com/meilof/pysnark/blob/main/README.md)
- [pysnark/qaptools/options.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/options.py)
- [pysnark/qaptools/runqapgenf.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/runqapgenf.py)
- [pysnark/qaptools/schedule.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/schedule.py)
- [pysnark/qaptools/qapsplit.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/qapsplit.py)
- [pysnark/snarkjsbackend.py](https://github.com/meilof/pysnark/blob/main/pysnark/snarkjsbackend.py)
</details>

# 项目简介

PySNARK 是一个用于编程 zk-SNARKs（零知识证明系统）的 Python 库，允许开发者在 Python 中直接编写零知识证明程序。它支持多种后端，包括 libsnark、snarkjs、qaptools 和 zkinterface，能够生成证明、验证密钥，并支持自动 Solidity 合约生成和 snarkjs 兼容的电路与证明格式。

PySNARK 的核心功能是跟踪程序执行过程中的约束系统，并在程序结束后生成相应的 zk-SNARK 证明。它允许开发者使用 Python 的自然语法编写程序，同时通过装饰器（如 `@snark`）将普通函数转换为可生成零知识证明的函数。

## 核心特性

### 支持多种后端

PySNARK 支持多个后端，包括：

- **libsnark**：一个广泛使用的 zk-SNARK 库，支持 Pinocchio 和 Groth16 证明系统。
- **snarkjs**：作为 circom 的替代，PySNARK 可以生成 snarkjs 所需的 `circuit.r1cs` 和 `witness.wtns` 文件。
- **qaptools**：用于生成和处理 QAP（Quadratic Arithmetic Programs）的工具集。
- **zkinterface**：支持与 zkinterface 兼容的后端，如 bulletproofs 和 bellman。

### 自动合约与证明生成

PySNARK 支持自动生成 Solidity 智能合约，以及 snarkjs 兼容的 `proof.json`、`verification_key.json` 和 `public.json` 文件。这使得开发者可以轻松地将 PySNARK 集成到区块链应用中。

### 支持的数据结构与运算

PySNARK 支持以下数据结构和运算：

- 整数算术运算（加法、乘法、取模等）
- 线性代数操作（向量、矩阵运算）
- 条件索引数组（支持 if 分支）
- 哈希函数（SHA-256）

### 分支与循环支持

PySNARK 提供了对条件分支和循环的支持，通过 `pysnark.branching` 模块可以实现 if/while/for 语句的零知识证明。

---

## 架构与工作流程

### PySNARK 工作流程图

```mermaid
graph TD
    A[用户编写 Python 程序] --> B[运行时跟踪约束系统]
    B --> C[生成约束系统]
    C --> D[选择后端生成证明]
    D --> E[生成证明与验证密钥]
    E --> F[验证证明]
```

### 运行时约束跟踪

PySNARK 在运行时跟踪程序执行过程中的约束关系。每个参与计算的变量（如 `PrivVal` 或 `PubVal`）都会被记录为线性组合（`LinearCombination`），并在程序结束时生成完整的约束系统。

#### `LinearCombination` 类

该类用于表示线性组合，支持加法、减法、乘法等操作。

```python
class LinearCombination:
    def __init__(self, lc): self.lc = lc
    def __add__(self, other):
        lc = dict()
        for a in self.lc:
            if a in other.lc:
                lc[a] = self.lc[a] + other.lc[a]
            else:
                lc[a] = self.lc[a]
        for b in other.lc:
            if not b in self.lc:
                lc[b] = other.lc[b]
        return LinearCombination(lc)
    
    def __sub__(self, other):
        return self+(-other)
    
    def __mul__(self, other):
        return LinearCombination({key:value*other for (key,value) in self.lc.items()})
```

Sources: [pysnark/snarkjsbackend.py:12-31]()

### 后端模块与配置

PySNARK 的后端模块通过 `pysnark.runtime` 加载，支持多种后端如 `libsnark`、`qaptools`、`snarkjs` 等。

#### `options.py` 配置模块

该模块定义了多个路径与配置选项，如密钥目录、证明目录、可执行文件路径等。

```python
def get_qaptool_exe(tool): return os.path.join(qaptoolsdir, tool+exefix)
def get_block_comm(bname): return os.path.join(datadir, "pysnark_comm_" + bname)
def get_block_file(bname): return os.path.join(datadir, "pysnark_wires_" + bname)
def get_cache_file(sz):    return os.path.join(datadir, "pysnark_coeffcache_" + str(sz))
def get_contract_dir():    return os.path.join(datadir, "contracts")
def get_conttest_dir():    return os.path.join(datadir, "test")
def get_ek_file(fn):       return os.path.join(datadir, "pysnark_ek_" + fn)
def get_eqs_file():        return os.path.join(datadir, "pysnark_eqs")
def get_io_file():         return os.path.join(pdatadir, "pysnark_values")
def get_mkey_file():       return os.path.join(datadir, "pysnark_masterek")
def get_mpkey_file():      return os.path.join(datadir, "pysnark_masterpk")
def get_proof_file():      return os.path.join(pdatadir, "pysnark_proof")
def get_schedule_file():   return os.path.join(datadir, "pysnark_schedule")
def get_vk_file(fn):       return os.path.join(datadir, "pysnark_vk_" + fn)
def get_wire_file():       return os.path.join(pdatadir, "pysnark_wires")
```

Sources: [pysnark/qaptools/options.py:43-64]()

### 证明生成与验证

PySNARK 支持通过 `libsnark` 或 `snarkjs` 生成和验证证明。`process_snark` 函数用于处理密钥生成、证明生成和验证流程。

```python
def process_snark(operation,namevals):
    keygen_only_flag=False
    prove_only_flag=False
    verify_only_flag=False

    if operation=="keygen": 
        keygen_only_flag=True
        if keygen_pk_file in namevals: keygen_pk_file=namevals[keygen_pk_file]
        if keygen_vk_file in namevals: keygen_pk_file=namevals[keygen_vk_file]
    elif operation=="prove": 
        prove_only_flag=True
        if prover_pk_file in namevals: prover_pk_file=namevals[prover_pk_file]
        if prover_proof_file in namevals: prover_proof_file=namevals[prover_proof_file]
        if prover_pubvals_file in namevals: prover_pubvals_file=namevals[prover_pubvals_file]
    elif operation=="verify":
        verify_only_flag=True
        if verifier_vk_file in namevals: verifier_vk_file=namevals[verifier_vk_file]
        if verifier_proof_file in namevals: verifier_proof_file=namevals[verifier_proof_file]
        if verifier_pubvals_file in namevals: verifier_pubvals_file=namevals[verifier_pubvals_file]
    else: 
        print("Unrecognised operation",operation)
        return

    if keygen_only_flag: 
       retval = (pk,vk)= keygen_only(keygen_pk_file,keygen_vk_file)   #(pk,vk)
    elif prove_only_flag: 
       retval = prove_only(prover_pk_file,prover_proof_file,prover_pubvals_file) #(proof,pubvals)
    elif verify_only_flag: 
        retval=verify_only(verifier_vk_file,verifier_pubvals_file,verifier_proof_file)
        print("Verified ?",retval)

    return retval
```

Sources: [pysnark/libsnark/backend.py:53-88]()

---

## 使用示例

### 示例：计算立方体

```python
import sys
from pysnark.runtime import snark

@snark
def cube(x):
    return x*x*x

print("The cube of", sys.argv[1], "is", cube(int(sys.argv[1])))
```

该程序将计算输入值的立方，并生成相应的 zk-SNARK 证明。

Sources: [README.md:23-34]()

---

## 安装与依赖

### 安装方式

```bash
pip3 install git+https://github.com/meilof/pysnark
```

### 后端安装

- **libsnark**: `pip3 install python-libsnark`
- **qaptools**: 下载并安装 [qaptools](https://github.com/Charterhouse/qaptools)
- **snarkjs**: `npm install snarkjs`

Sources: [README.md:53-62]()

---

## 总结

PySNARK 提供了一个在 Python 中直接编写 zk-SNARK 程序的框架，支持多种后端并自动生成证明和验证密钥。其运行时系统能够自动跟踪约束关系，并通过装饰器简化了 zk-SNARK 程序的编写。通过集成多种后端和自动合约生成功能，PySNARK 为开发者提供了一个强大的工具链用于构建零知识证明应用。

---

<a id='page-2'></a>

## 许可证与使用条款

### Related Pages

Related topics: [项目简介](#page-1)

<details>
<summary>相关源文件</summary>
- [pysnark/qaptools/qapsplit.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/qapsplit.py)
- [pysnark/qaptools/runqapgenf.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/runqapgenf.py)
- [pysnark/qaptools/schedule.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/schedule.py)
- [pysnark/snarkjsbackend.py](https://github.com/meilof/pysnark/blob/main/pysnark/snarkjsbackend.py)
- [pysnark/qaptools/options.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/options.py)
- [pysnark/qaptools/contract.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/contract.py)
- [pysnark/qaptools/testqap.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/testqap.py)
- [pysnark/libsnark/tosnarkjsgg.py](https://github.com/meilof/pysnark/blob/main/pysnark/libsnark/tosnarkjsgg.py)
- [README.md](https://github.com/meilof/pysnark/blob/main/README.md)
- [LICENSE.md](https://github.com/meilof/pysnark/blob/main/LICENSE.md)
</details>

# 许可证与使用条款

## 项目许可证

PySNARK 是一个基于 zk-SNARKs 的零知识证明系统实现，其代码库中包含了多个模块和工具。该项目的许可证主要为非商业用途设计，适用于研究和实验用途。根据文件 `LICENSE.md` 中的内容，该项目的版权许可条款如下：

- **版权归属**：该项目由 Koninklijke Philips N.V. 和 Meilof Veeningen 拥有版权。
- **非商业用途**：允许在非商业、实验和研究目的下使用、复制和分发源代码和二进制形式。
- **版权声明**：所有源代码分发必须保留原始版权通知、条件和免责声明。
- **专利授权**：该许可证不授予任何专利或其他权利。
- **免责声明**：软件按“原样”提供，不承担任何明示或暗示的担保责任，包括但不限于适销性、特定用途适用性和非侵权担保。

如果希望将 PySNARK 用于商业用途，必须联系 `info.licensing@philips.com` 以获得商业许可。

Sources: [LICENSE.md]()

## 使用条款

PySNARK 的使用主要围绕 zk-SNARKs 的构建、证明和验证。根据 `README.md` 文件，PySNARK 支持多种后端，包括 `libsnark`、`qaptools` 和 `snarkjs`。以下是使用条款的详细说明：

### 安装与依赖

- **安装方式**：PySNARK 可以通过 pip 安装：
  ```bash
  pip3 install git+https://github.com/meilof/pysnark
  ```

- **后端依赖**：
  - `libsnark`：需要安装 `python-libsnark`。
  - `qaptools`：需下载并安装 [qaptools](https://github.com/Charterhouse/qaptools)，并设置 `QAPTOOLS_BIN` 环境变量。
  - `snarkjs`：需通过 npm 安装：
    ```bash
    npm install snarkjs
    ```

Sources: [README.md]()

### 使用示例

#### 使用 `libsnark` 后端

运行示例程序 `cube.py` 来计算输入值的立方：
```bash
cd examples
python cube.py 3
```

如果 `libsnark` 后端可用，它将默认导入并使用。运行过程中会生成以下文件：
- `pysnark_ek`：用于生成证明的密钥材料。
- `pysnark_vk`：用于验证证明的密钥材料。
- `pysnark_log`：包含输入/输出和证明的日志文件。

Sources: [README.md]()

#### 使用 `libsnarkgg` 后端与 `snarkjs`

PySNARK 支持 Groth16 证明系统，通过 `libsnarkgg` 后端生成 `snarkjs` 兼容的文件：
```bash
cd examples
rm pysnark_*
PYSNARK_BACKEND=libsnarkgg python3 cube.py 3
```

运行后，使用 `tosnarkjsgg.py` 脚本生成 `public.json`、`proof.json` 和 `verification_key.json` 文件，并通过 `snarkjs` 验证：
```bash
python3 -m pysnark.libsnark.tosnarkjsgg
snarkjs groth16 verify verification_key.json public.json proof.json
```

Sources: [README.md](), [pysnark/libsnark/tosnarkjsgg.py]()

#### 使用 `snarkjs` 后端

PySNARK 可以生成 `circuit.r1cs` 和 `witness.wtns` 文件，供 `snarkjs` 使用：
```bash
PYSNARK_BACKEND=snarkjs python3 cube.py 33
snarkjs powersoftau new bn128
snarkjs groth16 setup circuit.r1cs
snarkjs groth16 prove circuit.vk witness.wtns proof.json public.json
snarkjs groth16 verify circuit.vk public.json proof.json
```

Sources: [README.md]()

#### 使用 `qaptools` 后端

PySNARK 的 `qaptools` 后端支持基于 QAP（Quadratic Arithmetic Programs）的证明系统。运行示例程序时，会生成以下文件：
- `pysnark_mastersk`：主私钥，由可信方保留。
- `pysnark_schedule`：函数调用调度文件。
- `pysnark_masterek`：主评估密钥。
- `pysnark_ek_main`：主函数的评估密钥。
- `pysnark_eqs_main`：主函数的等式文件。
- `pysnark_masterpk`：主公钥。
- `pysnark_vk_main`：主函数的验证密钥。
- `pysnark_proof`：证明文件。
- `pysnark_values`：输入/输出值文件。

Sources: [README.md](), [pysnark/qaptools/options.py]()

## 模块结构与许可证信息

### `pysnark/qaptools/qapsplit.py`

该模块用于处理 QAP（Quadratic Arithmetic Program）的分割与调度。主要功能包括：
- **函数定义**：`qapsplit()` 函数用于解析等式文件并生成调度文件。
- **数据结构**：使用 `eqs` 和 `blocks` 字典来存储等式和块信息。
- **文件操作**：读取等式文件并生成调度文件。

Sources: [pysnark/qaptools/qapsplit.py]()

### `pysnark/qaptools/runqapgenf.py`

该模块用于运行 `qapgenf` 工具，生成评估密钥和验证密钥。主要功能包括：
- **函数定义**：`run(nm, sig, sz=None)` 函数用于生成评估密钥和验证密钥。
- **文件操作**：读取和写入密钥文件。

Sources: [pysnark/qaptools/runqapgenf.py]()

### `pysnark/qaptools/schedule.py`

该模块用于解析调度文件并生成调度信息。主要功能包括：
- **函数定义**：`lines()` 函数用于读取调度文件。
- **数据结构**：使用生成器函数 `lines()` 生成调度信息。

Sources: [pysnark/qaptools/schedule.py]()

### `pysnark/snarkjsbackend.py`

该模块用于与 `snarkjs` 后端交互。主要功能包括：
- **类定义**：`LinearCombination` 类用于表示线性组合。
- **函数定义**：`privval(val)` 和 `pubval(val)` 函数用于生成私有值和公共值。
- **约束生成**：`add_constraint(v, w, y)` 函数用于添加约束。

Sources: [pysnark/snarkjsbackend.py]()

### `pysnark/qaptools/options.py`

该模块定义了与 QAP 工具相关的路径和配置选项。主要功能包括：
- **变量定义**：`datadir`、`pdatadir` 和 `qaptoolsdir` 用于存储数据目录。
- **函数定义**：`get_qaptool_exe(tool)`、`get_block_comm(bname)` 和 `get_block_file(bname)` 等函数用于获取文件路径。

Sources: [pysnark/qaptools/options.py]()

### `pysnark/qaptools/contract.py`

该模块用于生成智能合约文件。主要功能包括：
- **文件操作**：生成 `Pysnark.sol` 智能合约文件。
- **函数定义**：`proofg1(tok)` 和 `proofg2(tok)` 函数用于处理证明数据。

Sources: [pysnark/qaptools/contract.py]()

### `pysnark/qaptools/testqap.py`

该模块用于测试 QAP 文件是否满足所有等式。主要功能包括：
- **文件操作**：读取线文件和等式文件。
- **函数定义**：`main()` 函数用于测试线文件是否满足等式。

Sources: [pysnark/qaptools/testqap.py]()

### `pysnark/libsnark/tosnarkjsgg.py`

该模块用于将 `libsnark` 生成的证明转换为 `snarkjs` 兼容格式。主要功能包括：
- **文件操作**：生成 `verification_key.json`、`public.json` 和 `proof.json` 文件。
- **函数定义**：`process_g1()` 和 `process_g2()` 函数用于处理 G1 和 G2 曲线数据。

Sources: [pysnark/libsnark/tosnarkjsgg.py]()

## 总结

PySNARK 是一个基于 zk-SNARKs 的零知识证明系统实现，提供了多种后端支持，包括 `libsnark`、`qaptools` 和 `snarkjs`。其许可证为非商业用途设计，适用于研究和实验用途。项目的主要模块包括 QAP 分割、密钥生成、调度、合约生成、测试和与 `snarkjs` 的集成。每个模块都定义了相应的功能和数据结构，确保系统的完整性和正确性。

---

<a id='page-3'></a>

## 系统架构设计

### Related Pages

Related topics: [模块与组件关系](#page-4)

<details>
<summary>相关源文件</summary>

- [pysnark/runtime.py](https://github.com/meilof/pysnark/blob/main/pysnark/runtime.py)
- [pysnark/libsnark/backend.py](https://github.com/meilof/pysnark/blob/main/pysnark/libsnark/backend.py)
- [pysnark/qaptools/options.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/options.py)
- [pysnark/snarkjsbackend.py](https://github.com/meilof/pysnark/blob/main/pysnark/snarkjsbackend.py)
- [pysnark/qaptools/backend.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/backend.py)
</details>

# 系统架构设计

PySNARK 是一个用于实现 zk-SNARKs（零知识证明）的 Python 库，它允许开发者在 Python 中直接编写可验证的计算程序。其核心架构围绕着约束系统构建、证明生成与验证、以及与多个后端（如 libsnark、snarkjs、qaptools 等）的兼容性设计。PySNARK 的系统架构可以分为以下几个主要模块：

- **运行时系统（Runtime）**：负责管理约束系统、变量类型（如 PubVal、PrivVal）、以及装饰器（如 `@snark`）的执行。
- **后端系统（Backend）**：提供对多种 zk-SNARK 后端的抽象，支持不同的证明系统（如 Pinocchio、Groth16）和工具链（如 snarkjs、qaptools）。
- **线性组合与约束系统（Constraint System）**：通过 `LinearCombination` 类和 `add_constraint` 函数实现 R1CS（Rank-1 Constraint System）的构建。
- **证明与验证流程（Proving & Verification）**：封装了密钥生成、证明生成和验证的接口，支持不同后端的流程。
- **文件与数据管理（File & Data Handling）**：处理与后端交互所需的文件路径、输入输出格式等。

---

## 运行时系统（Runtime）

PySNARK 的运行时系统主要由 `runtime.py` 实现，其核心功能包括：

- **`@snark` 装饰器**：用于标记需要生成 zk-SNARK 证明的函数。
- **变量类型**：
  - `PubVal`：公共值，用于构建约束系统中的输入。
  - `PrivVal`：私有值，表示证明者的秘密输入。
- **自动约束系统构建**：在函数执行过程中自动构建 R1CS。

### 示例代码

```python
from pysnark.runtime import snark, PubVal

@snark
def cube(x):
    return x * x * x

print("The cube of", sys.argv[1], "is", cube(PubVal(int(sys.argv[1]))))
```

该代码定义了一个函数 `cube`，使用 `@snark` 装饰器使其成为一个 zk-SNARK 程序。在运行时，PySNARK 会自动构建 R1CS 并生成相应的证明文件。

Sources: [pysnark/runtime.py:179]()

---

## 后端系统（Backend）

PySNARK 支持多种后端，通过 `runtime.py` 中的 `backends` 列表进行配置：

```python
backends = [
    ["libsnark",    "pysnark.libsnark.backend"],
    ["libsnarkgg",  "pysnark.libsnark.backendgg"],
    ["qaptools",    "pysnark.qaptools.backend"],
    ["snarkjs",     "pysnark.snarkjsbackend"],
    ["zkinterface", "pysnark.zkinterface.backend"],
    ...
]
```

每个后端模块（如 `libsnark/backend.py`、`snarkjsbackend.py`）都实现了统一的接口，包括：

- `pubval(val)`：创建公共变量
- `privval(val)`：创建私有变量
- `add_constraint(v, w, y)`：添加 R1CS 约束
- `prove()` / `verify()`：生成/验证证明

### 后端选择机制

PySNARK 在运行时通过以下方式选择后端：

1. 检查 `sys.modules` 是否已加载某个后端
2. 查看环境变量 `PYSNARK_BACKEND`
3. 尝试导入默认后端（如 `nobackend` 用于 Jupyter Notebook）

Sources: [pysnark/runtime.py:1-30](), [pysnark/libsnark/backend.py](), [pysnark/snarkjsbackend.py]()

---

## 线性组合与约束系统（Constraint System）

PySNARK 使用 `LinearCombination` 类表示线性组合，并通过 `add_constraint(v, w, y)` 添加 R1CS 约束。

### `LinearCombination` 类结构（以 `libsnark/backend.py` 为例）

```python
class LinearCombination:
    def __init__(self, lc):
        self.lc = lc  # 字典形式存储线性组合系数

    def __add__(self, other):
        ...

    def __mul__(self, other):
        ...
```

### 添加约束示例

```python
def add_constraint(v, w, y):
    pb.add_r1cs_constraint(libsnark.R1csConstraint(v, w, y))
```

该函数将线性组合 `v`, `w`, `y` 转换为 libsnark 的 `R1csConstraint` 并添加到 `Protoboard` 中。

Sources: [pysnark/libsnark/backend.py]()

---

## 证明与验证流程（Proving & Verification）

PySNARK 的证明流程包括以下步骤：

1. 构建 R1CS
2. 生成密钥（Evaluation Key + Verification Key）
3. 生成证明（Proof）
4. 验证证明

### 证明流程图

```mermaid
graph TD
    A[开始] --> B[构建 R1CS]
    B --> C[生成密钥]
    C --> D[生成证明]
    D --> E[验证证明]
    E --> F[结束]
```

### 关键函数

- `keygen_only()`：仅生成密钥
- `prove_only()`：仅生成证明
- `verify_only()`：仅验证证明

Sources: [pysnark/libsnark/backend.py]()

---

## 文件与数据管理（File & Data Handling）

PySNARK 使用一系列文件来保存密钥、证明、输入输出等数据。这些文件路径由 `qaptools/options.py` 定义：

```python
def get_ek_file(fn):       return os.path.join(datadir, "pysnark_ek_" + fn)
def get_vk_file(fn):       return os.path.join(datadir, "pysnark_vk_" + fn)
def get_proof_file():      return os.path.join(pdatadir, "pysnark_proof")
def get_io_file():         return os.path.join(pdatadir, "pysnark_values")
```

### 文件结构示例

| 文件名               | 用途                           |
|--------------------|------------------------------|
| `pysnark_ek`         | 评估密钥（Evaluation Key）       |
| `pysnark_vk`         | 验证密钥（Verification Key）     |
| `pysnark_proof`      | 证明文件（Proof）               |
| `pysnark_values`     | 输入输出值（Public Inputs）       |

Sources: [pysnark/qaptools/options.py]()

---

## 总结

PySNARK 的系统架构围绕 zk-SNARK 的核心流程设计，包括运行时系统、后端抽象、线性组合与约束系统、证明流程、以及文件管理。其模块化设计使得开发者可以轻松切换不同的 zk-SNARK 后端，并在 Python 中直接实现高效的零知识证明程序。

---

<a id='page-4'></a>

## 模块与组件关系

### Related Pages

Related topics: [系统架构设计](#page-3)

<details>
<summary>Relevant source files</summary>

- [pysnark/qaptools/backend.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/backend.py)
- [pysnark/zkinterface/backend.py](https://github.com/meilof/pysnark/blob/main/pysnark/zkinterface/backend.py)
- [pysnark/snarkjsbackend.py](https://github.com/meilof/pysnark/blob/main/pysnark/snarkjsbackend.py)
- [pysnark/runtime.py](https://github.com/meilof/pysnark/blob/main/pysnark/runtime.py)
- [pysnark/libsnark/backend.py](https://github.com/meilof/pysnark/blob/main/pysnark/libsnark/backend.py)
</details>

# 模块与组件关系

## 模块与组件关系概述

PySNARK 是一个用于实现 zk-SNARKs 的 Python 库，支持多种后端（libsnark、qaptools、snarkjs、zkinterface 等），允许用户以 Python 代码形式编写零知识证明逻辑，并生成对应的约束系统、证明和验证密钥。项目的核心在于模块化设计，各个模块负责不同的功能，如约束生成、证明生成、验证以及与不同后端的交互。

模块与组件关系主要围绕以下几个核心模块展开：

1. **`runtime.py`**：核心运行时模块，管理后端加载和全局配置。
2. **`qaptools/backend.py`**：qaptools 后端实现，负责约束系统生成和处理。
3. **`libsnark/backend.py`**：libsnark 后端接口，用于生成和验证 zk-SNARK 证明。
4. **`zkinterface/backend.py`**：zkinterface 后端接口，支持 Bulletproofs 和 Bellman。
5. **`snarkjsbackend.py`**：snarkjs 后端接口，用于生成 snarkjs 兼容的 R1CS 和 witness 文件。

这些模块之间通过统一的接口进行通信，确保不同后端可以无缝切换，同时保持上层逻辑的一致性。

## 模块架构与关系

### `runtime.py` - 后端加载与管理

`runtime.py` 负责加载和管理所有支持的后端。它通过 `sys.modules` 和环境变量 `PYSNARK_BACKEND` 来决定使用哪个后端。该模块维护了一个后端列表，尝试按优先级加载合适的后端。

```python
backends = [
    ["libsnark",    "pysnark.libsnark.backend"],
    ["libsnarkgg",  "pysnark.libsnark.backendgg"],
    ["qaptools",    "pysnark.qaptools.backend"],
    ["snarkjs",     "pysnark.snarkjsbackend"],
    ["zkinterface", "pysnark.zkinterface.backend"],
    ["zkifbellman", "pysnark.zkinterface.backendbellman"],
    ["zkifbulletproofs", "pysnark.zkinterface.backendbulletproofs"],	
    ["nobackend",   "pysnark.nobackend"]
]
```

`runtime.py` 是整个模块架构的入口点，决定了后续所有操作使用的后端。它通过 `importlib` 动态加载模块，并设置全局变量 `backend` 和 `backend_name`。

Sources: [pysnark/runtime.py:10-30]()

### `qaptools/backend.py` - 约束系统生成

`qaptools/backend.py` 提供了基于 QAP 的约束系统生成能力。该模块通过 `pysnark.qaptools.options` 模块读取配置，并使用 `pysnark.qaptools.runqapgen` 生成约束文件。它支持将约束系统输出为 `pysnark_eqs` 文件，并通过 `pysnark_schedule` 管理函数调用顺序。

```python
def add_constraint(v, w, y):
    # 将约束添加到 QAP 系统中
    ...
```

该模块主要用于生成可被 `qaptools` 处理的约束文件，并支持与外部数据（如 commit 数据）交互。

Sources: [pysnark/qaptools/backend.py]()

### `libsnark/backend.py` - libsnark 后端接口

`libsnark/backend.py` 提供了与 libsnark 的接口，支持生成 zk-SNARK 证明和验证。它通过 `libsnark.alt_bn128` 模块提供底层支持，并通过 `ProtoboardPub` 类管理约束系统。

```python
pb=libsnark.ProtoboardPub()

def privval(val):
    pbv=libsnark.PbVariable()
    pbv.allocate(pb)
    pb.setval(pbv, val)
    return libsnark.LinearCombination(pbv)
```

该模块支持生成 `pysnark_ek` 和 `pysnark_vk` 文件，并通过 `prove()` 和 `verify()` 方法执行证明和验证。

Sources: [pysnark/libsnark/backend.py]()

### `zkinterface/backend.py` - zkinterface 后端接口

`zkinterface/backend.py` 提供了对 zkinterface 的支持，允许使用 Bulletproofs 和 Bellman 后端。它通过 `pysnark.zkinterface` 模块调用 zkinterface 工具链，生成 `circuit.zkif` 和 `bulletproofs-proof` 文件。

```python
def add_constraint(v, w, y):
    # 将约束添加到 zkinterface 系统中
    ...
```

该模块支持生成 zkinterface 格式的约束系统，并通过 `zkif_bulletproofs` 工具生成和验证证明。

Sources: [pysnark/zkinterface/backend.py]()

### `snarkjsbackend.py` - snarkjs 后端接口

`snarkjsbackend.py` 提供了与 snarkjs 的接口，生成 `circuit.r1cs` 和 `witness.wtns` 文件，支持 snarkjs 的 Groth16 证明系统。

```python
def add_constraint(v, w, y):
    constraints.append([v,w,y])
```

该模块通过 `LinearCombination` 类管理线性组合，并通过 `privval()` 和 `pubval()` 函数处理私有和公开变量。

Sources: [pysnark/snarkjsbackend.py]()

## 模块间交互流程

```mermaid
graph TD
    A[用户代码] --> B[runtime.py]
    B --> C{后端选择}
    C -->|libsnark| D[libsnark/backend.py]
    C -->|qaptools| E[qaptools/backend.py]
    C -->|snarkjs| F[snarkjsbackend.py]
    C -->|zkinterface| G[zkinterface/backend.py]
    D --> H[生成 zk-SNARK 证明]
    E --> I[生成 QAP 约束]
    F --> J[生成 snarkjs R1CS]
    G --> K[生成 zkinterface 约束]
```

Sources: [pysnark/runtime.py](), [pysnark/qaptools/backend.py](), [pysnark/libsnark/backend.py](), [pysnark/snarkjsbackend.py](), [pysnark/zkinterface/backend.py]()

## 模块依赖关系

| 模块 | 功能 | 依赖模块 |
|------|------|----------|
| `runtime.py` | 后端加载与管理 | `sys`, `importlib`, `os` |
| `qaptools/backend.py` | QAP 约束系统生成 | `pysnark.qaptools.options`, `pysnark.qaptools.runqapgen` |
| `libsnark/backend.py` | libsnark 接口 | `libsnark.alt_bn128` |
| `snarkjsbackend.py` | snarkjs 接口 | `gmpy` |
| `zkinterface/backend.py` | zkinterface 接口 | `pysnark.zkinterface` |

Sources: [pysnark/runtime.py](), [pysnark/qaptools/backend.py](), [pysnark/libsnark/backend.py](), [pysnark/snarkjsbackend.py](), [pysnark/zkinterface/backend.py]()

## 总结

PySNARK 的模块化设计使得它能够灵活支持多种 zk-SNARK 后端，并通过统一的接口提供一致的开发体验。`runtime.py` 负责加载合适的后端，`qaptools/backend.py`、`libsnark/backend.py`、`snarkjsbackend.py` 和 `zkinterface/backend.py` 分别负责与不同后端交互，生成约束系统、证明和验证密钥。这种设计使得 PySNARK 可以轻松集成到不同的 zk-SNARK 工具链中，提供强大的零知识证明能力。

---

<a id='page-5'></a>

## zk-SNARK 编程基础

### Related Pages

Related topics: [支持的后端系统](#page-6)

<details>
<summary>Relevant source files</summary>

- [pysnark/runtime.py](https://github.com/meilof/pysnark/blob/main/pysnark/runtime.py)
- [examples/cube.py](https://github.com/meilof/pysnark/blob/main/examples/cube.py)
- [pysnark/qaptools/backend.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/backend.py)
- [pysnark/libsnark/backend.py](https://github.com/meilof/pysnark/blob/main/pysnark/libsnark/backend.py)
- [pysnark/snarkjsbackend.py](https://github.com/meilof/pysnark/blob/main/pysnark/snarkjsbackend.py)
</details>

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

# 支持的后端系统

## 简介

PySNARK 是一个用于直接在 Python 中编程 zk-SNARK 的框架，允许开发者将计算表示为约束系统，并生成可验证的证明。PySNARK 支持多种后端系统，包括 `libsnark`、`snarkjs`、`qaptools` 和 `zkinterface`，每种后端都有其特定的用途和功能。这些后端系统提供了不同的证明生成和验证机制，支持从简单的测试到复杂的区块链应用。

PySNARK 的后端系统通过 `runtime.py` 中的模块加载机制进行动态选择，允许用户根据需求灵活切换不同的后端。后端系统的选择会影响生成的证明格式、性能、兼容性以及与其他工具（如 Solidity 智能合约）的集成能力。

## 后端系统列表

PySNARK 支持以下主要后端系统：

| 后端名称       | 描述                                                                 | 特点                                                                 |
|----------------|----------------------------------------------------------------------|----------------------------------------------------------------------|
| `libsnark`     | 基于 SCIPR Lab 的 libsnark 实现，支持 Pinocchio 和 Groth16 证明系统 | 高性能，适用于研究和实验环境                                       |
| `snarkjs`      | 与 circom 兼容的后端，生成 snarkjs 可验证的证明                     | 支持浏览器和 Node.js 环境，适用于去中心化应用                       |
| `qaptools`     | 本地 QAP 工具链，支持 R1CS 格式的电路生成和验证                     | 适用于 Windows/Linux/Mac OS，可生成 Solidity 合约                  |
| `zkinterface`  | 支持多种零知识证明协议（如 Bulletproofs 和 Bellman）                | 支持多种证明系统，灵活性高                                           |
| `nobackend`    | 无后端模式，用于调试和测试                                         | 不生成实际证明，适合开发初期                                       |

Sources: [runtime.py:24-40]()

## 后端系统架构

PySNARK 的后端系统架构采用模块化设计，通过 `runtime.py` 中的 `backends` 列表定义可用的后端模块。每个后端模块实现了统一的接口，确保后端切换的透明性。

```mermaid
graph TD
    A[用户代码] --> B{运行时选择后端}
    B --> C[libsnark]
    B --> D[snarkjs]
    B --> E[qaptools]
    B --> F[zkinterface]
    B --> G[nobackend]
    C --> H[Pinocchio/Groth16]
    D --> I[snarkjs 验证流程]
    E --> J[QAP 工具链]
    F --> K[Bulletproofs/Bellman]
    G --> L[调试模式]
```

Sources: [runtime.py:24-40](), [libsnark/backend.py](), [snarkjsbackend.py](), [qaptools/backend.py](), [zkinterface/backend.py]()

### `libsnark` 后端

`libsnark` 后端是 PySNARK 的默认后端，基于 [libsnark](https://github.com/scipr-lab/libsnark) 实现，支持 Pinocchio 和 Groth16 两种证明系统。它通过 `libsnark/backend.py` 提供接口，允许生成和验证 SNARK 证明，并支持生成 Solidity 合约。

`libsnark` 后端使用 Groth16 时，可以通过 `libsnarkgg` 模块切换到更高效的证明系统。该后端的主要功能包括：

- 生成 `pysnark_ek` 和 `pysnark_vk` 文件作为证明和验证密钥
- 支持与 snarkjs 集成生成 `proof.json` 和 `verification_key.json`
- 提供 `pysnark_log` 文件记录计算日志

```python
from pysnark.runtime import snark

@snark
def cube(x):
    return x * x * x
```

Sources: [libsnark/backend.py](), [runtime.py:24-40]()

### `snarkjs` 后端

`snarkjs` 后端提供与 [circom](https://github.com/iden3/circom) 兼容的接口，生成的 `.r1cs` 和 `.wtns` 文件可被 `snarkjs` 工具链处理。该后端通过 `snarkjsbackend.py` 实现，主要功能包括：

- 生成 `circuit.r1cs` 和 `witness.wtns` 文件
- 支持 `snarkjs` 的命令行验证流程
- 提供与浏览器和 Node.js 环境的集成能力

```bash
PYSNARK_BACKEND=snarkjs python3 cube.py 33
```

Sources: [snarkjsbackend.py](), [runtime.py:24-40]()

### `qaptools` 后端

`qaptools` 后端是 PySNARK 自带的本地工具链，支持 R1CS 格式的电路生成和验证。它通过 `qaptools/backend.py` 提供接口，并支持生成 Solidity 合约用于以太坊智能合约验证。

该后端的主要功能包括：

- 生成 `pysnark_eqs` 文件记录约束系统
- 支持生成 `contracts/Pysnark.sol` 合约
- 提供 `pysnark_wires` 和 `pysnark_comm` 文件用于外部输入验证

```bash
PYSNARK_BACKEND=qaptools python3 cube.py 33
python -m pysnark.qaptools.contract
```

Sources: [qaptools/backend.py](), [qaptools/contract.py](), [runtime.py:24-40]()

### `zkinterface` 后端

`zkinterface` 后端基于 [zkinterface](https://github.com/QED-it/zkinterface) 协议实现，支持多种零知识证明协议，如 Bulletproofs 和 Bellman。该后端通过 `zkinterface/backend.py` 提供接口，主要功能包括：

- 支持多种证明系统（如 Bulletproofs、Bellman）
- 提供统一的接口抽象不同证明系统的差异
- 支持跨平台使用（Windows/Linux/Mac OS）

```bash
PYSNARK_BACKEND=zkinterface python3 cube.py 33
```

Sources: [zkinterface/backend.py](), [runtime.py:24-40]()

### `nobackend` 模式

`nobackend` 是一个无后端模式，用于调试和测试。它不执行实际的证明生成和验证，而是记录计算过程，适合在开发初期快速迭代。

```bash
PYSNARK_BACKEND=nobackend python3 cube.py 33
```

Sources: [runtime.py:24-40]()

## 后端系统选择机制

PySNARK 的后端选择机制通过 `runtime.py` 中的 `backends` 列表定义，优先从已加载的模块中选择，若未加载则根据环境变量 `PYSNARK_BACKEND` 选择。如果环境变量未设置，则尝试按顺序加载所有后端，直到找到第一个可用的后端。

```python
backends = [
    ["libsnark",    "pysnark.libsnark.backend"],
    ["libsnarkgg",  "pysnark.libsnark.backendgg"],
    ["qaptools",    "pysnark.qaptools.backend"],
    ["snarkjs",     "pysnark.snarkjsbackend"],
    ["zkinterface", "pysnark.zkinterface.backend"],
    ["zkifbellman", "pysnark.zkinterface.backendbellman"],
    ["zkifbulletproofs", "pysnark.zkinterface.backendbulletproofs"],	
    ["nobackend",   "pysnark.nobackend"]
]
```

Sources: [runtime.py:24-40]()

## 总结

PySNARK 支持多种后端系统，每种后端都有其特定的应用场景和优势。`libsnark` 适用于高性能的 zk-SNARK 实验，`snarkjs` 适用于去中心化应用，`qaptools` 适用于 Solidity 合约生成，`zkinterface` 提供多协议支持，而 `nobackend` 适合调试。通过 `runtime.py` 的模块化设计，开发者可以灵活切换后端，适应不同开发和部署需求。

---

<a id='page-7'></a>

## 数据流与约束系统

### Related Pages

Related topics: [证明生成与验证流程](#page-8)

<details>
<summary>Relevant source files</summary>

- [pysnark/runtime.py](https://github.com/meilof/pysnark/blob/main/pysnark/runtime.py)
- [pysnark/qaptools/options.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/options.py)
- [pysnark/qaptools/qapsplit.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/qapsplit.py)
- [pysnark/qaptools/runqapinput.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/runqapinput.py)
- [pysnark/qaptools/backend.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/backend.py)
</details>

# 数据流与约束系统

数据流与约束系统是 PySNARK 项目的核心机制之一，用于支持零知识证明（zk-SNARK）的构建与验证。该系统通过将计算过程转化为一组数学约束，使得证明者可以生成一个证明，验证者可以快速验证计算的正确性，而无需重新执行整个计算。

在 PySNARK 中，数据流与约束系统的实现依赖于多个模块的协同工作，包括运行时环境（`runtime.py`）、QAP 工具（`qaptools`）以及后端接口（如 `qaptools/backend.py`）。这些模块共同负责将用户定义的计算逻辑转化为约束系统，并生成相应的证明和验证密钥。

---

## 数据流架构

PySNARK 的数据流架构主要包括以下几个关键组件：

1. **输入数据流**：用户提供的输入值通过 `runqapinput.py` 模块处理，生成用于证明的承诺文件（commitment file）。
2. **约束生成**：`qapsplit.py` 模块解析用户定义的计算逻辑，生成一组约束条件，并将其存储在 `pysnark_eqs` 文件中。
3. **证明生成**：使用 QAP 工具（如 `qapgen` 和 `qapprove`）根据约束条件生成证明。
4. **验证**：通过 `runqapver.py` 模块验证生成的证明是否有效。

### 数据流示意图

```mermaid
graph TD
    A[用户输入] --> B[runqapinput.py]
    B --> C[生成承诺文件]
    C --> D[qapsplit.py]
    D --> E[生成约束条件]
    E --> F[qapgen]
    F --> G[生成证明]
    G --> H[runqapver.py]
    H --> I[验证证明]
```

Sources: [pysnark/qaptools/runqapinput.py](), [pysnark/qaptools/qapsplit.py](), [pysnark/qaptools/backend.py]()

---

## 约束系统

约束系统是 zk-SNARK 的核心部分，它将计算逻辑转化为一组数学约束。在 PySNARK 中，约束系统通过 `qapsplit.py` 模块生成，并存储在 `pysnark_eqs` 文件中。

### 约束生成过程

1. **函数调用记录**：用户定义的计算逻辑被记录为一组函数调用，这些调用信息存储在 `pysnark_schedule` 文件中。
2. **上下文管理**：`contextualize` 函数用于管理不同约束块的上下文，确保生成的约束条件一致性。
3. **约束表达式**：每个函数调用被转化为一组约束表达式，这些表达式描述了输入与输出之间的关系。

### 约束生成示例

```python
def contextualize(lst):
    global context
    context = None
    def nxt(z):
        global context
        l,m,r=z.partition("/")
        if m!="":
            if context!=None and l!=context:
                raise ValueError("Inconsistent contexts: " + str(l) + " <-> " + str(context) + " in: " + str(lst))
            context=l
            return r
        return l
    ctl = list(map(nxt, lst))
    return context, ctl
```

Sources: [pysnark/qaptools/qapsplit.py:1-20]()

---

## 数据流与约束系统的配置

PySNARK 提供了多种配置选项，允许用户自定义数据流与约束系统的生成和处理方式。这些配置主要通过 `options.py` 模块实现。

### 配置选项

| 配置项 | 描述 | 默认值 |
|--------|------|--------|
| `PYSNARK_KEYDIR` | 存储密钥文件的目录 | 当前工作目录 |
| `PYSNARK_PROOFDIR` | 存储证明文件的目录 | `PYSNARK_KEYDIR` |
| `QAPTOOLS_BIN` | QAP 工具的路径 | 空字符串 |
| `QAPTOOLS_DEBUG` | 是否启用调试模式 | `0` |

### 配置示例

```python
datadir = os.environ["PYSNARK_KEYDIR"] if "PYSNARK_KEYDIR" in os.environ else ""
pdatadir = os.environ["PYSNARK_PROOFDIR"] if "PYSNARK_PROOFDIR" in os.environ else datadir
qaptoolsdir = os.environ["QAPTOOLS_BIN"] if "QAPTOOLS_BIN" in os.environ else ""
```

Sources: [pysnark/qaptools/options.py:1-20]()

---

## 数据流与约束系统的运行时支持

PySNARK 的运行时支持主要由 `runtime.py` 模块提供，它负责管理后端接口、加载配置以及处理用户定义的计算逻辑。

### 后端接口管理

```python
backend = None
backend_name = None

backends = [
    ["libsnark",    "pysnark.libsnark.backend"],
    ["libsnarkgg",  "pysnark.libsnark.backendgg"],
    ["qaptools",    "pysnark.qaptools.backend"],
    ["snarkjs",     "pysnark.snarkjsbackend"],
    ["zkinterface", "pysnark.zkinterface.backend"],
    ["zkifbellman", "pysnark.zkinterface.backendbellman"],
    ["zkifbulletproofs", "pysnark.zkinterface.backendbulletproofs"],	
    ["nobackend",   "pysnark.nobackend"]
]

for mod in backends:
    if mod[1] in sys.modules:
        backend_name = mod[0]
        backend = sys.modules[mod[1]]
        break
```

Sources: [pysnark/runtime.py:1-20]()

---

## 总结

数据流与约束系统是 PySNARK 项目的核心组成部分，它们通过将计算逻辑转化为数学约束，实现了高效的零知识证明生成与验证。该系统依赖于多个模块的协同工作，包括运行时环境、QAP 工具以及后端接口。通过合理的配置和管理，用户可以灵活地控制数据流与约束系统的生成和处理过程。

---

<a id='page-8'></a>

## 证明生成与验证流程

### Related Pages

Related topics: [数据流与约束系统](#page-7)

<details>
<summary>Relevant source files</summary>

- [pysnark/libsnark/backend.py](https://github.com/meilof/pysnark/blob/main/pysnark/libsnark/backend.py)
- [pysnark/qaptools/runqapver.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/runqapver.py)
- [pysnark/qaptools/contract.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/contract.py)
- [pysnark/qaptools/runqapinput.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/runqapinput.py)
- [pysnark/qaptools/runqapprove.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/runqapprove.py)
</details>

# 证明生成与验证流程

## 证明生成与验证流程概述

PySNARK 是一个用于生成和验证零知识证明（zk-SNARK）的 Python 库。它允许开发者以 Python 代码的形式定义计算逻辑，并通过 zk-SNARK 技术生成证明，验证者可以在不访问原始数据的情况下验证计算的正确性。

PySNARK 的证明生成与验证流程主要包括以下几个阶段：

1. **密钥生成（Key Generation）**：由可信方生成评估密钥（Evaluation Key）和验证密钥（Verification Key）。
2. **证明生成（Proof Generation）**：由证明者使用评估密钥和输入数据生成证明。
3. **证明验证（Proof Verification）**：由验证者使用验证密钥验证生成的证明。

PySNARK 支持多种后端，包括 `libsnark`、`qaptools` 和 `snarkjs`，每种后端都有其特定的实现方式。本 wiki 页面主要聚焦于 `qaptools` 后端的证明生成与验证流程。

Sources: [pysnark/libsnark/backend.py](), [pysnark/qaptools/runqapver.py](), [pysnark/qaptools/contract.py](), [pysnark/qaptools/runqapinput.py](), [pysnark/qaptools/runqapprove.py]()

## 证明生成流程

### 密钥生成

在 PySNARK 中，密钥生成由可信方执行。可信方需要运行包含计算逻辑的 Python 脚本，并提供输入值。例如：

```bash
cd examples
python cube.py 3
```

此命令将执行一个验证计算，计算输入值 3 的立方，并生成所有必要的密钥材料。生成的密钥包括：

- `pysnark_mastersk`: zk-SNARK 主秘密密钥
- `pysnark_schedule`: 计算中调用的函数列表
- `pysnark_masterek`: 主评估密钥
- `pysnark_ek_main`: 主函数的 zk-SNARK 评估密钥
- `pysnark_eqs_main`: 主函数的方程
- `pysnark_masterpk`: 主公钥

可信方需要将这些文件分发给证明者和验证者。

Sources: [pysnark/qaptools/runqapver.py]()

### 证明生成

证明者需要获取可信方生成的密钥材料，并运行相同的 Python 脚本：

```bash
cd examples
python cube.py 3
```

此命令将基于已有的密钥材料生成证明。生成的文件包括：

- `pysnark_proof`: 证明文件
- `pysnark_values`: 输入/输出值

证明者需要将这些文件分发给验证者。

Sources: [pysnark/qaptools/runqapver.py]()

### 证明验证

验证者需要获取可信方和证明者分发的文件，并运行验证命令：

```bash
python -m pysnark.qaptools.runqapver
```

此命令将验证生成的证明是否与 `pysnark_values` 文件中的输入/输出值一致。

Sources: [pysnark/qaptools/runqapver.py]()

## 证明生成与验证流程图

```mermaid
graph TD
    A[可信方] --> B[密钥生成]
    B --> C[pysnark_mastersk]
    B --> D[pysnark_schedule]
    B --> E[pysnark_masterek]
    B --> F[pysnark_ek_main]
    B --> G[pysnark_eqs_main]
    B --> H[pysnark_masterpk]

    I[证明者] --> J[证明生成]
    J --> K[pysnark_proof]
    J --> L[pysnark_values]

    M[验证者] --> N[验证证明]
    N --> O[验证结果]
```

Sources: [pysnark/qaptools/runqapver.py]()

## 证明生成与验证流程中的关键函数

### `pysnark/qaptools/runqapver.py`

该文件包含验证证明的关键函数：

```python
def verify_only(vk_fname="pysnark_vk", pubval_fname="pysnark_pubvals", proof_fname="pysnark_proof", do_print=True):
    ...
```

此函数用于验证生成的证明是否与输入/输出值一致。

Sources: [pysnark/qaptools/runqapver.py]()

### `pysnark/qaptools/runqapinput.py`

该文件包含生成承诺的关键函数：

```python
def gencomm(blocknm, vals, rnd=None):
    ...
```

此函数用于生成承诺文件和承诺。

Sources: [pysnark/qaptools/runqapinput.py]()

### `pysnark/qaptools/runqapprove.py`

该文件包含生成证明的关键函数：

```python
def run():
    ...
```

此函数用于生成计算证明。

Sources: [pysnark/qaptools/runqapprove.py]()

### `pysnark/qaptools/contract.py`

该文件包含生成智能合约的关键函数：

```python
def run():
    ...
```

此函数用于生成 Solidity 智能合约。

Sources: [pysnark/qaptools/contract.py]()

### `pysnark/libsnark/backend.py`

该文件包含生成和验证证明的关键函数：

```python
def prove(do_keygen=True, do_write=True, do_print=True):
    ...
```

此函数用于生成证明。

Sources: [pysnark/libsnark/backend.py]()

## 证明生成与验证流程中的关键文件

| 文件名 | 描述 |
|------|------|
| pysnark_mastersk | zk-SNARK 主秘密密钥 |
| pysnark_schedule | 计算中调用的函数列表 |
| pysnark_masterek | 主评估密钥 |
| pysnark_ek_main | 主函数的 zk-SNARK 评估密钥 |
| pysnark_eqs_main | 主函数的方程 |
| pysnark_masterpk | 主公钥 |
| pysnark_proof | 证明文件 |
| pysnark_values | 输入/输出值 |

Sources: [pysnark/qaptools/runqapver.py]()

## 证明生成与验证流程中的关键步骤

1. **密钥生成**：由可信方生成所有必要的密钥材料。
2. **证明生成**：由证明者生成证明。
3. **证明验证**：由验证者验证生成的证明。

Sources: [pysnark/qaptools/runqapver.py]()

## 证明生成与验证流程中的关键函数调用

```mermaid
sequenceDiagram
    participant TrustedParty
    participant Prover
    participant Verifier

    TrustedParty->>Prover: 分发密钥材料
    Prover->>Verifier: 分发证明和输入/输出值
    Verifier->>Verifier: 验证证明
```

Sources: [pysnark/qaptools/runqapver.py]()

---

<a id='page-9'></a>

## 部署与运行环境配置

### Related Pages

Related topics: [示例与测试用例](#page-10)

<details>
<summary>相关源文件</summary>

- [README.md](https://github.com/meilof/pysnark/blob/main/README.md)
- [pysnark/qaptools/options.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/options.py)
- [pysnark/runtime.py](https://github.com/meilof/pysnark/blob/main/pysnark/runtime.py)
- [pysnark/snarkjsbackend.py](https://github.com/meilof/pysnark/blob/main/pysnark/snarkjsbackend.py)
- [pysnark/libsnark/backend.py](https://github.com/meilof/pysnark/blob/main/pysnark/libsnark/backend.py)
</details>

# 部署与运行环境配置

## 简介

`PySNARK` 是一个用于编写 zk-SNARK（零知识证明）程序的 Python 库，允许开发者以纯 Python 的方式构建验证计算。其运行环境配置涉及多个模块和后端支持，包括 `libsnark`、`qaptools`、`snarkjs`、`zkinterface` 等。这些后端决定了密钥生成、证明生成与验证的具体实现方式。

`PySNARK` 的部署与运行环境配置主要通过环境变量控制，例如 `PYSNARK_BACKEND` 用于指定后端，`PYSNARK_KEYDIR` 用于指定密钥存储路径等。这些配置决定了运行时的行为、文件输出路径以及与外部工具的交互方式。

## 运行时后端配置

### 支持的后端

`PySNARK` 支持多种后端，包括：

- `libsnark`: 基于 SCIPR Lab 的 libsnark 实现，支持 Pinocchio 和 Groth16 证明系统。
- `libsnarkgg`: 用于 Groth16 证明的 libsnark 变体。
- `qaptools`: 基于 QAPTools 的后端，用于生成和验证 QAP（Quadratic Arithmetic Program）。
- `snarkjs`: 支持 snarkjs 工具链，兼容 circom 电路格式。
- `zkinterface`: 支持 zkInterface 协议，兼容多种零知识证明系统（如 Bellman、Bulletproofs）。
- `nobackend`: 无后端模式，用于测试或不执行实际证明。

这些后端在 `runtime.py` 中定义，并通过 `PYSNARK_BACKEND` 环境变量进行切换。

### 后端加载机制

`PySNARK` 会优先从已加载的模块中查找后端，如果未找到，则尝试从环境变量中读取 `PYSNARK_BACKEND`，并动态导入对应的模块。如果环境变量未设置，则按顺序尝试加载默认后端。

```python
if backend is None and "PYSNARK_BACKEND" in os.environ:
    for mod in backends:
        if os.environ["PYSNARK_BACKEND"]==mod[0]:
            backend_name = mod[0]
            backend = importlib.import_module(mod[1])
    if backend is None:
        print("*** PySNARK: unknown backend in environment variables: " + os.environ["PYSNARK_BACKEND"])
```

Sources: [pysnark/runtime.py:22-31]()

### 默认后端选择

如果未指定后端，`PySNARK` 会尝试按顺序加载以下模块：

1. `pysnark.libsnark.backend`
2. `pysnark.qaptools.backend`
3. `pysnark.snarkjsbackend`
4. `pysnark.zkinterface.backend`
5. `pysnark.nobackend`

Sources: [pysnark/runtime.py:33-43]()

## 文件路径与环境变量配置

### 核心文件路径

`PySNARK` 的运行依赖多个文件路径，这些路径由 `options.py` 中的函数定义，并受环境变量影响：

- `PYSNARK_KEYDIR`: 密钥目录，默认为空。
- `PYSNARK_PROOFDIR`: 证明目录，默认与 `PYSNARK_KEYDIR` 相同。
- `QAPTOOLS_BIN`: QAPTools 工具路径，默认为空。

这些路径决定了生成文件的存储位置，如密钥文件、证明文件、约束系统文件等。

### 文件路径生成函数

以下是一些关键的文件路径生成函数：

```python
def get_ek_file(fn):       return os.path.join(datadir, "pysnark_ek_" + fn)
def get_vk_file(fn):       return os.path.join(datadir, "pysnark_vk_" + fn)
def get_proof_file():      return os.path.join(pdatadir, "pysnark_proof")
def get_wire_file():       return os.path.join(pdatadir, "pysnark_wires")
```

Sources: [pysnark/qaptools/options.py:25-35]()

## 与外部工具的集成

### SnarkJS 集成

`PySNARK` 可以与 SnarkJS 集成，作为 circom 的替代方案。使用 `snarkjs` 后端时，`PySNARK` 会生成 `circuit.r1cs` 和 `witness.wtns` 文件，分别表示约束系统和见证值。

```python
def prove():
    # 生成 witness.wtns 和 circuit.r1cs 文件
    ...
```

Sources: [pysnark/snarkjsbackend.py:100-110]()

### Libsnark 集成

`libsnark` 后端使用 `libsnark.ProtoboardPub` 来管理约束系统，并通过 `add_r1cs_constraint` 添加约束。生成的密钥文件包括 `pysnark_ek`（评估密钥）和 `pysnark_vk`（验证密钥）。

```python
pb = libsnark.ProtoboardPub()

def add_constraint(v, w, y):
    pb.add_r1cs_constraint(libsnark.R1csConstraint(v, w, y))
```

Sources: [pysnark/libsnark/backend.py:10-20]()

## 部署流程

### 信任方部署流程

信任方负责生成密钥材料。运行示例程序后，`PySNARK` 会生成以下文件：

- `pysnark_mastersk`: 主秘密密钥（应保密）。
- `pysnark_masterek`: 主评估密钥（分发给证明者）。
- `pysnark_ek_main`: 主函数评估密钥。
- `pysnark_vk_main`: 主函数验证密钥（分发给验证者）。

```bash
cd examples
python cube.py 3
```

Sources: [README.md:200-210]()

### 证明者部署流程

证明者使用 `pysnark_ek` 和 `pysnark_masterek` 生成证明，并输出 `pysnark_proof` 和 `pysnark_values`。

```bash
PYSNARK_BACKEND=libsnark python cube.py 3
```

Sources: [README.md:210-220]()

### 验证者部署流程

验证者使用 `pysnark_vk` 和 `pysnark_proof` 验证证明。

```bash
PYSNARK_BACKEND=libsnark python -c "import pysnark; pysnark.verify('pysnark_vk_main', 'pysnark_values', 'pysnark_proof')"
```

Sources: [README.md:220-230]()

## 总结

`PySNARK` 的部署与运行环境配置通过环境变量和模块加载机制实现，支持多种后端以适应不同的零知识证明系统。其文件路径管理、与外部工具的集成以及部署流程均通过模块化设计实现，确保了灵活性和可扩展性。开发者可以根据需求选择合适的后端，并通过环境变量控制运行时行为。

---

<a id='page-10'></a>

## 示例与测试用例

### Related Pages

Related topics: [部署与运行环境配置](#page-9)

<details>
<summary>Relevant source files</summary>

- [examples/cube.py](https://github.com/meilof/pysnark/blob/main/examples/cube.py)
- [examples/test.py](https://github.com/meilof/pysnark/blob/main/examples/test.py)
- [test/test_bench.py](https://github.com/meilof/pysnark/blob/main/test/test_bench.py)
- [pysnark/qaptools/qapsplit.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/qapsplit.py)
- [pysnark/qaptools/runqapgenf.py](https://github.com/meilof/pysnark/blob/main/pysnark/qaptools/runqapgenf.py)
</details>

# 示例与测试用例

## 1. 示例与测试用例概述

PySNARK 是一个用于编程 zk-SNARKs（零知识证明）的 Python 库，允许开发者通过简单的 Python 代码实现可验证的计算。在 PySNARK 项目中，示例和测试用例不仅用于展示库的基本用法，还用于验证其功能的正确性。这些示例和测试用例覆盖了 zk-SNARK 的生成、验证、外部输入处理、条件分支、循环结构等关键特性。

示例代码（如 `cube.py` 和 `test.py`）展示了如何使用 `@snark` 装饰器将函数转换为 zk-SNARK 程序，并生成相应的约束系统、证明和验证密钥。测试用例（如 `test_bench.py`）则用于验证 PySNARK 工具链在不同后端（如 libsnark、qaptools、snarkjs）下的行为是否一致。

Sources: [examples/cube.py](), [examples/test.py](), [test/test_bench.py]()

## 2. 示例分析

### 2.1 `cube.py` 示例

`cube.py` 是 PySNARK 提供的最基础示例之一，用于演示如何使用 `@snark` 装饰器将一个普通 Python 函数转换为 zk-SNARK 程序。

```python
import sys
from pysnark.runtime import snark

@snark
def cube(x):
    return x * x * x

print("The cube of", sys.argv[1], "is", cube(int(sys.argv[1])))
```

该示例定义了一个 `cube` 函数，用于计算输入值的立方，并通过 `@snark` 装饰器将其转换为 zk-SNARK 程序。执行时，PySNARK 会生成以下文件：

- `pysnark_ek`: 评估密钥（Evaluation Key）
- `pysnark_vk`: 验证密钥（Verification Key）
- `pysnark_proof`: 证明文件
- `pysnark_values`: 输入/输出值文件

Sources: [examples/cube.py]()

### 2.2 `test.py` 示例

`test.py` 示例展示了 PySNARK 对复杂控制流的支持，包括 `if` 分支、`while` 循环、`for` 循环以及嵌套的条件判断。

```python
@_if(guard == 2)
def _(_ = {"out": out}):
    _["out"] = 3
```

该示例使用了 `@_if`, `@_while`, `@_ifelse`, `@_elseif`, `@_else` 等装饰器，模拟了类似传统编程语言的控制流结构，并将其转换为 zk-SNARK 可处理的约束系统。

Sources: [examples/test.py]()

### 2.3 Mermaid 图：`cube.py` 的执行流程

```mermaid
graph TD
    A[用户输入 x] --> B[调用 @snark 装饰器]
    B --> C[生成约束系统]
    C --> D[生成评估密钥和验证密钥]
    D --> E[生成证明]
    E --> F[输出验证结果]
```

该流程图展示了 `cube.py` 示例中从输入到生成 zk-SNARK 证明的全过程。

Sources: [examples/cube.py]()

## 3. 测试用例分析

### 3.1 `test_bench.py` 测试套件

`test_bench.py` 是 PySNARK 的核心测试文件之一，用于验证不同后端（如 libsnark、qaptools、snarkjs）在 zk-SNARK 生成和验证过程中的行为是否一致。

```python
def test_bench():
    assert run_backend("libsnark", "cube.py", "3") == "35937"
    assert run_backend("qaptools", "cube.py", "3") == "35937"
    assert run_backend("snarkjs", "cube.py", "3") == "35937"
```

该测试函数调用 `run_backend` 方法，分别使用不同后端运行 `cube.py` 示例程序，并验证输出是否一致。如果输出一致，则说明各后端在 zk-SNARK 生成和验证逻辑上保持一致性。

Sources: [test/test_bench.py]()

### 3.2 Mermaid 图：测试流程

```mermaid
graph TD
    A[选择后端] --> B[运行测试程序]
    B --> C{是否成功?}
    C -->|是| D[记录成功]
    C -->|否| E[记录失败]
```

该流程图展示了 `test_bench.py` 中测试逻辑的基本流程。

Sources: [test/test_bench.py]()

## 4. 示例与测试用例的集成

### 4.1 后端集成

PySNARK 支持多个 zk-SNARK 后端，包括：

- **libsnark**：基于 libsnark 库，支持 Pinocchio 和 Groth16 证明系统
- **qaptools**：基于 qaptools 工具链，支持生成 Solidity 智能合约
- **snarkjs**：基于 snarkjs，可作为 circom 的替代方案

每个后端都提供了相应的配置选项和文件输出路径，确保示例和测试用例可以在不同环境下运行。

Sources: [examples/cube.py](), [pysnark/qaptools/qapsplit.py](), [pysnark/qaptools/runqapgenf.py]()

### 4.2 Mermaid 图：后端选择流程

```mermaid
graph TD
    A[设置 PYSNARK_BACKEND 环境变量] --> B{值为 libsnark?}
    B -->|是| C[使用 libsnark 生成 zk-SNARK]
    B -->|否| D{值为 qaptools?}
    D -->|是| E[使用 qaptools 生成 zk-SNARK]
    D -->|否| F{值为 snarkjs?}
    F -->|是| G[使用 snarkjs 生成 zk-SNARK]
```

该流程图展示了 PySNARK 如何根据环境变量选择不同的 zk-SNARK 后端。

Sources: [examples/cube.py](), [pysnark/qaptools/qapsplit.py]()

## 5. 测试覆盖率与验证机制

### 5.1 输入/输出验证

PySNARK 的测试用例通常包含输入/输出验证机制，确保 zk-SNARK 生成的证明与预期结果一致。例如，在 `cube.py` 中，程序会输出 `pysnark_values` 文件，记录输入和输出值，供后续验证使用。

### 5.2 表：测试文件与用途

| 文件名              | 用途说明                           |
|---------------------|------------------------------------|
| `pysnark_values`    | 存储输入/输出值，用于验证          |
| `pysnark_proof`     | 存储 zk-SNARK 证明                  |
| `pysnark_ek`        | 存储评估密钥（Evaluation Key）      |
| `pysnark_vk`        | 存储验证密钥（Verification Key）    |
| `pysnark_schedule`  | 存储函数调用顺序，用于调度执行       |

Sources: [examples/cube.py](), [pysnark/qaptools/qapsplit.py](), [pysnark/qaptools/runqapgenf.py]()

## 6. 总结

PySNARK 的示例和测试用例为开发者提供了清晰的 zk-SNARK 使用范例，并确保了工具链在不同后端下的功能一致性。通过 `cube.py` 和 `test.py` 示例，开发者可以快速上手 zk-SNARK 编程；通过 `test_bench.py` 测试套件，可以验证 PySNARK 在不同 zk-SNARK 后端下的行为是否符合预期。

Sources: [examples/cube.py](), [examples/test.py](), [test/test_bench.py](), [pysnark/qaptools/qapsplit.py](), [pysnark/qaptools/runqapgenf.py]()

---

