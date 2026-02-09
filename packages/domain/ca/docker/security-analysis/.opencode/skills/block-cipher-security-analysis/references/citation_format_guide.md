# 引用格式规范 (Citation Format Guide)

## 正确的引用格式 ✅

### 文内引用 (In-text Citations)

**格式**: `作者 (年份) 描述 [编号].`

**示例**:
```markdown
Biham 和 Shamir (1991) 首次提出了差分密码分析方法 [1]。

Matsui (1993) 提出的线性密码分析是首个成功攻击完整DES的方法 [2]。

多位研究者 [3, 4, 5] 对AES进行了深入的安全性分析。
```

### 参考文献列表 (Bibliography)

**格式**: `[N] 作者. (年份). 标题. 发表于 *会议/期刊* (页码). 出版社.`

**示例**:
```markdown
## 9. 参考文献 (References)

[1] Biham, E., & Shamir, A. (1991). Differential Cryptanalysis of DES-like Cryptosystems. *Journal of Cryptology*, 4(1), 3-72.

[2] Matsui, M. (1993). Linear Cryptanalysis Method for DES Cipher. In *EUROCRYPT 1993*, LNCS 765 (pp. 386-397). Springer.

[3] Daemen, J., & Rijmen, V. (2002). *The Design of Rijndael: AES - The Advanced Encryption Standard*. Springer.
```

## 错误的引用格式 ❌

### 不要使用 DBLP 记录 ID

**错误示例**:
```markdown
❌ Biham & Shamir (1991) [BihamS91]
❌ Matsui (1993) [conf/eurocrypt/Matsui93]
❌ Phan (2004) [7122521]  ← DBLP 内部 ID
❌ Keliher (2004) [7151864]  ← DBLP 内部 ID
```

**为什么错误**:
- `[BihamS91]` 是 BibTeX 引用键，不是编号
- `[conf/eurocrypt/Matsui93]` 是 DBLP 路径
- `[7122521]` 和 `[7151864]` 是 DBLP 数据库内部记录 ID
- 读者无法从这些标识找到对应的参考文献

**正确方式**:
```markdown
✅ Biham & Shamir (1991) 提出了差分密码分析 [1].
✅ Matsui (1993) 提出了线性密码分析 [2].
✅ Phan (2004) 首次攻击了7轮AES [3].
```

### 不要在文中使用完整引用

**错误示例**:
```markdown
❌ Biham, E., & Shamir, A. (1991). Differential Cryptanalysis of DES-like
   Cryptosystems. Journal of Cryptology, 4(1), 3-72. 这篇论文提出了...
```

**正确方式**:
```markdown
✅ Biham 和 Shamir (1991) 提出了差分密码分析方法 [1]。

## 9. 参考文献
[1] Biham, E., & Shamir, A. (1991). Differential Cryptanalysis...
```

## 完整示例

```markdown
## 3. 差分密码分析详述 (Differential Cryptanalysis)

### 研究概述

差分密码分析由 Biham 和 Shamir (1990) 首次提出 [1]，是针对分组密码的
强大攻击方法。该方法利用明文对的差分在加密过程中的传播特性来恢复密钥。

### 代表性研究

对于 DES，Biham 和 Shamir (1991) 证明了 15 轮 DES 可以用 $2^{47}$
选择明文攻击 [2]，而完整的 16 轮 DES 仍然安全。

后续研究 [3, 4, 5] 进一步改进了差分密码分析技术，包括截断差分、
高阶差分和不可能差分等变体。

## 9. 参考文献 (References)

[1] Biham, E., & Shamir, A. (1990). Differential Cryptanalysis of DES-like
    Cryptosystems. In *CRYPTO 1990*, LNCS 537 (pp. 2-21). Springer.

[2] Biham, E., & Shamir, A. (1991). Differential Cryptanalysis of DES-like
    Cryptosystems. *Journal of Cryptology*, 4(1), 3-72.

[3] Knudsen, L. R. (1994). Truncated and Higher Order Differentials.
    In *FSE 1994*, LNCS 1008 (pp. 196-211). Springer.

[4] Biham, E., Biryukov, A., & Shamir, A. (1999). Cryptanalysis of
    Skipjack Reduced to 31 Rounds Using Impossible Differentials.
    In *EUROCRYPT 1999*, LNCS 1592 (pp. 12-23). Springer.

[5] Lai, X. (1994). Higher Order Derivatives and Differential
    Cryptanalysis. In *Communications and Cryptography* (pp. 227-233).
    Springer.
```

## 引用编号规则

1. **按首次出现顺序编号**: 第一次引用的是 [1]，第二次是 [2]
2. **文中引用与参考文献一致**: [1] 在文中和参考文献中指向同一篇论文
3. **重复引用使用相同编号**: 如果多次引用同一篇论文，使用相同的编号
4. **多篇文献**: 可以使用 [1, 2, 3] 或 [1-3]

## 检查清单

生成报告时，请确保：

- [ ] 所有文内引用使用 [数字] 格式
- [ ] 编号从 [1] 开始，按顺序递增
- [ ] 参考文献列表中的编号与文内引用匹配
- [ ] 没有使用 DBLP 记录 ID（如 [7151864]）
- [ ] 没有使用 BibTeX 键（如 [BihamS91]）
- [ ] 参考文献格式完整（作者、年份、标题、出处）
- [ ] 所有引用都能在参考文献列表中找到

---

**重要提示**: 如果看到报告中出现类似 `[7151864]` 的引用，这是错误的！
应该替换为正确的顺序编号 `[1]`、`[2]` 等。
