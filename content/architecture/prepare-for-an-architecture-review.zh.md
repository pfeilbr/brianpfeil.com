+++
title = "如何准备架构评审"
description = "带什么去参加云架构评审，才能一次会议搞定而不是三次：准入条件、评审人需要的架构图、常被遗忘的横切关注点，以及如何处理悬而未决的问题。"
date = 2026-09-26
slug = "prepare-for-an-architecture-review"
weight = 20
tags = ["architecture", "architecture-review", "diagrams", "career"]
+++

大多数开砸了的架构评审，砸的原因都一样：团队带着一个好设计，却讲了一个不完整的故事。评审人花一个小时去发现漏洞，而不是讨论取舍，最后大家只好再约第二次会。

下面是我会对任何准备评审的团队说的话。这些都不针对某一家公司；无论在哪里，评审人想弄清楚的都是这些。

{{< diagram >}}
<svg viewBox="0 0 720 120" role="img" aria-label="评审流程：预读材料、评审、建议、目标态文档、构建">
  <g font-size="13" font-family="inherit" text-anchor="middle">
    <rect x="4" y="30" width="120" height="56" rx="10" fill="var(--dg-fill)" stroke="var(--dg-line)"/>
    <text x="64" y="55" fill="currentColor" font-weight="600">预读材料</text>
    <text x="64" y="73" fill="var(--dg-muted)" font-size="11">文档 + 架构图</text>
    <rect x="152" y="30" width="120" height="56" rx="10" fill="var(--dg-fill)" stroke="var(--dg-line)"/>
    <text x="212" y="55" fill="currentColor" font-weight="600">评审</text>
    <text x="212" y="73" fill="var(--dg-muted)" font-size="11">提问、比较方案</text>
    <rect x="300" y="30" width="120" height="56" rx="10" fill="var(--dg-fill)" stroke="var(--dg-line)"/>
    <text x="360" y="55" fill="currentColor" font-weight="600">建议</text>
    <text x="360" y="73" fill="var(--dg-muted)" font-size="11">首选 + 过渡</text>
    <rect x="448" y="30" width="120" height="56" rx="10" fill="var(--dg-accent-fill)" stroke="var(--dg-accent)"/>
    <text x="508" y="55" fill="currentColor" font-weight="600">目标态</text>
    <text x="508" y="73" fill="var(--dg-muted)" font-size="11">已批准的文档</text>
    <rect x="596" y="30" width="120" height="56" rx="10" fill="var(--dg-fill)" stroke="var(--dg-line)"/>
    <text x="656" y="55" fill="currentColor" font-weight="600">构建</text>
    <text x="656" y="73" fill="var(--dg-muted)" font-size="11">重大变更时再评审</text>
  </g>
  <g stroke="var(--dg-line)" stroke-width="1.5" fill="none" marker-end="url(#arr1)">
    <path d="M124 58h26M272 58h26M420 58h26M568 58h26"/>
  </g>
  <defs><marker id="arr1" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 10 5 0 10z" fill="var(--dg-line)"/></marker></defs>
</svg>
{{< /diagram >}}

## 1. 满足准入条件 {#1-meet-the-entry-criteria}

在看任何一张架构图之前，评审人想先知道五件事。缺了哪一件，他们第一个问的就是它。

| 要带上的 | 为什么要问 |
| --- | --- |
| **业务需求和一份简短的执行摘要** | 每一个取舍，都要对照这个系统*是为了什么*来判断。 |
| **拟议的架构** | 这不用多说——但要用架构图，而不是大段文字（见下文）。 |
| **是否受监管** | 会改变所需的控制措施、证据，有时还会改变区域。 |
| **数据分级** | 决定了加密、访问控制、保留期限和日志。 |
| **业务关键程度** | 决定了可用性目标，以及到底需不需要灾备。 |

## 2. 带上评审人看得懂的架构图 {#2-bring-diagrams-reviewers-can-read}

好的架构图能在问题被提出之前就给出答案。按云厂商参考架构的风格来画，给主流程的每一步编号，并画出边界：互联网、你的公司、本地数据中心、其他云、合作伙伴和 SaaS；账号、区域、网络、可用区和子网；设备和用户。

一张图展示不了所有东西。我会要四张：

1. **核心方案**——请求和数据流，带编号。
2. **构建与部署**——流水线，从提交代码到生产环境。
3. **可用性、备份与恢复**——什么会故障切换到哪里。
4. **供应商或合作伙伴的生命周期**（如果有的话）——谁发布更新，更新又是怎么到达的。

更多内容见[评审人信得过的架构图与决策记录](/zh/architecture/diagrams-and-decision-records/)。

## 3. 覆盖横切关注点 {#3-cover-the-cross-cutting-concerns}

这些是团队最常漏掉的话题，每一项都可能让你被打回去。把表里每一行的答案，都写在某一页文档或某一张图上。

| 关注点 | 背后的问题 |
| --- | --- |
| 基础设施即代码 | 整个系统能否从一个代码仓库重建出来？ |
| CI/CD | 每次提交时会发生什么？ |
| IAM，按组件划分 | 每个组件能做什么，并且仅限于此？ |
| 密钥 | 放在哪里，会不会轮换？ |
| 应用配置 | 存放在哪里，如何安全地变更？ |
| 日志、指标、告警 | 出故障时谁会知道？ |
| 备份 | 备份了什么、多久一次，恢复演练做过没有？ |
| 自愈 | 哪些东西无需人工就能恢复？ |
| 灾难恢复 | 恢复时间目标和恢复点目标是多少，你打算如何达到。 |
| 版本管理 | API、数据结构、制品。 |
| 审计 | 有哪些证据，放在哪里？ |
| 成本 | 包括闲置成本和数据传输费用。 |

## 4. 标出每个服务的状态 {#4-mark-every-services-status}

如果你们组织维护着一份已批准的云服务清单，就在架构图上把每个服务标注为**已批准**、**有条件批准**、**未批准**或**尚未申请**，并带上一份缺口清单。这能把一种模糊的担心（“我们能用那个吗？”）变成一项可跟踪的待办事项。

## 5. 为任何非托管的部分给出理由 {#5-justify-anything-that-isnt-managed}

凡是没有完全托管、不是按用量付费的东西，评审人都会推着它往阶梯上走：服务器往容器走，容器往无服务器走，自定义代码往托管服务走。这没问题——有时确实有真实的理由。但要准备好证明你对自己的工作负载了如指掌：它的流量形态、它的状态、它的运行时、它的限制。“我们一直都是跑在虚拟机上的”不算理由。

## 6. 带着决策离开，而不只是笔记 {#6-leave-with-decisions-not-just-notes}

- 准备一个**共享的“问题停车场”**，存放会上没人答得上来的问题，再建一个聊天频道用于后续跟进，免得会议卡住。
- 预期会收到**分两档的建议**：首选的目标方案，以及一个你现在就能交付、通往目标的过渡步骤。
- 选定方案之后，写出**目标态架构文档**，并在开工*之前*获得批准。只有发生重大变化时，才需要回来再评审。
- 把重大选择记录成[架构决策记录](/zh/architecture/diagrams-and-decision-records/#decision-records)。
- 把每一份产物按版本存放在一个固定、好找的位置，并关联到跟踪这项工作的工单。

{{< callout "key" >}}
你的架构图和文档越完整地记录了达成一致的架构，最终建出来的东西就越可能与之相符。这正是整件事的意义所在。
{{< /callout >}}

## 发出会议邀请之前 {#before-you-send-the-invite}

- [ ] 执行摘要、业务需求、监管情况、数据分级、关键程度
- [ ] 核心方案、CI/CD、可用性/灾备，以及（如相关）供应商架构图，都已编号并画出边界
- [ ] 上表中每个横切关注点都有答案
- [ ] 每个服务都标注了审批状态；缺口已列出
- [ ] 每个非托管、非按用量付费的部分都有理由
- [ ] 一份包含闲置成本和数据传输费用的成本估算
- [ ] [评审检查清单](/zh/architecture/architecture-review-checklist/)已逐条作答
