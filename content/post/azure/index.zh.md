+++
title = "Azure"
slug = "azure"
author = "Brian Pfeil"
date = "2021-06-15"
lastmod = "2021-06-15"
draft = false
categories = []
tags = ["azure"]
summary = "Azure 核心服务的简短说明"
description = "Azure 主要服务的速查笔记：每个服务几句话讲清楚，附与 AWS 对应服务的对照和参考链接。"

+++

# azure {#azure}
* [管理](#management)
* [IAM](#iam)
    * [服务主体（Service Principal）](#service-principals)
    * [角色](#roles)
    * [角色分配](#role-assignments)
    * [参考资料](#resources)
* [Azure Policy](#azure-policy)
* [Azure 资源管理器（ARM）](#azure-resource-manager-arm)
    * [参考资料](#resources-1)
* [Azure Blueprints](#azure-blueprints)
* [Blob Storage](#blob-storage)
    * [参考资料](#resources-2)
* [Storage Queues](#storage-queues)
* [Service Bus Queues](#service-bus-queues)
* [Service Bus Topics](#service-bus-topics)
    * [参考资料](#resources-3)
* [Event Grid](#event-grid)
    * [参考资料](#resources-4)
* [Event Hub](#event-hub)
* [Cosmos DB](#cosmos-db)
* [SQL Database](#sql-database)
* [SQL Managed Instance](#sql-managed-instance)
* [Static Web Apps](#static-web-apps)
* [Functions](#functions)
    * [参考资料](#resources-5)
* [Function Proxies](#function-proxies)
    * [参考资料](#resources-6)
* [API Management（APIM）](#api-management-apim)
    * [参考资料](#resources-7)
* [SignalR](#signalr)
    * [参考资料](#resources-8)
* [Key Vault](#key-vault)
* [CDN](#cdn)
* [App Configuration](#app-configuration)
* [Data Factory](#data-factory)
* [Synapse Analytics](#synapse-analytics)
* [HDInsight](#hdinsight)
* [Databricks](#databricks)
* [Data Lake Analytics](#data-lake-analytics)
* [Logic Apps](#logic-apps)
    * [参考资料](#resources-9)
* [Application Insights](#application-insights)
* [Cognitive Search](#cognitive-search)
* [身份认证入门](#introducing-authentication)
* [Azure AD 面向用户的认证方式](#azure-ad-authentication-options-for-users)
* [Azure 成本管理与计费文档](#azure-cost-management--billing-documentation)

## 管理 {#management}

* 层级：账户（Account）-> [管理组（Management Groups）] -> 订阅（Subscriptions）-> 资源组（Resource Groups）-> 资源（Resources）
	* 例如 Key Vault 资源的 URI 就体现了这个层级：`/subscriptions/8a1f586d-1032-4471-803a-25126ef17c42/resourceGroups/resource-group-01/providers/Microsoft.KeyVault/vaults/pfeilkeyvault01`
* 管理组（用于企业级治理）是可选的，但它可以把多个订阅归为一组，并在管理组层级应用策略，组内所有订阅都会继承这些策略（例如只允许在某个地理区域内创建存储账户）。
* 计费在订阅层级进行
* 资源组：应用基于角色的访问控制（RBAC）权限的作用域

![](https://www.evernote.com/l/AAGdmzF3n3pDX7VmRSXndC7A8LQfnIKUgrYB/image.png)

* 区域（Regions）
* 可用区（Availability Zones）
* 每个 Azure 区域都会与同一地理区域内的另一个区域配对，用来提供可靠的服务和数据冗余

（译注：中国大陆的 Azure 由世纪互联运营，与全球 Azure 是相互独立的云，需要单独的账号和订阅，部分服务在那里不可用或功能有差异。）

## IAM {#iam}

* Azure AD：在目录中存储身份，并管控对 Azure 资源的访问。（译注：Azure AD 已于 2023 年更名为 Microsoft Entra ID。）
* 身份（Identity）：“是某个事物或某个人”这一事实，例如用户、应用、服务器。
* 认证（Authentication）：验证身份的过程
* 授权（Authorization）：确保通过认证的身份只能访问已被授予权限的资源的过程。
* 访问管理（Access Management）：对授权用户和应用的访问进行控制、验证、跟踪和管理的过程。

![](https://www.evernote.com/l/AAHeMR81MMZKRapGvhkxOYN71U8J8vRyXGIB/image.png)

* RBAC：基于角色的访问控制
* Azure AD 角色：用于管理全局（租户级）设置和服务的角色，例如用户和组管理员、域名、添加/移除用户许可证等。
* Azure 角色：定义对 Azure 资源有哪些权限的角色。
* Privileged Identity Management（PIM）：对高权限角色的即时（just-in-time）访问。先把“符合条件”（Eligible）的角色分配给用户，用户需要时再到 PIM 里申请访问。申请并承担这个高权限角色时，可以设置时长和理由。


### 服务主体（Service Principal） {#service-principals}

> Azure 服务主体是一种安全身份，供用户创建的应用、服务和自动化工具访问特定的 Azure 资源。可以把它理解为一个带有特定角色、权限受到严格控制的“用户身份”（登录名加密码或证书）。与普通用户身份不同，它只需要能做特定的几件事。只授予它完成管理任务所需的最小权限，可以提升安全性。

类似 AWS 的 IAM User

* 在门户中通过 **Azure AD | App registrations** 创建服务主体

```sh
# 创建服务主体
az ad sp create-for-rbac --name "http://service-principal-01"

# 分配角色
az role assignment create --assignee "00133c8e-a08e-490e-ae7c-872ea2debf1e" --role Contributor

# 登录
az login --service-principal -u <appid> --password {password-or-path-to-cert} --tenant {tenant}
```

### 角色 {#roles}

* 权限（permissions）：读取 blob（`Microsoft.Storage/storageAccounts/blobServices/containers/blobs/read`）。读取存储队列消息（`Microsoft.Storage/storageAccounts/queueServices/queues/messages/read`）
* 作用域（scopes）：这个角色可以在哪些订阅或资源组中被分配。
* Azure RBAC 的作用域涵盖管理组、订阅、资源组和资源
* 在门户的 Subscription | Access control (IAM)（订阅 | 访问控制）中分配 / 创建 / 删除角色。

### 角色分配 {#role-assignments}

* 在特定作用域上，把角色定义附加到用户、组、服务主体或托管标识上，从而授予访问权限的过程
* 角色定义（权限）+ 资源 + 作用域
* 可以在门户的“Access control (IAM)”（访问控制）边栏选项卡中查看 / 管理

### 参考资料 {#resources}

* [Role-Based Access Control | AZ-900 Episode 28 - Cheat Sheet](https://marczak.io/az-900/episode-28/cheat-sheet/)
* [Use Azure service principals with Azure CLI](https://docs.microsoft.com/en-us/cli/azure/create-an-azure-service-principal-azure-cli)
* [Create an Azure AD app & service principal in the portal - Microsoft identity platform](https://docs.microsoft.com/en-us/azure/active-directory/develop/howto-create-service-principal-portal)
* [Securing Azure Services with Managed Identities](https://marczak.io/posts/2019/07/securing-websites-with-msi/)
* [Azure AD consent framework](https://docs.microsoft.com/en-us/azure/active-directory/develop/consent-framework)：介绍给应用授予权限的过程以及用户同意（consent）流程

## Azure Policy {#azure-policy}

* 策略关注的是资源的属性
* 例如：只允许创建位置（location）在美国的资源。
* 策略定义（Policy Definitions）：包含 ALLOW 和 DENY，一条定义对应一项检查、一种效果
* Initiative（计划）：多条策略的组合
* 可以在以下作用域级别分配策略：管理组、订阅、资源组
	* 可以添加排除作用域，指定哪些地方不应用该策略
* 能看到哪些资源符合策略、哪些不符合
* 既有内置策略，也可以创建自己的自定义策略

总结

![](https://www.evernote.com/l/AAETzFRSpUxFjJZ8bKruWXdUgPiHngXfQHEB/image.png)

Azure 门户中的视图

![](https://www.evernote.com/l/AAGQ8QTauf1HzJkwmbdu1Iriu4wc1Y2KOQUB/image.png)

策略阻止了资源创建

![](https://www.evernote.com/l/AAFcBSccmh9C8I1COF9IGonCSzPzH_yp3ssB/image.png)

## Azure 资源管理器（ARM） {#azure-resource-manager-arm}

* 用 JSON 实现基础设施即代码
* 参数（parameters）、变量（variables）、资源（resources）、输出（outputs）
* 嵌套模板
* 外部模板，通过 URL 引用

### 参考资料 {#resources-1}

* [Azure/azure-quickstart-templates](https://github.com/Azure/azure-quickstart-templates)

## Azure Blueprints {#azure-blueprints}

类似 AWS Service Catalog

* 有助于确保安全与合规
* 由各种 Azure 组件（工件，artifacts）打成的包：资源组、ARM 模板、策略分配、角色分配
* 预先审批过的模式和方案的集中仓库
* 蓝图定义（Blueprint Definitions）：工件的容器
* 蓝图分配（Blueprint Assignments）：分配到资源组后，会把工件部署进去
* 支持版本管理。

## Blob Storage {#blob-storage}

### 参考资料 {#resources-2}

* [Static website hosting in Azure Storage](https://docs.microsoft.com/en-us/azure/storage/blobs/storage-blob-static-website)

## Storage Queues {#storage-queues}

* 适合异步的 worker 进程
* 消息大小上限 64 KB
* 消息最多保存 7 天

## Service Bus Queues {#service-bus-queues}

* FIFO（先进先出）
* 消息大小 256 KB - 1 MB
* 重复检测（幂等）
* 支持按序投递和至多一次（at-most-once）投递
* 死信队列
* 消息过期

## Service Bus Topics {#service-bus-topics}

* 支持主题和订阅
* 重复检测（幂等）
* 消息 TTL
* 死信队列

### 参考资料 {#resources-3}

* [Service Bus Explorer on the Azure portal is now available in preview](https://azure.microsoft.com/en-us/updates/sesrvice-bus-explorer/)

## Event Grid {#event-grid}

* 相当于 AWS EventBridge
* 发布者（Publishers）：来自 Azure 服务的内置事件，以及来自自己应用的自定义事件
* 事件源（Event Sources）：事件发生的地方，例如 Azure Storage
* 主题（Topics）：事件源发送事件的端点
	* 系统主题（System topics）：Azure 服务提供的内置主题，例如 Azure Storage、Azure Event Hubs 和 Azure Service Bus
	* 自定义主题（Custom topics）：应用和第三方的主题
* 订阅（Subscriptions）：你想接收某个主题上的哪些事件。创建订阅时，需要提供一个处理事件的端点

### 参考资料 {#resources-4}

* [Azure Resource Manager template samples - Event Grid - Azure Event Grid](https://docs.microsoft.com/en-us/azure/event-grid/template-samples)
* [Receive events from Azure Event Grid to an HTTP endpoint - Azure Event Grid](https://docs.microsoft.com/en-us/azure/event-grid/receive-events)

## Event Hub {#event-hub}

* 相当于 AWS Kinesis
* 流式处理
* 分区
* 消费者组、消费者
* 监听数据流的应用
* 以 .avro 文件的形式流式写入 Blob Storage（类似 AWS Firehose -> S3）

* 命名空间（namespace）-> hub

## Cosmos DB {#cosmos-db}

* NoSQL
* 多模型 / 多种接口：SQL、MongoDB、Cassandra、Tables 和 Gremlin
* 类似 AWS DynamoDB

## SQL Database {#sql-database}

* PaaS 数据库引擎（并非完全托管）
* 升级、打补丁、备份和监控都由它负责，无需用户介入
* 类似 AWS RDS

## SQL Managed Instance {#sql-managed-instance}

* ...

## Static Web Apps {#static-web-apps}

* 用来构建现代 Web 应用，GitHub 上的变更会自动发布上线。

## Functions {#functions}

* 触发器（triggers）和绑定（bindings）
* [Azure Durable Functions](https://docs.microsoft.com/en-us/azure/azure-functions/durable/)：可以在无服务器计算环境中编写有状态的函数。类似 AWS Step Functions，但它是以语言级别的库来实现的
* [自定义处理程序（custom handlers）](https://docs.microsoft.com/en-us/azure/azure-functions/functions-custom-handlers)：通过一个运行本地 HTTP 服务器的二进制文件来实现

通过 zip 文件部署函数。注意要符合正确的 [Node.js 文件夹结构](https://docs.microsoft.com/en-us/azure/azure-functions/functions-reference-node?tabs=v2#folder-structure)

```sh
az functionapp deployment source config-zip -g <resource_group> -n \
<app_name> --src <zip_file_path>
```

当 HTTP 触发的函数[配置了 Azure AD 认证](https://docs.microsoft.com/en-us/azure/app-service/configure-authentication-provider-aad?toc=/azure/azure-functions/toc.json)时，身份信息位于
`req.headers` 中

示例

```json
"x-ms-client-principal-name": "brian.pfeil@gmail.com",
"x-ms-client-principal-id": "38d35c72-5a26-464c-bbb3-c4487a1d4779",
"x-ms-client-principal-idp": "aad",
```

### 参考资料 {#resources-5}

* [mspnp/serverless-reference-implementation](https://github.com/mspnp/serverless-reference-implementation)：非常好的全栈无服务器参考实现
* [Zip push deployment for Azure Functions](https://docs.microsoft.com/en-us/azure/azure-functions/deployment-zip-push)
* [JavaScript developer reference for Azure Functions](https://docs.microsoft.com/en-us/azure/azure-functions/functions-reference-node)


## Function Proxies {#function-proxies}

* 代理定义在项目根目录下的 proxies.json 配置文件中。详见 https://docs.microsoft.com/en-us/azure/azure-functions/functions-proxies#advanced-configuration
* 可以为多个函数应用（function app）提供统一的 API 入口
* 把一个路径（/something）映射到后端 URL，例如 /hello -> https://durablefnsplayground01.azurewebsites.net/api/orchestrators/{functionName}?code=UD0/aY27zc3FPpjNjaAqMU73yVJuLB1tva3U9TaaWDAMzwEzg3qeVA==
* 这样就不需要暴露 code 查询字符串参数
* 可以映射一个路径并硬编码返回内容，用来做 mock

### 参考资料 {#resources-6}

* [Work with proxies in Azure Functions](https://docs.microsoft.com/en-us/azure/azure-functions/functions-proxies)
* [Microsoft Azure Function Proxies in 5 Minutes](https://www.youtube.com/watch?v=NyysLRSJUmk)


## API Management（APIM） {#api-management-apim}

* 相当于 AWS API Gateway
* 可以导入 OpenAPI / Swagger 规范
* 可以把函数应用作为 API 导入 API Management
* APIM 产品（product）：包含一个或多个 API，以及使用配额和使用条款。产品发布后，开发者就可以订阅该产品，开始使用其中的 API
* 订阅（Subscriptions）：要调用已发布 API 的开发者，必须在 HTTP 请求中带上有效的订阅密钥
	* 作用域可以是某个产品、所有 API 或单个 API
	* 调用时需要提供 `ocp-apim-subscription-key` 请求头
* [策略（Policies）](https://docs.microsoft.com/en-us/azure/api-management/api-management-howto-policies)：发布者可以通过配置来改变 API 的行为。
	* 用 XML 编写
	* 支持请求和响应转换、限流。类似 AWS APIG 的请求/响应映射模板。
* 截至 2021-02-12，创建一个 API Management 实例大约要 30 分钟

### 参考资料 {#resources-7}

* [Import an Azure Function App as an API in API Management - Azure API Management](https://docs.microsoft.com/en-us/azure/api-management/import-function-app-as-api)
* [Policies in Azure API Management](https://docs.microsoft.com/en-us/azure/api-management/api-management-howto-policies)

## SignalR {#signalr}

* 实时应用
* WebSocket、SSE（EventSource）、HTTP 长轮询

### 参考资料 {#resources-8}

* [Enable automatic updates in a web application using Azure Functions and SignalR Service - Learn](https://docs.microsoft.com/en-us/learn/modules/automatic-update-of-a-webapp-using-azure-functions-and-signalr/)
* [MicrosoftDocs/mslearn-advocates.azure-functions-and-signalr](https://github.com/MicrosoftDocs/mslearn-advocates.azure-functions-and-signalr)

## Key Vault {#key-vault}

* 相当于 AWS Secrets Manager
* 函数可以使用 Key Vault 引用，让机密以环境变量的形式提供给函数。每个函数实例启动时还会把这些机密缓存下来

机密示例

![](https://www.evernote.com/l/AAEIj8NWGyVPGZAIVI8hDdhhiJZYIgtZ3rAB/image.png)

## CDN {#cdn}

* CDN 配置文件（profile）：CDN 端点的集合

## App Configuration {#app-configuration}

* 集中管理应用设置和功能开关（feature flag）的服务
* 支持与 Key Vault 集成：通过引用来使用存放在 Key Vault 中的机密
* 与 Event Grid 集成。App Configuration 发生变更时会发出事件，你可以订阅并做出响应
* 例如：按百分比做 A/B 测试
* 例如：多个应用共用同一套设置，比如存储密钥

## Data Factory {#data-factory}

* 托管的 ETL 服务
* 概念
	* 管道（Pipelines）：最外层的容器
	* 连接（Linked Services，链接服务）：源（source）和接收器（sink）的连接信息，包括凭据 / 密钥
	* 数据集（Dataset）：文件格式和 schema
	* 活动（Activities）：复制数据、转换等
	* 触发器（Triggers）：触发一次管道运行的方式，可以是按需/手动（REST API）、定时、翻转窗口（tumbling window），或通过 Event Grid 基于 Blob Storage 事件触发
	* 参数（Parameters）：可以传入管道，并在上述各类对象中使用。

## Synapse Analytics {#synapse-analytics}

* ...

## HDInsight {#hdinsight}

* Apache Spark、Apache Hadoop、Apache Kafka、Apache HBase、Apache Storm 以及 Machine Learning Services
* 类似 AWS EMR

## Databricks {#databricks}

* Spark、Hadoop 以及它们的一众小伙伴……

## Data Lake Analytics {#data-lake-analytics}

* ...

## Logic Apps {#logic-apps}

* 当你需要跨企业或组织集成应用、数据、系统和服务时，用它来调度、自动化和编排任务、业务流程与工作流

**选型建议**

下面这张流程图总结了考虑使用 Logic Apps 时需要问的几个关键问题。

![](https://www.evernote.com/l/AAEbJ6SJWaBCLq0wvDqR_wsghtF9ClpKyJwB/image.png)

### 参考资料 {#resources-9}

* [Securing Logic App with Azure AD authentication using API Management](https://marczak.io/posts/2019/08/secure-logic-app-with-api-management/)
* [Workflow Definition Language schema reference - Azure Logic Apps](https://docs.microsoft.com/en-us/azure/logic-apps/logic-apps-workflow-definition-language)

## Application Insights {#application-insights}

* 用 [Kusto 查询语言（KQL）](https://docs.microsoft.com/en-us/azure/data-explorer/kql-quick-reference)编写查询

## Cognitive Search {#cognitive-search}

* 索引
	* 推送模型（push）：上传 JSON 文档进行索引
	* 拉取模型（pull）：让索引器（indexer）指向内容所在的位置，例如 Azure Blob Storage
* 查询：支持相关性调优、自动补全、同义词匹配、模糊匹配、模式匹配、过滤和排序，还能处理拼写错误，支持地理空间查询、分页、高亮。
* 技能集（Skillset）：针对非结构化和结构化内容（docx、pdf 等）的内容类型索引器。可以用 Microsoft 预定义的技能，也可以自己写自定义技能，例如文本拆分技能、情感检测技能
	* 文档破解（document cracking）：理解文档的内容，包括文本、图片、元数据等。
* 底层技术有一部分基于 Apache Lucene

---

## 身份认证入门 {#introducing-authentication}

* OAuth 2.0 专门解决授权和权限问题
* OpenID Connect（OIDC）专注于认证，构建在 OAuth 2.0 之上。规范里对 JWT 的格式有严格规定。

* 身份令牌（identity token）
  * 通常是 JWT
  * 用户声明（claims），例如用户名、邮箱
* 访问令牌（access token）
  * 有效期短（例如 1 小时）
  * 通常是 JWT
  * 作用域（scope）
* 刷新令牌（refresh token）
  * 有效期长（例如 14 天）
  * 可以用它申请新的访问令牌，用户无需重新登录

## Azure AD 面向用户的认证方式 {#azure-ad-authentication-options-for-users}

* Azure AD Connect：把 AD 中的对象同步复制到 Azure AD。AD 是唯一可信来源（source of truth）。

## Azure 成本管理与计费文档 {#azure-cost-management--billing-documentation}

* <https://docs.microsoft.com/en-us/azure/cost-management-billing/>
