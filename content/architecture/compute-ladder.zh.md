+++
title = "计算阶梯：无服务器优先，再往回倒推"
description = "代码该跑在哪里的一个简单优先顺序——SaaS、无服务器、容器、服务器——为什么每往上一级都能卸掉一类工作，以及如何先设计理想版本，只在有真实约束时才往下退。"
date = 2026-09-26
slug = "compute-ladder"
weight = 30
tags = ["architecture", "serverless", "aws", "containers", "lambda"]
+++

当一个团队问“这个该跑在哪里？”时，我不会从他们现有的技术栈说起。我会从阶梯的最顶端开始，问是什么让我们没法留在那里。

{{< diagram >}}
<svg viewBox="0 0 640 300" role="img" aria-label="计算阶梯：最顶端是 SaaS，其次是无服务器、容器，最底层是服务器。越往上，需要运维的越少。">
  <g font-family="inherit">
    <rect x="150" y="10" width="340" height="56" rx="10" fill="var(--dg-accent-fill)" stroke="var(--dg-accent)"/>
    <text x="320" y="36" text-anchor="middle" font-size="15" font-weight="700" fill="currentColor">1 · SaaS</text>
    <text x="320" y="55" text-anchor="middle" font-size="11.5" fill="var(--dg-muted)">全部由别人替你运行</text>
    <rect x="120" y="80" width="400" height="56" rx="10" fill="var(--dg-fill)" stroke="var(--dg-line)"/>
    <text x="320" y="106" text-anchor="middle" font-size="15" font-weight="700" fill="currentColor">2 · 无服务器与托管服务</text>
    <text x="320" y="125" text-anchor="middle" font-size="11.5" fill="var(--dg-muted)">函数、工作流、队列、托管数据库</text>
    <rect x="90" y="150" width="460" height="56" rx="10" fill="var(--dg-fill)" stroke="var(--dg-line)"/>
    <text x="320" y="176" text-anchor="middle" font-size="15" font-weight="700" fill="currentColor">3 · 容器</text>
    <text x="320" y="195" text-anchor="middle" font-size="11.5" fill="var(--dg-muted)">批处理 → 无服务器容器 → 容器编排</text>
    <rect x="60" y="220" width="520" height="56" rx="10" fill="var(--dg-fill)" stroke="var(--dg-line)"/>
    <text x="320" y="246" text-anchor="middle" font-size="15" font-weight="700" fill="currentColor">4 · 服务器</text>
    <text x="320" y="265" text-anchor="middle" font-size="11.5" fill="var(--dg-muted)">打补丁、扩容、看护，全靠你自己</text>
  </g>
  <g stroke="var(--dg-line)" stroke-width="1.5" fill="none">
    <path d="M610 270V20" marker-end="url(#arr3)"/>
  </g>
  <text x="596" y="150" font-size="11" fill="var(--dg-muted)" text-anchor="middle" style="writing-mode: vertical-rl; text-orientation: upright">运维越来越少</text>
  <defs><marker id="arr3" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 10 5 0 10z" fill="var(--dg-line)"/></marker></defs>
</svg>
{{< /diagram >}}

## 规则 {#the-rule}

**先设计出理想的、托管程度最高的版本。然后一级一级往回退，并且只为一个你说得出名字的约束而退。**

我最常看到的错误恰恰相反：从团队已经在跑的东西出发，只有在有人坚持时才往上走。这样产出的架构是被习惯塑造的，而不是被问题塑造的。

## 为什么每往上一级都值得 {#why-each-rung-up-is-worth-it}

在阶梯上每往上走一步，就把一整类工作交给了别人：

| 从…… | ……到 | 你不再需要负责 |
| --- | --- | --- |
| 服务器 | 容器 | 操作系统镜像、大部分补丁、手工装箱调度（bin-packing） |
| 容器 | 无服务器 | 集群容量、扩缩容策略、闲置成本 |
| 无服务器 | SaaS | 代码本身 |

这就是为什么我把托管程度低的方案看作需要给出理由的一方。举证责任在服务器那边，而不在函数那边。

## 每一级内部，也有一架阶梯 {#within-each-rung-theres-a-ladder-too}

同样的思路也适用于每一级的内部。

**无服务器函数**，托管程度最高的排在前面：

1. 云厂商提供的托管运行时
2. 托管运行时，加上存放共享代码的层（Layer）
3. 用容器镜像作为函数包
4. 自定义运行时

**容器**，托管程度最高的排在前面：

1. 托管批处理服务，适合跑完就结束的任务
2. 无服务器容器——没有集群要管
3. 容器编排平台，留给你确实需要它那份控制力的时候

## “首选”服务长什么样 {#what-a-preferred-service-looks-like}

在几个服务之间做选择时，我会优先选的那些都有四个共同点：

- **按用量付费**——什么都没发生时，没有闲置成本。
- **完全托管**——不用打补丁，不用做容量规划。
- **默认高可用**——不用额外工作就是多可用区。
- **责任共担模型中的大部分由云厂商承担。**

一个服务具备的特点越多，你的团队需要围绕它构建和运维的东西就越少。

## 服务就是乐高积木 {#services-are-lego-blocks}

无服务器架构主要是**组合，而不是编程**。看待云厂商的托管服务，就像看待一门语言的标准库：你不会自己写哈希表，那也别自己写队列、重试循环或工作流引擎。

由此引出两个习惯：

- **配置优于代码。** 如果一个服务能通过配置完成这项工作——直连集成、路由规则、生命周期策略——就优先用配置，而不是写一个函数。代码是负债：得有人测试、打补丁、负责。
- **熟悉每一块积木。** 你不了解的东西，就没法拿来组合。在围绕任何服务做设计*之前*，先读它的限制和配额页面；大多数意外都藏在那里。

## 往下退一级的正当理由 {#good-reasons-to-step-down-a-rung}

往下退不等于失败。下面这些约束我会接受：

- **执行时间或资源**超出了函数允许的上限。
- **供应商产品**只以容器或服务器镜像的形式交付。
- **真正的本地状态**，或专用硬件。
- **经过验证的成本拐点**：在持续高负载下确实更便宜——要拿出数字，并且算上你要重新接手的运维成本。

而下面这些我不会接受：用惯了、“以后可能用得上”，或者一个只因为要定时轮询才需要服务器的设计（把它改成[事件驱动](/zh/architecture/architecture-anti-patterns/#polling-and-cron)的）。

{{< callout "key" >}}
如果确实要往下退，就在[决策记录](/zh/architecture/diagrams-and-decision-records/#decision-records)里写明原因，并给“再往上走一级”定一个日期。今天的约束，往往就是明年新推出的托管功能。
{{< /callout >}}
