+++
author = "Brian Pfeil"
categories = ["heroku"]
date = 2014-07-05T16:01:23Z
description = "Heroku Connect 把 Salesforce 数据双向同步到 Heroku Postgres，本文介绍它的来历和完整的配置过程。"
draft = false
slug = "heroku-connect"
tags = ["heroku"]
title = "Heroku Connect"
summary = "用 SQL 以及各种业界标准的 SQL 工具访问你的 Salesforce 数据"

+++


[Heroku Connect](https://www.heroku.com/connect) 是在 [Dreamforce](http://www.salesforce.com/dreamforce) '13 上发布的，就在 Salesforce 收购 [cloudconnect](http://www.cloudconnect.com/) 之后不久。Cloudconnect 是前 [Dropbox](http://dropbox.com) 员工 [Adam Gross](https://twitter.com/adam_g) 打造的原始产品，后来演变成了 Heroku Connect。

围绕 [Rails](http://rubyonrails.org/)、[Django](https://www.djangoproject.com/)、[Express](http://expressjs.com/)、[Symfony](http://symfony.com/) 等流行 Web 框架构建的 Web 应用，有着非常丰富的开发者生态。这些框架都默认用关系型数据库做后端；关系型数据库历史悠久、用得广泛、现成的工具又多，所以上手很容易。Salesforce 的 force.com 平台也想获得这种易用性和开发速度。但 Salesforce 有自己的数据存储方案，它是为大规模和多租户而设计的，没法干净地映射到标准的关系模型上。

Connect 解决这个问题的办法，是把你的 Salesforce 数据双向同步到一个 Heroku Postgres 数据库。数据进了 Postgres，就可以用这些拥有庞大开发者社区的流行 Web 框架来开发 Salesforce 应用了。

## Heroku Connect 配置 {#heroku-connect-setup}

Connect 以 [Heroku add-on](https://addons.heroku.com/) 的形式提供，可以很方便地和 Heroku 应用集成。前提是先开通一个 Postgres 数据库，供 Connect 把 Salesforce 数据同步过去。数据库就绪后，用下面的命令安装这个 add-on

`heroku addons:add herokuconnect -a appname`

效果是这样的

![](images/1.png)

其余的设置和配置都在 Heroku Connect 的 Web 界面里完成。登录 Heroku，进入你的应用，然后点击 Add-ons 区域里的 Heroku Connect 链接，就会打开它的 Web UI。

![](images/2.png)

第一次打开时会看到一个设置页面。它会自动使用 `DATABASE_URL` 配置变量，这个变量在开通 Postgres 数据库时就已经设置好了。

![](images/3.png)

![](images/4.png)

最终的设置结果如下

![](images/5.png)

接下来需要授权 Connect 访问你的 Salesforce org

![](images/6.png)

授予权限

![](images/7.png)

然后就可以配置要在 Connect 中使用的数据了。

![](images/8.png)

## 参考资料 {#resources}

- [Introducing Heroku Connect: Connecting Clouds and Customers](https://blog.heroku.com/archives/2014/5/13/introducing_heroku_connect)
- [Heroku Connect 的 Dev Center 文档](https://devcenter.heroku.com/articles/herokuconnect)
