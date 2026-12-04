+++
title = "AWS Serverless 使用反馈"
slug = "aws-serverless-feedback"
author = "Brian Pfeil"
date = "2020-09-11"
lastmod = "2020-09-11"
draft = false
categories = []
tags = ["aws", "serverless"]
summary = "关于在 AWS 上使用无服务器的反馈，基于我与使用 AWS 无服务器服务的团队共事时的经验和观察。"
description = "一线团队用 AWS 无服务器服务踩过的坑：按服务逐条列出挑战与改进建议。"

+++

关于在 AWS 上使用无服务器（Serverless）的一些反馈，基于我与使用 AWS 这一整套“无服务器”服务的团队共事时的经验和观察。每条反馈针对一个主题、概念、服务或功能，格式是**挑战**（Challenge）加**建议**（Suggestion）。


### 目录 {#table-of-contents}

* [AWS 上的 Serverless：总体](#serverless-at-aws-general)
    * [挑战：技能要求 / 开发者上手门槛](#challenge-skill-set--developer-accessibility)
    * [建议：技能要求 / 开发者上手门槛](#suggestion-skill-set--developer-accessibility)
    * [挑战：开发者体验（DX）](#challenge-developer-experience-dx)
    * [建议：开发者体验（DX）](#suggestion-developer-experience-dx)
    * [挑战：成本预估](#challenge-cost-forecasting)
    * [建议：成本预估](#suggestion-cost-forecasting)
    * [挑战：非 AWS 的企业核心工具](#challenge-non-aws-core-enterprise-tools)
    * [建议：非 AWS 的企业核心工具](#suggestion-non-aws-core-enterprise-tools)
* [IAM](#iam)
    * [挑战：技能要求 / 开发者上手门槛](#challenge-skill-set--developer-accessibility-1)
    * [建议：技能要求 / 开发者上手门槛](#suggestion-skill-set--developer-accessibility-1)
* [CloudFormation](#cloudformation)
    * [挑战：部署时间](#challenge-deployment-time)
    * [建议：部署时间](#suggestion-deployment-time)
* [Lambda](#lambda)
    * [挑战：选 Lambda 还是容器](#challenge-lambda-or-container-decision)
    * [建议：选 FaaS 还是容器](#suggestion-lambda-or-container-decision)
    * [挑战：成本与性能调优](#challenge-cost-vs-performance-tuning)
    * [建议：成本与性能调优](#suggestion-cost-vs-performance-tuning)
* [DynamoDB](#dynamodb)
    * [挑战：学习曲线](#challenge-learning-curve)
    * [建议：学习曲线](#suggestion-learning-curve)
* [Amplify CLI](#amplify-cli)
    * [挑战：企业级支持](#challenge-enterprise-support)
    * [建议：企业级支持](#suggestion-enterprise-support)
    * [挑战：“魔法”多到让人不安](#challenge-uncomfortable-level-of-magic)
    * [建议：“魔法”多到让人不安](#suggestion-uncomfortable-level-of-magic)
* [AppSync](#appsync)
    * [挑战：以 GraphQL 为中心的开发，学习曲线陡](#challenge-graphql-centered-development-learning-curve)
    * [建议：以 GraphQL 为中心的开发，学习曲线陡](#suggestion-graphql-centered-development-learning-curve)
* [API Gateway](#api-gateway)
    * [挑战：HTTP API -> AWS 服务集成支持的服务有限](#challenge-limited-service-support-for-http-api---aws-service-integrations)
    * [建议：HTTP API -> AWS 服务集成支持的服务有限](#suggestion-limited-service-support-for-http-api---aws-service-integrations)
    * [挑战：VTL 映射模板](#challenge-vtl-mapping-templates)
    * [建议：VTL 映射模板](#suggestion-vtl-mapping-templates)
* [EventBridge](#eventbridge)
    * [挑战：安全模型](#challenge-security-model)
    * [建议：安全模型](#suggestion-security-model)
    * [挑战：可观测性](#challenge-observability)
    * [建议：可观测性](#suggestion-observability)
    * [挑战：实时与高吞吐的事件](#challenge-real-time-and-high-volume-event-rates)
    * [建议：实时与高吞吐的事件](#suggestion-real-time-and-high-volume-event-rates)
* [X-Ray](#x-ray)
    * [挑战：启用成本高](#challenge-effort-to-enable)
    * [建议：启用成本高](#suggestion-effort-to-enable)
* [AWS Serverless Application Model（SAM）](#aws-serverless-application-model-sam)
    * [挑战：基础设施资源与代码的局部性](#challenge-infrastructure-resource-to-code-locality)
    * [建议：基础设施资源与代码的局部性](#suggestion-infrastructure-resource-to-code-locality)

---

## AWS 上的 Serverless：总体 {#serverless-at-aws-general}

### 挑战：技能要求 / 开发者上手门槛 {#challenge-skill-set--developer-accessibility}

无服务器需要的技能，与其说是写代码，不如说是了解每个服务能做什么，以及怎样把它们集成、组合在一起。在构建高效的无服务器方案时，架构师的角色变得至关重要。而且这种趋势会越来越明显，因为服务之间的集成正越来越倾向于“配置优于代码”。

“传统”应用开发者会把容器看作下一步，因为它更熟悉，更接近他们习惯的东西（跑在操作系统上的长生命周期进程，而不是一个短暂存在的运行时环境）。要绕过容器和 k8s 这一块，直接跳到无服务器，这一步迈得很难。

### 建议：技能要求 / 开发者上手门槛 {#suggestion-skill-set--developer-accessibility}

这方面主要靠教育、学习资源等手段。继续并加快在 AWS 博客、Twitch 频道、YouTube 频道、播客、社交媒体上的开发者布道师（Developer Advocate）等渠道产出内容。

Amplify 这套工具和服务正在帮助解决这个问题，让刚接触 AWS 无服务器开发的人更容易上手。



---

### 挑战：开发者体验（DX） {#challenge-developer-experience-dx}

推动“无服务器”落地的关键，已经从“基础技术是否到位”转向了“改善开发者体验”。大家都认可无服务器是正确的方向，现在要做的是让它真正用起来，让大量只做过“传统”应用开发的开发者也能用得上。

### 建议：开发者体验（DX） {#suggestion-developer-experience-dx}

SAM 和 Amplify 的工具正在快速补齐这些短板。把已经在做的事情加速推进就好。

---



### 挑战：成本预估 {#challenge-cost-forecasting}

目前很难估算无服务器方案的成本，因为一个方案通常由许多服务组合而成。要搞清楚所有用到的服务里每一个影响成本的维度，再把它们拼起来，工作量相当大。

### 建议：成本预估 {#suggestion-cost-forecasting}

做一个“成本分析器”（Cost Profiler）功能：在实际运行方案的同时把过程“录制”下来，然后外推，给出每个“用户”事务 / 每单位时间（针对持续性的事务）等维度的成本。“成本分析器”就类似于性能分析器（profiler）。

这和 X-Ray 分布式追踪有相似之处，也许可以直接利用 X-Ray 的分布式追踪数据，加上每个服务默认已经采集的 CloudWatch 指标。

---

### 挑战：非 AWS 的企业核心工具 {#challenge-non-aws-core-enterprise-tools}

在大型企业里搭建一条有效的 CI/CD 流水线，需要用到企业里已经在用的非 AWS 工具，比如 Bitbucket、Jenkins 和 Artifactory。

结果就是一条“最小公分母”式的流水线，达不到 CI/CD 应有的愿景。这些与云无关的工具是否提供针对某个云的适配器 / 集成等，决定了流水线能做到什么程度。

AWS 对上面每一种工具都有对应的服务，目标环境是 AWS 时，用它们搭建 CI/CD 流水线会轻松很多。最大的好处是通过 IAM 实现的集成安全，贯穿所有服务之间的交互，而安全通常正是卡住大家的地方。为了让公司能维持目前的多云（AWS、Azure、GCP 等）立场而选择这些非 AWS 的替代品，换来了灵活性，但也损失了“潜在”的价值。


### 建议：非 AWS 的企业核心工具 {#suggestion-non-aws-core-enterprise-tools}

这是很多大型企业在多云上“不 all-in”的立场造成的。在这方面多做一些教育：明确承认*在特定的企业领域*采用单一云的做法，同时理解并记录下切换到另一朵云的成本，这就足以化解这种“感知上”的风险。

---

## IAM {#iam}

### 挑战：技能要求 / 开发者上手门槛 {#challenge-skill-set--developer-accessibility-1}

安全本身就很难，涉及许多复杂的实体以及它们之间的关系。要在 AWS 上用得好、用得成功，客户必须懂这些。这是入场的基本门槛。在我看到的 AWS 用户里，IAM 一直是最大的入门障碍。它是必要的，也很健壮，但对“传统”开发者来说是个全新的概念。很多开发者用过的最接近的东西，是关系型数据库（RDBMS）的权限。

### 建议：技能要求 / 开发者上手门槛 {#suggestion-skill-set--developer-accessibility-1}

AWS 正在把 Amplify 这套工具当作 AWS 新用户的入门途径。它目前通过自动化 / 代码生成等方式“包办”了所有 IAM 相关的事情。也许可以加一些功能，让开发者在这方面承担更多的主导权，类似 SAM CLI 通过 [AWS SAM Policy Templates](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/serverless-policy-templates.html) 所做的那样。

---

## CloudFormation {#cloudformation}

### 挑战：部署时间 {#challenge-deployment-time}

我在无服务器开发中观察到的一个问题是：CloudFormation 部署一次要跑很久，导致迭代式的开发流程变慢。开发者习惯的是 live reload 那种速度，改完马上就能看到效果。

### 建议：部署时间 {#suggestion-deployment-time}

部署再快一点 :)

---

## Lambda {#lambda}

### 挑战：选 Lambda 还是容器 {#challenge-lambda-or-container-decision}

Lambda 的功能和配置项已经越来越多。Lambda 的功能在向 Fargate 靠拢，反过来也一样。本来就已经需要在两者之间做选择，这种趋同可能会让选哪个变得更加模糊。又或者，如果其中一个消失、两者合并，迁移路径又是什么。

### 建议：选 Lambda 还是容器 {#suggestion-lambda-or-container-decision}

* 提供更多类似 [Well-Architected](https://aws.amazon.com/architecture/well-architected/) 的工具来帮助决策。
* 把 Lambda 和容器的功能合并到同一个服务里

---

### 挑战：成本与性能调优 {#challenge-cost-vs-performance-tuning}

外部社区已经有了像 lambda power tuning 这样的方案，可以自动找到合适的计算/内存配置，满足某个应用在性能和成本之间的权衡偏好。

### 建议：成本与性能调优 {#suggestion-cost-vs-performance-tuning}

AWS 掌握着容器环境在整个运行期间的所有信息和指标。如果能把这个做成一项服务就好了。比如叫“Lambda 调优建议”，只提供信息，要由人来决定是否应用配置变更。这对客户有帮助，对 AWS 自身也有好处，可以通过底层的资源调度（例如调度、工作负载放置、容器装箱等）实现它自己的效率目标。

---

## DynamoDB {#dynamodb}

### 挑战：学习曲线 {#challenge-learning-curve}

* 默认的无服务器数据库。
* NoSQL 没有像 RDBMS 和扩展的 SQL 家族那样的标准。你学的是一个 AWS 专有的数据库，以及如何通过 API 和它交互。  * 没有像 SQL 那样的平滑过渡 / 降低门槛的一层。

这个数据库要想用好，就得真正去学。我见过开发者想依靠语言 / 库 / 框架里的 ORM，但那只能帮到一定程度。要开发、调试、部署、运维和排查问题，你就得懂它。

### 建议：学习曲线 {#suggestion-learning-curve}

继续推出像 [NoSQL Workbench for DynamoDB GUI Client](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/workbench.html) 这样的工具和教育资源。

关于一个应用用单表设计还是多表设计，已经有很多内容。我见过开发者走“专家”路线做单表设计，但上线之后需要支持维护时，支持团队就得学习“高级”的单表概念。他们犯了一些错误等等，最后我们还是拆成了多表设计，因为这样更好维护。

---

## Amplify CLI {#amplify-cli}

### 挑战：企业级支持 {#challenge-enterprise-support}

Amplify 目前的形态在企业中使用会遇到一些挑战。原因是它代替开发者自动创建了大量 IAM 资源。使用它需要一大堆权限，包括创建新 IAM 资源的权限。在共享账号里，这就成了应用之间的隔离 / 防火墙问题，此外还增加了围绕 IAM 的安全顾虑。

### 建议：企业级支持 {#suggestion-enterprise-support}

增加各种 IAM 角色 / 策略等参数，让这些可以配置。

不过它的目标是对目标用户保持简单，这种额外的 / 高级的用法可能和产品定位不匹配，因此可能不在这个产品的范围内。

---

### 挑战：“魔法”多到让人不安 {#challenge-uncomfortable-level-of-magic}

Amplify CLI 正在让 AWS 对“传统”开发者更友好。它把所有资源创建的环节都自动化了，上手非常容易。可一旦你需要走出“快乐路径”（happy path）、调试、排查问题、处理 IAM 等等，开发者就得理解这些概念。它为开发者生成的基础设施代码和源代码数量之多，让人“感觉”魔法太多了。所有这些额外生成的文件都要提交到代码仓库里，让人“感觉”随着 CLI 的演进很容易出问题。

### 建议：“魔法”多到让人不安 {#suggestion-uncomfortable-level-of-magic}

为了照顾那些想跳出有护栏的“新手”模式、更多地掌控资源创建的用户，允许从 Amplify CLI 单向“弹出”（eject）到 SAM CLI，类似 [create-react-app | npm run eject](https://create-react-app.dev/docs/available-scripts#npm-run-eject) 那样。这样开发者就有了一条自然的学习和技能过渡路径，去接触并理解更多 AWS 概念，从而更有效地使用 AWS 平台。

---

## AppSync {#appsync}

### 挑战：以 GraphQL 为中心的开发，学习曲线陡 {#challenge-graphql-centered-development-learning-curve}

很棒的服务，以 GraphQL 为中心的开发也有明显的好处。

但 GraphQL 本身就带着一条必然陡峭的学习曲线。开发者要学很多“新”概念：API、Schema、DataSource、Resolver、Resolver Function、Resolver Pipeline。还要学新的 GraphQL schema 语言，而且要用好它，还得学 AWS 专有的 schema 指令（directive）。

感觉有点厂商锁定的味道，但换来的是自动创建的数据库、可配置的安全（例如 Cognito UserPools）和生成好的客户端代码。

### 建议：以 GraphQL 为中心的开发，学习曲线陡 {#suggestion-graphql-centered-development-learning-curve}

回顾过去其他技术的演进，下一步很可能是社区围绕 GraphQL 托管服务形成标准。AppSync 提供的价值远不止 GraphQL 本身。它借助 Amplify CLI 这类工具，在 schema 的基础上进一步带来了强类型、自动创建存储后端（AWS GraphQL 指令）、客户端代码生成等好处。这些都是 AWS 特有的，还没有标准，也没有一个通用的社区叫法。也许永远不会有，它就像 DynamoDB 一样，是一个**只在 AWS 云上才有、能形成差异化优势的超级服务**；但如果不是这样，AWS 可以成为未来那个标准组织的一员，和其他云厂商一起推动标准化。

---

## API Gateway {#api-gateway}

### 挑战：HTTP API -> AWS 服务集成支持的服务有限 {#challenge-limited-service-support-for-http-api---aws-service-integrations}

HTTP API -> AWS 服务集成非常好，能简化架构，把 Lambda 从单纯做“胶水层”的角色里拿掉。但目前支持的服务还比较有限。

### 建议：HTTP API -> AWS 服务集成支持的服务有限 {#suggestion-limited-service-support-for-http-api---aws-service-integrations}

保持势头，继续增加支持的服务。

---

### 挑战：VTL 映射模板 {#challenge-vtl-mapping-templates}

在和我共事过的开发者身上，我观察到 VTL 映射模板造成了很多困惑。他们是该成为 VTL 专家，把转换 payload 的逻辑写在里面吗？这又是一门要学的老语言，投入产出比很有限。还是应该直接在 Lambda 里用自己熟悉的语言来做？“感觉”这东西不应该暴露给客户，只应该在内部使用。它继承了 Java 那种啰嗦的风格，又是一门要学、要掌握的语言，这是把一个实现细节 / 内部关注点暴露给了客户。

### 建议：VTL 映射模板 {#suggestion-vtl-mapping-templates}

逐步淘汰 / 弃用。引入一种简化的、纯声明式的 YAML/JSON 表达方式（不要有控制结构，不要试图变成一门通用编程语言）。

---

## [EventBridge](https://aws.amazon.com/eventbridge/) {#eventbridge}

EventBridge 看起来正在成为无服务器方案的核心服务，和 Lambda 一样是无服务器的核心。

### 挑战：安全模型 {#challenge-security-model}

目前围绕事件的安全模型“感觉”有点不对劲，几乎让人觉得是在绕过安全机制。如果我能订阅某个总线上的事件，尤其是账号的“default”总线，我就能拿到来自一大堆服务的信息。它的敏感程度和 CloudTrail 差不多。敏感度高意味着安全方面的顾虑更多，这就限制了它的采用。

### 建议：安全模型 {#suggestion-security-model}

[IAM 策略条件](https://docs.aws.amazon.com/eventbridge/latest/userguide/policy-keys-eventbridge.html)确实覆盖了这一点，但感觉不像是一等公民级别的支持，开发者体验不太理想。IAM 策略条件本来就已经承载了太多东西，凡是不能干净地归入 Resources 和 Actions 这两类实体概念的，都被塞进了这里。

一个比较朴素的想法是引入新的 IAM 概念，比如“Events”以及对应的“Producers”和“Consumers”（Actions、Resources、Events、Producers、Consumers and Condition Keys for AWS Services）。和 Resources 类似，Events 也可以受益于 Events、Producers、Consumers 这样的一等 IAM 实体概念，从而符合开发者对事件驱动系统的预期。

---

### 挑战：可观测性 {#challenge-observability}

事件在可观测性方面普遍是个难题，EventBridge 也不例外。

### 建议：可观测性 {#suggestion-observability}

* 按总线设置事件保留期，类似 Kinesis 最长 7 天。
* 原生的事件重放 / 事件“时间旅行”，帮助开发调试、应用状态转换和事件 schema 演进。

---

### 挑战：实时与高吞吐的事件 {#challenge-real-time-and-high-volume-event-rates}

另外，和客户端基于事件的状态管理方案（例如 [React Redux](https://react-redux.js.org/)）这一趋势打通，对 EventBridge 来说也很自然。也许可以做成一个融入 Amplify 的库，因为 Amplify 本来就面向客户端的 Web 和移动技术。

很多系统里的事件量大、频率高，提供一个原生的 WebSocket API 来发布和消费事件会很有帮助。社区里已经有项目在这么做，说明这个需求是真实存在的。

### 建议：实时与高吞吐的事件 {#suggestion-real-time-and-high-volume-event-rates}

* 原生的 WebSocket API，用于高吞吐和实时场景，而不必引入 AppSync 或 API Gateway 带来的额外复杂度。

---

## [X-Ray](https://aws.amazon.com/xray/) {#x-ray}

### 挑战：启用成本高 {#challenge-effort-to-enable}

几乎所有无服务器方案都需要可观测性和分布式追踪，因为涉及的服务太多了。这就是“无服务器”版本的“传统”调用栈和/或本地应用日志，是开发者必不可少的工具。

这个服务有以下几个摩擦点：

* 要用 X-Ray SDK 给代码做埋点
* 每个服务开关它的方式都不一样，而且得是*支持它的服务*才行
* 得理解采样率并为此做决策
* 得学习每个服务里相当于“请求头”的地方，把关联 ID / 追踪 ID 放进去，同时又不能干扰“核心”payload 等

### 建议：启用成本高 {#suggestion-effort-to-enable}

理想情况下，它应该在所有服务上默认开启，费用直接包含在每个服务的定价里，客户也没有关闭的选项。这些都是管道层面的、分布式系统的、“无差别的繁重工作”（undifferentiated heavy lifting）类的问题，正是 AWS 最擅长处理的那一类。

我的看法是：所有服务都是 AWS 在运行，作为客户我不应该需要做任何事，只要用这些服务，就能获得这种可见性。

---

## [AWS Serverless Application Model（SAM）](https://aws.amazon.com/serverless/sam/) {#aws-serverless-application-model-sam}

### 挑战：基础设施资源与代码的局部性 {#challenge-infrastructure-resource-to-code-locality}

SAM 模板通过目录路径 / S3 位置等方式关联到本地代码，存在代码局部性（locality）的问题。基础设施和代码被明确地分开了（可以写内联代码，但有字符数上限），而它们本应该走向融合、用起来很自然。我设想的未来是：在方案中使用基础设施，就像使用语言或库里的一等概念一样，把语言层面、单进程的控制结构交给分布式、可扩展、弹性的基础设施去做（例如 Step Functions、EventBridge、SNS、SQS 等）。到最后我根本不用去想基础设施，只通过代码来表达它。现在则有一种“换挡”的感觉。

### 建议：基础设施资源与代码的局部性 {#suggestion-infrastructure-resource-to-code-locality}

随着 [CDK](https://aws.amazon.com/cdk/) 的推出，应用代码和基础设施创建代码之间的界线正在消融。“感觉”SAM 采用 CDK 风格才是更自然的路径。

如果把 CDK 在抽象层次上再往前推进一步，它就是一门面向云的编程语言。基础设施整体上是“无差别的繁重工作”，方案的最终用户并不关心它，它只是当下达成目的的手段。也许可以叫“CloudScript”？不过这个名字已经被微软用掉了 :)
