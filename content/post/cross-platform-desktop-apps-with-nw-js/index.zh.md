+++
author = "Brian Pfeil"
categories = ["JavaScript", "nodejs", "desktop", "nw.js"]
date = 2015-02-15T11:22:57Z
description = "用 NW.js 把 HTML、JS、CSS 加 Node.js 做成桌面应用：从安装、开发、运行到在 OS X 上打包。"
draft = false
#image = "images/nw.png"
slug = "cross-platform-desktop-apps-with-nw-js"
tags = ["javascript", "nodejs", "desktop", "nw.js"]
title = "用 NW.js 开发跨平台桌面应用"
summary = "借助 Node.js 的强大与易用，开发跨平台桌面应用"

+++


![](images/nw.png)

> 本文基于 [pfeilbr/nwjs-playground](https://github.com/pfeilbr/nwjs-playground) 项目。

# [NW.js](http://nwjs.io) 练手项目 {#nwjs-playground}


一个用来学习和试验 [NW.js](http://nwjs.io) 的项目。

NW.js 可以用来开发跨平台的桌面应用。UI 用标准的 HTML、JS 和 CSS 技术来写，而对底层桌面操作系统能力的访问，则是通过开放 [node.js](http://nodejs.org/) 给你来实现的。Node.js 的核心模块，以及任何第三方 [NPM](https://www.npmjs.com/) 模块，你都可以用。

## 安装 NW.js {#installing-nwjs}

从 <http://nwjs.io> 下载对应平台的 nwjs 应用并解压

> 在 OSX 上你会得到 `/Applications/nwjs.app`

## 开发你的应用 {#developing-your-app}

创建 `index.html` 和 `package.json` 两个文件

> 详见 [nw.js quick-start](https://github.com/nwjs/nw.js#quick-start)

这个应用是一个最小示例，额外加了一个放 JavaScript 的 `app.js` 文件，作用是把 `document.body` 设成 `'Hello There'`。

## 运行 {#running}

在 `~/.bash_profile` 里加一个别名，方便在终端里使用
```bash
# alias to nw
alias nw="/Applications/nwjs.app/Contents/MacOS/nwjs"
```

运行

```bash
$ cd ~/projects/nwjs-playground
$ nw .
```

## 在 OSX 上打包成应用 {#packaging-as-app-on-osx}

1. 创建 `.nw` 文件

	```
	$ cd ~/projects/nwjs-playground
	$ zip -r ../${PWD##*/}.nw *
	```

	>`.nw` 文件会生成在项目目录旁边

2. 复制一份 `nwjs.app`

	```
	$ cp -r /Applications/nwjs.app /Applications/myapp.app
	```

3. 把 `.nw` 文件拷进 myapp.app 应用包里

	```
	$ cp ../nwjs-playground.nw /Applications/myapp.app/Contents/Resources/app.nw
	```
