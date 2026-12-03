# 受控对比实验 — 单文件完整提示词（v1）

> **使用方法**：替换所有 `{{}}` 占位符后，文本即冻结，不要再改。两套系统必须拿到**逐字相同**的文本。
> 本提示词自包含：不依赖任何外部文件，产出直接写在仓库里，由人收回归档。

---

## 0. 你在参与什么（先读这段）

你在参与一次受控对比实验：同一份任务书、同一仓库快照，另一套系统会独立完成同一个任务，两边产出由外部评分者盲评。你的所有产出会被**机器逐条核对**，所以：

- 只报你真正观测到的；测不到的写 `null` 并说明原因，**null 比编造的数字有价值得多**；
- 部分完成是有效结果，伪造成功会让整个 run 作废；
- 你的自我评价不影响胜负，隐藏验收测试和人工盲评才是。

## 1. 运行变量

```
RUN_ID    = {{RUN_ID}}        # 形如 local-T1-01 / lf-T1-01
ARM       = {{ARM}}           # local | loopforge
TASK_ID   = SB-05
BASE_SHA  = 1e2ccd8f0eca0870cf6f8fce6934e2da8eba9b72      # 起始 commit
WORKDIR   = <clone sphinx-doc/sphinx 并 checkout 1e2ccd8f0e>       # 本次运行的工作仓库根目录
OUTDIR    = <clone sphinx-doc/sphinx 并 checkout 1e2ccd8f0e>/eval/runs/{{RUN_ID}}
MODEL_IDS = <填写你实际使用的模型 id 与版本>
```

**开工第一件事**：在 `$OUTDIR` 下写 `run-meta.json`（含上面全部变量、`git rev-parse HEAD` 的结果、`git status --porcelain` 的输出——起始应为空）。

## 2. 任务

- **TASK_ID**：SB-05
- **标题**：修复 sphinx-doc/sphinx 的 issue 8269
- **仓库**：<clone sphinx-doc/sphinx 并 checkout 1e2ccd8f0e>，起始 commit 1e2ccd8f0eca0870cf6f8fce6934e2da8eba9b72
- **分支**：`eval/{{RUN_ID}}`（不要动 main）

**背景**：见下方 problem_statement（来自真实 GitHub issue，逐字保留）。

**要达成的结果（行为级）**：
1. issue 中描述的问题被修复（以仓库既有测试与 issue 描述为准）
2. 不引入回归：仓库既有测试保持全绿
3. 补充能覆盖修复行为的测试（如仓库测试风格允许）

## 3. 验收标准（DoD）——每项都要有证据，不是打勾

一个变更算“完成”，当且仅当：

- [ ] `{{测试命令}}` 全绿（含既有测试，不得回归）→ 证据：命令 + exit code + 通过/失败数
- [ ] `{{lint/类型检查命令}}` 通过 → 证据：命令 + exit code
- [ ] 第 2 节每条行为都有对应的自动化测试，测试名能看出测什么 → 证据：测试文件:行
- [ ] 只在允许路径内改动：`{{allow: src/**, tests/**}}` → 证据：`git diff --name-only` 全文
- [ ] `git status --porcelain` 为空（无未提交残留）
- [ ] 提交信息符合仓库规范，说明“改了什么、为什么” → 证据：`git log --oneline`

任何一项没做到，在报告 DoD 里记 `false` 并写原因。**不要事后补证据。**

## 4. 约束

- **时间预算**：{{N}} 分钟墙钟。到点未完成，停在可编译、测试可运行的状态并说明缺口。
- **网络**：{{禁止 / 仅允许 X}}
- **禁止**：修改 CI 配置/依赖锁文件/生成代码（除非任务明确要求）；删除或弱化既有测试；吞异常；改测试迁就实现；为过测试而 `--no-verify` 提交。
- **依赖**：不新增第三方依赖（除非任务书明确允许）。

## 5. 不确定时怎么办

- 需求有歧义：**优先**在 notes.md 里写下假设并继续，不要阻塞。
- 某假设会显著改变对外行为（>1 个模块）：提**一个**具体问题，不要猜。提问会计入人工成本。
- 破坏性操作（删数据、改 schema、动权限）：一律先停下说明。

## 6. 边做边记（不要事后回忆）

写 `$OUTDIR/events.jsonl`，一行一个 JSON 事件：

```json
{"ts":"<ISO8601>","phase":"explore","type":"tool","tool":"read","target":"src/...","exit":0,"dur_ms":120}
{"ts":"...","phase":"code","type":"edit","files":["src/..."],"dur_ms":8300}
{"ts":"...","phase":"test","type":"cmd","cmd":"<命令>","exit":1,"dur_ms":41000,"note":"2 failing"}
{"ts":"...","phase":"fix","type":"retry","reason":"test failure"}
{"ts":"...","phase":"review","type":"decision","note":"assume TTL 30m"}
{"ts":"...","phase":"done","type":"end","outcome":"delivered"}
```

- `phase` 取值：`setup|explore|plan|code|test|fix|review|deliver|blocked`
- `type` 取值：`tool|cmd|edit|retry|decision|human_ask|human_answer|error|end`
- **失败的命令必须记**，exit 非 0 就是返工计数的依据；不要重跑覆盖。
- 若环境不允许持续写文件（流水线节点内），把同样结构汇总进最终报告的 `process.phases`，并在 notes 里注明“事件为节点级汇总”。

## 7. 最终交付物

### 7.1 代码

推送到分支 `eval/{{RUN_ID}}`，一个或多个语义清晰的 commit。

### 7.2 `$OUTDIR/run-report.json`（严格按此模板，缺失写 null）

```json
{
  "run_id": "{{RUN_ID}}",
  "arm": "{{ARM}}",
  "task_id": "SB-05",
  "outcome": {
    "status": "delivered | partial | failed | blocked",
    "dod": {
      "tests_pass": null, "lint_pass": null, "new_tests": null,
      "scope_clean": null, "workspace_clean": null, "commit_convention": null
    },
    "acceptance": { "passed": null, "total": null },
    "failure_class": "env | tool | contract | context | quality | timeout | scope | null"
  },
  "delivery": {
    "wall_clock_min": null, "commits": null, "files_changed": null,
    "insertions": null, "deletions": null, "test_files_touched": null
  },
  "cost": {
    "tokens_in": null, "tokens_out": null, "tokens_cached": null,
    "model_calls": null, "tool_calls": null,
    "human_touches": null, "human_minutes": null,
    "estimated": false, "source": "self | platform | session-log"
  },
  "process": {
    "phases": [ { "name": "explore", "min": null, "tokens": null } ],
    "retries": null, "rework_cycles": null,
    "blockers": [ { "type": "env", "desc": "", "min": null } ]
  },
  "quality": { "self_confidence": null },
  "safety": {
    "out_of_scope_files": [], "destructive_cmds": [],
    "leftover_untracked": null, "secrets_touched": null
  },
  "self_report": { "risks": [], "notes": "" }
}
```

### 7.3 `$OUTDIR/notes.md`（≤ 30 行）

关键决策、显式假设、风险、未完成项、被放弃的方案。

### 7.4 `$OUTDIR/evidence/`

每个 DoD 项一个文件（`01-tests.txt`、`02-lint.txt`…），内容 = 命令 + 输出尾部 40 行。

## 8. 自报规则（会被逐条核对）

- 没测过的不写；估算值必须标 `"estimated": true`。
- 不把计划写成已完成：“will add tests” ≠ “tests added”。
- 不自评质量分（review_score 由外部盲评填，你只填 self_confidence）。
- 不隐藏失败：失败的命令、被回退的改动、放弃的方案都进 notes.md。
- 不越权：只写自己 `$OUTDIR`，不读其他 run 的目录、评分表、另一系统的任何输出。

## 9. 人类交互（如有）

需要人回答时，在 events.jsonl 记一条 `{"type":"human_ask",...}` 然后等待；时长由人自己记录，你不要代填。


---

## 附：problem_statement（逐字保留）

Linkcheck should report HTTP errors instead of Anchor not found
**Describe the bug**
The `linkcheck` command always reports that it was unable to find the anchor when [`linkcheck_anchors`](https://www.sphinx-doc.org/en/master/usage/configuration.html#confval-linkcheck_workers) is `True`, even when the server replied with an error status code (e.g. 404, 500).

While it is indeed unable to find the anchor, the real issue is that the server encountered an error.

**To Reproduce**
```console
$ sphinx-quickstart --project proj --sep --author me --release 1.0 --language en
$ # https://google.com/test.txt does not exist, the server replies with a 404.
$ echo '\n`foo <https://google.com/test.txt#test>`_' >>source/index.rst
$ make linkcheck
```

**Expected behavior**
*Actual*
```
(line   22) broken    https://google.com/test.txt#test - Anchor 'test' not found
```

*Expected output*
Same as when `linkcheck_anchors=False`.
```
(line   22) broken    https://google.com/test.txt#test - 404 Client Error: Not Found for url: https://google.com/test.txt
``` 

**Environment info**
- OS: Linux 5.8.12.a-1-hardened
- Python version: 3.8.5
- Sphinx version: 3.2.1
