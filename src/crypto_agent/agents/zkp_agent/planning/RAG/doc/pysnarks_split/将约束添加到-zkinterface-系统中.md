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