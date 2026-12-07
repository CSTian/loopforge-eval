# SB-05 (sphinx-doc__sphinx-8269) — notes

## 决策
- `sphinx/builders/linkcheck.py`：在锚点检查分支里 `requests.get()` 之后先
  `response.raise_for_status()`，HTTP 错误（404/500…）不再被当成“锚点不存在”。
- 新增测试根 `tests/roots/test-linkcheck-anchor-error/`（conf.py + links.txt）与
  `tests/test_build_linkcheck.py::test_linkcheck_reports_http_error_instead_of_missing_anchor`
  （用 `response.raw = io.BytesIO(...)` 注入假响应，不发真实网络请求）。

## 显式假设
- 只在锚点检查分支加 `raise_for_status()`；无锚点的普通分支已由
  `requests`/`check_uri` 的既有状态码逻辑处理。

## 证据
- red：`Anchor 'section' not found`（`evidence/01-tests.txt`）
- green：1 passed
- 回归：`tests/test_build_linkcheck.py` → 3 failed / 3 passed；**同一组 3 个失败
  在 base commit（`git checkout -- sphinx/builders/linkcheck.py`）上完全一致**
  （`test_defaults` / `test_defaults_json` / `test_anchors_ignored`，均访问
  google.com），属沙箱网络限制，非回归；`evidence/05-regression.txt` 里有集合 diff。

## 风险
- 这 3 个网络依赖用例在任何离线环境都会失败；若隐藏 PASS_TO_PASS 含它们，需在
  联网环境复跑才能判定。
- 未跑 sphinx 全量测试。
