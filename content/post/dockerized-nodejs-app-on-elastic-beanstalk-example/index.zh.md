+++
author = "Brian Pfeil"
categories = ["nodejs", "docker", "elastic beanstalk", "aws"]
date = 2015-03-25T19:06:15Z
description = "从本地构建、运行 Docker 镜像，到用 eb CLI 部署和更新 Elastic Beanstalk，再到进入容器排查问题。"
draft = false
slug = "dockerized-nodejs-app-on-elastic-beanstalk-example"
tags = ["nodejs", "docker", "elastic beanstalk", "aws"]
title = "Elastic Beanstalk 上的 Docker 化 Node.js 应用示例"
summary = "用 Docker + Node.js 改进你的开发流程"

+++




一个开发 [Docker 化](https://www.docker.com/)的 [Node.js](https://nodejs.org/) 应用并部署到 [Elastic Beanstalk](http://aws.amazon.com/elasticbeanstalk/) 的示例

> 源码在 GitHub 上：[pfeilbr/Elastic-Beanstalk-Docker-Node.js-Example](https://github.com/pfeilbr/Elastic-Beanstalk-Docker-Node.js-Example)

## 本地开发流程 {#local-development-workflow}

1. 修改代码，比如 `index.js`
2. 构建镜像

	```
	$ docker build --tag="pfeilbr/eb-docker-node-example" .
	```

3. 运行

	```
	$ docker run -p 80:80 -it -rm -name eb-docker-node-example pfeilbr/eb-docker-node-example
	```

4. 获取 Docker 主机的 IP *（可选，只有用 [boot2docker](http://boot2docker.io/) 时才需要）*

	```
	$ boot2docker ip
	```

5. 在浏览器中打开 `http://<boot2docker ip>`

## 首次部署 {#initial-deployment}

1. 初始化 git 仓库

	```
	$ git init .
	```

2. 把文件加入仓库

	```
	$ git add .
	```

3. 提交改动

	```
	$ git commit -m "init"
	```

4. 创建 eb 应用

	```
	$ eb init # populate details
	```

	> 填好所有信息

5. 为应用创建环境

	```
	$ eb create dev-env
	```

	> **重要**：必须马上给 EC2 实例打上标签，免得它被终止；同时为这台 EC2 实例开启终止保护。

**输出**

![eb create 的输出](images/image1.png)


## 部署更新 {#deploying-updates}

1. 修改代码，并按[本地开发流程](#local-development-workflow)测试
2. 提交改动

	```
	$ git commit -a -m "my updates"
	```

3. 部署到 eb

	```
	$ eb deploy
	```

> 注意：每次部署改动需要 3 到 5 分钟。

**输出**

![eb deploy 的输出](images/image2.png)

## 在运行中的 Docker 容器里打开交互式 Bash Shell {#establish-interactive-bash-shell-in-running-docker-container}

1. 用 ssh 登录运行 Docker 的 EC2 主机

	```
	$ eb ssh
	```

2. 获取容器名

	```
	$ sudo docker ps # save off name of container
	```

3. 用交互式 bash 会话连接（attach）到容器

	```
	$ sudo docker exec -i -t <container name> bash
	```

**示例会话及输出**

![在容器中执行 docker exec 的会话](images/image3.png)
