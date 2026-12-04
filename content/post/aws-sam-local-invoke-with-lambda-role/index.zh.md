+++
title = "用 Lambda 角色运行 AWS SAM 本地调用"
slug = "aws-sam-local-invoke-with-lambda-role"
author = "Brian Pfeil"
date = "2020-07-30"
lastmod = "2020-07-30"
draft = false
categories = ["aws", "sam", "lambda"]
tags = ["aws", "sam", "lambda"]
summary = "用 SAM 在本地以 Lambda 角色的安全上下文运行函数"
description = "配置 AWS CLI 代入 Lambda 角色，让 sam local 在本地以与线上一致的权限运行函数。"
repoFullName = "pfeilbr/aws-sam-golang-playground"
repoHTMLURL = "https://github.com/pfeilbr/aws-sam-golang-playground"

+++

<div class="alert alert-info small bg-info" role="alert">
<span class="text-muted">本文代码</span>&nbsp;<a href="https://github.com/pfeilbr/aws-sam-golang-playground" target="_blank"><i class="fab fa-github fa-sm"></i>&nbsp;pfeilbr/aws-sam-golang-playground</a>
</div>

[AWS Serverless Application Model](https://aws.amazon.com/serverless/sam/)（SAM）可以通过 [sam local start-api](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/sam-cli-command-reference-sam-local-start-api.html) 在本地开发和测试由 Lambda 支撑的 API Gateway 端点。默认情况下，函数是用你为 [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/cli-chap-configure.html) 配置的默认凭证来调用的。如果函数还要访问其他 AWS 服务，就可能遇到权限问题。理想情况是，Lambda 在本地运行时的安全上下文尽量和部署之后保持一致。在下面的例子里，Lambda 会向一个 SQS 工作队列发送消息，而队列的权限配置为允许 Lambda 角色向它发送消息。下面就来看看具体怎么做。

### 允许代入 Lambda 角色 {#allowing-our-lambda-role-to-be-assumed}

在这个场景里，我们在 `~/.aws/credentials` 中有一个名为 `admin` 的本地用户 profile：

```
[admin]
aws_access_key_id     = YOUR_ACCESS_KEY
aws_secret_access_key = YOUR_SECRET_ACCESS_KEY
```

这个用户需要能够代入（assume）`my-lambda-role` 角色。为此，我们定义下面这条**角色信任**（Role Trust）策略：

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Service": "lambda.amazonaws.com"
      },
      "Action": "sts:AssumeRole"
    },
    {
      "Effect": "Allow",
      "Principal": {
        "AWS": "arn:aws:iam::xxxxxxxxxxxx:user/admin"
      },
      "Action": "sts:AssumeRole"
    }
  ]

```

### 通过 AWS CLI 配置代入角色 {#configure-assume-role-via-aws-cli}

接下来要让 AWS CLI 去代入这个角色。在 `~/.aws/config` 中加入以下内容即可：

```
# ~/.aws/config

[profile my-lambda-role]
role_arn = arn:aws:iam::xxxxxxxxxxxx:role/my-lambda-role
source_profile = admin
output = json
region = us-east-1
```

注意 `source_profile = admin` 这一行。它指定了用 `~/.aws/credentials` 里的哪个 profile 来代入角色。

> 各个选项的完整说明见 [How do I assume an IAM role using the AWS CLI?](https://aws.amazon.com/premiumsupport/knowledge-center/iam-assume-role-cli/)

可以用下面的命令测试一下：

```sh
aws --profile my-lambda-role sts get-caller-identity
```

如果成功，返回结果类似这样：

```json
{
    "UserId": "AROAXWO2SDPLLBS55Q345:botocore-session-1596129185",
    "Account": "xxxxxxxxxxxx",
    "Arn": "arn:aws:sts::123456789012:assumed-role/my-lambda-role/botocore-"
}
```

### 运行 SAM Local {#running-sam-local}

SQS 队列的 URL 是通过环境变量传给 Lambda 的，在 SAM 模板里定义：

`template.yaml`

```yaml
Environment:
    Variables:
        QUEUE_URL: !Ref Queue
```

我们需要让本地运行的函数也能拿到 `QUEUE_URL`。为此，可以创建一个环境变量 .json 文件，作为参数传给 sam local 使用。

`env-vars.json`

```json
{
    "Parameters": {
        "QUEUE_URL": "https://sqs.us-east-1.amazonaws.com/xxxxxxxxxxxx/aws-sam-golang-example-Queue-Q12J860AETTS"
    }
}
```


现在就可以启动本地 SAM API 服务器，测试我们的端点了：

```sh
sam local start-api --profile my-lambda-role --env-vars env-vars.json

curl -X POST http://127.0.0.1:3000/job -d '{"name": "my job"}'
```

### 总结 {#conclusion}

我们看到了如何在本地以与部署后相同的安全上下文运行 Lambda。SAM 提供了很好的开发流程，可以快速迭代。它通过 Docker 提供的本地环境会尽量贴近 AWS 的真实环境，但你还是应该尽早用真实的服务来测试。

有一点要注意：Lambda 要交互的 AWS 资源必须事先创建好。比如 SQS 队列必须已经存在，SAM 并不提供在本地运行的 SQS 服务。

这个例子的[源码](https://github.com/pfeilbr/aws-sam-golang-playground)是用 Go 写的，Go 的开发体验非常好。本文的重点不在代码上，但如果你想深入了解 **Go + SAM + Lambda**，一定要看看 AWS Serverless 开发者布道师 [Rob Sutter](https://twitter.com/rts_rob) 制作的 AWS [GO SERVERLESS!](https://golang.serverlessworkshops.io/) 动手实验（workshop），里面详细介绍了用 Go 配合 SAM 的各种细节和工作流程。




