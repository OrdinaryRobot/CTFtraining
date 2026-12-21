# 辅助索引

`challenges.csv` 是扁平查询索引（一行一题），字段说明见 [memory/data/README.md](../README.md)。表头是权威列；无题目时只有表头是正常的。

- 追加新行前确认 `challenge_id` 唯一，并与 `memory/data/splits/<split>/<category>/<id>/challenge.json` 的 `category`、`difficulty`、`split`、`group_id` 一致。
- 不手工维护互相矛盾的派生统计；如需按题型/难度视图，从 CSV 生成并注明生成时间/来源 commit。
- 提交前运行 `ctf-python tooling\scripts\check_repo.py --strict`。
