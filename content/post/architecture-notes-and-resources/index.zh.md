+++
title = "架构笔记与学习资源"
slug = "architecture-notes-and-resources"
author = "Brian Pfeil"
date = "2020-12-11"
lastmod = "2020-12-11"
draft = false
categories = []
tags = ["architecture"]
summary = "架构笔记与学习资源"
description = "我的软件架构笔记：定义、关键问题、质量属性、常用模式，以及值得收藏的书和网站。"

+++

- [定义](#definitions)
- [关键问题](#key-questions)
- [组织层面的考量](#organization-considerations)
- [质量属性](#quality-attributes)
- [模式](#patterns)
  - [事件溯源（event-sourcing）](#event-sourcing)
    - [参考资料](#resources)
  - [六边形架构（Hexagonal）](#hexagonal)
    - [参考资料](#resources-1)
- [主题 / 概念 / 术语](#topics--concepts--terms)
  - [数据库](#database)
  - [随机分片（Shuffle Sharding）](#shuffle-sharding)
  - [恒定工作量（Constant Work）](#constant-work)
  - [金丝雀发布（Canary）](#canary)
- [学习资源](#resources-2)
  - [书籍（*oreilly.com*）](#books-oreillycom)
  - [网站](#websites)
  - [幻灯片](#decks)
  - [视频](#videos)

---

* 让业务价值来指导所有架构决策
* 业务和技术都变化得很快，要跟上这个节奏，就需要演进式架构

## 定义 {#definitions}

* “架构讲的就是那些重要的东西，至于什么算重要，具体情况具体分析”
* 那些你希望在项目早期就能做对的决策
* 资深开发者对系统设计所达成的共识
* 各个组件如何组装、如何组织，并且这种组织方式要满足各项质量属性
* 塑造一个系统的重大设计决策，而“重大”与否，由变更成本来衡量 —— *Grady Booch*

## 关键问题 {#key-questions}

* 用户是谁
* 会用到哪些设备和终端形态
* 用户是在什么场景下使用的
* 规模和增长预期
* 系统里的主要参与者有哪些（领域对象，例如订单、商品等）
* 数据分级（是否涉及 PII 个人敏感信息）
* 数据类型和大小（关系型记录、文档、媒体文件等）
* 交付周期是多久
* 有没有现成的产品 / SaaS / 开源项目等，能提供整个方案或者其中一部分 / 部分组件
* 容量估算与约束条件
* 功能性需求
* 非功能性需求：延迟、一致性、可用性、高吞吐等
* 哪些不在范围内
* 组织和团队结构

> 一个不错的参考案例见 <https://medium.com/partha-pratim-sanyal/system-design-doordash-a-prepared-food-delivery-service-bf44093388e2>

## 组织层面的考量 {#organization-considerations}

* 工程（应用和平台）
* 运维（应用和平台）

## 质量属性 {#quality-attributes}

* 可靠性：在预先定义的条件下持续运行的能力
* 可用性：系统可用时间占总工作时间的比例
* 可扩展性：负载增加时系统仍能保持性能不下降的能力
* 效率
* 性能
* 安全性
* 成本
* 互操作性
* 正确性
* 可维护性
* 可读性
* 可扩展性（extensibility，指功能上易于扩展）
* 可测试性

---

## 模式 {#patterns}

### 事件溯源（event-sourcing） {#event-sourcing}

> 把应用状态的所有变更都记录为一串事件。

**核心设计决策**

* 领域实体和事件
    * 常用的方法是[事件风暴（Event Storming）](https://en.wikipedia.org/wiki/Event_storming)
* 事件内容
    * 每个事件只存增量状态
    * 每个事件存完整状态
        * 这样遇到重复事件时，幂等就很好解决
* 全局有序（有序的事件流，相当于一本账本）
    * 确保所有事件按顺序处理，存在因果关系时必须这样做。
    * 例如：同一个实体相关的两条消息，顺序就很重要

#### 参考资料 {#resources}

* [Scaling Event Sourcing for Netflix Downloads, Episode 1](https://netflixtechblog.com/scaling-event-sourcing-for-netflix-downloads-episode-1-6bc1595c5595)
* [Scaling Event Sourcing for Netflix Downloads, Episode 2](https://netflixtechblog.com/scaling-event-sourcing-for-netflix-downloads-episode-2-ce1b54d46eec)
* [InfoQ | Scaling Event Sourcing for Netflix Downloads | Video + Presentation](https://www.infoq.com/presentations/netflix-scale-event-sourcing)：详细讲了他们如何基于 Cassandra 实现事件溯源
* [matrinfowler.com | Event Sourcing](https://martinfowler.com/eaaDev/EventSourcing.html)
* [Pattern: Event sourcing](https://microservices.io/patterns/data/event-sourcing.html)
* [EventBridge Storming — How to build state-of-the-art Event-Driven Serverless Architectures](https://medium.com/serverless-transformation/eventbridge-storming-how-to-build-state-of-the-art-event-driven-serverless-architectures-e07270d4dee)：一套梳理业务领域中事件、边界和实体的方法
* [Decomposing the Monolith with Event Storming](https://medium.com/capital-one-tech/event-storming-decomposing-the-monolith-to-kick-start-your-microservice-architecture-acb8695a6e61)

---

### 六边形架构（Hexagonal） {#hexagonal}

让应用既能被用户驱动，也能被程序、自动化测试或批处理脚本同等地驱动，并且在开发和测试时，可以和最终运行时所依赖的设备与数据库隔离开来。

#### 参考资料 {#resources-1}

* [Hexagonal Architecture: three principles and an implementation example](https://blog.octo.com/en/hexagonal-architecture-three-principles-and-an-implementation-example/)
* [Hexagonal architecture](https://alistair.cockburn.us/hexagonal-architecture/)

---

## 主题 / 概念 / 术语 {#topics--concepts--terms}

### 数据库 {#database}

* [CAP 定理](https://en.wikipedia.org/wiki/CAP_theorem)
    * 一致性（Consistency）：每次读取都能拿到最近一次写入的数据，否则返回错误
    * 可用性（Availability）：每个请求都能收到（非错误的）响应，但不保证包含最近一次写入的数据
    * 分区容错性（Partition tolerance）：即使节点之间的网络丢弃（或延迟）了任意数量的消息，系统仍能继续运行
* [可串行化（Serializability）](https://en.wikipedia.org/wiki/Serializability)
* [快照隔离（Snapshot isolation）](https://en.wikipedia.org/wiki/Snapshot_isolation)
* [多版本并发控制（MVCC）](https://en.wikipedia.org/wiki/Multiversion_concurrency_control)

* [Things I Wished More Developers Knew About Databases](https://medium.com/@rakyll/things-i-wished-more-developers-knew-about-databases-2d0178464f78)


---

### 随机分片（Shuffle Sharding） {#shuffle-sharding}

在多租户系统中限制 / 隔离各个租户，避免某个租户拖累其他租户。本质上是一种把租户分配到资源上的方法。

**参考资料**

* [Workload isolation using shuffle-sharding](https://aws.amazon.com/builders-library/workload-isolation-using-shuffle-sharding/?did=ba_card&trk=ba_card)
* [AWS Well-Architected Labs | Fault isolation with shuffle sharding](https://wellarchitectedlabs.com/reliability/300_labs/300_fault_isolation_with_shuffle_sharding/)

### 恒定工作量（Constant Work） {#constant-work}

把资源超额预置到这样一种程度：即便某个可用区（AZ）不可用，系统依然能正常运行。

某个 AZ 挂掉时，不需要临时再去开新资源，只要快速切一下流量就行。相当于你的基础设施一直按故障模式在跑（双活，active-active）。

**参考资料**

* [Static stability using Availability Zones](https://aws.amazon.com/builders-library/static-stability-using-availability-zones)
* [Reliability, constant work, and a good cup of coffee](https://aws.amazon.com/builders-library/reliability-and-constant-work/?did=ba_card&trk=ba_card)

---

### 金丝雀发布（Canary） {#canary}

> 金丝雀发布是一种降低新版本软件上线风险的技术。新版本（也就是“金丝雀”）会和稳定运行的旧版本并行部署，但只面向一小部分用户。流量在两个版本之间切分，一部分请求被导到金丝雀上。这样可以在不影响大多数用户的前提下，快速发现新版本的问题。

**参考资料**

* [Automated Canary Analysis at Netflix with Kayenta](https://netflixtechblog.com/automated-canary-analysis-at-netflix-with-kayenta-3260bc7acc69)

---

## 学习资源 {#resources-2}

### 书籍（*oreilly.com*） {#books-oreillycom}

* [The Software Architect Elevator](https://learning.oreilly.com/library/view/the-software-architect/9781492077534/)
* [Fundamentals of Software Architecture](https://learning.oreilly.com/library/view/fundamentals-of-software/9781492043447/)
* [Clean Architecture: A Craftsman's Guide to Software Structure and Design, First Edition](https://learning.oreilly.com/library/view/clean-architecture-a/9780134494272/)
* [Software Architecture Patterns](https://learning.oreilly.com/library/view/software-architecture-patterns/9781491971437)
* [Building Evolutionary Architectures](https://learning.oreilly.com/library/view/building-evolutionary-architectures/9781491986356/)
* [Clean Architecture: A Craftsman's Guide to Software Structure and Design, First Edition](https://learning.oreilly.com/library/view/clean-architecture-a/9780134494272/)
* [Domain-Driven Design: Tackling Complexity in the Heart of Software](https://learning.oreilly.com/library/view/domain-driven-design-tackling/0321125215/)
* [Microservices Patterns](https://learning.oreilly.com/library/view/microservices-patterns/9781617294549/)
* [Patterns of Enterprise Application Architecture](https://learning.oreilly.com/library/view/patterns-of-enterprise/0321127420/)
* [Refactoring: Improving the Design of Existing Code](https://learning.oreilly.com/library/view/refactoring-improving-the/9780134757681/)
* [Design Patterns: Elements of Reusable Object-Oriented Software](https://learning.oreilly.com/library/view/design-patterns-elements/0201633612/)
* [Designing Distributed Systems](https://learning.oreilly.com/library/view/designing-distributed-systems/9781491983638)
* [Designing Distributed Control Systems: A Pattern Language Approach (Wiley Software Patterns Series)](https://www.amazon.com/Designing-Distributed-Control-Systems-Language/dp/1118694155/)
* [Distributed Tracing in Practice](https://learning.oreilly.com/library/view/distributed-tracing-in/9781492056621/)
* [Making Sense of Stream Processing](https://learning.oreilly.com/library/view/making-sense-of/9781492042563/)
* [I Heart Logs](https://learning.oreilly.com/library/view/i-heart-logs/9781491909379/)
* [Streaming Systems](https://learning.oreilly.com/library/view/streaming-systems/9781491983867/)

**组织架构**

* [Accelerate: Building and Scaling High Performing Technology Organizations](https://learning.oreilly.com/api/v1/continue/9781457191435/)
* [The Phoenix Project](https://learning.oreilly.com/library/view/the-phoenix-project/9781457191350/)

### 网站 {#websites}

* [The System Design Primer](https://github.com/donnemartin/system-design-primer)：*大量真实的架构和设计案例，非常推荐*
* [martinfowler.com](https://martinfowler.com/)
    * [martinfowler.com | Software Architecture Guide](https://martinfowler.com/architecture/)
* [AWS Architecture Center](https://aws.amazon.com/architecture)
* [AWS Architecture Blog](https://aws.amazon.com/blogs/architecture)
* [Amazon Builders' Library](https://aws.amazon.com/builders-library/?cards-body.sort-by=item.additionalFields.customSort&cards-body.sort-order=asc)
* [Azure Architecture Center](https://docs.microsoft.com/en-us/azure/architecture/)
* [medium | software architecture](https://medium.com/tag/software-architecture)
* [C4 model：软件架构可视化方法](https://c4model.com/)


### 幻灯片 {#decks}

* [Scalability, Availability &amp; Stability Patterns](https://www.slideshare.net/jboner/scalability-availability-stability-patterns/)

### 视频 {#videos}

* [The elephant in the architecture - Martin Fowler](https://learning.oreilly.com/videos/oreilly-software-architecture/0636920333777/0636920333777-video329476)
