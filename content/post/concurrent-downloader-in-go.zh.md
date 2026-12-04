+++
author = "Brian Pfeil"
categories = ["golang", "concurrency"]
date = 2015-03-26T01:36:21Z
description = "用 goroutine 和 channel 写一个并发下载器，体会 Go 对并发的一等支持。"
draft = false
slug = "concurrent-downloader-in-go"
tags = ["golang", "concurrency"]
title = "用 Go 写一个并发下载器"
summary = "Go 一等并发支持的示例"

+++


[Go](https://golang.org/) 在[顶尖程序员](https://medium.com/code-adventures/farewell-node-js-4ba9e7f3e52b)圈子里越来越火，原因是它简单、速度快，以及最被津津乐道的一点：它让并发方案变得容易实现。

Go 是一门很小的语言。如果你用过几门语言，几天就能学会，而且能把整门语言装进脑子里、记得住。用其他大多数语言时，我习惯一边写代码一边查文档、翻 stackoverflow 上的例子。用 Go 的时候，我发现自己很少这样做了。

它受 C 以及其他花括号语言家族的影响。它编译出来的是不依赖任何东西的独立二进制文件。这一点对做跨平台工具有多好，我怎么强调都不为过。代码写一次，就能在三大主流系统（[osx](https://www.google.com/search?q=osx)、[linux](https://www.google.com/search?q=linux)、[windows](https://www.google.com/search?q=windows)）中的任何一个上交叉编译出另外几个平台的程序。不需要为了构建 Windows 版本专门开一个 Windows 虚拟机。

它最显眼、可能也是被讨论最多的特性，就是它的并发模型。它提供了 [channel](https://gobyexample.com/channels) 这个基础构件，再配合相应的[语法](https://gobyexample.com/channels)，处理并发问题比大多数语言提供的传统线程要直观得多。

为了真正吃透 Go 的并发，我想找一个天然适合用并发解决的真实问题。[ATP](http://atp.fm/episodes/98) 播客里 [Marco Arment](http://marco.org) 的一期节目给了我一个真实场景的灵感。高效地下载网页内容并建立索引，是很多 Web 服务都要处理的问题。给网页内容建索引计算开销很大，最好只在必要的时候才做。如果网页内容没变，就不应该浪费计算资源去重新索引。一种检测办法是对网页内容（HTML 页面）计算 MD5 哈希，只有内容变了才去索引。

第一步是通过 URL 获取 Web 资源的内容。内置的 `net/http` 包一行代码就能搞定

	resp, err := http.Get(url)

然后拿到响应体

	body, err := ioutil.ReadAll(resp.Body)

再计算它的 MD5 哈希

	hash := md5.Sum(body)


接下来是有意思的部分：并行化。我们先建一个简单的结构体，用来存放执行任务所需的信息。这里只需要一个 URL

	type URLJob struct {
		url string
	}


还需要一个结构体来存放结果

	type URLResult struct {
		URL  string
		Body string
		MD5  string
	}

有了这些，就可以把注意力放在真正干活的 `worker` 函数上了。

	func worker(id int, jobs <-chan URLJob, results chan<- URLResult) {
		for j := range jobs {
			fmt.Println("worker", id, "processing job", j.url)
			results <- fetch(j.url)
		}
	}

先看参数。`jobs <-chan URLJob` 是一组 channel，可以往里发送 `URLJob` 实例；`results chan<- URLResult` 也是一组 channel，我们可以把结果发送进去。

然后通过 goroutine 来调用它

	go worker(w, jobs, results)

神奇的地方就在这里。`go func` 会创建一个 goroutine，由 Go 运行时并发执行。

在我们的例子里，瓶颈在于等待网络返回 URL 的内容。这种情况下，所有这些 HTTP GET 请求基本上会同时发出去，响应陆续返回时，我们的 `results` channel 就会被更新。你可以一次请求成千上万个 URL，只要响应内容不是特别大，在一台配置合理的机器上，CPU 和内存几乎不会有明显变化。

如今所有硬件都内置了并行能力，这也是计算硬件行业维持摩尔定律的方式。像 Go 这样的现代语言需要把这些进步暴露给开发者，同时又不能带来使用线程时常见的心智负担。终极目标是：像写同步代码一样写程序，然后自动并行化，用上所有核心等等。这个目标看起来还很遥远，很可能永远也实现不了。在此之前，Go 在这个方向上已经做得相当不错，推动着我们向前走。

并发下载器的示例代码在 GitHub 上：[pfeilbr/concurrent-downloader](https://github.com/pfeilbr/concurrent-downloader)。