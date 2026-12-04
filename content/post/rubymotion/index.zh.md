+++
author = "Brian Pfeil"
categories = ["Ruby"]
date = 2012-05-11T01:34:00Z
description = "RubyMotion 初体验：用 Ruby 和 rake 开发原生 iOS 应用的感受、优缺点，以及我对它前景的看法。"
draft = false
slug = "rubymotion"
tags = ["ruby"]
title = "RubyMotion"
summary = "用你的 Ruby 技能开发原生 iOS 应用"

+++



![RubyMotion](images/ruby-motion.png)

[RubyMotion](http://www.rubymotion.com/) 是一套让你用 [Ruby](http://www.ruby-lang.org/) 开发 iOS 应用的工具链。我是 Ruby 的忠实粉丝，从 2001 年起就断断续续地在用。很多时候它都帮我省下了大量时间，让我能快速写个脚本把问题解决掉。听说 Ruby 要登陆 iOS，我非得试试不可。

这套工具链以及各个组件的用法，跟 [rails](http://rubyonrails.org/) 的开发流程如出一辙。打开你最喜欢的文本编辑器和一个终端，就可以开工了。比如创建一个新项目：

``` sh
motion create project
```

和工具链打交道全靠 [rake](http://rake.rubyforge.org/)。改完文件，输入 `rake device`，应用就会编译并在 iOS 模拟器里启动。整个开发流程既顺手又熟悉。

用 Ruby 的一大好处是代码简洁。和 [Objective-C](http://en.wikipedia.org/wiki/Objective-C) 相比，同样一个应用，代码量会少很多。比如用 Ruby，你甚至可以把整个应用写在一个 .rb 文件里；而用 Objective-C，每个类都有 .h 和 .m 两个文件，你得花不少时间在它们之间来回切换。

Ruby 能让应用开发轻松一些，但 iOS 开发的大部分学习成本和真功夫，在于理解各种 iOS 框架。用了 RubyMotion，这一点也不会消失，你还是得花时间去学。学习的一部分是看 Apple 提供的示例代码，而这些全都是用 Objective-C 写的。掌握一个平台的原生语言永远是最好的选择，如果有人想入门 iOS 开发，我会建议先学 Objective-C。

RubyMotion 售价 200 美元，这可能会妨碍它流行起来。Ruby 社区习惯了开源和**免费**。要是他们能学学 Apple 对待 Xcode 的做法就好了：用免费的 Apple 开发者账号就能创建应用，只是只能在模拟器里运行；交了 99 美元加入开发者计划之后，才能把应用装到设备上、上架 App Store。RubyMotion 完全可以照做：在模拟器上运行的应用免费，想把应用上架 App Store 再付费购买。

它的作者是前 Apple 员工 [Laurent
Sansonetti](http://twitter.com/lrz)，他还主导过 [MacRuby](http://www.macruby.org/) 项目的开发，MacRuby 的目标类似，让开发者能用 Ruby 开发 OS X 应用。Apple 过去曾大力支持 MacRuby 项目，但随着 iOS 的崛起，这个项目似乎慢了下来。我猜 Sansonetti 在 Apple 时提过在 iOS 上用 Ruby，但没有得到内部支持。Apple 不喜欢别人在它自己的平台之上再搭平台，因为这样它就会失去控制权；如果用这种平台做出来的应用不符合 Apple 想要的用户体验，它也无能为力（还记得 Flash 吗）。

我不太看好它能流行起来，但绝对在为它加油。
