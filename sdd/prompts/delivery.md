# 交付确认

当前状态是 `PR_READY`：实现、验证和 `PR_BODY.md` 都已完成，但**还没有创建 PR**。

1. 检查 `PR_BODY.md` 是否包含 `Context`、`Implementation`、`Testing`、
   `How to Verify`，以及 Spec 文件、Spec Item 和 AC 验证清单。
2. 检查每条结论是否能指到 Spec/AC、文件路径或 `verification-evidence.jsonl`；
   “信息不足/未验证”段落必须保留，不能补写推测。
3. 不要创建 PR，不要 push 默认分支。
4. 先展示交付范围摘要、验证结论和 `PR_BODY.md` 要点，然后运行：

```powershell
python -m sdd merge --spec <spec> --request --json
```

5. 把返回的口令和有效期发给人类，例如
   “请在对话里回复：确认 7K2M-9QX4（30 分钟内有效）”。
6. 等人类在对话里回复口令后运行：

```powershell
python -m sdd merge --spec <spec> --confirm <code> --evidence "<用户原话>"
```

7. 不要自行生成、猜测或复用口令；确认后状态变为 `MERGED`，再按
   `next.action=open_pr` 创建 PR。
