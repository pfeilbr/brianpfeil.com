+++
title = "多账号 AWS 环境"
description = "梳理搭建多账号 AWS 环境的几种方案：Landing Zone、Control Tower、superwerker 和 org-formation。"
slug = "multi-account-aws-environment"
author = "Brian Pfeil"
date = "2021-04-29"
lastmod = "2021-04-29"
draft = false
categories = []
tags = ["aws", "governance", "management"]
summary = " "

+++

搭建多账号 AWS 环境的几种选择。

## [AWS Landing Zone](https://aws.amazon.com/solutions/implementations/aws-landing-zone/) {#aws-landing-zone}

简单说，它就是一组 AWS 账号，再加上在这些账号里建立护栏（guardrails）的其他机制。

它是 [AWS Solutions Library](https://aws.amazon.com/solutions/) 的一部分。

> AWS Landing Zone 目前处于长期支持（Long-term Support）阶段，不会再增加任何新功能

现在应该改用 [AWS Control Tower](https://aws.amazon.com/controltower/)

* 一个装着 CloudFormation 模板的 zip 文件
* 构建各种类型的账号
* 启用 AWS Config，并应用 Config 规则
* 启用 CloudTrail
* 启用 SSO 和 AD Connector
* 构建 Account Vending Machine（账号自动售货机）：一个基于 Service Catalog 的自助服务门户，开发者可以在上面申请账号，账号随后通过 CodePipeline 创建

### 核心账号 {#core-accounts}

以下由 Landing Zone 管理的账号会在搭建 Landing Zone 时一并创建

* Log Archive - 集中存放日志文件
* Security - 从 Security 账号向所有由 AWS Landing Zone 管理的账号创建审计员（只读）和管理员（完全访问）两类跨账号角色。它同时也是 Amazon GuardDuty 的主账号
* Shared services - AD、DNS、LDAP
* Sandbox Accounts - 开发者可以在这里做实验、PoC 等
* Business Unit accounts - dev、test、prod 工作负载

## [AWS Control Tower](https://aws.amazon.com/controltower/) {#aws-control-tower}

* 封装和托管得更好的 AWS Landing Zone，相当于把 AWS Landing Zone 做成了一等的 AWS 服务。
* 本质上是在 AWS Organizations、AWS Config、CloudTrail、CloudFormation 以及其他几个服务之上预先搭好的一层抽象
* 全部在 AWS 控制台里操作，没有对应的 IaC。

（译注：AWS 中国区域（北京、宁夏）由本地合作伙伴独立运营，使用单独的账号，本文提到的服务在中国区域未必都可用，使用前请先查阅中国区域的服务列表。）

### 创建 Control Tower Landing Zone {#control-tower-landing-zone-creating}

<img src="https://www.evernote.com/l/AAHzUuao8-xBY7THr-S8jMHCuWoZ6xAImO4B/image.png" alt="" width="100%" />

<img src="https://www.evernote.com/l/AAF68UnbRtpBc7gngxxQ8H4gp97py7vUgHgB/image.png" alt="" width="100%" />

### Service Catalog | 创建由 Control Tower 管理的账号 {#service-catalog--create-control-tower-manged-account}

<img src="https://www.evernote.com/l/AAFeQwzHYGhCIb2AhcWz6E3nmiEVXWejih0B/image.png" alt="" width="100%" />

<img src="https://www.evernote.com/l/AAFLSYmR7RlGVI2aMQccrD6MUDJVjhGoPQUB/image.png" alt="" width="100%" />

## [superwerker](https://github.com/superwerker/superwerker) {#superwerker}

* 在 Control Tower 之上一层带有明确主张（opinionated）的封装。
* 按照规范化的最佳实践，自动搭建 AWS 云环境。

## [AWS Organization Formation](https://github.com/org-formation/org-formation-cli) {#aws-organization-formation}

* 面向 AWS Organizations 的基础设施即代码（IaC）工具。
* 基于 CloudFormation 自定义资源类型（provider）实现，由它们来编排并调用相应的 AWS API

## 参考资料 {#resources}

* [AWS Control Tower](https://aws.amazon.com/controltower/)
* [Customizations for AWS Control Tower | Implementations | AWS Solutions](https://aws.amazon.com/solutions/implementations/customizations-for-aws-control-tower/)
* [AWS Organizations](https://docs.aws.amazon.com/organizations/index.html)
* [superwerker](https://github.com/superwerker/superwerker)
* [AWS Organization Formation](https://github.com/org-formation/org-formation-cli)
* [AWS CONTROL TOWER - How to Automate Landing Zone deployment with AWS Control Tower | Detailed DEMO](https://www.youtube.com/watch?v=1124VPrQiWo)（视频）
