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