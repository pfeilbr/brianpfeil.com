+++
author = "Brian Pfeil"
categories = ["productivity", "dropbox", "appengine"]
date = 2011-11-20T11:48:00Z
description = "发一封邮件就能把待办事项追加到 Dropbox 里的 TODO 文本文件：用 Google App Engine 收信，再调用 Dropbox API。"
draft = false
slug = "emailing-todos-to-dropbox"
tags = ["productivity", "dropbox", "appengine"]
title = "用邮件把待办事项发到 Dropbox"
summary = "通过邮件把待办事项存进 Dropbox，随时随地都能访问"

+++



工作加上家里的事，我要做的事情总是多到脑子记不过来。和大多数人一样，我也用待办清单，这样就不用担心忘事。我的待办清单就是一个简单的、带项目符号的文本文件（[Markdown] 格式），放在 [Dropbox] 里，在哪儿都能打开。

<pre>
# TODOS

* get gas
* get leaf bags
* send thank you cards

# Completed

* get propane
* get burgers and hot dogs
</pre>

这套方法用起来还不错，但有时候我想到一件要做的事，却因为添加起来太费时间，最后没记进清单。通常的情况是我不在电脑前，只能用 iPhone 来加。市面上可选的待办应用和 Dropbox 文本编辑器应用一大堆（实在太多了），但没有一个能让我输入得足够快，也没有一个契合我这套*把待办清单文本文件放在 Dropbox 里*的用法。

最理想的情况是有这样一个应用：一打开就等着我输入下一条待办，我敲进去，它就按正确的格式把这条加到 Dropbox 里的待办清单文件中。我也想过干脆自己写一个这样的应用，但我知道肯定有更简单的办法。这时我想到了邮件。邮件简单到不能再简单，而且到处都能用。这样我就再也没有借口不把事情记进清单了。发邮件也又快又方便。

## 解决方案 {#solution}

我的方案是：往一个专门的“todo”邮箱地址发邮件，邮件主题就是待办事项本身；邮件被处理后，这一条就会被加到 Dropbox 里的待办清单文本文件中。

[Google App Engine] 可以让你在 Google 的基础设施上免费运行 Web 应用，而且它提供了接收和处理邮件的方式。Dropbox 提供了 [Dropbox Python SDK] 来访问你的文件，正好 Python 也是 App Engine 开发的主要语言，两者配合得很好。

可以先看一下 [Google App Engine Receiving Email Documentation]，大意是：发往 `NAME@APP.appspotmail.com` 的邮件，会变成一个发往 `/_ah/mail/NAME@APP.appspotmail.com` 的 `HTTP POST` 请求，POST 的请求体就是邮件内容。Google 还提供了一个很好用的 `InboundMailHandler` 类，处理收到的邮件轻而易举。

首先要为收到的邮件映射一个处理函数。我的 App Engine 应用用的是 [Django] 这个 Python Web 框架，它提供了一些便利的机制。要把 URL 映射到处理函数，在 `urls.py` 文件里加上下面的内容：

```language-python
urlpatterns = patterns('',
    (r'^_ah/mail/todo@myapp.appspotmail.com`, 'emailengine.views.todo_email_handler'),
```

我们把这个 URL 映射到了 `todo_email_handler` 方法：


```language-python
def todo_email_handler(request):
    if request.POST:
        message = mail.InboundEmailMessage(request.raw_post_data)
        logging.info("Received a message from: " + message.sender)
        if is_whitelisted_email_address(message.sender):
            mgr = DropboxManager()
            mgr.add_todo(message.subject)
            logging.info("Received a message from: " + message.sender + ", Todo:" + message.subject)
    return HttpResponse('ok')
```

为了防止任何人都能往我的清单里加待办，我加了一个 `is_whitelisted_email_address` 方法，只处理我自己发来的邮件。

```language-python
def is_whitelisted_email_address(email):
    result = False
    for whitelist_email in EMAIL_ADDRESS_WHITELIST:
        if email.lower().find(whitelist_email) != -1:
            result = True

    return result
```

把待办事项加到 Dropbox 里 TODO.txt 文件的工作，就是下面这两行：

```language-python
mgr = DropboxManager()
mgr.add_todo(message.subject)
```

我写了一个 `DropboxManager` 类，对 Dropbox API 做了一层简单的封装。这样代码更整洁，所有 Dropbox 相关的东西，比如 app key、secret 和 token，都集中在一个地方。

## 总结 {#conclusion}

我相信现有的众多待办应用里，总有一款能满足大多数人的需要。我这个方案前期需要花一点功夫，但已经证明能帮我节省不少时间。

[Dropbox]: http://dropbox.com
[Dropbox Python SDK]: https://www.dropbox.com/developers/start/setup#python
[Google App Engine]: http://code.google.com/appengine
[Google App Engine Receiving Email Documentation]: http://code.google.com/appengine/docs/python/mail/receivingmail.html
[Markdown]: http://daringfireball.net/projects/markdown/
[Django]: https://www.djangoproject.com/