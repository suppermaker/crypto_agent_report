# 🔧 重要提示：避免速率限制

## 搜索策略

为了避免触发 API 速率限制，skill 在执行时应该：

1. **优先使用本地资源**
   - 先检查 `references/papers/{cipher}/` 目录
   - 如果有本地论文摘要，直接使用
   - 减少对外部 API 的依赖

2. **控制请求频率**
   - 在连续 WebFetch 调用之间添加延迟（2-3秒）
   - 不要在短时间内发起超过 3-4 个请求
   - 批量搜索而不是单个论文搜索

3. **使用 WebSearch 而非 WebFetch**
   - WebSearch 比 WebFetch 更稳定
   - 优先用 `WebSearch("SM4 cryptanalysis DBLP")`
   - 只在需要详细信息时才用 WebFetch

4. **错误处理**
   - 如果遇到速率限制，使用已有的本地参考资料
   - 不要重试失败的请求

## 示例：正确的搜索顺序

```
1. Read("references/papers/SM4/*.md")  ← 先读本地
   ↓ 如果本地没有
2. WebSearch("SM4 differential cryptanalysis")  ← 用 WebSearch
   ↓ 等待 2-3 秒
3. WebSearch("SM4 linear cryptanalysis")
   ↓ 只在必要时
4. WebFetch(特定 DBLP 链接) - 仅用于关键论文
```

---

**添加日期**: 2026-02-01
**原因**: 防止 API 速率限制错误
