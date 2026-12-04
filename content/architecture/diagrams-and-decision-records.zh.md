+++
title = "评审人信得过的架构图与决策记录"
description = "如何画出能提前回答问题的云架构图，以及一份轻量的架构决策记录（ADR）模板，用来记录那些你迟早要为之辩护的选择。"
date = 2026-09-26
slug = "diagrams-and-decision-records"
weight = 50
tags = ["architecture", "diagrams", "adr", "documentation"]
+++

架构评审中，大部分工作是靠两份产物完成的：**架构图**，说明你要建的是什么；**决策记录**，说明为什么这么建。两样都做好，会上讨论的就是取舍，而不是考古。

## 架构图 {#diagrams}

### 采用参考架构的画法 {#use-the-reference-architecture-style}

按照云厂商参考架构的风格来画，使用厂商的官方图标。评审人对这套视觉语言非常熟悉，也省得大家争论某个方框到底代表什么。免费工具就够用——draw.io（包括它的 VS Code 扩展）内置了主流云厂商的图标集。

### 给流程编号 {#number-the-flow}

在主路径的每个箭头上标上数字——1、2、3——并在图旁边用一个简短的列表解释每一步。这样评审人就能说“第 4 步，如果……会怎样”，所有人看的都是同一个地方。

### 画出边界 {#draw-the-boundaries}

大多数安全和网络问题，其实都是关于边界的问题。把边界画出来：

| 边界 | 为什么重要 |
| --- | --- |
| 互联网 · 你的公司 · 本地数据中心 | 暴露了什么，哪些东西跨越了边界 |
| 其他云 · 合作伙伴 · SaaS | 你依赖谁，以及如何连接 |
| 账号 · 区域 | 爆炸半径、数据驻留、灾备 |
| 网络 · 可用区 · 子网（公有/私有） | 可达性和高可用 |
| 设备 · 用户 | 每个流程实际上由谁发起 |

### 一张图做不了所有事 {#one-diagram-cant-do-everything}

我要的是一小套图，而不是一张大海报：

1. **核心方案**——带编号的请求和数据流。
2. **构建与部署**——从提交代码到生产环境。
3. **可用性、备份与恢复**——什么会故障切换到哪里，什么从哪里恢复。
4. **供应商或合作伙伴的生命周期**——如果相关的话，他们的更新是怎么到你这里的。

{{< callout "key" >}}
如果某个横切关注点——密钥、告警、备份、成本——在任何一张图或任何一页文档里都找不到，评审人就会认为它还没被设计过。通常他们是对的。
{{< /callout >}}

## 决策记录 {#decision-records}

**架构决策记录（Architecture Decision Record，ADR）**是一份简短的文档，记录一个重要决策：你选了什么、没选什么，以及为什么。写起来成本很低，但一年后有人问“我们当初到底为什么要……？”时——问的人往往就是你自己——它能帮你省下好几个小时。

每当你在几个真实的选项之间做选择时，就写一份：数据库、计算阶梯上的哪一级、供应商、集成方式，或者一个你打算以后再修复的妥协。

### 模板 {#a-template}

```markdown
# ADR-NNN: <short decision title>

- Status: proposed | accepted | superseded by ADR-MMM
- Deciders: <roles, not just names>
- Date: YYYY-MM-DD

## Context and problem
What forces are at play? What question are we answering?

## Decision drivers
- e.g. time to deliver, team skills, cost, risk, compliance

## Options considered
1. Option A
2. Option B
3. Option C

## Decision
We chose <option>, because <the drivers it satisfies best>.

### Positive consequences
### Negative consequences (and how we'll live with them)

## Pros and cons of each option
### Option A
- Good, because …
- Bad, because …
```

### 让 ADR 真正有用的几个技巧 {#tips-that-make-adrs-useful}

- **写上你否决掉的选项。** 正是这些被否决的选项，才能防止同样的争论再来一遍。
- **先列出决策驱动因素，再写决策。** 这能让选择保持诚实。
- **用新记录取代，而不是修改旧记录。** 决策变了，就写一份新记录，并链接到旧的那份。历史本身就是价值所在。
- **记录妥协时附上日期。** “我们暂时先跑在服务器上”是一个决策；“……并在第三季度前迁移到无服务器容器”才让它成为一个计划。

## 分两档给出建议 {#recommendations-in-two-tiers}

我写评审结论时，建议通常分成两档：

- **首选方案**——假如没有任何掣肘，我们想要的目标架构。
- **过渡方案**——团队现在就能交付的一步，常常是“先原样跑在托管计算上”，它朝首选方案前进，又不耽误交付。

如果有几个候选服务，我会**按评估顺序**把它们列出来，托管程度最高、最便宜的排在最前——这样团队会停在第一个能用的方案上，而不是第一个自己熟悉的方案上。

## 目标态文档 {#the-target-state-document}

团队做出选择之后，要写一份**目标态架构文档**——把达成一致的架构、架构图和决策放在一处——并在开工之前获得批准。只有发生重大变化时，才需要回来再评审。把它连同其他所有材料一起，按版本存放在一个固定、好找、并且关联到工作项的位置。

相关阅读：[如何准备架构评审](/zh/architecture/prepare-for-an-architecture-review/)。
