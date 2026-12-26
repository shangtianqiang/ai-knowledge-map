# AI 大模型知识地图

> 面向初学者的中文 AI 学习网站：**10 站路线、18 节专题课、123 张知识卡片、40 道自测题、42 个术语**，从“大模型是什么”一步步学到能把 AI 用进工作。

[![在线预览](https://img.shields.io/badge/在线预览-GitHub%20Pages-2B8A3E?style=for-the-badge&logo=githubpages)](https://shangtianqiang.github.io/ai-knowledge-map/)
[![License: MIT](https://img.shields.io/badge/License-MIT-D6409F?style=for-the-badge)](https://opensource.org/licenses/MIT)

**👉 在线访问：[https://shangtianqiang.github.io/ai-knowledge-map/](https://shangtianqiang.github.io/ai-knowledge-map/)**

无需安装、无需注册。也可以把整个仓库下载到本地，双击 `index.html` 离线阅读。学习进度只保存在读者自己的浏览器里。

## 网站里有什么

- **学习路线**：10 站，从基础概念到实际应用，每站都有专题课或知识卡片。
- **专题课**：18 节，每节约 6 分钟，配演示、常见问题和来源链接。
- **知识卡片**：123 张，每张讲清一个概念，支持全文搜索。
- **自测**：每站 4 题，答错会指出该回去看哪一课或哪张卡片。
- **术语速查**：42 个词，按主题分类。

## 学习路线

| 站 | 主题 | 专题课 |
|:---:|:---|:---|
| 01 | 看懂大模型 | [大模型](lessons/什么是大模型.html) |
| 02 | 学会提问 | [思维链](lessons/什么是思维链.html)、[Prompt 工程](lessons/什么是Prompt工程.html)、[幻觉](lessons/什么是幻觉.html) |
| 03 | 给它资料 | [RAG](lessons/什么是RAG.html) |
| 04 | 让它动手 | [AI Agent](lessons/什么是Agent.html)、[Skill](lessons/什么是Skill.html)、[MCP](lessons/什么是MCP.html) |
| 05 | 把 Agent 做可靠 | [Agent Harness](lessons/什么是AgentHarness.html)、[DeepSeek Harness](lessons/什么是DeepSeekHarness.html)、[飞书 CLI](lessons/什么是飞书CLI.html)、[记忆](lessons/什么是记忆.html)、[多智能体](lessons/什么是多智能体.html) |
| 06 | 定制与降本 | [微调](lessons/什么是微调.html) |
| 07 | 看图、听声、进入现实 | [多模态](lessons/什么是多模态.html) |
| 08 | 评测与安全 | [提示注入](lessons/什么是提示注入.html) |
| 09 | 用到工作里 | [AI 工具怎么选](lessons/什么是AI工具选择.html)、[FDE 前沿部署工程师](lessons/什么是FDE.html) |
| 10 | 工程底座（选修） | 只有知识卡片 |

## 目录结构

```
ai-knowledge-map/
├── index.html      首页：路线、起点、术语
├── 知识卡片.html    全部知识卡片与搜索
├── 自测.html        每站自测
├── 404.html        找不到页面时显示；旧的课程网址会自动跳到 lessons/
├── lessons/        18 节专题课，一课一个网页
├── assets/         图片
├── data/           路线、卡片、题目、术语、图标数据
├── tools/          生成网页的脚本和模板
└── docs/           维护说明
```

网页都是静态 HTML，样式和脚本写在页面里，没有外部依赖。要更新内容，看[维护说明](docs/维护说明.md)。

## 内容来源与免责声明

- 内容整理自官方文档、公开论文、权威媒体和个人学习笔记，专题课页底列出了来源。
- 本项目是独立学习指南，与所提及的各家公司没有关联，也不构成任何背书。
- AI 领域变化很快，部分内容可能过时，请以官方信息为准。发现错误欢迎提交 Issue。

## 关注作者

全网同名「**大话数据分析**」，分享数据、分析与 AI 实战：

- **GitHub**：[shangtianqiang](https://github.com/shangtianqiang)
- **知乎**：[@大话数据分析](https://www.zhihu.com/people/xin-cheng-jiu-meng-98)
- **小红书**：[大话数据分析](https://www.xiaohongshu.com/user/profile/609ff36a0000000001007360)
- **今日头条**：[大话数据分析](https://www.toutiao.com/)
- **CSDN**：[大话数据分析](https://blog.csdn.net/weixin_42684533)
- **微信公众号**：「大话数据分析」（点击首页或专题课页脚的微信图标，可扫码关注）

## License

本项目基于 [MIT License](https://opensource.org/licenses/MIT) 开源，欢迎学习、转载与二次分发，请注明出处。

---

<p align="center">如果这个项目对你有帮助，欢迎点一个 ⭐ Star，这是对我最大的鼓励。</p>
