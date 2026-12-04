+++
author = "Brian Pfeil"
categories = ["docker", "elastic beanstalk", "aws", "elastic search"]
date = 2015-03-25T21:25:09Z
description = "用官方 Docker 镜像和 Dockerrun.aws.json，把 Elasticsearch 部署到 Elastic Beanstalk 并持续更新。"
draft = false
#image = "images/es.jpeg"
slug = "running-elasticsearch-on-elastic-beanstalk"
tags = ["docker", "elastic beanstalk", "aws", "elastic search"]
title = "在 AWS Elastic Beanstalk 上运行 Elasticsearch"
summary = "把 Elasticsearch 跑在 AWS Elastic Beanstalk 这个 PaaS 上，省掉自己管服务器的麻烦"

+++


> **TL;DR** 代码在 GitHub 上：[pfeilbr/Elastic-Beanstalk-Dockerrun.aws.json-Example](https://github.com/pfeilbr/Elastic-Beanstalk-Dockerrun.aws.json-Example)

本文一步步介绍如何在 [AWS Elastic Beanstalk](http://aws.amazon.com/elasticbeanstalk/) 上运行 [elasticsearch](https://www.elastic.co/)。示例用的是 [elasticsearch 的 Docker 镜像](https://registry.hub.docker.com/_/elasticsearch/)。跑起来之后访问 `http://<beanstalk domain>/?pretty`，就能看到 Elasticsearch 根路径返回的 JSON。

## 首次部署 {#initial-deployment}

1. 按需修改 `Dockerrun.aws.json`。
	> [Dockerrun.aws.json](http://docs.aws.amazon.com/elasticbeanstalk/latest/dg/create_deploy_docker_image.html#create_deploy_docker_image_dockerrun) 参考文档
1. 把改动提交到仓库
	```sh
	$ git commit -a -m "changes"
	```
	> 这里假设 `Dockerrun.aws.json` 已经加入仓库。如果还没有，先执行 `git add .`

1. 创建 eb 应用

	```
	$ eb init # populate details
	```

	> 注意：平台选择 Docker，并填好所有信息。

1. 为应用创建环境

	```
	$ eb create dev-env
	```

	> **重要**：必须马上给 EC2 实例打上标签，免得它被终止；同时为这台 EC2 实例开启终止保护。

## 部署更新 {#deploying-updates}

1. 按需修改 `Dockerrun.aws.json`。
2. 提交改动

	```
	$ git commit -a -m "my updates"
	```

3. 部署到 eb

	```
	$ eb deploy
	```

> 注意：每次部署改动需要 3 到 5 分钟。

## 备注 {#notes}

AWS Beanstalk 特有的端口映射细节

![](images/config.png)
