# 作业 4（加分选做）· 开源贡献 C2 · PR 准备稿

> **状态：草稿，未复现、未提交。** 提 PR 需要你本人登录 GitHub 操作；本稿只把可直接用的目标、正文和补丁写好。
> 依据：课程已查证的 smolagents issue #606 / PR #618（见 `D:/Python/开源贡献记录.md`），
> 并于 2026-12-07 查证官方 `docs/source/en/guided_tour.md` 当前内容。

## 一、选的目标（低风险文档修复）

- 仓库：`https://github.com/huggingface/smolagents`
- 目标文件：`docs/source/en/guided_tour.md`
- 查证结论：
  - 该文件有 `ToolCallingAgent` 小节，也有多智能体（`managed_agents`）示例；
  - 但多智能体示例**只用 `CodeAgent` 当 manager**，而 issue #606 正是 `ToolCallingAgent` 当 manager 时报 `missing task`；
  - 全文**没有出现 `instructions` 参数**，也没有说明它从哪个版本起可用（课程代码 `a_layer_smolagents.py` 第 173–181 行因此用了宽泛 `try/except TypeError` 兜底，会静默丢掉系统提示词）。

## 二、PR 标题与正文（可直接复制）

**标题**：
```
docs: note ToolCallingAgent instructions version and managed_agents compatibility (refs #606, #618)
```

**正文**：
```markdown
### What does this PR do?
Adds a short compatibility note to `docs/source/en/guided_tour.md` next to the
`ToolCallingAgent` / `managed_agents` examples.

### Why?
Two recurring points of confusion when using `ToolCallingAgent` as a manager:

1. `instructions` is accepted only in releases that include PR #618. On older
   releases, `ToolCallingAgent(..., instructions=SYSTEM_PROMPT)` raises
   `TypeError: unexpected keyword argument 'instructions'`, and the docs do not
   state a minimum version. See issue #606 and PR #618.
2. In those older releases, a `ToolCallingAgent` manager with
   `managed_agents=[...]` passes `request` where `MultiStepAgent.__call__`
   expects `task`, producing `missing task` (issue #606). The current
   multi-agent example uses `CodeAgent` as the manager, so it does not show
   this failure mode.

Without the note, teaching codebases pinned to older lab-machine versions fall
back to a broad `try/except TypeError` that silently drops the system prompt.

### Proposed change
Insert the paragraph below after the `ToolCallingAgent` example.

### Checklist
- [ ] Docs-only change; no runtime behaviour changed
- [ ] Links to #606 / #618 verified
- [ ] `git diff --check` clean
```

## 三、建议插入的段落（补丁内容）

```markdown
> **Version compatibility.** The `instructions` argument for `ToolCallingAgent`
> is available only in releases that include PR #618; older releases raise
> `TypeError: unexpected keyword argument 'instructions'`. Also, using a
> `ToolCallingAgent` as a manager with `managed_agents=[...]` on those releases
> can raise `missing task` because the prompt uses `request` while
> `MultiStepAgent.__call__` expects `task` (issue #606). If you cannot upgrade,
> use `CodeAgent` as the manager as in the multi-agent example above, or pin a
> version that includes #618.
```

## 四、可选加分：补一个回归测试

在 `tests/` 下对应 agent 的测试文件中加一条：用 `ToolCallingAgent` 作为 manager、`managed_agents=[web_agent]` 构造并调用，断言不抛 `TypeError: ... missing task`（**提交前先确认测试文件路径与当前测试框架**）。本稿未在本机安装 smolagents，故未复现。

## 五、备选路线：继续 C1 issue

若不想发 PR，可直接把 `D:/Python/开源贡献记录.md` 第二节的 issue 草稿提交到
`https://github.com/huggingface/smolagents/issues/new/choose`。提交前把 `api_key="..."` 保持占位符，不要填真实密钥。

## 六、提交清单

| 项 | 状态 |
|---|---|
| 找到真实可改的文档缺口并给出补丁 | ✅ 本稿 |
| 本机复现 / 跑测试 | ⬜ 需你安装 smolagents 后确认 |
| 从你本人 GitHub 账号发 PR 或 issue | ⬜ 需你本人操作 |
| 把 PR / issue 链接记入《开源贡献记录》并 push | ⬜ 需你本人操作 |
