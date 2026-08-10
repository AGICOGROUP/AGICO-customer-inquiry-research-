# -*- coding: utf-8 -*-
"""
运行日志记录器（追加模式）
每次运行追加到日志末尾，不覆盖旧日志。手动清理。

使用方法：
  python run_log.py new                    → 开始新运行（追加分隔线+头部，不清空）
  python run_log.py append "阶段内容"       → 追加一段日志
  python run_log.py read                   → 读取当前日志
  python run_log.py phase "Phase 0+1" "结果数据..."  → 追加带阶段标记的日志
  python run_log.py finish "汇总"          → 结束运行
"""
import sys
import os
from datetime import datetime

LOG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_log.md")

def new_run():
    """开始新运行，追加分隔线+头部（不清空旧日志）"""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    separator = f"\n\n{'='*60}\n\n# 运行日志\n\n**运行开始时间：** {ts}\n**状态：** 运行中\n\n---\n\n"
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(separator)
    print(f"LOG: 新运行开始 ({ts})")

def append(text):
    """追加日志内容"""
    ts = datetime.now().strftime("%H:%M:%S")
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(f"\n## [{ts}] {text}\n\n")
    print(f"LOG: 追加 ({ts}) — {text[:80]}")

def phase(phase_name, data=""):
    """追加带阶段标记的日志"""
    ts = datetime.now().strftime("%H:%M:%S")
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(f"\n## [{ts}] {phase_name}\n\n")
        if data:
            f.write(f"```\n{data}\n```\n\n")
    print(f"LOG: {phase_name} ({ts})")

def finish(summary=""):
    """结束运行，写入汇总。只修改最后一次运行的头部状态，不影响历史记录。"""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(f"\n---\n\n## 运行结束 ({ts})\n\n")
        if summary:
            f.write(f"{summary}\n\n")
        f.write(f"**状态：** 已完成\n")
    # 只替换最后一次出现的"运行中"（从后往前找）
    with open(LOG_PATH, "r", encoding="utf-8") as f:
        content = f.read()
    # 找最后一次出现的位置，只替换那一个
    idx = content.rfind("**状态：** 运行中")
    if idx >= 0:
        content = content[:idx] + "**状态：** 已完成" + content[idx+len("**状态：** 运行中"):]
    with open(LOG_PATH, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"LOG: 运行结束 ({ts})")

def read():
    """读取当前日志"""
    if not os.path.exists(LOG_PATH):
        print("LOG: 无日志文件")
        return
    with open(LOG_PATH, "r", encoding="utf-8") as f:
        content = f.read()
    print(content)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法:")
        print('  python run_log.py new                  → 开始新运行')
        print('  python run_log.py append "内容"         → 追加日志')
        print('  python run_log.py phase "Phase X" "数据" → 追加带阶段标记')
        print('  python run_log.py finish "汇总"         → 结束运行')
        print('  python run_log.py read                  → 读取日志')
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == "new":
        new_run()
    elif cmd == "append":
        text = sys.argv[2] if len(sys.argv) > 2 else ""
        append(text)
    elif cmd == "phase":
        name = sys.argv[2] if len(sys.argv) > 2 else ""
        data = sys.argv[3] if len(sys.argv) > 3 else ""
        phase(name, data)
    elif cmd == "finish":
        summary = sys.argv[2] if len(sys.argv) > 2 else ""
        finish(summary)
    elif cmd == "read":
        read()
    else:
        print(f"未知命令: {cmd}")
        sys.exit(1)
