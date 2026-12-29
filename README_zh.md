# 一人市场团队的 AI Skills

把总部一份英文报告，变成中国客户的线索：四个 AI Skill，从翻译一直做到把邮件发给对的人。

```text
英文报告  →  中文材料  →  公开文章  →  被 AI 引用  →  发给对的人
          doc-localization  report-to-article  geo-publishing  email-list-builder
```

外企很少缺内容，难的是让内容在本地市场起作用，而且往往只有很小的团队。只做翻译不够：用词读着别扭，读者看完就走，国内的 AI 助手看的是另一套平台，邮件发给了库里所有人。

| 步骤 | 常见的难处 | 这个 Skill 怎么做 |
|---|---|---|
| 1. [`doc-localization`](skills/doc-localization/) | 术语前后不一，中文放进去版式就乱 | 以一份行业词表为准，保留原版式，逐页检查 |
| 2. [`report-to-article`](skills/report-to-article/) | 文章有人看，却没人留下联系方式 | 先规划三步：文章、摘要、演示，[每一步都留好下一步的理由](skills/report-to-article/references/next-step.md) |
| 3. [`geo-publishing`](skills/geo-publishing/) | 同一篇文章到处发，AI 还是不引用 | 每篇只答一个真实问题，发到[各家 AI 常看的平台](skills/geo-publishing/references/china-platforms.md)，再测 AI 怎么说 |
| 4. [`email-list-builder`](skills/email-list-builder/) | 群发了一大批，真正相关的没几个 | 先为主题[画出产业链](skills/email-list-builder/references/topic-map.md)，再找上面的公司 |

每个 Skill 也可以单独用，换个市场也行：把词表、平台和目标客户换成自己的。

内容来自我在一家 B2B 数据公司的日常市场工作。公司信息已全部去除，示例都用虚构公司。

## 为什么做成 Skill

提示词只帮得上一次。Skill 把经验留了下来，每次都按同一套标准做，换同事、换 AI 工具也能接着用。每个 Skill 里有三样东西：

- **方法**：步骤、可以用的来源、验证过的格式。
- **判断**：什么不能公开，哪几步必须由人来做。
- **质量检查**：一个小脚本，专门找这类工作里代价最大的错误。

运行 `python3 demo.py` 就能看到检查的效果，需要 Python 3.9 或更新版本，不用再装别的。

## 怎么用

1. 选一个最接近你每周工作的 Skill。
2. 安装。Claude Code：把 Skill 文件夹放进项目的 `.claude/skills/` 或 `~/.claude/skills/`；Claude 网页和桌面端：打包上传为自定义 Skill；其他 AI 工具：在 `AGENTS.md` 里写一句按哪个 `SKILL.md` 执行。
3. 填好标着 `CONFIGURE` 的部分：禁用来源、目标客户、词表、发送上限。
4. 正式使用前，跑一遍 [`evals/`](evals/) 里的用例。这些用例会故意引诱 AI 走捷径。

## 做自己的 Skill

- [`docs/playbook.md`](docs/playbook.md)：五步方法，包括怎么把一条规则变成一道检查
- [`docs/task-selection.md`](docs/task-selection.md)：哪些工作值得做成 Skill，哪些应该留给人
- [`docs/team-rollout.md`](docs/team-rollout.md)：带一个团队试用两周的计划，和一场 90 分钟的工作坊
- [`skill-template/`](skill-template/)：空白模板

以上文档为英文。

## 许可

[MIT](LICENSE)
