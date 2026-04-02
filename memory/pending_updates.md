# Pending Memory Updates

这里只放“候选记忆”，不代表已经成为正式规则。

## 状态说明

- `proposed`：已提炼，等待用户确认
- `approved`：用户已确认，可移入正式记忆
- `rejected`：用户否决，不移入正式记忆

## 录入模板

```md
### 2026-04-02 12:00 | proposed
- source: 用户改文反馈
- target_file: memory/project_profile.yaml
- target_field: hard_constraints
- candidate: 正文不直接点出神话生物专名
- reason: 用户明确要求通过外貌、动作、声音、气味和社会痕迹暗示
- user_confirmation: pending
```

## 当前候选

暂无。后续由 `tools/writer_kb.py propose-memory` 追加。
