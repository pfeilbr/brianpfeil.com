+++
author = "Brian Pfeil"
categories = ["JavaScript", "ios", "react", "react native"]
date = 2015-03-27T16:36:59Z
description = "React Native 开源第二天的上手体验：教程、单文件写法、Native Modules 和 fetch。"
draft = false
slug = "react-native-initial-thoughts"
tags = ["javascript", "ios", "react", "react native"]
title = "React Native 初体验"
summary = "用 React 来开发 iOS 和 Android 应用"

+++


![React 标志](images/react.png)

[React Native](http://facebook.github.io/react-native/) 昨天正式开源了。自从 [React.js Conf 2015 的那段视频](https://www.youtube.com/watch?v=7rDsRXj9-cU)放出来之后，大家的期待就一直在升温。视频里演示了用 Web 开发式的工作流（你最顺手的编辑器加上 livereload）来写一个**真正的** App。我之前用 [React.js](http://facebook.github.io/react/) 做过一些应用，很喜欢它的简洁和开发流程。原生 App 开发也能有同样的体验，确实让人兴奋。我花了几个小时上手试了试，目前看来它确实对得起这波热度。

我从[官方教程](http://facebook.github.io/react-native/docs/tutorial.html#content)开始，做的是一个电影 App，数据来自 [Rotten Tomatoes（烂番茄）](http://www.rottentomatoes.com/)。主界面就是一个再普通不过的 [List View](http://facebook.github.io/react-native/docs/listview.html#content)，每个单元格里有一张海报，加上电影名和年份。

教程演示了如何通过网络获取数据、渲染列表视图时要注意的一些问题，以及 React 的核心理念：借助 `ListView.DataSource.rowHasChanged`，只重新渲染发生变化的部分。

示例里零星用到了一些 [ES6](https://github.com/lukehoban/es6features) 语法，其中有些我还得去查一下。用这种方式让大家慢慢接触 ES6 挺好的。不过如果你本来就是在学一个新东西，这可能会有点分散注意力：在学新框架的同时还要学语言层面的新特性，有些人可能会因此打退堂鼓。

## 没错，所有代码都在一个文件里 {#yep-its-all-in-that-single-file}

教程的节奏把握得不错：先从一个最小的视图开始，再一层层加入不同的概念，最后做出来的东西比 `hello world` 丰富，但又还算不上一个**真正的** App。让我印象最深、也让教程好跟得多的一点是：所有代码都在一个文件里。UI、样式、逻辑和数据全在一起。从学习和用户上手的角度看，这一点意义重大。对于更大的应用，这样很快就会变得难以维护，到时候拆成多个 `.js` 文件、再用 `require` 引进来，就能管理得过来。

我见过太多 JavaScript 框架，一上来就花大量篇幅介绍[文件和目录结构](https://scotch.io/tutorials/angularjs-best-practices-directory-structure)。如今 JavaScript 框架有多少种，目录结构的组织方式就有多少种。我同意目录结构对可维护性和协作很重要，但刚开始的时候，我觉得应该保持简单，等真有需要了再重构。有选择是好事，但我希望 Facebook 能明确写出他们推荐的目录结构，大家直接照着用就好。

## Native Modules：呼唤社区贡献 {#native-modules-call-for-community-contributions}

如果 React Native 没有提供你需要的 UI 组件或能力，可以通过 [Native Modules](http://facebook.github.io/react-native/docs/nativemodulesios.html#content) 来扩展。桥接从来都不优雅，因为总感觉要切换上下文，还得时刻意识到这是一个 `bridge component`。他们已经尽力把这种感觉降到最低，而且秉承 React 的一贯风格，做得很轻量，只需要最少量的钩子就能完成工作。

你只需要实现 [RCTBridgeModule](http://facebook.github.io/react-native/docs/nativemodulesios.html#ios-calendar-module-example) [协议（protocol）](https://developer.apple.com/library/ios/documentation/Cocoa/Conceptual/ProgrammingWithObjectiveC/WorkingwithProtocols/WorkingwithProtocols.html)，就能把原生代码暴露出来。

这是官方的[示例](http://facebook.github.io/react-native/docs/nativemodulesios.html#content)

```
// CalendarManager.h
#import "RCTBridgeModule.h"

@interface CalendarManager : NSObject <RCTBridgeModule>
@end

// CalendarManager.m
@implementation CalendarManager

- (void)addEventWithName:(NSString *)name location:(NSString *)location
{
  RCT_EXPORT();
  RCTLogInfo(@"Pretending to create an event %@ at %@", name, location);
}

@end

var CalendarManager = require('NativeModules').CalendarManager;
CalendarManager.addEventWithName('Birthday Party', '4 Privet Drive, Surrey');
```

可以看到，不管是 Objective-C 这边还是 JS 这边，侵入性都很小。

Native Modules 是整个项目里社区参与的部分，如果做得好，会让 React Native 走得更远。`npm install awesomesauce` 带来的生产力和开发体验，正是 JavaScript / Node 流行的核心原因之一。

到底是用 [npm](https://www.npmjs.com/)，还是用 [CocoaPods](http://cocoapods.org/) 这样的原生包管理器来打包和分发 Native Modules，这个问题需要尽早拍板。要保持跨平台、支持 Android 的话，npm 显然是首选。React Native 团队有必要从一开始就做出决定并定下规范。React Native 没覆盖到的地方，社区自然会去补上。社区发布模块越容易，生态就会越健康。

## [Fetch](https://fetch.spec.whatwg.org/) {#fetch}

网络能力，更具体地说是获取 HTTP 资源的能力，是如今绝大多数应用的核心能力。跟着教程走的时候，我看到了 [fetch](http://facebook.github.io/react-native/docs/network.html#content) 的用法，之前从没见过。我以为是 Facebook 自己定义、注入进来、桥接到 iOS 网络层的东西。它确实做了这些，但除此之外，它是基于 [fetch 网络 API](https://fetch.spec.whatwg.org/) 的，而这个 API 正在走标准化流程。希望像 React Native 这样有影响力的项目能帮它推广开来。


## 展望 {#onward}

在目标平台上用原生方式开发，永远会是更主流的选择。React Native 并不打算、也没必要去取代原生开发。光是吸引 Web 开发者这一个群体，受众就已经非常大了。更重要的是，React 社区里有一大批超级明星开发者，他们会积极地为自己喜欢的东西摇旗呐喊。如果它能做到 [Xamarin](http://xamarin.com/) 那样的成功和社区规模，那就相当了不起了。

现在还很早。如果你没有太多空闲时间，或者不想站在最前沿，我建议先等一等，再用它开发生产环境的 App。和任何新东西一样，从长远目标来看，肯定会有一堆 bug 要解决、会有不兼容的变更、API 调整，还需要补上更多开发和调试工具等等。

就算我暂时不深入使用，至少也会通过 RSS 和 Twitter 持续关注它的进展。为 React Native 团队这次出色的发布点赞，祝他们一切顺利。
