+++
author = "Brian Pfeil"
categories = ["windows", "win8", "metro"]
date = 2011-09-21T23:12:00Z
description = "看完 BUILD 大会后对 Windows 8 Metro 界面的第一印象：沉浸式设计的亮点，以及可发现性、鼠标操作和磁贴风格的隐患。"
draft = false
slug = "metro-ui-initial-thoughts"
tags = ["windows", "win8", "metro"]
title = "Metro UI 初体验"
summary = "Windows 界面的一次惊艳大改版"

+++



过去一周，我一直在消化关于 Windows 8 和 Metro 的各种新信息。我看了 [BUILD Conference](http://www.buildwindows.com/) 的 [Channel 9 视频](http://channel9.msdn.com/Events/BUILD/BUILD2011?t=metro%2Bstyle%2Bapp)，读了 [Windows Dev Center](http://msdn.microsoft.com/en-us/windows/apps/) 上的文章和文档，还有 [Building Windows 8 博客](http://blogs.msdn.com/b/b8/)。如果想从设计角度弄明白 Metro 到底是怎么回事，最值得花时间看的是 [8 traits of great Metro style apps](http://channel9.msdn.com/Events/BUILD/BUILD2011/BPS-1004)。

Metro 风格界面是一种全新的、原创的 UI 思路。微软在设计上下了很大功夫，BUILD 的几场分享里也介绍了背后的研究：他们观察了用户如何握持和使用平板设备，拇指能够到屏幕的哪些区域，等等。

把所有可用的屏幕空间都留给内容、不要任何界面装饰（chrome），这个理念完全说得通。但它并不适合所有应用，尤其是功能丰富的那些。比如，微软展示了 Photoshop 以及它那一堆工具面板和菜单，很明显你不会去做一个 Metro 风格的 Photoshop。Metro 适合偏“消费类”的应用，比如休闲游戏、效率工具和富媒体应用，也就是你在 iPad 或 Android 平板上看到的那类东西。这也是微软必须继续支持“经典” Windows 应用、没法彻底转向 Metro 风格 UI 的原因之一。

沉浸式内容加零界面装饰的做法，有一个潜在问题：用户很难发现可以对内容执行哪些操作。Metro 很依赖从屏幕边缘发起的手势。比如要调出超级按钮栏（charm bar），你得把手指放在屏幕右侧之外、没有内容也不识别触摸的地方，然后往屏幕中间滑。再比如底部的应用栏，你得往上滑才能把它叫出来。用户会知道要这么做吗？设备第一次开机时，会不会弹出一个怼到你脸上的教程来教这些？已经有很多研究证明，看不见的东西用户就发现不了。对触摸来说，你只能默认用户会两种手势：点击和滑动滚动，其他的都属于高级用户的范畴。

还有一个问题是在 Metro 里用鼠标。微软声称 Metro 除了适合触摸，也天然适合鼠标。我一直在 VMware 里跑 Developer Preview，用鼠标操作 Metro 非常繁琐。鼠标和屏幕上发生的事情之间隔着一层间接操作，那些用触摸很顺手的操作，换成鼠标就变得很费劲。实在太痛苦了，我最后干脆用 [Windows 8 键盘快捷键](http://www.groovypost.com/groovytip/windows-8-metro-keyboard-shortcuts/)来调出标准的工具栏和菜单。如果一个应用的交互只有点击和/或键盘输入，没有应用栏，那鼠标也许还行，但这样的应用恐怕屈指可数。

在 BUILD 的所有演示里，主屏幕的磁贴界面都很好看：排版讲究、图片丰富、配色柔和。微软自己掌控所有应用的时候，这当然很棒，演示效果也好。可一旦有一整个社区的应用开发者来做 Metro 应用，而他们对设计和风格各有主张，会怎么样？有的应用不用柔和的颜色做磁贴背景，有的放一张用户用手机拍的、曝光过度的烂照片，有的用一个难看的图标，等等。没有什么能阻止人们这么做。微软也意识到了这一点，在 BUILD 的分享里反复强调要使用 Visual Studio 11 提供的模板。这是任何平台都有的问题，iOS 和 Android 上也一样，但它对 Metro 来说更严重，因为这对沉浸式体验至关重要。你拥有的只有内容，没有带统一外观的标准标题栏和工具栏来让你的应用显得协调。内容就是一切，内容一差，就会格外扎眼。

现在还早。微软一向会提前预览、早早把东西交到用户手里，所以我相信还会有一些调整。这对微软来说是一次很大的转变，最近一次同等规模的动作，还是他们凭 XBox 进军游戏主机领域。让时间来证明吧。


