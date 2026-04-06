---
name: agent-wake-up
description: 用外部事件触发OpenClaw Agent执行任务。当用户说"帮我监控XX"或"达到YY条件提醒我"时使用。技能会自动生成监控脚本并部署，用户无需编写任何代码。
---

# agent-wake-up

## 这个技能是什么？

**一句话：** 让你的 OpenClaw Agent 自动监控任何事情，条件达到时立即通知你。

**比如：**
- "帮我监控BTC价格，跌到70000提醒我"
- "帮我监控这个文件夹，有新文件就告诉我"
- "帮我定时提醒我喝水"
- "帮我监控网站状态，挂了就通知我"

**你不需要写任何代码！** 只需要告诉你的 Agent 你想监控什么，它会自动搞定一切。

---

## 小白使用方式

### 第一步：安装技能

把 `agent-wake-up.skill` 文件安装到你的 OpenClaw。

### 第二步：告诉你的 Agent

**直接说你的需求就行！** 不需要懂技术。

**示例话语（照着改）：**

| 你想做的事 | 告诉 Agent 这么说 |
|-----------|------------------|
| 监控加密货币价格 | "帮我监控BTC，涨到80000提醒我" |
| 监控ADX指标 | "帮我监控ETH的ADX，超过45提醒我" |
| 定时提醒 | "每小时提醒我站起来活动一下" |
| 监控网站 | "帮我监控 google.com，网站挂了提醒我" |
| 监控文件夹 | "帮我监控D盘的下载文件夹，有新文件告诉我" |
| 监控日志 | "帮我监控这个日志文件，有error就告诉我" |
| 任何自定义条件 | "帮我监控XX，达到YY条件提醒我" |

### 第三步：Agent 自动完成

你的 Agent 会：
1. 了解你的需求
2. 生成专属的监控脚本
3. 部署运行
4. 告诉你"已经搞定了"
5. 以后条件达到就会通知你

**就这么简单！**

---

## Agent 执行流程

当用户提出监控需求时，Agent 自动执行：

```
用户: "帮我监控BTC，跌破70000提醒我"
       ↓
Agent: 确认细节（可选）
       ↓
Agent: 生成专属监控脚本
       ↓
Agent: 一键部署运行
       ↓
Agent: 告诉用户"已启动，条件达到会通知你"
       ↓
条件触发 → Agent 收到消息 → 分析 → 执行
```

---

## 技术原理（Agent看的）

```
外部事件 → 触发器（脚本）→ openclaw agent CLI → Gateway → Agent Session
```

**触发方式：**
- Script触发（Python脚本监控）
- HTTP触发（第三方服务Webhook）
- 文件触发（监控文件变化）
- 定时触发（cron-like）

**核心命令：**
```bash
openclaw agent --message "任务内容" --session-id <uuid>
```

**Session UUID 获取：**
```bash
openclaw sessions
```

---

## 示例：用户需求 → Agent全自动

### 用户说：
> "帮我监控SOL币，ADX超过50提醒我"

### Agent 自动：

**1. 生成脚本（大致这样）：**
```python
# 监控SOL的ADX，超过50就通知
import time
from wake_up import monitor

def check_sol():
    adx = get_adx("SOLUSDT")  # 获取ADX
    if adx > 50:
        notify("SOL的ADX已超过50，请分析是否止盈！")

monitor(check_sol, interval=60)  # 每分钟检查一次
```

**2. 部署运行：**
```bash
python sol_adx_monitor.py
```

**3. 告诉用户：**
> "✅ 已启动！SOL监控中，ADX超过50会立即通知你。"

---

## 一键安装脚本

用户双击这个就能自动安装：

```batch
@echo off
echo 安装 agent-wake-up 技能...
pip install requests -q
echo.
echo 安装完成！现在告诉你的 Agent：帮我监控XXX
pause
```

---

## 常见问题

**Q: 我不懂代码能用吗？**
A: 能！只需要告诉你的 Agent 你想监控什么，其他都是自动的。

**Q: 监控会一直跑吗？**
A: 会！脚本在后台24小时运行，不用电脑开着也可以（需要服务器）。

**Q: 怎么停止监控？**
A: 告诉你的 Agent "停掉XX监控"，它会帮你关掉。

**Q: 能同时监控多个东西吗？**
A: 能！告诉 Agent 多个需求就行。

**Q: 免费吗？**
A: 免费！基于 OpenClaw 和 Python，没有任何额外费用。
