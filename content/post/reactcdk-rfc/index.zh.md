+++
title = "ReactCDK RFC"
slug = "reactcdk-rfc"
author = "Brian Pfeil"
date = "2021-04-11"
lastmod = "2021-04-11"
draft = false
categories = []
tags = ["cdk", "react", "rfc"]
summary = "一份 CDK RFC 提案：用 React JSX / TSX 来描述云基础设施资源"
description = "我给 AWS CDK 提的 RFC：用 React JSX / TSX 组件来声明和组合云基础设施。"

+++

> *RFC 最初提交日期：2020-09-27*
>
> * [Issue | ReactCDK: Add JSX/TSX Support](https://github.com/aws/aws-cdk-rfcs/issues/256)
> * [PR | "RFC 256: ReactCDK - Add JSX/TSX Support"](https://github.com/aws/aws-cdk-rfcs/pull/258)
> * [渲染后的提案全文（feature：`react-cdk-add-jsx-tsx-support`）](https://github.com/pfeilbr/aws-cdk-rfcs/blob/f3fd72f30e/text/0256-react-cdk-add-jsx-tsx-support.md)

---

# 概述 {#summary}

支持用 React JSX / TSX 来描述云基础设施资源。云上的解决方案由许多服务组合而成，能否高效、自然地表达这种组合关系，是一个开发者体验（DX / developer ergonomics）问题。

# README {#readme}

用 React 来编写 CDK 应用。

## Hello ReactCDK {#hello-reactcdk}

一个 ReactCDK 应用示例

```jsx
const { ReactCDK, App, Stack } = require('@aws-cdk/react')
const Bucket = require('@aws-cdk/react/s3')
const { CloudFrontDistribution, Origins, DefaultOrigin } = require('@aws-cdk/react/cloudfront')
const { Api, Resource, Integration } = require('@aws-cdk/react/apigateway')
const Lambda = require('@aws-cdk/react/lambda')

const EchoLambda = (
  <Lambda>
  {
    async ({event, context}) => ({
      "statusCode": 200,
      "headers": {
            "Content-Type": "application/json"
        }
      "body: JSON.stringify(event)
    })
  }
  </Lambda>
)

const EchoApi = (
  <Api>
    <Resource path="*">
      <Integration type="lambda">
        <EchoLambda />
      </Integration>
    </Resource>
  </Api>
)

const WebsiteBucket = () => (
  <Bucket src="./public" />
)

const MyCloudFrontDistribution = (
  <CloudFrontDistribution>
    <Origins>
      <DefaultOrigin oai="true">
        <WebsiteBucket />
      </DefaultOrigin>
      <Origin path="/api/*">
        <EchoApi />
      </Origin>
    </Origins>
  </CloudFrontDistribution>
)

const MyApp = (
<App>
  <Stack>
    <MyCloudFrontDistribution />
  </Stack>
</App>
)

ReactCDK.render(MyApp, {region: 'us-east-1'})
```

# 动机 {#motivation}

**为什么要做这件事？**

为了让更多开发者用得上：扩大 AWS 平台的受众，让更多人能上手。

* 在 CDK 已经支持的编程语言之上再支持库 / 框架，是很自然的演进。
* 大量前端开发者都熟悉 React。它是一种通用的技术，能让开发者自然地表达“组合”，而组合正是 Serverless / 托管服务化（serviceful）方案的核心理念。
* 这能让开发者循序渐进地用上 AWS 更高级的能力，从而从平台中获得更多价值。
* 借助 jsii，在已支持的语言（TS）之上提供库 / 框架层面的支持

**它支持哪些使用场景？**

面向大量已有的 React 开发者，他们熟悉 React 以及基于组件的组合方式。这让他们可以复用已有的知识，来构建全栈的云上解决方案。

**预期的结果是什么？**

更多人用上 CDK 全家桶 -> 更多创新和解决方案 -> 推动人类进步。

# 设计概要 {#design-summary}

通过代码生成，得到一套 ReactCDK 组件，在功能上与所有 TS 组件对齐，从 cfn constructs 一直到 solutions constructs。

# 详细设计 {#detailed-design}

## 代码生成 ReactCDK 组件 {#codegen-reactcdk-components}

一套 ReactCDK 组件，在功能上与所有 TS 组件对齐，从 cfn constructs 一直到 solutions constructs。

* 把 React 的概念（props、state、children、render props）映射到 TypeScript 版 CDK 的构造函数、参数、层级嵌套（parent）等。
* 基于各 CDK 模块的 jsii manifest 生成代码，
[参见](https://twitter.com/emeshbi/status/1305017904027643906?s=20) @eladb
* 自定义 React renderer / reconciler，以云（cfn）作为渲染目标，中间经由 CDK 语言层。
* ReactCDKBaseComponent（同时兼容 class 组件和函数组件 / hooks）
* ReactCDKPatternComponent：针对常见场景预先组合好的基础设施。
* 借助 React 生态里的周边工具（例如 React Storybook 等）
* 把这些 ReactCDK 组件封装进 Amplify 的“Backend”库
* 特殊情况：Lambda 函数代码要经过 webpack + babel 等工具转译、打包，再交给 CDK 的资源创建层。
  > 这部分要复杂一些，也还需要调研。它涉及把应用代码和它要交互的基础设施资源融合在一起。
  > 有点类似
  [Meteor](https://blog.meteor.com/the-meteor-chef-an-introduction-to-apollo-b1904955289e)，
  只不过不止是 MongoDB，而是所有 cfn 支持的 AWS 服务。要避免重蹈 Meteor 的覆辙。
* Step Functions 的特殊处理：为了开发者体验，对组成它的各个组件做定制。
* 这是 amplify add [backend]（例如 api、auth 等）之外的另一种选择。

# 缺点 {#drawbacks}

* 不是所有人都喜欢 React。如果它和 CDK 绑在一起，可能会伤害品牌 / 产品形象。
* CDK 和 AWS 品牌是绑定的。AWS 一般会对所有“流行”框架一视同仁，偏向其中一个可能对品牌不利。
* 可能会引来对 Vue.js、Angular、Svelete 等的支持需求，带来更多工作量
* 前端库和框架的更替速度，比编程语言快得多。
* React 本身在不长的生命周期里，已经经历了几次大的“惯用写法”变化，比如 class、函数组件、hooks。JSX 一直比较稳定，但未来也可能出现“又一次”演进，让 JSX 变成一个移动靶。
* 给用户多引入了一层、一个选择：我是用某种已支持的编程语言，还是往上走一层，用某种已支持的更高层技术？

# 理由与替代方案 {#rationale-and-alternatives}

* 借助开发者已有的、让组件化方案更易用的技术知识。
* 不做这件事，在技术上没有任何负面影响，它纯粹是增量的。唯一的代价是“可能”错失的机会成本。

# 推广策略 {#adoption-strategy}

* 借助 Amplify 品牌在前端开发者社区里已有的平台 / 地位。
* 这是面向某一类 CDK 用户的一种增量“风格” / 选择，不影响已有的代码库。

# 待解决的问题 {#unresolved-questions}

* 如何把 React 的概念（props、state、children、render props）映射到 TypeScript 版 CDK 的构造函数、参数、层级嵌套（parent）等。

# 未来可能性 {#future-possibilities}

目前 CDK、SAM、CFN 等都有一个“代码局部性”的问题：我定义的基础设施，离用到它的应用代码很远（比如 Lambda 代码放在单独的文件里，通过 `s3://.zip` 引用）。显式的 IAM 权限（或者本可以通过代码生成得到的权限）只存在于基础设施代码里。设想应用代码里表达的事件，可以无缝地用上 EventBridge，而开发者不需要做任何额外的工作。这会是迈向“云原生编程语言”的一步：编程语言的控制结构可以自然地扩展、映射到对应的服务上（例如 控制流 -> Step Functions，事件 -> EventBridge，语言层面的 lambda -> AWS Lambda :)）

# 实施计划 {#implementation-plan}

# 参考资料 {#resources}

* 最初的“概念”讨论在 [Twitter 上](https://twitter.com/pfeilbr/status/1304757893544148992?s=20)
* [`Hello ReactCDK` 应用概念的 gist](https://gist.github.com/pfeilbr/78db35ec7cac5886f771bc2d81e7aacd)
* [Part 1/3 - Beginners guide to Custom React Renderers. How to build your own renderer from scratch?](https://blog.atulr.com/react-custom-renderer-1)
