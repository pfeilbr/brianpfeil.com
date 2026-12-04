+++
title = "架构式思维"
slug = "thinking-architecturally"
author = "Brian Pfeil"
date = "2021-05-13"
lastmod = "2021-05-13"
draft = false
categories = []
tags = ["architecture"]
summary = "架构式思维"
description = "Nathaniel Schutta《Thinking Architecturally》演讲笔记：如何评估新技术、取舍和适应度函数。"

+++
### 原始资料 {#source-resources}

* [Thinking Architecturally - Nathaniel Schutta](https://www.youtube.com/watch?v=d5bNZX8tpiI)：YouTube 视频
* [Thinking Architecturally: Lead Technical Change Within Your Engineering Team](https://learning.oreilly.com/library/view/thinking-architecturally/9781492034421/)：O'Reilly 图书
* [Infrastructure & Ops Superstream Series: CI/CD](https://learning.oreilly.com/videos/infrastructure-ops/0636920531654/)：O'Reilly 视频
* [Building Evolutionary Architectures](https://learning.oreilly.com/library/view/building-evolutionary-architectures/9781491986356/)：O'Reilly 图书
### 笔记（[Thinking Architecturally - Nathaniel Schutta](https://www.youtube.com/watch?v=d5bNZX8tpiI) YouTube 视频） {#notes-thinking-architecturally---nathaniel-schutta-youtube-video}

* AaaS：架构即服务（Architecture-as-a-Service）
* 各方诉求相互竞争
* 技术变化是常态
* 没人愿意待在老旧平台上
  * 但 Java 是 AWS、Google、Twitter、Netflix 等公司的基础技术
* 如何评估一项技术
* 追逐新东西
* 计算机科学：终身学习
* 学习永远不会结束，要学一辈子。
* 开发者都有很强的个人观点
* 新技术和老技术 https://youtu.be/d5bNZX8tpiI?t=681
* 新技术：不完善、bug 还没被发现、没经过验证
* 老技术：打磨过、稳定、经过检验
* 可预测的炒作周期
* 我们怎么知道哪些地方不该用某项技术？只能靠反复试错。
* 让我们用几周前才拿到的工具，去做一个从来没人做过的东西，然后还惊讶于我们说不清要做多久
* 开发者很容易厌倦
* 学习能让人保持新鲜感
* 总要在某个时间点做出承诺，不能一直实验下去
* 用最前沿（bleeding edge）的技术……意味着你会流血
* 开拓者……就是背上中箭的那些人
* 希望不是策略
* 在技术选型上要深思熟虑、有意为之
* 难点在于如何跟上节奏（*“技术旋转木马”*）
* 把学习变成日常习惯
  * “早晨咖啡时间”：浏览一下科技新闻
* 注意力是你最宝贵的资源
  * 注意力是一种资源，而且它无法扩展。
  * 别浪费注意力，必须有所取舍。
* 如果一件事足够重要，你自然会听说。
* 我们怎么知道该把时间投到哪里？
  * 意识到自己的偏见
  * 滑向冰球曾经在的位置（而不是它将要去的位置）
* ThoughtWorks 技术雷达
  * 20% 项目是个不错的做法，只是在某些圈子里已经不那么流行了
* 创新星期五
* 架构简报：一个人负责调研，然后向团队汇报，时间短，大约 45 分钟
  * 如果简报的结论靠谱 -> 再做工作坊 / 投入更多
* 绿地项目（greenfield）永远都能跑通。必须放到目标环境里用，才能了解真实的约束
* 从低风险的能力入手，不要碰公司核心业务
* 安全：既想保持安全，又需要跑得快。拖得越久，越给黑客可乘之机
* 需要有策略。衡量和执行才是难点
* 优缺点：永远都有取舍
* “看情况”的意思是 -> 再多跟我说说。它不是拦路虎。
* 正视缺点。从这个问题里能学到的东西最多
* “只有当你明白一个工具什么时候不该用，你才算真正掌握了它” —— *Kelsey*
* 评估时用什么样的量表合适？例如 1-5 分
  * 哈维球（Harvey balls）：用图形来淡化*“具体分数”*带来的过度关注
    <img src="https://www.evernote.com/l/AAHMoUYQ7Y1Jyq7b1-9Czp1FbEVI4zr0-NQB/image.png" alt="" width="50%" />
  * 没人会告诉你该用哪些评估标准，得你自己定，而且必须在信息不完整的情况下做决定
* 架构师精力被摊得很薄，需要借助原则、北极星目标等来扩大影响力
* 敏捷对架构的反弹。
* 选择能够演进的技术：演进式架构
  * 在设计架构时就预期它会变化。正如 Werner 所说：*“一切都会失败，而且无时无刻”*
  * *“演进式架构支持跨多个维度的、有引导的增量式变更”*
* `[arch]`适应度函数（fitness functions）
  * `0: make arch change, 1: eval result, 2: closer to goal? yes -> keep, no -> trash, 3: -> goto 0` *（就像统计 / 机器学习里基本的回归迭代）*
  * 一组用来验证架构的测试，我们会去执行它们。*（相当于架构的单元测试）*
  * 提醒团队里的每个人，对你的架构来说什么才是重要的
  * 为关于取舍的讨论提供依据
  * 需要对团队可见
  * 需要定期评审
* 能衡量的东西，不一定就是重要的
* 避免“简历驱动设计”
