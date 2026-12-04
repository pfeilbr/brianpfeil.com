+++
author = "Brian Pfeil"
categories = ["golang", "atom"]
date = 2015-12-02T13:54:15Z
description = "记录我在 Atom 里搭 Go 开发环境的步骤：go-plus、build 插件的配置和常用快捷键。"
draft = false
slug = "atom-golang-support"
tags = ["golang", "atom"]
title = "在 Atom 中配置 Golang 开发环境"
summary = "Atom 和 Golang，天生一对"

+++


最近做 Web 开发时，我从 [Sublime Text](http://www.sublimetext.com/) 换到了 [Atom](https://atom.io)。两者的很多快捷键和功能都差不多，所以迁移得还算顺利。我很喜欢用 Atom，也希望写 [Go](https://golang.org/) 的时候能有同样的体验。这篇文章记录了我在 Atom 里的 Go 配置。

### 安装与配置步骤 {#install-and-configuration-steps}

1. 安装 [go-plus](https://github.com/joefitzgerald/go-plus)
2. 在 go-plus 的设置里填好 `GOPATH`

	![](http://static-content-01.s3-website-us-east-1.amazonaws.com//Settings_-__Users_pfeilbr_go_src_github_com_pfeilbr_go-gorilla-mux-playground_-_Atom_1C0E5214.png)

	> 理想情况下，Atom 应用进程的 `ENV` 里本来就该有 `GOPATH`，不需要再手动设置。

3. 安装 Atom 的 [build](https://atom.io/packages/build) 插件
4. 把 build 的 `Panel Visibility` 设置为 `Keep Visible`

	![](http://static-content-01.s3-website-us-east-1.amazonaws.com//Screenshot_12_1_15__5_12_PM_1C0E52F8.png)

4. 在项目根目录下添加 `.atom-build.json`

```json
{
  "cmd": "$GOROOT/bin/go run {FILE_ACTIVE}",
  "shell": true,
  "env": {
    "GOROOT": "/usr/local/go",
    "GOPATH": "/Users/pfeilbr/go"
  }
}
```

![](http://static-content-01.s3-website-us-east-1.amazonaws.com//Screenshot_12_1_15__5_05_PM_1C0E513F.png)


### 快捷键 {#keyboard-shortcuts}

* `cmd-alt-b` - 运行当前文件
* `cmd-alt-g` - 跳转到定义
* `ctrl-space` - 代码补全
