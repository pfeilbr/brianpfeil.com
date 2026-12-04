+++
title = "Serverless 架构：各服务的关键考量"
slug = "serverless-architecture-key-considerations-per-service"
author = "Brian Pfeil"
date = "2020-07-20"
lastmod = "2020-07-28"
draft = false
categories = ["architecture", "aws", "serverless"]
tags = ["architecture", "aws", "serverless"]
summary = "Serverless 架构中各个服务的关键考量和配置选项"
description = "逐个梳理 Lambda、SQS、DynamoDB、API Gateway 等常用 AWS 服务在 Serverless 架构中的关键配置和坑。"

+++

一个无服务器（Serverless）架构“通常”由很多服务组合而成。下面整理的是 Serverless 架构中*最常用*的那些 AWS 服务的关键考量和配置选项。

（译注：AWS 中国区域（北京、宁夏）独立运营，需要单独的账号，下文提到的部分服务或功能在那里可能尚未上线，使用前请先确认。）

---

<!-- TOC -->

- [相关模式](#relevant-patterns)
- [Lambda](#lambda)
- [SNS](#sns)
- [SQS](#sqs)
- [Kinesis](#kinesis)
- [EventBridge](#eventbridge)
- [DynamoDB](#dynamodb)
- [Step Functions](#step-functions)
- [API Gateway](#api-gateway)
- [CloudFront](#cloudfront)
- [Route53](#route53)
- [Global Accelerator](#global-accelerator)
- [WAF](#waf)

<!-- /TOC -->

---

### 相关模式 {#relevant-patterns}

在<u>大规模</u> Serverless 架构中值得考虑的常见云原生模式

* 事件溯源（event sourcing）
* 熔断器（circuit breaker）：断开电路，防止下游系统被压垮
* [减载（load shedding）](https://aws.amazon.com/builders-library/using-load-shedding-to-avoid-overload/)：防止积压越堆越多
* 处理毒消息（poison message）：毒消息会让 Kinesis 和 DynamoDB Streams 卡住无法往前推进
* 避免分布式事务。例如：Lambda 把任务发到 SQS，同时把状态存到 DynamoDB。应该把它拆开：Lambda 把任务状态写入 DynamoDB -> DynamoDB Stream -> Lambda 把任务发到 SQS

---

### [Lambda](https://aws.amazon.com/lambda/) {#lambda}

* 同步、异步还是基于轮询（基于轮询的属于同步）：这会影响自动重试、毒消息导致的消息卡住等问题。
  * 参见 [Understanding the Different Ways to Invoke Lambda Functions](https://aws.amazon.com/blogs/architecture/understanding-the-different-ways-to-invoke-lambda-functions/)
* 如果 Lambda 只是在 API Gateway 和后端 AWS 服务之间做一层纯转发的胶水，可以考虑用 [API Gateway Service Proxies](https://lumigo.io/blog/the-why-when-and-how-of-api-gateway-service-proxies/) 把 Lambda 去掉，更简单也更便宜。
* 内存
* DLQ（死信队列）
* Lambda Destinations（仅适用于异步调用）
* 预留并发（reserved concurrency）：分配给某个特定函数的并发。例如：我希望函数 X 始终能同时跑 10 个调用
* 预置并发（provisioned concurrency）：预热好的 Lambda 实例，没有冷启动，适合对延迟敏感的场景
    * 可以选择配合 Auto Scaling，根据指标和 / 或定时计划来调整。
    * 超出部分会溢出到按需扩展（Lambda 的默认方式）
    * 预置并发占用的是你所在区域的并发配额
* 并发执行数（限流）：每个账号 1000
* 超时：15 分钟
    * 根据 context 里提供的剩余调用时间，在代码里设置超时
* 突发并发：500 - 3000
* 突发扩展速度：每分钟新增 500 个实例

* 基于轮询的事件源选项（Kinesis、DynamoDB、SQS）
    * 失败时的目标（SNS 或 SQS）
    * 重试次数
    * 记录的最大存活时间：可以用来实现减载（优先处理较新的消息）
    * 出错时拆分批次
    * 每个分片的并发批次数


### [SNS](https://aws.amazon.com/sns/) {#sns}

* 通过扇出（fan out）应对规模
* 用 [KMS](https://aws.amazon.com/kms/) 加密消息内容

### [SQS](https://aws.amazon.com/sqs/) {#sqs}

* 批大小：整个批次作为一个整体失败
* 可见性超时：设为 Lambda 超时时间的 6 倍
* 消息保留期
* 投递延迟：最多 15 分钟
* 类型：标准队列 vs FIFO
    * 标准队列：至少一次投递，需要保证幂等
* 对队列深度设置告警
* KMS

### [Kinesis](https://aws.amazon.com/kinesis/) {#kinesis}

* 分区键（partition key）：要谨慎选择，因为顺序只在单个分片内有保证，而分区键决定了消息落在哪个分片上
* 毒消息（会一直重试直到成功，可能导致积压）
* 用 [KMS](https://aws.amazon.com/kms/) 加密消息内容
* 通过 AWS::Kinesis::StreamConsumer 实现增强型扇出（enhanced fan-out）。每个消费者在订阅的每个分片上都能获得每秒 2 MiB 的吞吐，每个流最多可以订阅 5 个消费者。

### [EventBridge](https://aws.amazon.com/eventbridge/) {#eventbridge}

* PutEvents：每个区域每秒 2400 个请求
* 调用[配额](https://docs.aws.amazon.com/eventbridge/latest/userguide/cloudwatch-limits-eventbridge.html)：每个区域每秒 4500 个请求（一次调用指的是一个事件匹配到某条规则，并被发送到该规则的目标）

### [DynamoDB](https://aws.amazon.com/dynamodb/) {#dynamodb}

* 全局表（global tables）：用于构建高韧性的双活（active-active）架构
* 限流
* Streams：数据保留 24 小时。注意毒消息（会一直重试直到成功，可能导致积压）
* 分区键：让数据均匀分布在各个节点上，尽量减少热分区
* TTL：数据能否自动删除

### [Step Functions](https://aws.amazon.com/step-functions/) {#step-functions}

* 标准工作流（Standard Workflows）vs [快速工作流（Express Workflows）](https://aws.amazon.com/about-aws/whats-new/2019/12/introducing-aws-step-functions-express-workflows/)
* 用 [Saga](https://theburningmonk.com/2017/07/applying-the-saga-pattern-with-aws-lambda-and-step-functions/) 模式实现回滚
* 寻找可以用 [并行 Map](https://aws.amazon.com/blogs/aws/new-step-functions-support-for-dynamic-parallelism/) 的地方：让任务并行执行

### [API Gateway](https://aws.amazon.com/api-gateway/) {#api-gateway}

* REST API vs [HTTP API](https://aws.amazon.com/blogs/compute/announcing-http-apis-for-amazon-api-gateway/)（[更便宜](https://aws.amazon.com/api-gateway/pricing/)）
* [缓存](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-caching.html)：按时间收取固定费用，不是按用量付费
* 限流
* 超时：29 秒
* 认证：Cognito、JWT、IAM（AWS SigV4）、自定义 Lambda 授权
* 用 OpenAPI 规范做请求体校验
* Service Proxies：中间不需要 Lambda 做胶水
* 自定义域名
* WebSocket

### [CloudFront](https://aws.amazon.com/cloudfront/) {#cloudfront}

* 用 [源访问身份（Origin Access Identity）](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html) 强制流量经过 CloudFront，去掉对 S3 网站域名 URL 的直接访问
* [签名 URL 或签名 Cookie](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/PrivateContent.html)
* Lambda@Edge：处理仅涉及请求头的请求、重写 URL、服务端渲染（SSR）、认证等
* 缓存失效（invalidation）
* 非 GET 的 HTTP 方法支持：必须显式开启对 PUT、POST、PATCH 等方法的支持
* 前面挂一层 WAF

### [Route53](https://aws.amazon.com/route53/) {#route53}

* 面向多区域的全球化方案，可以用[地理位置临近路由（Geoproximity routing）](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy.html#routing-policy-geoproximity)

### [Global Accelerator](https://aws.amazon.com/global-accelerator/) {#global-accelerator}

> 利用 AWS 全球网络优化从用户到应用的路径，最多可将流量性能提升 60%

### [WAF](https://aws.amazon.com/waf/) {#waf}

* 可以放在 API Gateway 或 CloudFront 前面
* API Gateway 有一部分功能和 WAF 是重叠的，需要判断该用哪个服务。
