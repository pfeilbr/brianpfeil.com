+++
author = "Brian Pfeil"
categories = ["web", "heroku"]
date = 2012-09-16T02:43:00Z
description = "用 Heroku 免费方案托管一个纯静态的个人网站，顺便解决免费 dyno 闲置后访问变慢的问题。"
draft = false
slug = "hosting-static-sites-on-heroku"
tags = ["web", "heroku"]
title = "在 Heroku 上托管静态网站"
summary = "用 git push 轻松把静态网站部署到 Heroku"

+++



<img src="images/heroku.jpg" width="125px">

最近我在给一位家人做网站，到处找最合适的托管方案。这是一个只有静态内容的简单个人网站。可选的方案很多，从免费的 WordPress 到 Rackspace 之类的都有。但那些“网站发布平台”类的服务都不合适，因为我想完全掌控网站的布局和外观。

我日常工作中一直在用 [Heroku](http://heroku.com) 跑 Web 应用，上手很简单，而且不花钱。Heroku 允许你免费创建 Web 应用，只有在需要扩容来扛流量时才需要付费。

用 Heroku 免费方案有一个限制：如果你的应用一小时内没有收到任何请求，Heroku 就会让它进入闲置状态。他们管这个叫 [dyno idling](https://devcenter.heroku.com/articles/dynos)（dyno 闲置）。有请求进来而 dyno 正处于闲置状态时，Heroku 得先把它重新拉起来，这需要时间。按我的经验，访问网站时大约要等 5 秒才有响应。毕竟是免费的，为了节省计算资源这么做可以理解；如果你付了费或者有多个 dyno，他们就永远不会让你的应用闲置。（译注：Heroku 已于 2022 年 11 月停止提供免费 dyno，本文描述的是当时的情况。）

要绕过这个问题，只需要保证每小时至少有 1 个请求进来。办法有很多，我选了最简单的：用一个监控服务（[pingdom](https://www.pingdom.com/)）每 5 分钟检查一次（ping 一下）网站的可用性。你也可以用一个后台 worker 进程来实现。


Heroku Dev Center 上有一篇很棒的教程 [Creating Static Sites in Ruby with Rack](https://devcenter.heroku.com/articles/static-sites-ruby)，几分钟就能让你跑起来。他们还提供了一个功能完整的[示例应用](https://github.com/leereilly/static-site-heroku-cedar-example)，改一改就能变成你自己的。
