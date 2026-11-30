## 变更类型 | Change Type

- [ ] 框架规则修改（`collaboration/README.md`、`TPM.md` 等）Framework rules
- [ ] 模板修改（`templates/` 下文件）Templates
- [ ] 实践案例新增 / 更新 Practice cases
- [ ] 文档 / 注释修正 Docs / comments
- [ ] 工具脚本 Tooling scripts

## 变更检查清单 | Checklist

- [ ] 已确认改动遵循**最小改动原则**，不涉及无关部分 Minimal changes only
- [ ] 模板修改不破坏下游文件格式（占位符一致、命名规范一致）Templates don't break downstream format
- [ ] 新规则或字段对已有项目**向后兼容** New rules are backward-compatible
- [ ] 涉及 `collaboration/` 文件时，已确认语言面向 **Agent 读者**（非人类营销语言）Language targets Agent readers
- [ ] 实践案例中不包含密钥、内部 URL 等敏感信息 No secrets in practice cases
- [ ] 工具脚本修改：已同步三副本（`collaboration/scripts/` → `collaboration_en/scripts/`、`collaboration-live/scripts/`），且 `python -m unittest discover -s tests` 全部通过 Script copies synced + tests green

## 关联 Issue | Linked Issue

Closes #

## 变更说明 | Description

简要描述改了什么、为什么。Briefly describe what changed and why.
