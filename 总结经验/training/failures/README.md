# 失败案例库

按 `<category>/<slug>.md` 归档，命名 `FAIL-YYYYMMDD-<slug>.md`，从 `training/templates/failure.md` 创建。

- 失败分类枚举：`F-READ`、`F-KNOW`、`F-HYP`、`F-TOOL`、`F-ENV`、`F-VERIFY`、`F-TIME`、`F-HINT`、`F-REPRO`；
- 写事实、证据、5 Whys、反事实与一条最小改进行动；
- 不嘲讽、不归因于不可改变的因素；不写“下次注意”之类空话；
- 周期性回看并回填 `recurrence_count`，在评测记录中报告失败复发率；
- 未解/放弃的记录也应留下失败案例并关联 `session_id`。
