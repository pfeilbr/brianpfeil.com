+++
author = "Brian Pfeil"
categories = ["mac", "network"]
date = 2011-08-05T00:58:00Z
description = "用 OS X 自带的 scselect 加一段小脚本，按 IP 地址自动在公司和家的网络位置之间切换。"
draft = false
slug = "automatic-network-location"
tags = ["mac", "network"]
title = "自动切换网络位置"
summary = "不管人在哪儿，网络设置都自动搞定"

+++



我每天带着一台 MacBook Pro 在公司和家之间来回跑。
在公司时我在防火墙后面，访问公网站点必须走 Web 代理。我设置了两个网络位置（Location）：**home** 和 **work**。
到公司后我手动把位置切成 work，回到家再手动切回 home。

总要记着做这件事，实在烦人，于是我四处找了找，发现了 [scselect][]。
`scselect` 是 **OS X** 自带的命令行工具，可以按名字设置网络位置。

```sh
scselect "home"
```

接下来只需要判断我是在公司还是在家，再用对应的位置运行 [scselect][] 就行。
公司分配的 IP 地址有固定前缀，可以据此判断我在公司，其他情况一律默认是在家。

```sh
# exit code is 0 if on work network and 1 otherwise
ifconfig | grep -i "inet 59.33" > /dev/null
```

为了避免重复设置成同一个位置，需要先知道当前是哪个位置。
不带参数运行 `scselect` 会列出所有位置，当前生效的那个用星号（*）标出。下面是我的列表。

```sh
> scselect
Defined sets include: (* == current set)
   575844ED-8466-479C-9567-3F0B7D767EE9	(home)
   3DF4B8B9-2E92-4F61-B684-74E0D0D38DEE	(Automatic)
 * 6064213B-532D-43C9-8941-DC72B6487955	(work)
```

输出有点乱，我们得从里面解析出当前生效的位置。

```ruby
#!/usr/bin/env ruby

# example output: * 6064213B-532D-43C9-8941-DC72B6487955	(work)
output = `scselect 2>&amp;1 | grep ' \\* '`

# parse out the location.
location = output.scan(/\(.*\)/).first.gsub(/[\(\)]/, "")

# location = work
```

然后把当前位置和根据 IP 地址判断出的位置做比较。如果不一样，就用新位置调用 `scselect`。

完整脚本见[这里](https://gist.github.com/1195922)。

[scselect]: http://developer.apple.com/library/mac/#documentation/Darwin/Reference/ManPages/man8/scselect.8.html
