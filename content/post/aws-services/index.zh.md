 +++
author = "Brian Pfeil"
categories = ["aws"]
date = 2020-03-29T09:40:13-04:00
description = "常用 AWS 服务速查：每个服务在架构设计时要考虑的要点和关键特性"
draft = false
slug = "aws-services"
tags = ["aws"]
title = "AWS 服务速查"
summary = "常用 AWS 服务的简明说明，以及每个服务在架构设计时要考虑的要点"

+++

# AWS 服务速查 {#aws-services}

下面这些是做 AWS 方案时最常用到的服务。每个服务我都列出了在架构和设计时需要考虑的要点和关键特性。

（译注：AWS 中国区域（北京、宁夏）由本地合作伙伴独立运营，需要单独的账号，部分服务或功能在中国区可能尚未上线，选型前请先确认。）

- [Serverless 服务](#serverless-services)
- [Serverless 的好处](#serverless-benefits)
- [相关模式](#relevant-patterns)
- [部署方式](#deployment-types)
- [网络与内容分发](#networking-and-content-delivery)
  - [VPC](#vpc)
  - [ELB/ALB](#elbalb)
  - [PrivateLink / VPC Endpoint](#privatelink--vpc-endpoint)
  - [Route 53](#route-53)
  - [Cloud Map](#cloud-map)
  - [Global Accelerator](#global-accelerator)
  - [CloudFront](#cloudfront)
  - [API Gateway](#api-gateway)
  - [AppSync](#appsync)
- [计算](#compute)
  - [EC2](#ec2)
  - [ECS](#ecs)
  - [ECR](#ecr)
  - [Fargate](#fargate)
  - [Batch](#batch)
  - [EKS](#eks)
  - [App Runner](#app-runner)
  - [LightSail](#lightsail)
  - [Elastic Beanstalk](#elastic-beanstalk)
  - [Lambda](#lambda)
  - [Lambda@Edge](#lambdaedge)
  - [EC2 Image Builder](#ec2-image-builder)
- [存储](#storage)
  - [S3](#s3)
  - [Glacier](#glacier)
  - [EFS（Elastic File System）](#efs-elastic-file-system)
  - [FSx](#fsx)
  - [FSx for Windows File Server](#fsx-for-windows-file-server)
  - [FSx for Lustre](#fsx-for-lustre)
  - [FSx for ONTAP](#fsx-for-ontap)
  - [Storage Gateway](#storage-gateway)
  - [Amazon File Cache](#amazon-file-cache)
  - [EBS](#ebs)
  - [AWS Transfer](#aws-transfer)
  - [AWS Backup](#aws-backup)
- [数据库](#database)
  - [DynamoDB](#dynamodb)
  - [DocumentDB（兼容 MongoDB）](#documentdb-mongodb-compatibility)
  - [RDS](#rds)
  - [Amazon Aurora](#amazon-aurora)
  - [Aurora Serverless](#aurora-serverless)
  - [Redshift](#redshift)
  - [Redshift Serverless](#redshift-serverless)
  - [ElastiCache](#elasticache)
  - [ElasticSearch / OpenSearch](#elasticsearch--opensearch)
  - [Amazon OpenSearch Serverless](#amazon-opensearch-serverless)
  - [Neptune](#neptune)
  - [Timestream](#timestream)
  - [Cloud Directory](#cloud-directory)
  - [SSM Parameter Store](#ssm-parameter-store)
- [应用集成](#application-integration)
  - [AppFlow](#appflow)
  - [Step Functions](#step-functions)
  - [SNS](#sns)
  - [SQS](#sqs)
  - [SES](#ses)
  - [EventBridge](#eventbridge)
  - [Kinesis](#kinesis)
  - [AWS Application Composer](#aws-application-composer)
- [数据分析](#analytics)
  - [Kinesis Data Analytics](#kinesis-data-analytics)
  - [Pinpoint](#pinpoint)
  - [EMR](#emr)
  - [Data Pipelines](#data-pipelines)
  - [Glue](#glue)
  - [Glue DataBrew](#glue-databrew)
  - [Athena](#athena)
  - [QuickSight](#quicksight)
  - [Lake Formation](#lake-formation)
- [管理与治理](#management--governance)
  - [Well-Architected Framework（架构完善框架）](#well-architected-framework)
  - [Control Tower](#control-tower)
  - [Organizations](#organizations)
  - [CloudFormation](#cloudformation)
  - [Serverless Application Repository（SAR）](#serverless-application-repository-sar)
  - [Service Catalog](#service-catalog)
  - [Config](#config)
  - [AppConfig](#appconfig)
  - [CloudWatch Logs](#cloudwatch-logs)
  - [CloudWatch Events（见 EventBridge）](#cloudwatch-events-see-eventbridge)
  - [CloudWatch Insights](#cloudwatch-insights)
  - [CloudWatch Metrics](#cloudwatch-metrics)
  - [CloudWatch Dashboards](#cloudwatch-dashboards)
  - [CloudWatch Alarms](#cloudwatch-alarms)
  - [CloudWatch Synthetics（Canaries）](#cloudwatch-synthetics-canaries)
  - [CloudTrail](#cloudtrail)
  - [Proton](#proton)
- [开发者工具](#developer-tools)
  - [AWS Application Composer](#aws-application-composer-1)
  - [Cloud9](#cloud9)
  - [CodeCommit](#codecommit)
  - [CodeBuild](#codebuild)
  - [CodeDeploy](#codedeploy)
  - [CodePipeline](#codepipeline)
  - [CodeArtifact](#codeartifact)
  - [X-Ray](#x-ray)
  - [AWS CLI](#aws-cli)
  - [Amplify](#amplify)
  - [SAM（Serverless Application Model）](#sam-serverless-application-model)
  - [CDK](#cdk)
  - [AWS SDKs](#aws-sdks)
- [迁移与传输](#migration--transfer)
  - [AWS DataSync](#aws-datasync)
  - [AWS DMS（Database Migration Service）](#aws-dms-database-migration-service)
- [机器学习](#machine-learning)
  - [SageMaker](#sagemaker)
  - [Comprehend](#comprehend)
  - [Polly](#polly)
  - [Rekognition](#rekognition)
  - [Textract](#textract)
  - [Translate](#translate)
  - [Transcribe](#transcribe)
  - [Forecast](#forecast)
  - [Personalize](#personalize)
  - [Lex](#lex)
  - [Kendra](#kendra)
- [安全、身份与合规](#security-identity-and-compliance)
  - [IAM](#iam)
  - [Cognito](#cognito)
  - [Secrets Manager](#secrets-manager)
  - [WAF](#waf)
  - [Certificate Manager（ACM）](#certificate-manager-acm)
  - [KMS](#kms)
  - [Directory Service](#directory-service)
- [媒体服务](#media-services)
  - [Amazon Interactive Video Service](#amazon-interactive-video-service)

## Serverless 服务 {#serverless-services}

- [Route53](#route-53)
- [Global Accelerator](#global-accelerator)
- [WAF](#waf)
- [Cognito](#cognito)
- [CloudFront](#cloudfront)
- [API Gateway](#api-gateway)
- [AppSync](#appsync)
- [Amplify](#amplify)
- [Lambda](#lambda)
- [DynamoDB](#dynamodb)
- [S3](#s3)
- [SNS](#sns)
- [SQS](#sqs)
- [SES](#ses)
- [Kinesis](#kinesis)
- [EventBridge](#eventbridge)
- [Glue](#glue)
- [Step Functions](#step-functions)
- [Athena](#athena)
- [SSM Parameter Store](#ssm-parameter-store)
- [Secrets Manager](#secrets-manager)
- [AppConfig](#appconfig)
- [AWS Config](#config)
- [CloudWatch Synthetics（Canaries）](#cloudwatch-synthetics-canaries)
- [CloudWatch Metrics 和 Alarms](#cloudwatch-metrics)
- [CloudWatch Logs](#cloudwatch-logs)
- [CloudFormation](#cloudformation)
- [Serverless Application Repository（SAR）](#serverless-application-repository-sar)
- [SAM（Serverless Application Model）](#sam-serverless-application-model)
- [CDK](#cdk)
- [X-Ray](#x-ray)

## Serverless 的好处 {#serverless-benefits}

* 要自己管的东西更少
* 运维更少，甚至零运维
* 成本：按用量付费
* 弹性伸缩，基本不用再操心扩容上限
* 更快交付价值
* 团队规模化 / 更契合组织结构
* 持久性 / 韧性：服务自带跨可用区（AZ）或跨区域的复制
* 每个服务都有软限制（soft limit）作为保护

---

## 相关模式 {#relevant-patterns}

* 事件溯源（event sourcing）
* 熔断器（circuit breaker）：触发熔断，防止下游系统被压垮
* 削峰 / 负载卸除（load shedding）：避免积压越堆越多
* 处理毒消息（poison message）：它会卡住 Kinesis 和 DynamoDB Streams，让消费无法继续往前推进
* 避免分布式事务。比如一个 Lambda 既把任务发到 SQS，又把状态写进 DynamoDB，这时就该拆开：Lambda 把任务状态写进 DynamoDB -> DynamoDB Stream -> 另一个 Lambda 把任务发到 SQS
* 绞杀者模式（strangler）：从单体逐步迁移到 Serverless。比如数据库层：一段时间内 RDS 和 DynamoDB 并行运行，两边同时更新

---

## 部署方式 {#deployment-types}

* 一次性全量（all-at-once）
* 蓝绿部署（blue/green）
* 金丝雀（canary）：按百分比切流量，同时盯着指标
* 线性（linear）：按配置时给定的百分比，逐步增加切到新版本的流量。

---

## 网络与内容分发 {#networking-and-content-delivery}

### VPC {#vpc}

* 虚拟私有云（virtual private cloud）
* 子网、路由表、互联网网关（internet gateway）、弹性 IP、NAT 网关、网络 ACL、安全组、前缀列表（prefix list）

### ELB/ALB {#elbalb}

* Elastic Load Balancing（TCP）

* ALB 应用负载均衡器（application load balancer）：七层（HTTP/HTTPS 流量），灵活
* NLB 网络负载均衡器（network load balancer）：四层（TLS/TCP/UDP 流量），支持静态 IP
* CLB 经典负载均衡器（classic load balancer）：四层/七层（HTTP/TCP/SSL 流量），老产品，别再用了

* NLB 只是转发请求，而 ALB 会检查 HTTP 请求头的内容来决定把请求路由到哪里。也就是说，ALB 做的是基于内容的路由。
* 资源类型层级
  * `AWS::ElasticLoadBalancingV2::LoadBalancer -> AWS::ElasticLoadBalancingV2::Listener -> [AWS::ElasticLoadBalancingV2::ListenerRule] (e.g. path based) -> AWS::ElasticLoadBalancingV2::TargetGroup -> [Instance | IP Address | Lambda | ALB]`

### PrivateLink / VPC Endpoint {#privatelink--vpc-endpoint}

* PrivateLink 让你可以访问 AWS 服务，以及其他 AWS 客户托管的服务，同时网络流量始终留在 AWS 网络内部。
* 从 VPC 访问 AWS 服务，不用走公网
* 让你的 VPC 私密地连接到受支持的 AWS 服务，以及由 PrivateLink 提供的 VPC 终端节点服务，不需要互联网网关、NAT 设备、VPN 连接或 AWS Direct Connect
* 网关终端节点（gateway endpoint）：用于 S3 和 DynamoDB，通过 VPC 路由表生效。
    * 它是一个网关，你在路由表里把它设为发往受支持 AWS 服务的流量的路由目标
* 接口终端节点（interface endpoint）：用于其他所有服务，通过 VPC/子网的 DNS 解析生效
    * 它是一块弹性网卡（ENI），带一个从你子网 IP 段里分配的私有 IP，作为发往受支持服务的流量入口
    * 需要指定子网、安全组、IAM 策略文档，并开启私有 DNS
* [VPC 终端节点服务](https://docs.aws.amazon.com/vpc/latest/privatelink/endpoint-service.html)：在你自己的 VPC 里搭一个应用，把它配置成由 AWS PrivateLink 提供的服务（称为终端节点服务，endpoint service）。其他 AWS 主体可以用接口 VPC 终端节点，从他们的 VPC 连到你的终端节点服务。你是服务提供方，连到你服务的那些 AWS 主体是服务使用方。
  ![](https://docs.aws.amazon.com/vpc/latest/privatelink/images/vpc-endpoint-service.png)

### Route 53 {#route-53}

* 托管 DNS
* 可靠性 / 容灾（DR）的核心服务
* 公有域和私有域（托管区域，hosted zone）
* 可以路由到 AWS 服务：CloudFront、API Gateway、ELB、RDS、S3 存储桶、EC2、VPC 接口终端节点
* 记录集（record set）、TTL
* 健康检查：检查公网端点，或者基于 CloudWatch 指标（比如用于私有端点，见 [`AlarmIdentifier`](https://docs.aws.amazon.com/Route53/latest/APIReference/API_HealthCheckConfig.html#Route53-Type-HealthCheckConfig-AlarmIdentifier)）
  * 健康检查可以关联到记录集上，比如 Route 53 的故障转移（failover）记录集。
* 基于 DNS 的负载均衡
* 路由策略：基于延迟的路由、Geo DNS、地理邻近（Geoproximity）路由、加权轮询
* 域名注册
* 地理位置路由、地理邻近路由
* 别名记录（alias，AWS 特有，用于根域名 / 裸域名）
* [AWS Route53 — Cheat Sheet(In 2 Minutes)](https://medium.com/@kumargaurav1247/aws-route53-cheat-sheet-in-2-minutes-ada9b7f0fcb)

### Cloud Map {#cloud-map}

* 通过 API 或 DNS 给云资源命名并实现服务发现

### Global Accelerator {#global-accelerator}

* 利用高可用、不拥塞的 AWS 全球网络，把用户的互联网流量引到你部署在 AWS 上的应用
* 通过静态 IP 地址为应用提供固定入口
* 为你的应用分配全球唯一、不会变化的静态 Anycast IP 地址

### CloudFront {#cloudfront}

* CDN
* POP / 边缘节点：流量走 AWS 全球基础设施
* 价格等级（price class）
* 用 ACM 管理 TLS/SSL 证书
* 缓存策略：Cookie、请求头、查询字符串、TTL 等配置
* [源访问身份（origin access identity）](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html)
* 回源自定义请求头
* 签名 URL 或签名 Cookie
* 源站组（origin group）：一个主源站，外加一个用于故障转移的备用源站
* 自定义错误响应：把 HTTP 错误码映射到某个响应页面路径
* 地理限制
* Lambda@Edge：处理请求头、改写 URL、服务端渲染（SSR）、鉴权等等。
* CloudFront Functions：运行轻量的 JavaScript 代码
  * 不能访问网络和文件系统。
  * 最长运行时间：不到 1 毫秒。
  * Lambda@Edge 部署在 13 个区域性边缘缓存节点之一，而 CloudFront Functions 部署得更靠下、离用户更近，在 280 多个边缘节点上运行
* [CloudFront KeyValueStore](https://aws.amazon.com/blogs/aws/introducing-amazon-cloudfront-keyvaluestore-a-low-latency-datastore-for-cloudfront-functions/)：低延迟的内存数据存储，可以在 CloudFront Function 里读写数据
* 缓存失效（invalidation）
* 支持 GET 以外的 HTTP 方法，但必须显式开启对 PUT、POST、PATCH 等方法的支持
* 可以关联 WAF
* 可以指向 Object Lambda Access Point

### API Gateway {#api-gateway}

* REST API 与 HTTP API 的区别（成本）。见 [Choosing between HTTP APIs and REST APIs](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-vs-rest.html)
* 边缘优化（CloudFront）端点和区域端点
* 缓存（memcached）（按时间收固定费用，不是按用量付费）
* API Key
* 使用计划（Usage Plan）/ 配额
* 客户端证书：确保发到后端的请求确实来自 API Gateway
* 限流
* 前面挂上 WAF 后，可以设置基于速率的规则，限定每个客户端 IP 在一个持续滚动更新的 5 分钟窗口内允许的请求数。*这个不需要 API Key*
* 超时：29 秒
* 请求（POST）负载上限 10 MB。响应大小没有限制（我用代理集成测过下载 200 MB 的视频文件）
* 鉴权：Cognito、JWT、IAM（AWS SigV4）、自定义 Lambda 鉴权器
* 用 OpenAPI / Swagger 规范做负载校验
* 服务集成：中间不需要 Lambda 当胶水，比如 API Gateway -> Step Functions
* Velocity 模板（VTL）：请求/响应映射
* 自定义域名
  * [custom domain names for REST APIs](https://docs.aws.amazon.com/apigateway/latest/developerguide/how-to-custom-domains.html)
  * [custom domain names for HTTP APIs](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-custom-domain-names.html)
* [私有 REST API](https://docs.aws.amazon.com/apigateway/latest/developerguide/apigateway-private-apis.html)：只能从你的 VPC 内部访问的端点
  * 见[示意图](https://d2908q01vomqb2.cloudfront.net/1b6453892473a467d07372d45eb05abc2031647a/2021/08/10/Screen-Shot-2021-08-10-at-1.33.13-PM.png)
* [API Gateway 私有集成](https://docs.aws.amazon.com/apigateway/latest/developerguide/set-up-private-integration.html)：把 VPC 里的 HTTP/HTTPS 资源暴露出来，供 VPC 外的客户端访问
  * [VPC links for REST APIs](https://docs.aws.amazon.com/apigateway/latest/developerguide/set-up-private-integration.html)：API Gateway 端点 ->（VPC 内的 NLB）
  * [VPC links for HTTP APIs](https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-vpc-links.html)：API Gateway 端点 ->（VPC 内的负载均衡器）
  * 见 [Understanding VPC links in Amazon API Gateway private integrations](https://aws.amazon.com/blogs/compute/understanding-vpc-links-in-amazon-api-gateway-private-integrations/)
  * 见[示意图](https://d2908q01vomqb2.cloudfront.net/1b6453892473a467d07372d45eb05abc2031647a/2021/08/10/Screen-Shot-2021-08-10-at-1.35.25-PM.png)
* WebSocket
* Lambda 集成。部署时指向 Lambda 别名（alias）。
* 阶段（stage）
* Mock 集成 / 模拟响应

### AppSync {#appsync}

* 托管的 GraphQL 服务
* 可以集成 Amazon DynamoDB、Amazon Elasticsearch 和 AWS Lambda
* 解析器（resolver）
* 用 Velocity（VTL）写解析器映射模板
* 实时订阅
* AWS 特有的 GraphQL schema [`@directives`](https://docs.amplify.aws/cli/graphql-transformer/directives)，用于模型（DynamoDB）、鉴权（Cognito）等
* GraphiQL
* 用 JavaScript 替代 VTL 的支持即将推出（2021-03-28）

---

## 计算 {#compute}

### EC2 {#ec2}

* AMI
* 弹性 IP
* 自动伸缩组（ASG，用启动模板）
* UserData：实例启动时执行的脚本
* EC2 元数据服务

### ECS {#ecs}

* 容器管理服务
* Fargate 和 EC2 两种启动类型
* 优先选 ECS on Fargate，而不是 ECS on EC2。用 Fargate 就不用自己管 EC2 集群了
* 如果用 ECS on EC2，系统选 Bottlerocket
  * [Using Bottlerocket with Amazon ECS](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/ecs-bottlerocket.html) *Bottlerocket 操作系统的 Amazon ECS 优化 AMI 版本以 AMI 形式提供*
* 任务定义（task definition）
* 服务（Service）：让某个任务定义始终保持指定数量的实例在运行
  * 服务负载均衡：把流量均匀分到服务里的各个任务上
  * 服务自动伸缩：通过 Application Auto Scaling 服务，基于 CPU/内存使用率的 CloudWatch 指标
* 持久化存储用 EFS 或 EBS
    * 推荐 EFS。可以被多个 ECS 任务同时挂载，并行访问
    * EBS 也能用，但它和宿主 EC2 实例绑定，Fargate 上不支持。
 

### ECR {#ecr}

* 容器镜像仓库服务
* 核心概念
    * 注册表（Registry）：可以在你的注册表里创建镜像仓库，把镜像存进去
    * 授权令牌（Authorization token）：客户端在推送和拉取镜像之前，必须以 AWS 用户身份向 Amazon ECR 注册表认证
    * 仓库（Repository）：存放 Docker 镜像、开放容器倡议（OCI）镜像以及 OCI 兼容的制品
    * 仓库策略（Repository policy）：用仓库策略控制对仓库及其中镜像的访问
    * 镜像（Image）：向仓库推送、从仓库拉取容器镜像
        * 可以在 ECS 任务定义和 EKS Pod 规约里使用
* ECR Public（公共仓库）
* 基于 AWS IAM 的资源级权限
* [Announcing Pull Through Cache Repositories for Amazon Elastic Container Registry](https://aws.amazon.com/blogs/aws/announcing-pull-through-cache-repositories-for-amazon-elastic-container-registry/)

### Fargate {#fargate}

[文档 | Amazon ECS on AWS Fargate](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/AWS_Fargate.html)

* 容器
* 任务定义
* 运行容器，无需管理服务器或集群
* 不用再选服务器类型、决定什么时候扩容集群，也不用去优化集群的装箱（bin packing）。
* 用 Fargate 启动类型运行任务和服务时，你只需把应用打包进容器，声明 CPU 和内存需求，定义网络和 IAM 策略，然后启动应用即可。
* Fargate 上的 Amazon ECS 任务可以用基本认证访问私有镜像仓库（包括 Docker Hub）。开启私有仓库认证后，就能在任务定义里使用私有 Docker 镜像。
* Fargate Spot：能容忍中断的 Amazon ECS 任务可以用比 Fargate 正常价格更低的折扣价运行。Fargate Spot 用的是闲置算力，AWS 需要收回算力时，会提前两分钟发出警告，然后中断你的任务。
* ECS 服务：期望任务数。让你在 Amazon ECS 集群里同时运行并维持指定数量的任务定义实例。如果某个任务因为任何原因失败或停止，Amazon ECS 服务调度器会再启动一个任务定义的实例来替换它，以保持服务中的期望任务数。
  * 前面可以选择挂一个 ALB
  * [服务自动伸缩](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/service-auto-scaling.html)通过 Application Auto Scaling 服务实现。见 [How can I configure Amazon ECS Service Auto Scaling on Fargate?](https://aws.amazon.com/premiumsupport/knowledge-center/ecs-fargate-service-auto-scaling/)
* 默认多可用区：*Fargate 会尽量把任务分散放到所有可用的可用区*
* [部署类型](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/deployment-types.html)：滚动更新、蓝绿部署（通过 CodeDeploy）

### Batch {#batch}

* 用容器运行批处理计算作业
* 核心概念：
  * 计算环境（Compute Environment）：一组托管或非托管的计算资源，用来运行作业。Fargate 或 EC2。可以指定环境的最小、期望和最大 vCPU 数。
  * 作业队列（Job Queue）：背后对应 1 个或多个计算环境，可以设置优先级
  * 作业定义（Job Definition）：CPU 和内存需求，以及访问其他 AWS 资源用的 IAM 角色
  * 作业（Job）：在 Fargate 或 EC2 上跑的东西，可以是 shell 脚本、Linux 可执行文件或 Docker 容器镜像
    * [数组作业（Array Jobs）](https://docs.aws.amazon.com/batch/latest/userguide/array_jobs.html)：运行并行作业，比如蒙特卡洛模拟、参数扫描或大型渲染任务。每个作业都会拿到一个环境变量 `AWS_BATCH_JOB_ARRAY_INDEX`，表示*当前索引*
    * [自动重试作业](https://docs.aws.amazon.com/batch/latest/userguide/job_retries.html)
    * [作业依赖](https://docs.aws.amazon.com/batch/latest/userguide/job_dependencies.html)

### EKS {#eks}

* 托管 Kubernetes
* 自动化容器化应用的部署、伸缩和管理

### App Runner {#app-runner}

* 服务类型
  * [基于镜像的服务](https://docs.aws.amazon.com/apprunner/latest/dg/service-source-image.html)：容器镜像（Docker）
  * [基于代码的服务](https://docs.aws.amazon.com/apprunner/latest/dg/service-source-code.html)：源代码加一个受支持的运行时（[托管平台](https://docs.aws.amazon.com/apprunner/latest/dg/service-source-code.html#service-source-code.managed-platforms)，比如 Python、Node.js、Java、.NET、PHP、Ruby、Go）
    * 用源代码仓库创建 AWS App Runner 服务时，App Runner 需要知道如何构建和启动你的服务。可以用[配置文件](https://docs.aws.amazon.com/apprunner/latest/dg/config-file.html)（[`apprunner.yaml`](https://docs.aws.amazon.com/apprunner/latest/dg/config-file-examples.html)）来设置服务选项。
* 服务来源：源代码（Python、Node、Java 等，使用其提供的托管运行时）和源镜像（容器 / Docker 镜像）。
* 计算配置：从 0.25 vCPU（512 MB 内存）到最高 4 vCPU（12 GB 内存）
* 服务端点支持公有和私有（VPC）两种
* 代码仓库来源：支持 GitHub、Bitbucket 和 ECR
* **私有服务（端点）**：可以从 VPC 内部访问 App Runner 服务。
  * [Enabling Private endpoint for incoming traffic](https://docs.aws.amazon.com/apprunner/latest/dg/network-pl.html)
  * [AWS::AppRunner::VpcIngressConnection](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-apprunner-vpcingressconnection.html)：把 App Runner 服务关联到一个 Amazon VPC 终端节点
    * [AWS::AppRunner::VpcIngressConnection.DomainName](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-apprunner-vpcingressconnection.html#DomainName-fn::getatt)。用 `!Sub https://${AppRunnerService1VpcIngressConnection.DomainName}` 拼出 URL
  * 创建 [AWS::EC2::VPCEndpoint](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-ec2-vpcendpoint.html)，并设置 `ServiceName: !Sub "com.amazonaws.${AWS::Region}.apprunner.requests"`
  * 完整示例见 [KarlDeux/arps/template.yaml](https://github.com/KarlDeux/arps/blob/master/template.yaml)。
* 服务访问 VPC 里的资源：比如应用访问跑在 VPC 里的 RDS 数据库
  * VPC Connector：通过创建 VPC 终端节点，把你的服务关联到某个 VPC
  * [Enabling VPC access for outgoing traffic](https://docs.aws.amazon.com/apprunner/latest/dg/network-vpc.html)
  * [AWS::AppRunner::VpcConnector](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-apprunner-vpcconnector.html)


### LightSail {#lightsail}

* 虚拟服务器、存储、数据库和网络，价格低且可预期。
* 底层是 EC2，但更容易上手
* 类似 DigitalOcean

### Elastic Beanstalk {#elastic-beanstalk}

* PaaS，支持各种语言运行时和 Docker 容器
* 类似 Heroku
* 新应用推荐用 [App Runner](#app-runner)

### Lambda {#lambda}

* 调用方式：同步、异步、基于轮询 / 流处理（基于轮询其实是同步调用，通过事件源映射实现），以及响应流式传输（response streaming）
* 内存：内存和 CPU 共用一个旋钮（128 MB 到 10,240 MB，最多 6 个 vCPU）
* [Lambda 函数 URL](https://docs.aws.amazon.com/lambda/latest/dg/lambda-urls.html)
* 死信队列（DLQ）
* Lambda Destinations（仅限异步调用）
* 预留并发（reserved concurrency）：分配给某个函数专用的并发。比如我希望函数 X 无论何时都能同时跑 10 个调用
* 预置并发（provisioned concurrency）：预热好的 Lambda 实例，没有冷启动。适合对延迟敏感的场景
    * 可以选择配合自动伸缩，根据指标和/或定时计划调整。
    * 超出部分会溢出到按需伸缩（Lambda 的默认行为）
    * 预置并发占用的是你所在区域的并发配额
* 并发执行数（超出会被限流）：每个账号 1000
* 超时：15 分钟
    * 根据 context 里提供的剩余调用时间来设置代码内部的超时
* 突发并发：500 - 3000
* 突发扩容：每分钟 500 个新实例
* 基于轮询的事件源选项（Kinesis、DynamoDB、SQS）
    * 失败目标（on-failure destination，SNS 或 SQS）
    * 重试次数
    * 记录最大存留时间：可以用来实现负载卸除（优先处理较新的消息）
    * 出错时拆分批次
    * 每个分片的并发批次数
* API Gateway -> Lambda
* ALB -> Lambda
* 服务集成：[Using AWS Lambda with other services - AWS Lambda](https://docs.aws.amazon.com/lambda/latest/dg/lambda-services.html)
* [Lambda 私有端点](https://aws.amazon.com/blogs/aws/new-use-aws-privatelink-to-access-aws-lambda-over-private-aws-network/)：从 VPC 访问 Lambda，不经过公网
* [Lambda Extensions](https://docs.aws.amazon.com/lambda/latest/dg/runtimes-extensions-api.html)：放在 /opt/extensions 下、遵循 [Lambda Extensions API](https://docs.aws.amazon.com/lambda/latest/dg/runtimes-extensions-api.html) 的可执行文件
* [容器镜像](https://docs.aws.amazon.com/lambda/latest/dg/lambda-images.html)
  * [运行时接口客户端（Runtime interface clients）](https://docs.aws.amazon.com/lambda/latest/dg/runtimes-images.html#runtimes-api-client)
    * 容器镜像里的运行时接口客户端负责 Lambda 和你的函数代码之间的交互
    * Lambda 为每个受支持的运行时都提供了开源的运行时接口客户端，比如 Node.js、Python 等。
  * [Lambda Runtime Interface Emulator](https://github.com/aws/aws-lambda-runtime-interface-emulator/)
    * 可以在本地测试打包成容器镜像的 Lambda 函数
    * 一个 Web 服务器，把 HTTP 请求转换成 JSON 事件，功能上和 Lambda Runtime API 保持一致
  * 镜像最大：10 GB
* [Lambda Wrapper Scripts | Modifying the runtime environment](https://docs.aws.amazon.com/lambda/latest/dg/runtimes-modify.html#runtime-wrapper)：自定义 Lambda 函数运行时的启动行为，比如设置环境变量、添加或修改参数。
  * 代码示例 [aws-samples/aws-lambda-environmental-variables-from-aws-secrets-manager](https://github.com/aws-samples/aws-lambda-environmental-variables-from-aws-secrets-manager/blob/main/README.md)
* [AWS Lambda Operator Guide](https://docs.aws.amazon.com/lambda/latest/operatorguide/intro.html)
* [Lambda 运行时管理控制](https://aws.amazon.com/blogs/compute/introducing-aws-lambda-runtime-management-controls/)
  * 能看到函数当前用的是运行时的哪个补丁版本，以及运行时更新是什么时候应用的
  * 可以选择让运行时更新和函数部署同步进行
  * 可以把函数回滚到更早的运行时版本。
    * 示例：Lambda 的 CloudWatch 日志行
      `Runtime Version: python:3.9.v14	Runtime Version ARN: arn:aws:lambda:eu-south-1::runtime:7b620fc2e66107a1046b140b9d320295811af3ad5d4c6a011fad1fa65127e9e6I`
* [Introducing AWS Lambda response streaming](https://aws.amazon.com/blogs/compute/introducing-aws-lambda-response-streaming/)
  * 可以发送超过 Lambda 6 MB 响应负载上限的响应，软限制最高 20 MB。

**AWS Lambda 的责任共担模型**

![AWS Lambda 的责任共担模型](https://substackcdn.com/image/fetch/w_1456,c_limit,f_webp,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fd5495203-d9b4-4804-a246-7e9a50dc111d_599x287.png)

### Lambda@Edge {#lambdaedge}

* Amazon CloudFront 的一项功能，让代码在离应用用户更近的地方运行，从而提升性能、降低延迟

### EC2 Image Builder {#ec2-image-builder}

> 自动化地创建、管理和部署定制化、安全且保持最新的“黄金”服务器镜像，镜像里预装、预配置好软件和设置，满足特定的 IT 标准。

* 自动构建 EC2 AMI 和 Docker 镜像

---

## 存储 {#storage}

### S3 {#s3}

* 对象 / Blob 存储，提供强一致的写后读（read-after-write）
* 存储桶版本控制
* 用预签名 URL 访问私有内容（下载或上传）
* [S3 批量操作](https://docs.aws.amazon.com/AmazonS3/latest/dev/batch-ops-basics.html)
* S3 Select
* 通过 Athena 查询
* [批量操作](https://docs.aws.amazon.com/AmazonS3/latest/userguide/batch-ops-basics.html)：对清单（manifest）里列出的一批对象执行操作，比如调用 Lambda、复制等。
* [存储类别](https://docs.aws.amazon.com/AmazonS3/latest/userguide/storage-class-intro.html)：Standard、Standard-IA、Intelligent-Tiering、One Zone-IA、Glacier Instant Retrieval、Glacier Flexible Retrieval、Glacier Deep Archive
* 生命周期规则：在存储层级之间迁移对象以节省成本
* [复制：跨区域、同区域](https://docs.aws.amazon.com/AmazonS3/latest/userguide/replication.html)
* 访问点（access point）：用于大规模管理数据访问。每个访问点都有唯一的主机名，对经由它发出的所有请求强制执行各自的权限和网络控制；很多应用各自带着自己的一套权限访问同一个桶时，用它就能扩展开。
* [S3 Object Lock](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html)：一次写入、多次读取（WORM）模型，支持保留期和法律保留（legal hold）。
* [静态网站托管](https://docs.aws.amazon.com/AmazonS3/latest/userguide/WebsiteHosting.html)
* [多区域访问点（Multi-Region Access Points）](https://docs.aws.amazon.com/AmazonS3/latest/userguide/MultiRegionAccessPoints.html)
    * 解决的痛点：管理这种共享桶的访问，需要用一个桶策略去控制几十上百个权限级别各不相同的应用
    * [Multi-Region access points](https://aws.amazon.com/blogs/aws/s3-multi-region-access-points-accelerate-performance-availability/)
* S3 事件通知：通知目标可以是 SNS、SQS、Lambda
* [Use Amazon S3 Event Notifications with Amazon EventBridge](https://aws.amazon.com/blogs/aws/new-use-amazon-s3-event-notifications-with-amazon-eventbridge/)
* [S3 Object Lambda](https://aws.amazon.com/blogs/aws/introducing-amazon-s3-object-lambda-use-your-code-to-process-data-as-it-is-being-retrieved-from-s3/)：从 S3 取出的数据在返回给应用之前，先交给 Lambda 处理。Lambda 调用 [`writeGetObjectResponse`](https://docs.aws.amazon.com/AWSJavaScriptSDK/latest/AWS/S3.html#writeGetObjectResponse-property) 把修改后的对象内容返回给 `GET` 请求。先创建 S3 访问点，再创建 Object Lambda 访问点。
* [Mountpoint for Amazon S3](https://github.com/awslabs/mountpoint-s3)

### Glacier {#glacier}

* 低成本的长期对象 / Blob 存储

### EFS (Elastic File System) {#efs-elastic-file-system}

* 弹性文件系统，面向 Linux 工作负载，可配合 AWS 云服务和本地（on-premises）资源使用。
* 可以作为 NFS v4 挂载
* 例如共享文件系统：很多台 EC2 实例可以挂载同一个 EFS 文件系统。
* 可以挂载到 Lambda 的本地文件系统

### FSx {#fsx}

* File System X，X 代表你选的文件系统，可以应对任何工作负载
* NetApp ONTAP、Windows File Server、Lustre、ZFS

### FSx for Windows File Server {#fsx-for-windows-file-server}

* 全托管的原生 Windows 文件系统
* 支持 SMB、NTFS，集成 AD

### FSx for Lustre {#fsx-for-lustre}

* 全托管的原生 Lustre 文件系统：一种开源的并行文件系统
* 面向任意 Linux 工作负载设计，兼容 POSIX
* 亚毫秒级延迟、数百万 IOPS，吞吐量可达每秒数百 GB。
* 适用的工作负载：HPC、机器学习、媒体处理与转码、大数据
* 部署选项
  * 临时文件系统（Scratch File Systems）：用于较短期的数据处理和临时存储。文件服务器一旦故障，数据不会保留，也不会被复制。
  * 持久文件系统（Persistent File Systems）：文件服务器保持高可用，数据会在文件系统所在的同一可用区（AZ）内自动复制。挂在文件服务器上的数据卷和它们所挂载的文件系统是分开复制的
* 可以把 Lustre 文件系统关联到 S3 存储桶
* [Choosing an Amazon FSx File System](https://aws.amazon.com/fsx/when-to-choose-fsx/)

### FSx for ONTAP {#fsx-for-ontap}

* 由 NetApp 提供支持的 NFS、SMB 和 iSCSI 存储
* 跨多可用区高可用
* 自动把数据分层到 S3，支持即时数据克隆

### Storage Gateway {#storage-gateway}

* 为 S3、FSx 提供 NFS 或 SMB 接口，另有卷网关和磁带网关
* 计算部分可以跑在以下任意一种环境上：EC2、KVM、VMware、Hyper-V 或硬件设备
* 如果用 SMB，需要[配置 Microsoft Active Directory 访问](https://docs.aws.amazon.com/filegateway/latest/files3/CreatingAnSMBFileShare.html#configure-SMB-file-share-AD-access)
* 支持 VPC。计算部分和 AWS 服务之间的网络流量走 VPC 终端节点
* 启用 VPC 终端节点后，网关和 AWS 服务之间所有经由 VPC 终端节点的通信，都通过你在 AWS 中的 VPC、经公共服务端点完成
* 为 Storage Gateway 创建 VPC 终端节点

### Amazon File Cache {#amazon-file-cache}

- 临时的高性能存储，用来缓存本地（on-premises）文件系统里的数据，或者 AWS 上文件系统或对象存储里的数据
- 可以把缓存关联到多个 NFS 文件系统（包括本地和云上的文件系统）或 Amazon Simple Storage Service（S3）存储桶，让分布在本地和多个 AWS 区域的数据有一个统一视图，并且访问更快
- 创建缓存时需要指定：缓存名称、缓存存储容量（可设为 1.2 TiB、2.4 TiB，或 2.4 TiB 的整数倍）、吞吐容量、VPC、安全组、子网
- 创建 **数据存储库关联（Data repository associations，DRA）**：把缓存关联到 Amazon S3 或 NFS 数据存储库
  - 数据存储库路径（例如 `s3://my-bucket/my-prefix/`），缓存路径（例如 `/ns1/subdir1`）
- 挂载 NFSv3 或 S3。
   ```
   sudo mount -t lustre -o relatime,flock cache_dns_name@tcp:/mountname /mnt
   ```
- 支持 EC2、ECS、EKS
- 支持写入缓存，但需要手动把改动导出回数据源
	- 要从缓存导出改动，用 HSM 命令。用 HSM 命令导出文件或目录时，缓存只会导出自上次导出以来新建或修改过的数据文件和元数据。
	- 见 https://docs.aws.amazon.com/fsx/latest/FileCacheGuide/exporting-files-hsm.html
	    ```
	    sudo lfs hsm_archive path/to/export/file
	    sudo lfs hsm_state path/to/export/file
     ```
- 要从 Linux 实例访问缓存，先安装开源的 Lustre 客户端。

### EBS {#ebs}

* 块级存储卷，配合 EC2 实例使用。EBS 卷的表现就像未格式化的裸块设备

### AWS Transfer {#aws-transfer}

* 通过 SFTP 传到 S3
* 可以用 SFTP 直接把文件传进、传出 S3
* 支持面向公网和 VPC 内部两种方式
* 文件传输工作流（[AWS::Transfer::Workflow](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-transfer-workflow.html)）：MFTW 是全托管的 Serverless 文件传输工作流服务，可以轻松地对上传的文件进行处理，并完成配置、运行、自动化和监控。

### AWS Backup {#aws-backup}

* 跨 AWS 服务集中、自动化地做数据保护
* 在一个地方为 AWS 资源配置备份策略并监控备份活动
* 支持备份和恢复：EC2 实例、S3 数据、EBS 卷、DynamoDB 表、RDS 数据库实例、Aurora 集群、EFS 和 FSx 文件系统、Storage Gateway 卷、DocumentDB 集群、Neptune 集群
* 核心概念
  * 备份保管库（Backup Vault）
    * 备份计划（Backup Plan）
      * 备份选择（Backup Selection）：比如备份带有某些标签的资源

---

## 数据库 {#database}

### DynamoDB {#dynamodb}

* 核心概念：表、项目（item）、查询（query）、扫描（scan）、索引
* 全局表（global tables）：用于有韧性的双活（active-active）架构
* DAX（DynamoDB Accelerator）：挡在前面的内存缓存
* GSI（全局二级索引）、LSI（本地二级索引）
* 事务
* 限流
* 时间点恢复（PITR）
* Streams：数据保留 24 小时。注意毒消息（会一直重试直到成功，可能造成积压）
* 分区键：把数据分散到各个节点，尽量减少热分区
* TTL：想想数据能不能自动删除
* 用 Lambda 处理 DynamoDB Streams 时的并行化因子（parallelization factor）
* 单表设计（single table design）
* 细粒度的项目级（`dynamodb:LeadingKeys`）和属性级（`dynamodb:Attributes`）IAM 权限，可以实现多租户隔离。
* [Amazon DynamoDB Encryption Client](https://docs.aws.amazon.com/dynamodb-encryption-client/latest/devguide/what-is-ddb-encrypt.html)
* [PartiQL - A SQL-Compatible Query Language for Amazon DynamoDB - Amazon DynamoDB](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/ql-reference.html)
* [把 DynamoDB 表导出到 S3](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/DataExport.html)
* [从 S3 导入 DynamoDB 表](https://aws.amazon.com/blogs/database/amazon-dynamodb-can-now-import-amazon-s3-data-into-a-new-table/)
* [DynamoDB Standard-IA 表类别](https://aws.amazon.com/blogs/aws/new-dynamodb-table-class-save-up-to-60-in-your-dynamodb-costs/)
  > 和 DynamoDB Standard 表类别相比，最多能省 60% 的存储成本。不过这种新表类别的读写价格比 Standard 表要高
* [DynamoDB zero-ETL integration with Amazon OpenSearch](https://aws.amazon.com/blogs/aws/amazon-dynamodb-zero-etl-integration-with-amazon-opensearch-service-is-now-generally-available/)
* [Amazon DynamoDB zero-ETL integration with Amazon Redshift](https://aws.amazon.com/about-aws/whats-new/2023/11/amazon-dynamodb-zero-etl-integration-redshift/)

### DocumentDB（兼容 MongoDB） {#documentdb-mongodb-compatibility}

### RDS {#rds}

* Aurora、PostgreSQL、MySQL、MariaDB、Oracle、SQL Server
* 数据库实例（包含 1 个或多个数据库）、实例类型（计算 + 内存）、实例存储
* 多可用区高可用
* [数据库活动流（Database Activity Streams）](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/DBActivityStreams.Overview.html)：支持 Oracle 和 SQL Server


### Amazon Aurora {#amazon-aurora}

* 全托管的关系型数据库引擎，**兼容 MySQL 和 PostgreSQL**
* 计算和存储分离。底层存储按需自动增长，一个 Aurora 集群卷最大可以长到 128 TiB
  * 高可用：即使集群里部分甚至全部数据库实例不可用，数据依然安全
* 一个 Aurora 数据库集群由一个或多个数据库实例，加上一个为这些实例管理数据的集群卷组成
* 数据写入主实例时，Aurora 会把数据同步复制到跨可用区的六个存储节点上，这些节点都属于你的集群卷。这样既有数据冗余，又消除了 I/O 冻结，还能把系统备份期间的延迟尖刺降到最低。
* **集群端点（cluster endpoint）**：一个固定不变的连接字符串，即使故障转移提升了新的主实例也不会变。集群端点永远指向集群当前的主实例。
* 数据库实例类型
  * 主实例（Primary DB instance）：支持读写，负责对集群卷做所有数据修改。每个 Aurora 集群有一个主实例。
  * Aurora 副本（Aurora Replica）：连接到和主实例相同的存储卷，只支持读操作。除主实例外，每个 Aurora 集群最多可以有 15 个 Aurora 副本。
* [Amazon Aurora 连接管理](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.Endpoints.html)
  * 主实例处理所有数据定义语言（DDL）和数据操作语言（DML）语句。
  * 最多 15 个 Aurora 副本处理只读查询流量
* [Aurora 端点类型](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Overview.Endpoints.html#Aurora.Overview.Endpoints.Types)
  * 集群端点：读 / 写 / DDL / DML（例如 `mydbcluster.cluster-123456789012.us-east-1.rds.amazonaws.com:3306`）
  * 读取器端点（Reader endpoint）：为连到集群的只读连接提供负载均衡。（例如 `mydbcluster.cluster-ro-123456789012.us-east-1.rds.amazonaws.com:3306`）
  * 自定义端点（Custom endpoint）：代表你自己挑选的一组数据库实例。连接这个端点时，Aurora 会做负载均衡，从组里挑一个实例来处理连接。（例如 `myendpoint.cluster-custom-123456789012.us-east-1.rds.amazonaws.com:3306`）
  * 实例端点（Instance endpoint）：连接到 Aurora 集群里某个特定的数据库实例。（例如 `mydbinstance.123456789012.us-east-1.rds.amazonaws.com:3306`）
* [Amazon Aurora 全球数据库](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-global-database.html)
  ![](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/images/aurora-global-databases-conceptual-illo.png)

![](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/images/AuroraArch001.png)

### [Aurora Serverless](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-serverless-v2.html) {#aurora-serverless}

* [Using the Data API for Aurora Serverless v1](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/data-api.html)：HTTP API，不需要长连接
  * 见 [Class: AWS.RDSDataService](https://docs.aws.amazon.com/AWSJavaScriptSDK/latest/AWS/RDSDataService.html)

### Redshift {#redshift}

* 托管的数据仓库服务。
* 基于 PostgreSQL
* RA3 实例：计算和存储独立扩展，查询更快、成本更低
* UDF：可以用 Lambda 实现
* Redshift Data API：基于 HTTP（不用 JDBC 或 ODBC）。异步执行，可以稍后再取结果，查询结果保存 24 小时
* Redshift Spectrum：直接用 SQL 查询存放在 S3 里的数据
* [Kinesis Data Streams 流式摄取](https://docs.aws.amazon.com/redshift/latest/dg/materialized-view-streaming-ingestion.html)：数据导入 Redshift 之前不再需要先落到 S3
* [零 ETL 集成（zero-ETL integrations）](https://docs.aws.amazon.com/redshift/latest/mgmt/zero-etl-using.html)：RDS -> Redshift
* [Amazon DynamoDB zero-ETL integration with Amazon Redshift](https://aws.amazon.com/about-aws/whats-new/2023/11/amazon-dynamodb-zero-etl-integration-redshift/)

### Redshift Serverless {#redshift-serverless}

- 自动预置数据仓库容量，并智能伸缩底层资源
- 核心概念
  - 命名空间（Namespace）：数据库对象和用户的集合
  - 工作组（Workgroup）：计算资源的集合
- RPU：Redshift 处理单元（Redshift Processing Units），用来处理工作负载的资源。
- 成本：按 RPU 小时计费，按秒结算。没有查询在跑时不收计算费用。Redshift 托管存储另外按存储的数据量收费。

### ElastiCache {#elasticache}

* 托管的 Redis 和 Memcached

### ElasticSearch / OpenSearch {#elasticsearch--opensearch}

* 集群
* Kibana：与 IAM 集成
* 用 IAM 对 ES API 操作做细粒度控制
* 通过索引生命周期策略，按时间自动删除数据

### Amazon OpenSearch Serverless {#amazon-opensearch-serverless}

* 不再需要配置、管理或扩展 OpenSearch 集群（也就是预置的 OpenSearch 域，容量需要你手动管理）
* 集合（collection）：一组索引，对应某个特定的工作负载或使用场景。有两种集合类型：时间序列和搜索
* 容量由 AWS 替你管理。你只要创建集合，然后照旧用同样的 OpenSearch API 查询和索引数据
* Serverless 的计算容量以 OpenSearch 计算单元（OCU）衡量。每个 OCU 由 6 GiB 内存和相应的虚拟 CPU（vCPU），以及到 S3 的数据传输组成
* 计算与存储解耦。把索引（摄取）组件和搜索（查询）组件分开，以 S3 作为索引的主存储。搜索和索引两部分可以彼此独立扩展，也和 S3 中被索引的数据独立扩展。
* 成本：按以下几部分收费：
  * 数据摄取的计算
  * 搜索和查询的计算
  * 保存在 S3 中的存储
* 账号里的第一个集合最少按 4 个 OCU 计费
* [CloudFormation Resource Types | OpenSearch Serverless](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/AWS_OpenSearchServerless.html)

### Neptune {#neptune}

* 图数据库。查询语言支持 Apache TinkerPop Gremlin 和 SPARQL（RDF）

### Timestream {#timestream}

* 时序数据库
* 用 [SQL 查询](https://docs.aws.amazon.com/timestream/latest/developerguide/reference.html)
* 核心概念
  * **时间序列（Time series）**：在一段时间内记录的一个或多个数据点（或记录）组成的序列。
  * **记录（Record）**：时间序列中的单个数据点
    * **多度量（Multi-measure）记录**：在一行里存多个度量值，而不是每行只存一个度量值
  * **维度（Dimension）**：描述时间序列元数据的属性。一个维度由维度名和维度值组成。
  * **度量（Measure）**：记录实际测量到的值，比如股价、CPU 或内存使用率、温度或湿度读数
  * **时间戳（Timestamp）**：表示某条记录的度量值是什么时候采集的
  * **表（Table）**：一组相关时间序列的容器。
  * **数据库（Database）**：表的顶层容器。
  * **定时查询（Scheduled Query）**：Timestream 会定期自动运行这些查询，并把查询结果可靠地写入另一张表。Serverless，全托管
    * **查询字符串（Query string）**：要运行的查询
    * **调度表达式（Schedule expression）**：定时查询什么时候运行，用 cron 表达式指定
    * **目标配置（Target configuration）**：把定时查询的结果映射到目标表，查询结果就存在那张表里。
    * **通知配置（Notification configuration）**：每次查询运行都会往你创建定时查询时配置的 SNS 主题发一条通知。
* 数据摄取、存储和查询完全解耦的架构，每个组件都能独立于其他组件扩展
* 存储分层：近期数据放内存存储，历史数据放磁性存储
* 同类产品：InfluxDB、Prometheus、Riak

![](https://docs.aws.amazon.com/timestream/latest/developerguide/images/concepts_simple.png)

![](https://docs.aws.amazon.com/timestream/latest/developerguide/images/ts-architecture.png)

### Cloud Directory {#cloud-directory}

* 云原生目录服务，可以存储数亿个应用相关的对象，支持多种关系和多个 schema

### SSM Parameter Store {#ssm-parameter-store}

* Systems Manager Parameter Store 提供安全的分层存储，用于配置数据管理和密钥（secret）管理

---

## 应用集成 {#application-integration}

### AppFlow {#appflow}

* 托管的集成（ETL）服务
* 在 SaaS 应用（Salesforce、Marketo、Slack 等）和 AWS 服务（S3、Redshift、EventBridge 等）之间安全地传输数据
* 核心概念：流（flow）、源、目标、流触发方式（按需、事件、定时）、源到目标的字段映射（公式转换、值校验）、过滤器（决定传哪些记录）
* 流通知：流的开始 / 完成 / 停用事件会发到 CloudWatch Events / EventBridge（`"source": "aws.appflow"`）
* 安全
    * 静态加密：连接数据存放在 Secrets Manager 里，用 AWS 托管或客户托管的 CMK 加密
    * 传输中加密（TLS 1.2）：可以选 AWS 托管的 CMK 或客户托管的 CMK。执行流时，Amazon AppFlow 会把数据临时存到一个中间 S3 存储桶，并用这个密钥加密。这个中间桶通过桶生命周期策略在 24 小时后删除。
* [Actions defined by Amazon AppFlow](https://docs.aws.amazon.com/service-authorization/latest/reference/list_amazonappflow.html#amazonappflow-actions-as-permissions)
* [AppFlow 集成](https://aws.amazon.com/appflow/integrations/)：内置集成
* [Custom Connector SDK](https://github.com/awslabs/aws-appflow-custom-connector-python)（Python 或 Java）：可以从任意系统拉取数据

### Step Functions {#step-functions}

* 标准工作流（Standard Workflows，最长运行 1 年）
  * 恰好一次（exactly-once）模型
* 快速工作流（Express Workflows，最长运行 5 分钟）
  * 需要幂等 / 至少一次（at-least-once）模型，一次执行有可能会运行不止一次
* 状态类型：Task、Choice、Wait、Pass、Parallel、Map、Succeed、Fail
* [Activities](https://docs.aws.amazon.com/step-functions/latest/dg/concepts-activities.html)：可以在状态机里放一个任务，由部署在任何地方的 worker 来完成实际工作。
* 启动其他 `[sub]` 工作流（子工作流）
* [错误处理](https://docs.aws.amazon.com/step-functions/latest/dg/concepts-error-handling.html)以及出错后的重试
* [输入/输出处理](https://docs.aws.amazon.com/step-functions/latest/dg/concepts-input-output-filtering.html)
  * * **InputPath** 用来选取状态输入的一部分
  * **Parameters** 字段用来构造一组键值对，作为输入传入
  * **ResultSelector** 字段用来在应用 `ResultPath` 之前加工状态的结果
  * **OutputPath** 用来选取状态输出的一部分，传给下一个状态
* 编排能力强，内置大量与 AWS 服务的集成
* [Step Functions AWS SDK Service Integrations](https://aws.amazon.com/blogs/aws/now-aws-step-functions-supports-200-aws-services-to-enable-easier-workflow-automation/)
* 每次执行都有完整的执行事件历史
* [内置函数（Intrinsic functions）](https://docs.aws.amazon.com/step-functions/latest/dg/amazon-states-language-intrinsic-functions.html)：用它们来处理逻辑，而不是为此专门写 Lambda。
* [用 CloudWatch Logs 记录日志](https://docs.aws.amazon.com/step-functions/latest/dg/cw-logs.html)
* [用 AWS CloudTrail 记录 Step Functions 日志](https://docs.aws.amazon.com/step-functions/latest/dg/procedure-cloud-trail.html)
* [CloudWatch Metrics](https://docs.aws.amazon.com/step-functions/latest/dg/procedure-cw-metrics.html)
* [EventBridge 事件](https://docs.aws.amazon.com/step-functions/latest/dg/cw-events.html)：执行开始、成功、失败、超时、中止
* [支持 X-Ray 追踪](https://docs.aws.amazon.com/step-functions/latest/dg/concepts-xray-tracing.html)
* 用 Saga 模式做回滚
* 找机会用并行 Map：让任务并行跑
* [服务集成](https://docs.aws.amazon.com/step-functions/latest/dg/welcome.html#welcome-integrations)：请求/响应、运行作业（`.sync`）、带任务令牌回调（`.waitForTaskToken`）
* JSONPath 表达式
* 数据流模拟器（Data flow simulator）
* [Step Functions Workflow Studio](https://aws.amazon.com/blogs/aws/new-aws-step-functions-workflow-studio-a-low-code-visual-tool-for-building-state-machines/)：状态机的可视化设计器
* [支持 VPC 终端节点](https://docs.aws.amazon.com/step-functions/latest/dg/vpc-endpoints.html)
* [Step Functions Local](https://docs.aws.amazon.com/step-functions/latest/dg/sfn-local.html)：可下载的 Step Functions 本地版，让你在自己的开发环境里运行 Step Functions 来开发和测试应用。


### SNS {#sns}

> 如果不是做“规模可观”的扇出（fan-out），先看看 EventBridge 能不能满足需求（它在归档、重放、重试方面功能更多）

* 发布/订阅（pub/sub）
* 按订阅做消息过滤
* 推送通知
* 标准主题
    * 至少一次投递
    * 尽力而为的顺序：要确保下游消费者是幂等的
* FIFO 主题
    * 严格有序
    * 严格去重：重复消息不会被投递。
    * 去重窗口是从消息发布时间算起的 5 分钟。
* [FIFO 主题消息归档与重放](https://aws.amazon.com/blogs/compute/archiving-and-replaying-messages-with-amazon-sns-fifo/)：比如把主题消息重放到 SQS
* 扇出
* 订阅过滤器
* 目标类型
    * SQS
    * Lambda
    * HTTP/S
    * 移动推送通知
    * 短信
    * 电子邮件
* 死信队列（DLQ）配置
* KMS 加密

### SQS {#sqs}

* 托管的消息队列服务
* 批大小：一个批次作为整体失败
* 可见性超时（visibility timeout）：设为 Lambda 超时时间的 6 倍
* 消息保留期
* 投递延迟：最长 15 分钟
* 类型：标准队列 vs FIFO 队列
    * 标准队列：至少一次投递，需要保证幂等
    * FIFO 队列：严格有序，恰好一次处理
* 针对队列深度设置告警
* KMS 加密
* [死信队列（DLQ）](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html)：无法投递到目标 SQS 队列的消息可以重新驱动（redrive）
* [部分批次响应（partial batch response）](https://aws.amazon.com/about-aws/whats-new/2021/11/aws-lambda-partial-batch-response-sqs-event-source/)：和 Lambda 一起用时，[报告批次中失败的条目](https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.html#services-sqs-batchfailurereporting)

### SES {#ses}

* 发送或接收电子邮件
* 验证域名（DNS TXT 记录）和/或邮箱地址（确认邮件）：证明你拥有要用来发信的邮箱地址或域名
* 弄清楚[服务配额](https://docs.aws.amazon.com/ses/latest/DeveloperGuide/quotas.html)
* 最大邮件大小：每封 10 MB（base64 编码之后）。
* 发件身份：域名或邮箱地址
* 通过 SMTP 或 API（AWS CLI、[AWS SDK](https://docs.aws.amazon.com/AWSJavaScriptSDK/latest/AWS/SES.html#sendEmail-property)）发信
* 连接到提供 Amazon SES API 或 SMTP 接口端点的 URL（例如 email-smtp.us-east-1.amazonaws.com:587）
* 支持 DKIM：DKIM 会在邮件头里加一个数字签名，收件方可以用组织 DNS 记录里的公钥来验证这个签名
* 支持 SPF：SPF 让收件服务器能够验证，某个域名发来的邮件确实是从该域名管理员授权的主机发出的
* 用 IAM 控制用户发信的权限（例如 `ses:SendEmail`）
* 配置集（Configuration sets）：一组规则，可以应用到你用 Amazon SES 发出的邮件上。可以把发信事件发布到 CloudWatch Logs、Firehose、SNS
* 事件类型：Send、Reject、Delivery、Bounce、Complaint、Click、Open、Rendering Failure
* 把收到的邮件存到 S3
* 根据收到的邮件触发 Lambda
* 把发信事件发布到 CloudWatch Logs 或 Kinesis Firehose
* 用邮件模板发送个性化邮件。模板里有占位符，基于 Handlebars 模板系统
* 列表管理
    * 客户可以管理自己的邮件列表，也就是联系人列表（contact list）。
    * 可以创建主题（topic），给联系人关联主题偏好，并为每个主题指定 `OPT_[IN|OUT]`。
* 全局抑制列表（Global Suppression List）
    * SES 自带一个全局抑制列表。任何 Amazon SES 客户发出的邮件只要产生了硬退信（hard bounce），Amazon SES 就会把产生退信的邮箱地址加进全局抑制列表。说它“全局”，是因为它对所有 Amazon SES 客户都生效。换句话说，如果另一个客户尝试给这个列表里的地址发邮件，Amazon SES 会接收这封邮件，但不会真正发出去，因为该地址已被抑制。
    * 所有 Amazon SES 账号默认开启，而且无法关闭。
* 信誉仪表板，跟踪退信率和投诉率
* 专用 IP 地址
* IP 池管理：如果你租用了专用 IP 地址配合 Amazon SES 使用，可以把这些地址分组，称为专用 IP 池，然后把专用 IP 池关联到配置集上
* SES 沙箱：所有新账号都在沙箱里。
    * 只能给已验证的邮箱地址和域名发信
    * 只能用已验证的邮箱地址和域名发信
    * 每 24 小时最多发 200 封
    * 每秒最多发 1 封
* 要离开沙箱，需要[申请生产访问权限](https://docs.aws.amazon.com/ses/latest/DeveloperGuide/request-production-access.html?icmpid=docs_ses_console)
* 支持 VPC 终端节点：见 [New – Amazon Simple Email Service (SES) for VPC Endpoints](https://aws.amazon.com/blogs/aws/new-amazon-simple-email-service-ses-for-vpc-endpoints/)

### EventBridge {#eventbridge}

* 发布/订阅，内置大量集成
* 可以对接外部 SaaS 或任何自定义应用
* 总线到总线的路由：同账号同区域、跨账号、跨区域都支持。
* EventBridge 规则的死信队列：投递到目标失败的事件会进入一个 SQS 队列
* 例如，可以把账号里包括 CloudTrail 在内的所有事件都记录到一个 CloudWatch 日志组
* PutEvents：每个区域每秒 2400 个请求
* AWS 服务作为规则[目标](https://docs.aws.amazon.com/eventbridge/latest/userguide/eventbridge-targets.html)
* 事件向目标的投递是至少一次（要保证行为幂等）
* 不保证顺序
* [Schema Registry](https://docs.aws.amazon.com/eventbridge/latest/userguide/eventbridge-schemas.html)：帮你管理事件 schema 并做版本控制，方便演进。可以为多种语言生成处理事件的代码。可以通过观察总线上的事件自动发现 schema。基于 JSON Schema
* 调用配额：每个区域每秒 4500 个请求（一次调用指一个事件匹配了某条规则并被发送到该规则的目标）
* 死信队列（DLQ）
* EventBridge 资源策略
* 事件归档与重放
* IAM：基于资源的策略和基于身份的策略。EventBridge 资源（总线、规则等）的所有者是 AWS 根账号。
* 支持跨账号发送和接收事件
* [API destinations](https://aws.amazon.com/blogs/compute/using-api-destinations-with-amazon-eventbridge/)：通过 REST API 调用对接 AWS 以外的服务。比如把事件发给一个和 EventBridge 没有内置集成的第三方服务
* [SaaS 合作伙伴集成](https://docs.aws.amazon.com/eventbridge/latest/userguide/create-partner-event-bus.html)
* [支持 X-Ray 追踪](https://aws.amazon.com/blogs/compute/using-aws-x-ray-tracing-with-amazon-eventbridge/)
* [EventBridge Scheduler](https://aws.amazon.com/blogs/compute/introducing-amazon-eventbridge-scheduler/)：可以在众多 AWS 服务上一次性或周期性地调度数千万个任务
* [Amazon EventBridge Pipes](https://aws.amazon.com/blogs/aws/new-create-point-to-point-integrations-between-event-producers-and-consumers-with-amazon-eventbridge-pipes/)
  * 在事件生产者和消费者之间建立点对点集成，中间可选转换、过滤和数据增强步骤
  * 核心概念：[源（sources）](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-event-source.html)、[源事件过滤](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-event-filtering.html)、[转换与增强](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-input-transformation.html)、[目标（targets）](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-pipes-event-target.html)

### Kinesis {#kinesis}

* 采集、处理和分析实时流数据
* Kafka 的替代品
* 分区键
* 分片数
* [Kinesis Data Streams 按需模式](https://aws.amazon.com/blogs/aws/amazon-kinesis-data-streams-on-demand-stream-data-at-scale-without-managing-capacity/)：按写入、读取和存储在流中的数据量（GB）收费，即按吞吐量付费
* 同一分片内的消息保证有序
* [动态分区](https://aws.amazon.com/about-aws/whats-new/2021/08/introducing-dynamic-partitioning-amazon-kinesis-data-firehose/)：在 Kinesis Data Firehose 里用数据中的键（比如“customer_id”或“transaction_id”）对流数据持续分区，并按这些键分组投递到对应的 Amazon Simple Storage Service（Amazon S3）前缀下
* Lambda：Lambda 按分片轮询
    * 批大小
    * 批处理窗口
    * 并行化因子
        * 每个分片的并发批次数：同时处理来自同一分片的多个批次。
    * 通过 AWS::Kinesis::StreamConsumer 实现增强扇出（enhanced fan-out）。每个消费者在订阅的每个分片上都能获得每秒 2 MiB 的吞吐。每个流最多订阅 5 个消费者。
    * 起始位置：Latest、Trim horizon、At timestamp
    * 失败目标（On-failure destination）
    * 重试次数
    * 记录最大存留时间：Lambda 发给函数的记录最长能有多“老”。
    * 出错时拆分批次
* 毒消息（会一直重试直到成功，可能造成积压）
* KMS
* 在不超过大小限制的前提下，把多条记录聚合成一条，以提高吞吐量。见 <https://github.com/awslabs/kinesis-aggregation>
* 分片没有自动伸缩，需要自己管理和运维。先考虑 SQS，要管的东西更少，看看它能不能满足需求

### AWS Application Composer {#aws-application-composer}

---

## 数据分析 {#analytics}

### Kinesis Data Analytics {#kinesis-data-analytics}

用 SQL 或 Java 处理和分析流数据。

* 支持两种应用类型
  * [SQL 应用](https://docs.aws.amazon.com/kinesisanalytics/latest/dev/what-is.html)：AWS 特有
    * 核心概念：应用，输入流 -> 应用代码（SQL 语句）-> 输出流
    * 基于时间的窗口，滚动窗口（tumbling window）。
    * 泵（pump）
  * [Apache Flink 应用](https://docs.aws.amazon.com/kinesisanalytics/latest/java/what-is.html)：流处理领域的开源标准
    * 可以用 Java、Scala 或 SQL 来处理和分析流数据
    * 使用 [DataStream API](https://ci.apache.org/projects/flink/flink-docs-release-1.11/dev/datastream_api.html) 和 [Table API](https://ci.apache.org/projects/flink/flink-docs-release-1.11/dev/table/)

### Pinpoint {#pinpoint}

使用情况、客户和用户互动分析

### EMR {#emr}

Hadoop、Spark 以及它们的一众伙伴

* [Amazon EMR Serverless](https://aws.amazon.com/emr/pricing/?nc=sn&loc=4)
  * 在作业规约里，可以指定并发 worker 的最小和最大数量，以及每个 worker 的 vCPU、内存和存储
  * 按 worker 从开始执行到终止期间实际用掉的 vCPU、内存和存储资源总量收费，向上取整到秒，最少按一分钟计。

### Data Pipelines {#data-pipelines}

数据处理工作负载

> 用 AWS Data Pipeline，你可以定期访问存放在各处的数据，大规模地转换和处理，然后把结果高效地传到 Amazon S3、Amazon RDS、Amazon DynamoDB、Amazon EMR 等 AWS 服务。

### Glue {#glue}

* 数据目录 / 元数据（Hive 元数据目录）
* 爬网程序（crawler）自动发现 schema
* 数据源：S3、RDS、JDBC、DynamoDB、MongoDB、DocumentDB
* 数据目标：S3、RDS、JDBC、MongoDB、DocumentDB
* 作业（job）
* 作业类型：Spark、流式 ETL（Kinesis、Kafka，通过 Spark Structured Streaming 以微批方式处理）、Python shell
    * Python shell 作业的启动时间：7-30 秒（根据我的使用观察）
* 语言：[Py]Spark 和 Scala
* 核心概念：数据目录（Data Catalog）、分类器（Classifier）、连接（Connection）、爬网程序（Crawler）、数据库、表、动态帧（Dynamic Frame，扩展自 Spark RDD）、作业、转换（Transform）、触发器（Trigger，基于时间或事件）
* [Auto Scaling for AWS Glue](https://docs.aws.amazon.com/glue/latest/dg/auto-scaling.html)
* [AWS Glue 交互式会话](https://docs.aws.amazon.com/glue/latest/dg/interactive-sessions.html)：可以在本地通过 Jupyter Notebook 运行，取代了 Glue 开发终端节点（Dev endpoint）。Serverless，没有基础设施要管理。交互式会话启动非常快，最低按 1 分钟计费，并带有成本控制功能，能降低开发数据准备类应用的成本。
* [使用 Docker 镜像开发](https://docs.aws.amazon.com/glue/latest/dg/aws-glue-programming-etl-libraries.html#develop-local-docker-image)：AWS Glue 在 Docker Hub 上提供了 Docker 镜像，带有额外的工具，方便你搭建开发环境。
* Glue Notebook（Jupyter/Zeppelin）：在开发终端节点上交互式地开发和测试 ETL 脚本
* 分区
* AWS Data Wrangler：非常好用的集成库，可以在 Glue 的 Python shell 作业里使用
* [Starting an AWS Glue Workflow with an Amazon EventBridge Event](https://docs.aws.amazon.com/glue/latest/dg/starting-workflow-eventbridge.html)：通过 EventBridge 触发工作流 / 作业

### Glue DataBrew {#glue-databrew}

* 可视化的数据准备服务
* 大规模地抽取、清洗、规范化、转换和合并数据
* 目标用户：非技术背景的数据分析师
* Serverless，按用量付费
* 核心概念
  * 数据集（dataset）
  * 配方（recipe）：要在数据集上执行的一系列步骤
  * 作业（job）：配方 + 数据集的一次运行
  * 项目（project）：交互式处理数据的可视化工作区。可以应用改动，并在界面上直观地看到结果。你需要指定一份数据样本来操作。

![](https://www.evernote.com/l/AAG7ZKzRRblBGakFLIWEBGTrsChbY2sRNlkB/image.png)

### Athena {#athena}

* 以 Serverless 方式查询 S3 数据
* 联合查询（federated query）：对存放在关系型、非关系型、对象存储和自定义数据源里的数据运行 SQL 查询。
* CTAS：create table as select
* 原地查询 S3 数据，按查询 / 扫描的数据量付费。
* 集成 Glue 数据目录
* 底层技术是 Presto
* [Connecting to Amazon Athena with ODBC and JDBC Drivers](https://docs.aws.amazon.com/athena/latest/ug/athena-bi-tools-jdbc-odbc.html)
* [QuickSight 集成](https://docs.aws.amazon.com/quicksight/latest/user/create-a-data-set-athena.html)

### QuickSight {#quicksight}

### Lake Formation {#lake-formation}

---

## 管理与治理 {#management--governance}

### Well-Architected Framework（架构完善框架） {#well-architected-framework}

* 描述了在云上设计和运行工作负载的关键概念、设计原则和架构最佳实践
* 6 大支柱：卓越运营、安全性、可靠性、性能效率、成本优化、可持续性
* Well-Architected Tool：通过回答问题给出指导
* 透镜（Lens）：Serverless、数据分析、机器学习、SaaS 等

### Control Tower {#control-tower}

搭建并治理一个全新的、安全的 AWS 多账号环境。开发者点几下就能开出新的 AWS 账号，而你可以放心，这些账号都符合公司统一的策略

### Organizations {#organizations}

* 账号管理服务，可以把多个 AWS 账号整合进一个由你创建并集中管理的组织。

### CloudFormation {#cloudformation}

* 以声明式的方式预置 AWS 基础设施 / 资源
* 参数（parameter）、映射（mapping）、条件（condition）
* 内置函数（intrinsic functions）
* 变更集（change set）
* 嵌套栈（nested stack）
* 栈漂移（stack drift）
* StackSets：把栈部署到多个区域。提供要部署的账号和区域即可。用于容灾、双活等场景。
* 一个栈里最多声明 500 个资源
* [自定义资源](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/template-custom-resources.html)：由 Lambda 实现
* [宏（macro）](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/template-macros.html)：由 Lambda 来处理 / 转换模板
* 模块（module）：把资源配置打包起来，以透明、可管理、可复用的方式在多个栈模板中引用
* CloudFormation Registry
* [IaC 生成器](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/generate-IaC.html)：根据账号里已经存在、但还没被 CloudFormation 管理的资源，生成 CloudFormation 模板

### Serverless Application Repository（SAR） {#serverless-application-repository-sar}

> 让团队、组织和个人开发者能够查找、部署、发布、共享、存储并轻松组装 Serverless 架构

* 任何 CloudFormation 模板都可以做成 SAR 应用
* 用 IAM 控制对 SAR 应用的访问

### Service Catalog {#service-catalog}

* 创建和管理经批准可在 AWS 上使用的 IT 服务目录
* 核心概念：
    * 产品（product）就是 CloudFormation 模板
    * 产品组合（portfolio）是一组产品
        * 通过 IAM 用户、组、角色授予对产品组合的访问
    * IT 管理员创建产品和产品组合，并授予访问权限
    * 最终用户访问产品并部署
* 来自“方案工厂”（Solution Factory）、经批准的自助服务产品
    * 例如一个 Oracle RDS 数据库，安全配置、标签等全部预先配好
    * 例如静态网站：S3 + CloudFormation + WAF + ACM（证书）+ Route 53（托管区域、域名）
* 服务操作（Service Actions）：让最终用户通过 SSM 文档在 AWS Service Catalog 里执行运维任务、排查问题、运行经批准的命令或申请权限。

### Config {#config}

* 根据资源变更进行监控、通知、隔离和修复。
* RDK（规则开发工具包，rule development kit）。资源变更时，Config 会触发 Lambda。
* AWS Config 是一个用来评估、审计和检查 AWS 资源配置的服务。Config 持续监控并记录 AWS 资源配置，还能自动把记录下来的配置和期望配置进行比对评估。
* 定义规则，在发生任何变更时（比如预置了新资源）进行评估
* 一致性包（conformance pack）：一组 Config 规则和修复操作，可移植，可以跨多个账号和区域应用
* 服务自带一些 AWS 托管规则，你也可以用 Lambda 定义自定义规则

### AppConfig {#appconfig}

* 功能开关（feature flag）、不中断地更新应用、控制变更在整个应用中的发布
* AWS Systems Manager 的一项功能，用来创建、管理并快速部署应用配置。AppConfig 支持对任意规模的应用做受控部署，并内置校验检查和监控。部署在 EC2 实例、AWS Lambda、容器、移动应用或 IoT 设备上的应用都可以用 AppConfig。
* JSON Schema 校验器：确保新增或更新的配置项符合应用要求的最佳实践
* 例如一份包含应用配置的 JSON 文档，可以来自 S3 或 Parameter Store

### CloudWatch Logs {#cloudwatch-logs}

* 把你所有系统、应用和所用 AWS 服务的日志集中到一个高度可扩展的服务里
* 核心概念：日志组（log group）、日志流（log stream）
* 订阅：从 CloudWatch Logs 实时推送日志事件（Kinesis `[stream|firehose]`、Elasticsearch、Lambda）
* [Creating Metrics From Log Events Using Filters](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/MonitoringLogData.html)
* 用 KMS 加密

### CloudWatch Events（见 [EventBridge]()） {#cloudwatch-events-see-eventbridge}

* 定时（cron）触发器

### CloudWatch Insights {#cloudwatch-insights}

* 查询日志组
* [CWL Query Syntax](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/CWL_QuerySyntax.html)

### CloudWatch Metrics {#cloudwatch-metrics}

* 时序数据
* 指标（metric）：发布到 CloudWatch 的一组按时间排序的数据点
* 核心概念：命名空间（namespace）、维度（dimension，名称/值对）、单位（Bytes、Seconds、Count、Percent）、时间戳、分辨率（粒度）
* 统计量：sum、max、min、average、样本数（sample count）、百分位（pNN）（在指定时间段内对指标数据做聚合）
* 指标保留期
* [Creating Metrics From Log Events Using Filters](https://docs.aws.amazon.com/AmazonCloudWatch/latest/logs/MonitoringLogData.html)
* [嵌入式指标格式（Embedded Metric Format）](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Embedded_Metric_Format_Generation.html)：从结构化（JSON）日志消息生成指标
* [CloudWatch Metric Streams](https://aws.amazon.com/blogs/aws/cloudwatch-metric-streams-send-aws-metrics-to-partners-and-to-your-apps-in-real-time/)：指标会投递到一个 Kinesis Data Firehose 流

### CloudWatch Dashboards {#cloudwatch-dashboards}

* [CloudWatch Dashboards](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Dashboards.html)：用于可视化
* [仪表板自定义小部件](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Dashboards.html)：一种仪表板小部件，可以带自定义参数调用任意 AWS Lambda 函数，然后展示返回的 HTML 或 JSON。
* [CloudWatch 仪表板共享](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch-dashboard-sharing.html)：可以共享单个仪表板并指定特定的邮箱地址；可以公开共享单个仪表板，拿到链接的任何人都能查看；也可以共享账号里所有 CloudWatch 仪表板，并指定一个第三方单点登录（SSO）

### CloudWatch Alarms {#cloudwatch-alarms}

* 通过电子邮件、SNS 主题通知
* 创建 CloudWatch 告警，监控单个 CloudWatch 指标，或基于 CloudWatch 指标的数学表达式结果
* 告警在指定的时间段内监控单个指标，根据指标值随时间相对于阈值的变化，执行一个或多个指定的操作。操作可以是发往 Amazon SNS 主题的通知，或者一条 Auto Scaling 策略。告警也可以加到仪表板上。
* 复合告警（composite alarm）
* 告警状态：OK、ALARM、INSUFFICIENT_DATA（缺少数据点）
* [EventBridge 集成](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch-and-eventbridge.html)：每当 CloudWatch 告警的状态发生变化，CloudWatch 都会向 Amazon EventBridge 发送事件。

### CloudWatch Synthetics（Canaries） {#cloudwatch-synthetics-canaries}

* 支持 7x24 小时、每分钟监控你的 REST API、URL 和网站内容，应用端点表现不符合预期时给你发告警。
* 基于 Node.js 或 Python，运行时里打包了 Puppeteer + Chromium
* 触发方式：cron（最小频率 1 分钟）、只运行一次
* [可以在 VPC 里运行](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Synthetics_Canaries_VPC.html)
* 也可以用于任何需要通用浏览器自动化的工作负载
* 会在 [`CloudWatchSynthetics` 命名空间下创建若干 CloudWatch 指标](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Synthetics_Canaries_metrics.html)
* 支持 EventBridge。见 [monitoring canary events with Amazon EventBridge](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/monitoring-events-eventbridge.html)
* 通过 [`AWS::Synthetics::Canary`](https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-synthetics-canary.html) 支持 CloudFormation

> 创建金丝雀（canary），也就是按计划运行的可配置脚本，用来监控你的端点和 API。金丝雀走和客户一样的路径、做和客户一样的操作，所以即使应用上暂时没有任何客户流量，你也能持续验证客户体验。用了金丝雀，你就能赶在客户之前发现问题。

### CloudTrail {#cloudtrail}

* 把所有 AWS API 调用和管理控制台操作记录到 S3
* 可以用 Athena 查询

### Proton {#proton}

* 为平台赋能团队提供自助服务
* 让基于微服务的方案（由很多微服务组合而成）把横切关注点标准化。
* 例如每个微服务都需要以下这些，而且应当和标准及最佳实践保持一致：计算、DNS、负载均衡、代码部署流水线、监控和告警
* 目标和 [Netflix 的 Spinnaker](https://spinnaker.io/) 类似

k8s 生态

---

## 开发者工具 {#developer-tools}

### AWS Application Composer {#aws-application-composer-1}

* 可视化设计器，可以用多个 AWS 服务搭建你的 Serverless 应用

### Cloud9 {#cloud9}

* 基于云 / 浏览器的计算环境和 IDE。
* 云上的开发机（EC2 Amazon Linux），配有基于浏览器的 IDE 和终端

### CodeCommit {#codecommit}

* 全托管的源代码管理服务，托管安全的 Git 仓库

### CodeBuild {#codebuild}

* 托管的构建服务
* 提供预先打包好的构建环境
* 持续集成服务，负责编译源代码、运行测试并产出软件包
* 类似 Jenkins、Travis、CircleCI
* 核心概念：构建项目（build project）、环境（Linux/Windows、要用的容器镜像等）
* [`buildspec.yml`](https://docs.aws.amazon.com/codebuild/latest/userguide/build-spec-ref.html)：阶段（phase）、环境变量、制品（artifact）
* 需要运行超过 15 分钟的临时任务时，可以用它代替 Lambda

### CodeDeploy {#codedeploy}

* 把软件部署自动化到各种计算服务上，比如 Amazon EC2、AWS Fargate、AWS Lambda 以及你的本地服务器

### CodePipeline {#codepipeline}

* 持续交付服务，帮你把发布流水线自动化
* 编排 CodeBuild 和 CodeDeploy
* 代码来源：GitHub、CodeCommit、S3

### CodeArtifact {#codeartifact}

* 全托管的软件制品仓库服务，任何规模的组织都能用它安全地存储、发布和共享软件开发过程中用到的软件包
* Artifactory 的竞品

### X-Ray {#x-ray}

* 分布式追踪
* 对代码做埋点（instrument）
* 类似 Zipkin、Jaeger

### AWS CLI {#aws-cli}

* `~/.aws/[config|credentials]`
* `--generate-cli-skeleton`：例如 `aws codebuild start-build --generate-cli-skeleton > build.json` -> `aws codebuild start-build --cli-input-json file://start-build.json`

### Amplify {#amplify}

* 用 CLI 预置资源（Auth（Cognito）、API（API Gateway）、GraphQL（AppSync）、Storage（S3、DynamoDB））
* 客户端的 JavaScript/TypeScript、iOS、Android 库和 UI 组件
* Amplify Console：CI/CD 加静态网站托管。

### SAM（Serverless Application Model） {#sam-serverless-application-model}

* 更高层的 CloudFormation 资源类型（后端通过 CloudFormation 宏进行转换）
* SAM CLI
* 通过 Docker 提供本地开发功能（比如本地的 API Gateway 端点）

### CDK {#cdk}

* 用通用编程语言（TS/JS/Python/Java/C#）描述资源
* 构造（construct）分层：CloudFormation 层（L1）、CDK 层（L2）、模式 / 方案层（L3）
* 合成（synth）为 CloudFormation
* 云程序集（cloud assembly）：CloudFormation 模板 + 源代码、Docker 镜像、资产（S3）
* 切面（aspect）：可以遍历栈里的每个节点 / 资源并对其施加修改
* Application -> Stacks -> Constructs
* [运行时上下文（Runtime context）](https://docs.aws.amazon.com/cdk/latest/guide/context.html#context_example)
* `[tf|k8s]` CDKsnc
* jsii：多语言支持背后的核心基础技术，可以把任意语言绑定到底层的 TypeScript 实现上。
* 用 CDK Pipelines 做 CI/CD
* [CDK Migrate](https://docs.aws.amazon.com/cdk/v2/guide/migrate.html)：把 CloudFormation 迁移到 CDK

### AWS SDKs {#aws-sdks}

* 内置重试和超时
* 可以配置超时（例如 `AWS.config.update({maxRetries: 2, httpOptions: { timeout: 2 * 1000, connectTimeout: 3 * 1000, },})`）

---

## 迁移与传输 {#migration--transfer}

### AWS DataSync {#aws-datasync}

在 NFS、SMB、S3、EFS、FSx、HDFS 之间复制数据

**核心概念**

* 传输类型
  * 自管存储和 AWS 之间的数据传输
    * 需要安装一个能访问自管存储的代理（agent）
  * AWS 存储服务之间的数据传输
    * 不需要安装代理

* 代理（agent）
  * 运行同步软件的虚拟机。
  * 可以跑在 EC2 上，或者跑在虚拟化平台上（VMware ESXi、KVM 和 Microsoft Hyper-V）


* 定时传输

自管存储和 AWS 之间的数据传输

![](https://docs.aws.amazon.com/datasync/latest/userguide/images/DataSync-chart-on-prem.png)

AWS 存储服务之间的数据传输

![](https://docs.aws.amazon.com/datasync/latest/userguide/images/DataSync-chart-agentless.png)

[![image](https://www.awsgeek.com/AWS-DataSync/AWS-DataSync.jpg)](https://www.awsgeek.com/AWS-DataSync/)
### AWS DMS（Database Migration Service） {#aws-dms-database-migration-service}

- 迁移关系型数据库、数据仓库、NoSQL 数据库等，可以在云内迁移，也可以在云和本地之间的各种组合之间迁移
- 它本质上是云上的一台服务器（EC2），运行复制软件（复制引擎）。[DMS 复制实例类型](https://docs.aws.amazon.com/dms/latest/userguide/CHAP_ReplicationInstance.Types.html)
- 创建源连接和目标连接
- 在服务器上调度任务来搬数据
- 按用量付费
- 静态数据加密
- 传输中的数据用 SSL / TLS 加密
- 通过多可用区部署实现高可用
- 可以用 CloudFormation 预置 DMS 资源。
- 迁移类型：一次性迁移、持续复制（CDC）
- AWS DMS 不做 schema 或代码转换
	- 这部分可以用 AWS Schema Conversion Tool（AWS SCT）
- 创建端点（endpoint）来访问源或目标数据存储。
- 端点属性
	- 端点类型：源或目标。
	- 引擎类型：数据库引擎类型，比如 Oracle 或 PostgreSQL。
	- 服务器名：AWS DMS 能访问到的服务器名或 IP 地址。
	- 端口：数据库服务器连接使用的端口号。
	- 加密：如果用 SSL 加密连接，这里是安全套接字层（SSL）模式。
	- 凭证：一个具备所需访问权限的账户的用户名和密码。
- 从整体上看，用 AWS DMS 时你要做这几件事：
  - 创建一台复制服务器。
  - 创建源端点和目标端点，里面包含数据存储的连接信息。
  - 创建一个或多个迁移任务，在源和目标数据存储之间迁移数据。
- 一个复制任务主要可以分为三个阶段：
  - 现有数据的全量加载
  - 应用缓存的变更
  - 持续复制
- > 进入持续复制阶段之初，积压的事务通常会让源库和目标库之间出现一些延迟。处理完这些积压事务之后，迁移最终会进入稳定状态。
- > 如果是异构迁移（两个数据库使用不同的引擎类型），可以用 AWS Schema Conversion Tool（AWS SCT）为你生成完整的目标 schema。
- 根据你选的 Amazon EC2 实例类型，复制实例会自带 50 GB 或 100 GB 的数据存储
- 公有和私有复制实例
	- 当源数据库和目标数据库都在同一个网络里，并且这个网络连到了复制实例所在的 VPC 时，就用私有实例。网络可以通过 VPN、AWS Direct Connect 或 VPC 对等连接（peering）连到 VPC。
- DMS 复制流程
   ![](https://docs.aws.amazon.com/dms/latest/userguide/images/datarep-Welcome.png)
- 复制
  ![](https://docs.aws.amazon.com/dms/latest/userguide/images/datarep-intro-rep-instance1.png)
  ![](https://docs.aws.amazon.com/dms/latest/userguide/images/datarep-intro-rep-task1.png)

---
## 机器学习 {#machine-learning}

### SageMaker {#sagemaker}

* 构建、训练和部署机器学习模型
* 提供一套内置算法（以 Docker 容器形式提供）。这些都是常见的机器学习算法，经过优化，能在分布式环境下高效处理超大规模的数据
* 为常见机器学习框架（比如 TensorFlow、PyTorch 和 MXNet）提供预构建容器
* 客户也可以带上自己的自定义容器（自带算法和框架）
* 在 SageMaker 里训练模型，要创建一个训练作业，其中包括
  * 训练数据所在的 S3 位置
  * 指定由 SageMaker 管理的机器学习计算实例
  * 存放作业输出的 S3 位置
  * 训练代码所在的 ECR 路径
* 模型服务端点（推理）（[SageMaker Hosting Services](https://docs.aws.amazon.com/sagemaker/latest/dg/how-it-works-deployment.html#how-it-works-hosting)）。端点配置里指定实例类型、实例数量等。
* Jupyter Notebook
* SageMaker 笔记本实例是一个运行 Jupyter Notebook 应用的机器学习（ML）计算实例
* [Amazon SageMaker Python SDK](https://sagemaker.readthedocs.io/)
* [Serverless 推理](https://docs.aws.amazon.com/sagemaker/latest/dg/serverless-endpoints.html)：适合两次流量高峰之间有空闲期、并且能容忍冷启动的工作负载。Serverless 端点会根据流量自动启动计算资源并扩缩容，不用再选实例类型或管理伸缩策略
* [异步推理](https://docs.aws.amazon.com/sagemaker/latest/dg/async-inference.html)：适合负载大（最大 1GB）、处理时间长（最长 15 分钟）、对延迟要求接近实时的请求。异步推理在没有请求要处理时可以把实例数自动缩到零，所以只有端点在处理请求时你才付费，能省下不少成本。
* [SageMaker Model Building Pipelines](https://sagemaker.readthedocs.io/en/stable/amazon_sagemaker_model_building_pipeline.html)：用 SageMaker Python SDK 构建流水线
  * 可以通过 [SageMaker Pipelines 本地模式](https://docs.aws.amazon.com/sagemaker/latest/dg/pipelines-local-mode.html)在本地运行

### Comprehend {#comprehend}

* NLP（自然语言处理）
* 借助 NLP，可以从文本中提取重要短语、情感、句法、关键实体（比如品牌、日期、地点、人物等）以及文本的语言
* 从文本中发现洞察和关联
* 用例举例：根据通过客服电话、邮件、社交媒体和其他线上渠道收到的反馈，判断客户情绪是正面、中性、负面还是混合

### Polly {#polly}

* 文本转语音（TTS）
* 支持 MP3、Vorbis 和原始 PCM 音频流格式
* 神经网络文本转语音（NTTS）声音

### Rekognition {#rekognition}

* 分析任意图片或视频文件的 API
* 识别物体、人物、文字、场景和活动，还能检测不当内容。

### Textract {#textract}

* 从扫描文档中提取文字和数据
* 支持 PNG、JPEG 和 PDF 格式。同步 API 可以用 S3 对象或字节数组提交图片；异步 API 可以提交 S3 对象

### Translate {#translate}

* 神经机器翻译服务，支持在英语和众多语言之间互译

### Transcribe {#transcribe}

* 音频转文字
* 为音频文件提供转写服务。用先进的机器学习技术识别语音，并把它转写成文字。

### Forecast {#forecast}

* 托管的深度学习时序预测服务。把历史时序数据交给 Amazon Forecast，就能预测序列未来的值。

### Personalize {#personalize}

* 为使用你应用的客户生成个性化推荐
* 用例举例
    * 个性化推荐
    * 相似物品
    * 个性化重排序，即为某个用户重新排列一组物品
    * 个性化促销 / 通知

### Lex {#lex}

* 用语音和文本为任何应用构建对话式界面。Amazon Lex 提供先进的深度学习能力：把语音转成文字的自动语音识别（ASR），以及识别文本意图的自然语言理解（NLU）
* 聊天机器人

### Kendra {#kendra}

* 智能搜索服务（由机器学习驱动）
* 核心概念：索引（index）、文档（HTML、PDF、Word、PPT、TXT）、数据源（S3、Confluence、OneDrive 等）、查询（query）
* 让索引器指向 S3 里的文件
* 预置的分面搜索（faceted search）UI 组件（基于 Web）
* 支持[自定义数据源](https://docs.aws.amazon.com/kendra/latest/dg/data-source-custom.html)，比如 Salesforce 附件数据源
* 可以创建自定义文档属性
* 有开发者版和企业版

---

## 安全、身份与合规 {#security-identity-and-compliance}

### IAM {#iam}

* 术语：资源（Resources）、身份（Identities）、实体（Entities）、主体（Principals，人或应用）、操作（Actions）
* 认证、授权
* 对资源的操作（action / operation）
* 策略文档：AWS 托管策略、客户托管策略、内联策略
* 策略类型
  * 基于身份的策略（例如用户、组、角色）
  * 基于资源的策略（例如桶策略、IAM 角色信任策略、Lambda 权限、SNS 主题策略、SQS 队列策略、KMS 密钥策略、VPC 终端节点策略）
  * 权限边界（Permissions boundaries）
  * Organizations 的 SCP（服务控制策略）
  * 会话策略（Session policies）：通过 AssumeRole 或联合用户使用。会话策略限制所创建会话的权限，但本身不授予权限。
* STS：临时安全凭证
* 担任角色（assume role）
* 身份提供商 / 联合身份：联合用户和角色（通过 OIDC、SAML2）
* [基于属性的访问控制（ABAC）](https://docs.aws.amazon.com/IAM/latest/UserGuide/introduction_attribute-based-access-control.html)：基于属性（标签）定义权限
* [权限边界](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html)
* SigV4 签名请求
* 账号根用户
* MFA
* IAM Access Analyzer：校验策略、生成策略（基于 CloudTrail 日志、角色或用户以及时间范围）

### Cognito {#cognito}

* 用户池（UserPool）
* 身份池（IdentityPool）：用 UserPool.Identity 换取临时 IAM 凭证
    * 未认证角色和已认证角色
* 内置身份提供商（IdP）：Amazon、Google、Twitter、Facebook。
* 联合身份：OIDC、SAML
* API Gateway 授权方（authorizer）
* 自带登录界面

### Secrets Manager {#secrets-manager}

### WAF {#waf}

* Web 应用防火墙
* 可以关联到以下资源类型：ALB、CloudFront 分配（Distribution）、API Gateway REST API、AppSync GraphQL API
* 核心概念
  * Web ACL：包含规则和/或规则组
  * 规则（Rule）：包含一条定义检查条件的语句，以及请求满足条件时要执行的操作
  * 规则组（Rule group）：把规则分组，方便管理
* `AWS::SecretsManager::SecretTargetAttachment`：把数据库连接信息加进 Secrets Manager 密钥的 JSON 里，从而把这个密钥和对应的数据库关联起来

### Certificate Manager（ACM） {#certificate-manager-acm}

* 预置、管理和部署公有及私有的安全套接字层 / 传输层安全（SSL/TLS）证书，供 AWS 服务和你内部互联的资源使用。

### KMS {#kms}

* 密钥管理服务：[AWS KMS concepts](https://docs.aws.amazon.com/kms/latest/developerguide/concepts.html)
* 对称、非对称（PKI）
* 密钥类型：客户托管密钥（CMK）、AWS 托管密钥、AWS 拥有的密钥
* 密钥策略决定哪些主体（身份和服务）可以使用该密钥
* [信封加密（envelope encryption）](https://docs.aws.amazon.com/kms/latest/developerguide/concepts.html#enveloping)：用主密钥生成数据密钥，用数据密钥加密明文，再用主密钥加密数据密钥，最后把加密后的数据和加密后的数据密钥一起存起来
* [AWS Encryption SDK 和 CLI](https://docs.aws.amazon.com/encryption-sdk/latest/developer-guide/introduction.html)

### Directory Service {#directory-service}

* 提供多种方式来搭建和运行 Amazon Cloud Directory、Amazon Cognito 和 Microsoft AD，并与其他 AWS 服务配合使用。Amazon Cloud Directory 为应用的多层级数据提供高度可扩展的目录存储。Amazon Cognito 帮你创建一个目录存储，通过你自己的用户池或联合身份提供商来认证用户。AWS Directory Service for Microsoft Active Directory（企业版），也叫 Microsoft AD，让你那些依赖目录的工作负载和 AWS 资源可以在 AWS 云上使用托管的 Active Directory。

---

## 媒体服务 {#media-services}

### Amazon Interactive Video Service {#amazon-interactive-video-service}

> Amazon Interactive Video Service（Amazon IVS）是一个托管的直播解决方案，搭建起来又快又简单，非常适合打造互动视频体验。用 Open Broadcaster Software（OBS）这类标准推流软件把直播流发到 Amazon IVS，剩下让低延迟直播视频触达全球任何观众所需的一切都由它来完成，你只需专注于围绕直播视频打造互动体验。
