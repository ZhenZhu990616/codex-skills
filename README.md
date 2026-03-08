# codex-skills

这是一个用于分享 Codex skills 的仓库，内容来自本地 Codex 环境中可见的 skills。

## 仓库结构

- `skills/`：从 `~/.codex/skills` 复制过来的可见 skills
- `scripts/sync_skills.sh`：把本机 skills 重新同步到这个仓库的脚本

## 同步规则

- 不复制隐藏目录和系统目录
- 不包含运行时缓存和模型权重等大文件
- 仓库中已有的 skill 目录会被原地更新

## 使用方法

```bash
./scripts/sync_skills.sh
```
