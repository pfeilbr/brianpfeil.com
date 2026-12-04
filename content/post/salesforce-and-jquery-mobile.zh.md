+++
author = "Brian Pfeil"
categories = ["salesforce", "jquery", "mobile"]
date = 2011-09-11T00:58:00Z
description = "用 Apex Web Service 提供数据、jQuery Mobile 和 jQuery Templates 构建界面，做一个简单的移动 CRM 应用。"
draft = false
slug = "salesforce-and-jquery-mobile"
tags = ["salesforce", "jquery", "mobile"]
title = "Salesforce 与 jQuery Mobile"
summary = "用 jQuery Mobile 在 Salesforce 数据之上打造自定义移动界面"

+++



我想通过一个项目来学习 [salesforce]，但不想做那种 hello world 级别的小例子。我之前刚好玩过一下 [jQuery Mobile]，不过没拿它做过什么像样的东西。于是我决定做一个基础的移动 CRM 应用。下面是成品的样子。

![联系人列表截图](https://img.skitch.com/20110910-enbnxextqtsfyc431skq2m9ws6.png)
![查看联系人截图](https://img.skitch.com/20110910-di6tn8haxrr7abtks1927cj11r.png)
![编辑联系人截图](https://img.skitch.com/20110910-mq92tg5csrc43equ7rskyyjrp1.png)

[Salesforce] 向所有人免费提供一套功能完整的环境。[注册][sign-up]这个 [Developer Edition] 几乎不花时间，而且所有功能都能用。如果你刚开始接触 [salesforce]，我*强烈推荐* [developer.force.com] 上的在线教程、workbook 和文档。

## 访问应用数据 {#accessing-the-app-data}

我们的应用里有 Contact 和 Account 两类数据，用 Apex Web Service 方法来提供。获取所有 Contact 可以这样写：

```java
webService static List<Contact> getContacts() {
	ApexPages.StandardSetController setCon = new ApexPages.StandardSetController(
		Database.getQueryLocator(
        	[select id, name, lastname, firstname, title, department, phone, email from Contact]));
    return (List<Contact>)setCon.getRecords();
}
```

接下来要在客户端代码里调用这个 Web Service 方法。我们用 force.com 的 AJAX Apex JavaScript 库来访问数据。把下面这两个脚本引用加到页面的 `<head>` 部分。

```html
<script src="/soap/ajax/15.0/connection.js"></script>
<script src="/soap/ajax/15.0/apex.js"></script>
```

在 JavaScript 里调用 Web Service 方法只需要下面这一行：

```js
var contacts = sforce.apex.execute("MyWebService", "getContacts", {});
```

## 构建界面 {#building-the-ui}

我们这个移动应用的界面 100% 用 [jQuery Mobile] 实现，并可以用 [force.com] [Sites] 来提供纯 Web 内容。[Sites] 默认会提供可配置的页头、页脚、导航等，还能套用主题。但我们的应用不需要这些，因为界面上的一切都由我们自己控制。要关掉默认的样式表、页头和导航元素，`apex:page` 元素需要设置相应的属性，大致如下：

```html
<apex:page showHeader="false" sidebar="false" standardStylesheets="false" contentType="text/html">
```

然后加入 jQuery Mobile 的引用。

```html
<link rel="stylesheet" href="http://code.jquery.com/mobile/1.0b2/jquery.mobile-1.0b2.min.css" />
<script src="http://code.jquery.com/jquery-1.6.2.min.js"></script>
<script src="http://code.jquery.com/mobile/1.0b2/jquery.mobile-1.0b2.min.js"></script>
```

jQuery Mobile 的妙处在于，你只要给 HTML 加上正确的属性，就能得到一个移动端界面，一行 JavaScript 都不用写。通常的做法是由服务器直接输出经过 jQuery _Mobile 化_ 的 HTML。但我们希望应用在设备离线时也能运行，所以要在客户端运行时用 JavaScript 生成 HTML，去掉对服务器的依赖。

为了尽量少在 JavaScript 里嵌 HTML，我们用 [jQuery Templates]。[jQuery Templates] 让我们像平常一样编写界面的 HTML，只在需要替换的地方留出占位符。下面是一个用来生成列表页的模板示例。

```html
<script id="object-list-page-template" type="text/x-jquery-tmpl">

<div data-role="page" id="${type}-list-page" data-url='${type}-list-page'>
	<div data-role="header">
		<h1>${pageTitle}</h1>
		<a id='${type}-add-link' data-obj-type='${type}' class='ui-btn-right object-add-link' data-icon="add">Add</a>
	</div>

	<div data-role="content">
		<ul data-role="listview" id="${type}-list" data-filter="true">
		</ul>
	</div>

	<div data-role="footer" data-id='footer-nav-bar' data-position="fixed">
		<div data-role="navbar">
			<ul>
				<li><a href="#contact-list-page" data-transition="fade" class="${(type == 'contact') ? 'ui-btn-active' : ''} ui-state-persist">Contacts</a></li>
				<li><a href="#account-list-page" data-transition="fade" class="${(type == 'account') ? 'ui-btn-active' : ''} ui-state-persist">Accounts</a></li>
			</ul>
		</div>
	</div>
</div>

</script>
```

用 `${}` 包起来的部分会被替换成对应的值。使用模板的方法是调用 `$.tmpl`：

```js
var $page = $('#object-list-page-template').tmpl(data);
```

jQuery Templates 非常强大，对代码的可维护性帮助很大。想了解更多可以看看它的[文档](http://api.jquery.com/jQuery.template/)。

## 总结 {#conclusion}

本文概述了这个方案的核心部分以及用到的技术。如果你想深入研究，完整源码在 **[github](https://github.com/pfeilbr/salesforce-jquery-mobile)** 上，可以运行的应用在**[这里](http://j.mp/msales-dev)**（必须用基于 [WebKit] 的浏览器访问）。

[force.com]: http://force.com
[salesforce]: http://salesforce.com
[developer.force.com]: http://developer.force.com
[Developer Edition]: http://wiki.developerforce.com/index.php/Developer_Edition
[sign-up]: http://www.developerforce.com/events/regular/registration.php
[Sites]: http://developer.force.com/sites
[jQuery Mobile]: http://jquerymobile.com/
[jQuery Templates]: http://api.jquery.com/jQuery.template/
[WebKit]: http://www.webkit.org/