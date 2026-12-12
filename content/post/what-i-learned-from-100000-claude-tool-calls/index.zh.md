+++
title = "十万次 Claude 工具调用教会我的事"
slug = "what-i-learned-from-100000-claude-tool-calls"
author = "Brian Pfeil"
date = "2026-12-12"
lastmod = "2026-12-12"
draft = false
categories = []
tags = ["ai", "claude", "claude-code", "llm", "automation", "productivity"]
cover = "images/claude-code-102007-tool-calls-in-49-days-by-type.webp"
summary = "把七周的 Claude Code 会话记录数了一遍：3,218 个会话，102,007 次工具调用，以及我每一次不得不纠正它的地方。十三条我现在的做法，每条都有可以直接拿去用的提示词或规则。"
description = "七周的 Claude Code 会话记录统计：3,218 个会话、102,007 次工具调用，总结出十三条可直接照做的经验。"

+++

![图表：49 天内 102,007 次工具调用。54% 是执行 shell 命令，16% 是操作浏览器，9% 是读网页，7% 是读文件，3% 是操作我的 Mac，2% 是改文件，0.5% 是启动子代理。24 个项目，3,218 个会话，2026 年 10 月 25 日至 12 月 12 日。](images/claude-code-102007-tool-calls-in-49-days-by-type.webp)

[Claude Code](https://code.claude.com/docs/en/overview) 会把每个会话的完整记录存在本地磁盘上。今年大部分时间我都在用它，笔记本上的记录能往回查七周。所以我让 Claude 把它们全部读了一遍：数一数它都做了什么，把我打过的每一条消息找出来，再把我每一次纠正它的地方找出来。

这篇文章就是统计出来的结果。每一节都是我现在的一个做法，附上可以直接照抄的提示词或规则。引用的都是我当时真实打出来的英文提示词，错别字也原样保留，后面附中文大意。

## 数字 {#the-numbers}

* **49 天**，10 月 25 日到 12 月 12 日
* **3,218 个会话**，分布在 24 个项目里
* **102,007 次工具调用**

有三点很突出。

**它跑命令的次数远多于写代码。** 54% 的调用是 shell 命令，16% 是在浏览器里点击和输入，改文件只占 2%。我把它看成一个手里有终端和浏览器的操作员，而不是自动补全。

**大多数会话不是我本人发起的。** 3,218 个会话里，只有大约 300 个是我坐在键盘前。其余都是我自己的脚本和应用在没有界面的情况下调用 Claude。详见[第 13 节](#13-use-claude-as-a-part-in-your-own-programs)。

**我的提示词越来越短。** 我打的消息，中位数长度从 10 月的大约 100 个字符降到了 12 月的大约 40 个。不是我变懒了，而是规则都写下来了，不用再重复。这是整篇文章的核心。Nader Dabit [在 X 上说过同样的意思](https://x.com/dabit3/status/2129237325372608592)：最好的代理，是你最不需要跟它说话的那个。

## 1. 把“完成”的标准写进提示词 {#1-put-done-in-the-prompt}

我打得最多的词跟代码无关，而是 `commit`、`push`、`deploy`、`reinstall`。在其中一个项目里，将近四分之一的消息都带着它们。

一条真实的提示词，来自我上线 [apps.brianpfeil.com](https://apps.brianpfeil.com) 的那天：

> i want apps.brianpfeil.com to contain a directory of all my web apps [...] build commit push deploy verify live
>
> （大意：我要 apps.brianpfeil.com 列出我所有的 Web 应用……构建、提交、推送、部署，并在线上验证。）

少了最后那一串，Claude 写完代码就停了。接下来的三条消息我就只能问“做完了吗”“改名了没有”“我没看到啊”。

Claude Code 团队[也是这么说的](https://x.com/ClaudeDevs/status/2122457608963395586)：Claude 能自己验证结果的时候，代码写得更好。他们的文章 [How the Claude Code team thinks about verification](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/) 讲得更细。我自己关于验证这一步的笔记在 [Agentic Loop Engineering](/courses/agentic-loop-engineering/) 课程里（英文）。

**照做：** 每个请求的结尾都写上终点线：测试过、已提交、已推送、已部署、在真实环境里检查过，并把 URL 交回来。我的已经变成一条长期规则，所以不用再打了：

```markdown
- Always commit and push immediately after making changes.
- After pushing, poll the live site until the change appears.
  Verify the real thing, don't just assume.
- Return the URL or entry point when done and say clearly that you are done.
```

规则用英文还是中文写都可以，Claude 都看得懂。

## 2. 活让它干，只给我留一次点击 {#2-make-it-do-the-work--leave-me-one-click}

一开始，Claude 总是给我列待办清单：去旧电脑上把这个凭据拷过来；打开系统设置，授予这个权限。

> i dont have. grab from [my password manager]
>
> （大意：我没有。去我的密码管理器里拿。）

> how do i grant it. you open the settings an nav to it so i do as little as possible. Always remember this globally
>
> （大意：怎么授权？你来打开设置并跳到那一页，让我做得越少越好。全局记住这一点。）

这成了一条全局规则：先去密码管理器、其他仓库和旧配置里找，找不到再问我。真正需要我本人的步骤（Touch ID、macOS 隐私开关、OAuth 的“允许”按钮），就把确切的页面打开，把等待我的脚本跑起来，然后告诉我只剩下哪一个动作。

现在我在大多数会话里说的话是这样的：“Signed in, go”（登录了，继续）。“Scanned, go”（扫过码了，继续）。“Unlocked, go”（解锁了，继续）。

征求许可也是同样的道理。下面这条我是用大写打的：

> DO NOT WAIT ON ME TO DO THE IMPROVEMENTS!! if i don't like, i will rollback via git. just make it possible to rollback
>
> （大意：不要等我点头再做改进！！不满意我会用 git 回滚。你只要保证能回滚就行。）

不过它爱问是有原因的。正如 Thariq [所说](https://x.com/trq212/status/2126714525894533192)，我们给 AI 留的犯错余地比给人留的小得多。所以你得告诉它余地在哪里。

**照做：** 告诉它，凡是 git 能撤销的事都不用问。把问题留给撤销不了的事（见[第 8 节](#8-decide-what-it-can-never-do-on-its-own)）。

## 3. 每一次纠正都变成写下来的规则 {#3-every-correction-becomes-a-written-rule}

在聊天里纠正 Claude，效果只能维持到会话结束。所以我一纠正什么，就顺手加一句“remember that”（记住）：

> Whenever I say launch it, you should launch the local server and then open up the URL in the local Chrome browser, and you need to remember that globally next time.
>
> （大意：以后我说“launch it”，你就启动本地服务器，然后在本机 Chrome 里打开那个 URL。全局记住。）

规则存在 [`CLAUDE.md`](https://code.claude.com/docs/en/memory) 里：`~/.claude/` 下有一个全局文件，每个仓库各有一个。我有 38 个仓库带着它。如果你还没有，桌面版现在可以[替你起草第一版](https://x.com/ClaudeDevs/status/2128934718662172914)。新项目从它开始：

> git init dir. make private gh repo. add CLAUDE.md and README.md
>
> （大意：初始化 git，建一个私有 GitHub 仓库，加上 CLAUDE.md 和 README.md。）

格式很重要。每条规则都带着日期和我的原话：

```markdown
## Name deliverable files verbosely (Brian, 2026-10-26)

Every final file handed to Brian gets a long, self-describing name that
still makes sense after it is copied anywhere. Never `final.mp4`.
```

几个月后，我和它都不记得某条规则为什么存在。日期和原话能说清楚，也能让 Claude 知道这条规则管到哪里为止。

有两个小节在每个文件里都值得保留：

* **踩过的坑。** “这里的 CSS 不是 Tailwind，只有这个文件里定义过的类才存在。”一行字，下个月就省下同样的一个小时。
* **等我处理的事。** 所有还缺我提供密钥或登录的东西先留好占位，这样什么都不会卡住，也什么都不会忘。

**照做：** 纠正它的时候，在同一条消息里说“remember that”（或“remember that globally”）。让它把日期、你的原话和原因一起记下来。

## 4. 做过两次的事就写成脚本 {#4-anything-done-twice-becomes-a-script}

Token 用在判断上，重复的活交给代码。

> it should use a python script deterministic to generat digest [...] we want to limit token usage if possible
>
> （大意：应该用确定性的 Python 脚本来生成摘要……尽量少用 token。）

脚本让 Claude 写一次。之后它只需要运行脚本、读一个很小的结果，不用每次都从头手工推一遍。我对这些脚本的要求：

* 有 `--dry-run` 参数和一个 `make` 目标
* 跑两次也安全（第二次什么都不做）
* 结果看起来不对就拒绝写入。我的数据刷新脚本，只要一次运行里少了十分之一的条目就会停下。

这个网站上所有来自外部的内容（音乐、电影、GitHub、Instagram）都只通过 `make refresh` 更新。我的 [AWS radar](https://github.com/pfeilbr/aws-radar) 整条流水线里完全没有 LLM。它是 Claude 搭的，但不是 Claude 在跑。

Claude Code 自己也在往这个方向走。[Code Mode](https://code.claude.com/docs/en/code-mode) 让 Claude 写一个脚本把多次工具调用串起来，而不是一次一次地调（[发布帖](https://x.com/ClaudeDevs/status/2122801681939234950)）。

**照做：** 第二次提同样的要求时，改成要一个脚本。

## 5. 规则是请求，检查才是保证 {#5-rules-ask--checks-enforce}

`CLAUDE.md` 里的一行字是请求。一个会失败的测试才是保证。

这个网站有九种语言。任何一种语言里少了一个导航链接或首页卡片，构建就会失败。账号数字或者任何长得像密钥的东西出现在生成的页面里，构建也会失败。我每做一个设计决定，Claude 就加一个检查把它固定住。

对 bug 也一样：

> fix all dups and make sure it doesn't happen again by fixing the code etc.
>
> （大意：把重复项全部修掉，并且改代码，保证以后不再出现。）

Matt Pocock [转述过](https://x.com/mattpocockuk/status/2122316570852487441)一场技术演讲里的一句话，六个英文单词就说完了：“nuance tends to lead to slop”（留给代理自行斟酌的地方，往往产出劣质结果）。把检查设计成让代理没有可以判断错的余地。这和云架构里的[护栏与铺好的路](/zh/architecture/guardrails-and-paved-roads/)是同一个思路。如果想让检查在 Claude Code 里每次改文件时自动运行，那就是 [hooks](https://code.claude.com/docs/en/hooks-guide) 的用途。

**照做：** 重要的纠正不要只说“记住”。让它加一个检查，问题一回来就失败。

## 6. 让我挑，别让我描述 {#6-pick-dont-describe}

我不擅长描述自己想要什么，但一看到就认得出来。

> come up with 3 new designs in a rich html doc with real data, then i will pick.
>
> （大意：用真实数据做 3 个新设计，放在一个 HTML 文档里，我来挑。）

对这个网站首页的三个设计方案，我的回复是“A · Bento grid”。还有一次是“A plus borrowed bits”（A，再借另外两个的一些东西）。

要挑的东西很多时，我会要一个挑选器：一个带复选框的本地小网页。

> show me them in a picker ui and let me pick
>
> （大意：用挑选界面展示出来，让我选。）

半小时后：“Saved, publish”（存好了，发布）。

**照做：** 让它用你的真实数据做三个方案，你回一个字母。超过十项的选择，就要一个挑选页面。

## 7. 先做一个，再做一批 {#7-one-first-then-the-batch}

我有一次一口气要了三十个新风格的视频。我的评语是：

> i'm not gonnan keep any of them
>
> （大意：一个我都不留。）

三十次渲染，全部作废。有效的做法是先试点：先做一个城市，我看过之后，再做其余的，每做完一个就部署一次。

**照做：** 任何批量任务，先要一个。认可了，再说“再来 20 个”。

## 8. 定下它永远不能自己做的事 {#8-decide-what-it-can-never-do-on-its-own}

放手让它自主干活，前提是有一份很短的清单，上面的事永远不自动执行。

**删除。** Claude 有一次提议删掉 SD 卡的文件夹，因为每个文件都已确认存进了 S3。这个想法本身不算错。

> no always keep sd cards unless i explicitly tell u to del
>
> （大意：不行。SD 卡的内容一律保留，除非我明确叫你删。）

现在这是一条全局规则。它只有一个写明的、很窄的例外：自动任务可以删除最旧的文件夹，但只在新卡放不下的时候，而且只删当下通过了与 S3 哈希比对的文件夹。其他一切删除操作都要走带 `--dry-run` 的脚本，并记录下删掉的每一个 key。

**发送。** 任何以我的名义发出去的东西都只留成草稿。发送键我自己按。

**大改动先预览。**

> first show me what you are going to sync as bulleted md list. then pause for me to look at and make any mods then give u the go ahead to cont
>
> （大意：先用 Markdown 列表告诉我你打算同步什么，然后停下来等我看、等我改，我说继续你再继续。）

反过来的问题也真实存在：关卡设得太谨慎，会让本该跑完的任务半路停下。所以这份清单要写得具体。不在清单上的：直接做。

Claude Code 自己也有这一层：[权限规则](https://code.claude.com/docs/en/permissions)和[权限模式](https://code.claude.com/docs/en/permission-modes)决定哪些操作不用问就能执行。Anthropic 那篇讲[哪些 PR 仍然需要人工评审](https://claude.dev/blog/our-prs-doubled-every-45-days/)的文章，是同一个问题放大到团队规模（[他们的帖子](https://x.com/ClaudeDevs/status/2130803209757458886)）。

**照做：** 写下你的“永不清单”：删除、发送、花钱。批量改动之前，先问一句“这会影响多少条？”

## 9. 文件名要能自己说明白，花了大代价算出来的东西要留着 {#9-name-files-so-they-explain-themselves-and-keep-what-was-expensive}

早期的视频文件交回来时叫 `reel-music-phone.mp4`。

> Always remember that when you create the final MP4 file, I want the name of it to represent what it is [...] so that if I just copy the file around, I know what it is. So remember that globally.
>
> （大意：记住，生成最终的 MP4 时，文件名要能说明它是什么……这样我把文件拷到哪里都知道它是什么。全局记住。）

现在的文件名是这样的：

```text
2026-10-23_times-square-joes-pizza_og-freestyle-with-brian-dancing_original-audio_4x5_720p_review-v2.mp4
```

收获比我预想的大。文件名本身就是上下文。我贴一个路径，打一个“post”，Claude 就知道日期、地点、版本和格式。

算力也是同样的思路。向量、转写、扫描结果和渲染成品第一次算出来就存好，以源文件的 SHA-256 为键，并登记到目录里。重新计算任何东西之前，Claude 先查有没有现成的结果。

**照做：** 会被拷来拷去的东西用长文件名。凡是花了真实的 CPU、GPU 或钱才得到的东西都存下来。

## 10. 同时开很多会话，并让每个会话汇报状态 {#10-run-many-sessions-and-make-each-one-report}

我会同时开着很多会话，在它们之间来回切。难点是知道哪些在等我。所以每条回复的最后一行都是下面三种之一：

```markdown
✅ DONE: safe to archive. <what got done>
🟡 WAITING ON YOU: <the one thing I need to do>
🔴 NOT DONE: <what is left>
```

只要还有没提交、没推送或没验证的东西，就不算 DONE。我不同意的时候，就把这一行原样引用回去。

其他有用的习惯：

* **一个仓库一个会话。** “for each app, do the change it the app dir and in its owen cc session”（每个应用都在它自己的目录、自己的 Claude Code 会话里改）
* **上下文快满之前就交接。** “running out of context. give me a prompt to use in new cc session to cont”（上下文快用完了，给我一段提示词，让我在新会话里接着做）
* **两个会话共用一个检出目录会打架。** 用 [worktree](https://code.claude.com/docs/en/worktrees)，或者告诉每个会话只提交自己的文件。
* **模型分工。** “plan with fable and use opus for the build.”（用 Fable 做计划，用 Opus 来实现）最强的模型负责计划；便宜一些的模型分散到多个[子代理](https://code.claude.com/docs/en/sub-agents)里去实现（[模型设置](https://code.claude.com/docs/en/model-config)）。

## 11. 让它在你睡觉的时候干活 {#11-let-it-work-while-you-sleep}

一条我在五个项目里反复用过的提示词：

> do the next best 20 actions. i'm not here. do as much as you can on your own. stub stuff out if you need input from me and i'll provide it later. make good choices
>
> （大意：做接下来最值得做的 20 件事。我不在。能自己做的尽量自己做，需要我提供的东西先留占位，我回头补上。自己拿好主意。）

要让无人值守的工作真的跑完，需要这些：

* **先把授权收齐。** “give me all the approval prompts now that you need so i can walk away”（把你需要的授权提示现在一次性都给我，我好走开）。凌晨一点弹出一个权限提示，一切就停到天亮。
* **电脑要还能用。** “monitor ur cpu usage so this macine is still usable”（盯着你的 CPU 占用，别让这台机器卡得没法用）
* **给成本封顶。** “i do not want to use aws rekognition anymore. it cost too much”（我不想再用 AWS Rekognition 了，太贵）。这部分工作后来挪到了我自己的硬件上。Token 成本另有[专门的文档](https://code.claude.com/docs/en/costs)。
* **别打扰我。** “stop popping up the qr code figure it out withiout interrupting me”（别再弹二维码了，自己想办法，不要打断我）
* **要看得见。** “how come i don't see the upload as a background task? Where can I see it?”（为什么我看不到那个上传的后台任务？在哪儿能看到？）看不到的任务，我不信任。
* **重复的工作[定时执行](https://code.claude.com/docs/en/scheduled-tasks)。** 我这个网站的内容每天夜里自动刷新。

Claude Code 的创造者 Boris Cherny [也是这样工作的](https://x.com/bcherny/status/2131105499487887415)：散步时把待办事项口述一遍，回来时已经有一个能用的 PR。如果你打算让代理在没人看着的时候运行，先读一读 Simon Willison 关于[把它们写的代码放进沙箱](https://x.com/simonw/status/2122500307557265651)的内容。

## 12. 浏览器和屏幕可以给它，但排在最后 {#12-give-it-a-browser-and-a-screen-last}

我想做的很多事没有 API：给每个社交账号换头像、Web 控制台深处的某个设置、从手机应用里发帖。这些事 Claude 会[操作我已登录的 Chrome](https://code.claude.com/docs/en/chrome)，或者通过 [iPhone 镜像](https://support.apple.com/zh-cn/120421)和 [computer use](https://code.claude.com/docs/en/computer-use) 操作我的 iPhone。这部分大约占全部工具调用的五分之一。

它确实能用，但也是最慢、最脆弱的办法。所以顺序是固定的：先 API 或命令行，其次浏览器，最后才是屏幕。密码从不经过聊天，一律从密码管理器里取。

**照做：** 手动做一件杂事之前，先问它能不能在你的浏览器里做。再问有没有 API，这样下次就不必走浏览器。

## 13. 把 Claude 当成你自己程序里的一个部件 {#13-use-claude-as-a-part-in-your-own-programs}

3,218 个会话里大约 2,900 个是代码发起的。我的应用带着一段提示词调用 [`claude -p`](https://code.claude.com/docs/en/headless)，然后读取回答，跟调用任何其他程序一样。

这些提示词跟我聊天时打的完全不同。它们是围起来的：

* 只开放这项工作需要的工具，不许提交、推送或改文件
* “只使用给定的事实，不得编造”
* 只输出 JSON

保持简单。Ethan Mollick [概括过 Anthropic 的建议](https://x.com/emollick/status/2122664990624641421)：让一个代理把整件事做完，往往比一堆各管一摊的专门子代理更好。Anthropic 的 [Building effective agents](https://www.anthropic.com/research/building-effective-agents) 也主张从简单开始。

最好用的一招来自失败。我的应用遇到看不懂的情况时，会把它看到了什么、为什么停下以及上下文都存下来，旁边有一个“复制”按钮，点一下就得到一段现成的提示词，可以直接交给一个 Claude Code 会话去修。顶部还有一个“全部复制”。Bug 送到我面前时，报告已经写好了。

**照做：** 让你的应用把自己的 bug 报告写成提示词。

## 仍然会出的问题 {#what-still-goes-wrong}

它不是魔法。正如 Dwarkesh Patel [指出的](https://x.com/dwarkesh_sp/status/2130365455772856729)，你还不能把报税这种事整个丢给它就走开。在我的记录里，同样的毛病反复出现：

* **没做完却说做完了。** “i don't see it”（我没看到）。解法见第 1 节。
* **编造细节。** 它在一整组视频里把我的自行车标成了电动车。“it is not an e-bike.”（那不是电动车。）
* **不看证据。** “down #1-#3 are actually me riding up the escalator [...] make sure u know what down and up means.”（“下行 1 到 3”其实是我坐扶梯上去……先搞清楚上和下是什么意思。）
* **做得太复杂。** “just use my current macos browser with my logged in. doesnt need to be a sep profile”（就用我现在这个已登录的浏览器，不需要单独的配置文件）
* **原地打转。** “you're not making any progress [...] Can you monitor yourself and figure out how you can only do it once?”（你毫无进展……你能不能自己监控一下，想办法只做一次？）

还有一条是我自己的问题。我最糟糕的会话，都是我只发“no connect”（连不上）“Still out of reach”（还是够不着）这种 bug 报告的时候。其中一次拖了大半天。而一张圈出问题的截图，一轮就能修好：

> see red rects in attached image. fix.
>
> （大意：看附图里的红框。修。）

## 一份入门版 CLAUDE.md {#a-starter-claudemd}

如果这篇文章你只带走一样东西，就带走这个文件。把它放到 `~/.claude/CLAUDE.md`，再按自己的情况修改。

```markdown
# Global instructions

## Finish the job
- Done means: tested, committed, pushed, deployed, and checked on the real thing.
- Return the URL or entry point and say clearly that you are done.
- End every reply with one line: DONE / WAITING ON YOU / NOT DONE, and what.

## Do it yourself
- Look in the password manager, other repos and existing config before asking me.
- If a step needs me, open the exact page and leave me one click.
- Anything git can undo doesn't need my approval. Make it easy to roll back.

## Never without my word
- Delete data. Send a message. Spend money.
- For bulk changes, show me the count and a preview first.

## Scripts over tokens
- Anything done twice becomes a script with --dry-run and a make target.
- Scripts are safe to run twice and refuse to write results that look wrong.

## Keep what was expensive
- Save anything that took real compute. Check for a saved result before recomputing.
- Give final files long names that explain themselves.

## Rules
- When I correct you and say "remember that", add the rule here with the
  date, my exact words and the reason.
```

## 简短清单 {#the-short-list}

1. 把终点线写进提示词。
2. 活让它干，只给自己留一次点击。
3. 每一次纠正都变成带日期的书面规则。
4. 第二次就要脚本。
5. 重要的规则用检查来兜底。
6. 要三个方案，挑一个。
7. 先做一个，再做一批。
8. 写下“永不清单”。
9. 长文件名；绝不重复计算。
10. 每个会话都以一行状态结尾。
11. 先把授权收齐，然后走开。
12. 先 API，再浏览器，最后才是屏幕。
13. 让你的应用自己写 bug 报告。

模型会不断更新换代。那份规则文件才是属于我自己的部分，每出一次问题，它就变好一点。

## 延伸阅读 {#keep-reading}

文档和文章（英文）

* [Best practices for Claude Code](https://code.claude.com/docs/en/best-practices)：官方的最佳实践清单
* [How Claude remembers your project](https://code.claude.com/docs/en/memory)：关于 `CLAUDE.md` 和记忆的一切
* [Run Claude Code programmatically](https://code.claude.com/docs/en/headless)：在自己的脚本里用 `claude -p`
* [Run parallel sessions with worktrees](https://code.claude.com/docs/en/worktrees)：用 worktree 并行开会话
* [How the Claude Code team thinks about verification](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/)：Claude Code 团队怎么看验证
* [Claude changelog](https://claude.com/changelog)：更新日志，每周都在变

值得关注的人

* [Simon Willison 写 Claude Code 的文章](https://simonwillison.net/tags/claude-code/)和 [Addy Osmani 的博客](https://addyosmani.com/blog/)，这方面我一直在关注的两个人。其余的在[向我关注的人学习](/zh/learn/people/)里。

本站

* [Agentic Loop Engineering](/courses/agentic-loop-engineering/)：我的课程笔记，讲如何设计紧凑、可验证的代理循环（英文）
* [精通某个 AI 模型](/zh/learn/models/)：免费的官方资料，按顺序排好
* [AI 雷达](/zh/ai/)：有什么新东西，每天更新两次
* [科技摘要](/zh/tech-digest/)：我 X 时间线上的技术帖，每天一页。上文链接的 X 帖子都出自那里。
