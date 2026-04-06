"""
agent-wake-up 核心库
让 AI Agent 能够快速生成监控脚本

AI Agent 调用方式：
    from wake_up import monitor, notify, AlertScript
    
    # 生成一个监控脚本
    script = AlertScript(
        name="BTC价格监控",
        check_fn="get_btc_price() < 70000",
        check_interval=60,
        notify_message="BTC已跌破70000！"
    )
    script.save_and_run()
"""

import subprocess
import sys
import time
import re
from typing import Optional, Callable
from datetime import datetime


def get_openclaw_session(agent_name: str = "xiaodingdang") -> Optional[str]:
    """获取 Agent session UUID"""
    try:
        result = subprocess.run(
            [sys.executable, "-m", "openclaw", "sessions"],
            capture_output=True, text=True, timeout=20
        )
        for line in result.stdout.split("\n"):
            if f"agent:{agent_name}:main" in line:
                match = re.search(r'id:([a-f0-9-]{36})', line, re.IGNORECASE)
                if match:
                    return match.group(1)
        return None
    except Exception:
        return None


def notify(message: str, agent_name: str = "xiaodingdang") -> bool:
    """
    通过 OpenClaw Agent 发送通知
    
    Args:
        message: 通知内容
        agent_name: Agent 名称
    
    Returns:
        bool: 是否发送成功
    """
    session_uuid = get_openclaw_session(agent_name)
    if not session_uuid:
        print(f"[通知失败] 未找到 {agent_name} 的 session")
        return False
    
    try:
        result = subprocess.run([
            sys.executable, "-m", "openclaw", "agent",
            "--message", message,
            "--session-id", session_uuid,
            "--timeout", "120"
        ], capture_output=True, text=True, timeout=150)
        
        if result.returncode == 0:
            print(f"[通知] 发送成功: {message[:50]}...")
            return True
        else:
            print(f"[通知失败] {result.stderr[:100] if result.stderr else 'unknown error'}")
            return False
    except Exception as e:
        print(f"[通知异常] {e}")
        return False


def monitor(check_fn: str, notify_message: str, check_interval: int = 60,
            agent_name: str = "xiaodingdang", name: str = "监控任务"):
    """
    最简单的监控函数
    
    Args:
        check_fn: 检查条件（字符串，如 "get_price() < 70000"）
        notify_message: 触发时发送的消息
        check_interval: 检查间隔（秒）
        agent_name: 通知哪个 Agent
        name: 监控任务名称
    """
    print(f"[{name}] 启动，间隔 {check_interval} 秒")
    print(f"[{name}] 条件: {check_fn}")
    print(f"[{name}] 通知: {notify_message}")
    print("-" * 50)
    
    while True:
        try:
            # 执行检查条件
            result = eval(check_fn)
            if result:
                print(f"[触发!] {datetime.now().strftime('%H:%M:%S')} {notify_message}")
                notify(f"【{name}】{notify_message}", agent_name)
                time.sleep(check_interval)  # 触发后等待一个间隔，避免重复触发
        except Exception as e:
            print(f"[检查异常] {e}")
        time.sleep(check_interval)


class AlertScript:
    """
    警报脚本生成器
    AI Agent 用这个类快速生成完整的监控脚本
    """
    
    def __init__(
        self,
        name: str,
        check_fn: str,
        notify_message: str,
        check_interval: int = 60,
        agent_name: str = "xiaodingdang",
        imports: str = "",
        setup: str = "",
        description: str = ""
    ):
        """
        创建警报脚本
        
        Args:
            name: 脚本名称（中文）
            check_fn: 检查条件，如 "get_price() < 70000"
            notify_message: 触发时发送的消息
            check_interval: 检查间隔（秒）
            agent_name: 通知目标（xiaodingdang/xiaodutu/xiaoniuma/xiaobaotong/main）
            imports: 需要的 import 语句
            setup: 初始化代码（在检查函数之前执行）
            description: 脚本描述（会打印在脚本开头）
        """
        self.name = name
        self.check_fn = check_fn
        self.notify_message = notify_message
        self.check_interval = check_interval
        self.agent_name = agent_name
        self.imports = imports
        self.setup = setup
        self.description = description or f"自动生成的{self.name}监控脚本"
    
    def generate(self) -> str:
        """生成脚本代码"""
        script = f'''"""
{self.description}
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}
"""
import time
from datetime import datetime

# 通知模块
import sys
sys.path.insert(0, r"{sys.path[0] if hasattr(sys, 'path') else '.'}")
try:
    from wake_up import notify, get_openclaw_session
except ImportError:
    from scripts.wake_up import notify, get_openclaw_session

# ==================== 配置 ====================
AGENT_NAME = "{self.agent_name}"
CHECK_INTERVAL = {self.check_interval}
CHECK_CONDITION = lambda: {self.check_fn}
NOTIFY_MESSAGE = "{self.notify_message}"
TASK_NAME = "{self.name}"
# ==================== 配置 ====================

{self.imports}

def setup():
    """初始化（每次启动时执行一次）"""
{self.setup if self.setup else "    print('[启动] 初始化完成')"}

def check():
    """执行检查逻辑"""
    return CHECK_CONDITION()

def main():
    """主循环"""
    print(f"[{{TASK_NAME}}] 启动，间隔 {{CHECK_INTERVAL}} 秒")
    print(f"[{{TASK_NAME}}] 条件: {{CHECK_CONDITION.__doc__ or '{self.check_fn}'}}")
    print(f"[{{TASK_NAME}}] 通知Agent: {{AGENT_NAME}}")
    print("-" * 50)
    
    setup()
    
    last_trigger = 0  # 上次触发时间
    COOLDOWN = CHECK_INTERVAL  # 冷却时间，避免重复触发
    
    while True:
        try:
            result = check()
            now = time.time()
            
            if result and (now - last_trigger) > COOLDOWN:
                print(f"[触发!] {{datetime.now().strftime('%H:%M:%S')}} {{NOTIFY_MESSAGE}}")
                success = notify(f"【{{TASK_NAME}}】{{NOTIFY_MESSAGE}}", AGENT_NAME)
                if success:
                    last_trigger = now
            else:
                # 每10次检查打印一次状态（方便确认在运行）
                pass
                    
        except Exception as e:
            print(f"[错误] {{e}}")
        
        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    main()
'''
        return script
    
    def save_and_run(self, filename: Optional[str] = None) -> str:
        """
        生成脚本并保存
        
        Returns:
            保存的文件路径
        """
        if filename is None:
            # 生成文件名：去掉空格，中文转拼音
            import os
            safe_name = self.name.replace(" ", "_").replace("/", "_")
            filename = f"monitor_{safe_name}_{int(time.time())}.py"
        
        filepath = filename
        script = self.generate()
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(script)
        
        print(f"[生成] 脚本已保存: {filepath}")
        return filepath
    
    def run(self, filename: Optional[str] = None) -> subprocess.Popen:
        """生成并立即运行"""
        filepath = self.save_and_run(filename)
        
        print(f"[运行] 启动监控...")
        proc = subprocess.Popen(
            [sys.executable, filepath],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        print(f"[运行] PID: {proc.pid}")
        return proc


def create_price_monitor(symbol: str, above: float = None, below: float = None,
                         agent_name: str = "xiaodingdang") -> AlertScript:
    """
    创建价格监控脚本
    
    Args:
        symbol: 币种，如 "BTCUSDT"
        above: 价格高于此值触发
        below: 价格低于此值触发
        agent_name: 通知目标
    
    Returns:
        AlertScript 实例
    """
    # 检测市场
    if "USDT" in symbol:
        market = "futures" if "1000" not in symbol else "spot"
        price_fn = f"get_price('{symbol}', market='{market}')"
    else:
        price_fn = f"get_price('{symbol}')"
    
    conditions = []
    msg_parts = []
    
    if above is not None:
        conditions.append(f"{price_fn} > {above}")
        msg_parts.append(f"突破 {above}")
    
    if below is not None:
        conditions.append(f"{price_fn} < {below}")
        msg_parts.append(f"跌破 {below}")
    
    check_fn = " or ".join(conditions) if conditions else "False"
    notify_message = f"{symbol} 价格{'/'.join(msg_parts)}！请分析。"
    
    return AlertScript(
        name=f"{symbol}价格监控",
        check_fn=check_fn,
        notify_message=notify_message,
        check_interval=60,
        agent_name=agent_name,
        imports='''
import requests

def get_price(symbol, market="futures"):
    """获取币安价格"""
    if market == "futures":
        url = f"https://fapi.binance.com/fapi/v1/ticker/price?symbol={symbol}"
    else:
        url = f"https://api.binance.com/api/v3/ticker/price?symbol={symbol}"
    try:
        r = requests.get(url, timeout=10)
        return float(r.json()["price"])
    except:
        return None
''',
        setup=f'''
import requests
price = get_price("{symbol}")
print(f"[{symbol}] 当前价格: {{price}}")
''',
        description=f"自动生成的价格监控：{symbol}"
    )


if __name__ == "__main__":
    # 演示：创建BTC监控
    print("agent-wake-up 演示")
    print("=" * 50)
    
    # 示例：生成BTC监控脚本
    script = create_price_monitor("BTCUSDT", below=70000)
    path = script.save_and_run()
    print(f"\n脚本已生成: {path}")
    print("直接运行这个脚本即可开始监控")
