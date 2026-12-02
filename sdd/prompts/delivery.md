# 交付确认

当前状态是 `PR_READY`：实现、验证和 `PR_BODY.md` 都已完成，但**还没有创建 PR**。

1. 检查 `PR_BODY.md` 是否包含 `Context`、`Implementation`、`Testing`、
   `How to Verify`，以及 Spec 文件、Spec Item 和 AC 验证清单。
2. 检查每条结论是否能指到 Spec/AC、文件路径或 `verification-evidence.jsonl`；
   “信息不足/未验证”段落必须保留，不能补写推测。
3. 不要创建 PR，不要 push 默认分支，不要调用 `sdd merge`。
4. 把 `PR_BODY.md` 和验证结果交给人类，等人类运行：

```powershell
python -m sdd merge --spec <spec> --human --evidence "交付已确认"
```

5. 人类确认后，状态变为 `MERGED`，再按 `next.action=open_pr` 创建 PR。
