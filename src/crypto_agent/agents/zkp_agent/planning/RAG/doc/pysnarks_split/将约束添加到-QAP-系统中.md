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