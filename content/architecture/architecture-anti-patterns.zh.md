+++
title = "云架构反模式（以及更好的做法）"
description = "我在云架构评审中反复指出的 17 个反模式——胶水代码函数、同步执行长任务、轮询、凭证落盘、跳板机——每个都附上我推荐的替代做法。"
date = 2026-09-26
slug = "architecture-anti-patterns"
weight = 40
tags = ["architecture", "serverless", "aws", "event-driven", "security"]
+++

下面是我在架构评审中最常指出的模式。单拎出来，哪一个都算不上灾难。但每一个都会增加运维负担、掩盖某种故障模式，或者让下一次改动更难——而且它们会互相叠加。

示例用的是 AWS 的服务名，因为我评审得最多的就是 AWS；不过每家主流云都有对应的服务。（译注：AWS 中国区域（北京、宁夏）由本地合作伙伴独立运营，需要单独的账号，部分服务或功能可能尚未上线，选型前请先确认。）

## 集成 {#integration}

### 用函数写胶水代码 {#glue-code-in-a-function}

**替代做法：** 服务直连集成。如果一个函数存在的唯一目的，就是从一个托管服务取出消息、再转交给另一个服务，那就让服务之间直接对话——API Gateway 直接写入队列、工作流直接调用 SDK 集成、事件规则直接以下一个服务为目标。**代码是负债**：每一行都得有人测试、打补丁、负责。

### 一个大函数或脚本包揽多个步骤 {#one-big-function-or-script-that-does-many-steps}

**替代做法：** 用工作流引擎（Step Functions），每个步骤一个函数。重试、错误处理、超时和逐步的可观测性都是现成的，而且每一步都小到一眼就能看懂。

### 多个工作流首尾串联 {#several-workflows-chained-together}

**替代做法：** 用一个父工作流去调用其他工作流。这样一次运行就是一个整体，你能查看它、重试它、分析它，而不是一场接力赛。

### 在长任务前面放一个同步 API {#a-synchronous-api-in-front-of-a-long-job}

**替代做法：** 把请求放进队列，立即返回一个 ID；让客户端轮询（或接收通知）来获取结果。同步调用会把慢任务变成超时，把重试变成重复劳动。

### 存储事件直接连到函数 {#storage-events-wired-straight-to-a-function}

**替代做法：** 中间加一个队列——*先落到稳定的存储里*。队列能吸收突发流量、重试失败的处理，还给你一个可以排查的死信队列；否则函数一被限流，事件就会悄无声息地丢掉。

### 直接调用不稳定的、或别人家的下游 API {#calling-a-flaky-or-someone-elses-downstream-api-directly}

**替代做法：** 经过队列或事件总线，获得缓冲和背压。这样对方宕机只会变成你这边的积压，而不是你的故障。

### 轮询和定时任务 {#polling-and-cron}

**替代做法：** 事件驱动的触发器。一个每五分钟醒来问一次“有新东西吗？”的任务，要么不及时，要么浪费资源，而且它往往是这个设计需要一台服务器的唯一原因。大多数数据源都能在发生变化时发出事件。

## 计算 {#compute}

### 固定规模的虚拟机集群 {#a-fixed-fleet-of-virtual-machines}

**替代做法：** 托管或无服务器计算，至少也要用自动扩缩容组。参见[计算阶梯](/zh/architecture/compute-ladder/)。

### 在应用代码里写路由逻辑 {#routing-logic-in-application-code}

**替代做法：** 让 API 网关或负载均衡器来路由。写在配置里的路由看得见、可评审，改动也不需要重新部署。

### 用 Function URL 暴露内部 API {#function-urls-for-internal-apis}

**替代做法：** 使用带私有端点的 API 网关，让内部 API 在同一个地方获得认证、限流、日志和一个稳定的名称。

## 安全 {#security}

### 凭证放在环境变量或磁盘上 {#credentials-in-environment-variables-or-on-disk}

**替代做法：** 使用密钥管理服务或参数存储，在运行时由一个只被允许读取这一个密钥的角色去读取——并开启自动轮换。

### 自动化任务用个人凭证运行，或使用长期密钥 {#automation-running-on-a-persons-credentials-or-long-lived-keys}

**替代做法：** 使用角色。流水线、定时任务和集成都应该通过承担（assume）角色获取临时凭证。这样人离职了，什么都不会坏；密钥泄露了，它也早就过期了。

### 通过跳板机 SSH {#ssh-through-a-jump-host}

**替代做法：** 使用会话管理器（Systems Manager Session Manager 或类似服务）：不开入站端口，没有共享密钥，每次会话都有记录。

## 数据 {#data}

### 默认就上关系型数据库 {#a-relational-database-by-default}

**替代做法：** 先问清楚真实的访问模式是什么。对文件做分析，通常用对象存储加一层 SQL 查询就够了；突发型的事务负载，可能更适合无服务器关系型数据库或键值存储。给一个每天只跑两次的负载配一个常驻数据库，大部分钱都花在了闲置上。

### 长期用原始 CSV 存储 {#raw-csv-as-the-long-term-format}

**替代做法：** 使用列式格式（Parquet），配合生命周期规则把旧数据迁移到更便宜的存储层。查询更快、更省钱，数据保留也不用再手工处理。

### 系统之间用数据库链接 {#database-links-between-systems}

**替代做法：** 用 API 或事件。数据库链接（database link）会把两个系统的表结构、发布节奏和故障绑在一起，还会把这层依赖藏起来，让看架构图的每个人都看不到。

## 工具 {#tooling}

### 两个工具干一件事 {#two-tools-doing-one-job}

**替代做法：** 选一个。两套 API 管理层，或者一台兼职充当集成运行时的 CI 服务器，都会让补丁、权限，以及出问题时要排查的地方统统翻倍。

{{< callout "key" >}}
共同的主线：**优先选择托管服务，用配置把它们组合起来，用队列和事件把它们连接起来，通过角色来访问。** 上面大多数反模式，要么是缺了一个队列，要么是缺了一个角色，要么是用代码去顶替一个早已存在的服务。
{{< /callout >}}

想知道哪些问题能把这些反模式揪出来？都在[架构评审检查清单](/zh/architecture/architecture-review-checklist/)里。
