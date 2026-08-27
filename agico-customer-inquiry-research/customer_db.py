# -*- coding: utf-8 -*-
"""
本地客户分析数据库管理
功能：
1. 自动创建数据库（如不存在）
2. 查询客户是否已分析过（按邮箱/公司名/姓名匹配）
3. 写入新分析记录
4. 列出所有已分析客户

使用方法：
  python customer_db.py check "客户名" "邮箱" "公司名"   → 查询是否已分析
  python customer_db.py add "客户名" "邮箱" "公司名" "分析日期" "报告路径" "评分" "风险标签"  → 写入记录
  python customer_db.py list                                → 列出所有已分析客户
  python customer_db.py search "关键词"                     → 按关键词搜索
"""
import sqlite3
import sys
import os
import re
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "customer_analysis.db")
NO_COMPANY_SENTINEL = "__NO_COMPANY__"


def parse_add_arguments(args):
    """Parse `add` arguments without shifting fields when PowerShell drops ""."""
    if len(args) < 5:
        raise ValueError(
            "缺少参数。用法: python customer_db.py add 客户名 邮箱 公司名 分析日期 报告路径 [评分] [风险标签]"
        )

    # In PowerShell, an empty positional argument can be omitted when invoking
    # a native executable. Recognize the resulting date/path pattern and
    # restore the missing company field before any database write occurs.
    company_was_dropped = (
        len(args) >= 6
        and re.fullmatch(r"\d{4}-\d{2}-\d{2}", args[2] or "")
        and ("/" in (args[3] or "") or "\\" in (args[3] or ""))
    )
    if company_was_dropped:
        name, email, analysis_date, report_path = args[:4]
        score = args[4] if len(args) > 4 else ""
        risk_label = args[5] if len(args) > 5 else ""
        return name, email, "", analysis_date, report_path, score, risk_label

    name, email, company, analysis_date, report_path = args[:5]
    if company == NO_COMPANY_SENTINEL:
        company = ""
    score = args[5] if len(args) > 5 else ""
    risk_label = args[6] if len(args) > 6 else ""
    return name, email, company, analysis_date, report_path, score, risk_label

def get_conn():
    """获取数据库连接，自动建表"""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS analyzed_customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            email TEXT,
            company TEXT,
            analysis_date TEXT NOT NULL,
            report_path TEXT,
            score TEXT,
            risk_label TEXT,
            created_at TEXT DEFAULT (datetime('now', 'localtime'))
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_email ON analyzed_customers(email)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_company ON analyzed_customers(company)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_name ON analyzed_customers(customer_name)")
    conn.commit()
    return conn

def check(name, email=None, company=None):
    """查询客户是否已分析过。返回JSON格式结果。"""
    conn = get_conn()
    matches = []
    
    # 按邮箱匹配（最精准）
    if email and email.strip():
        email_lower = email.strip().lower()
        rows = conn.execute(
            "SELECT * FROM analyzed_customers WHERE LOWER(email) = ?", (email_lower,)
        ).fetchall()
        for r in rows:
            matches.append({"match_type": "email", "record": _row_to_dict(r)})
    
    # 按公司名匹配
    if company and company.strip():
        company_lower = company.strip().lower()
        rows = conn.execute(
            "SELECT * FROM analyzed_customers WHERE LOWER(company) = ?", (company_lower,)
        ).fetchall()
        for r in rows:
            d = _row_to_dict(r)
            if not any(m["record"]["id"] == d["id"] for m in matches):
                matches.append({"match_type": "company", "record": d})
    
    # 按姓名匹配（最不精准，仅当无邮箱和公司名时使用）
    if not matches and name and name.strip():
        name_lower = name.strip().lower()
        rows = conn.execute(
            "SELECT * FROM analyzed_customers WHERE LOWER(customer_name) = ?", (name_lower,)
        ).fetchall()
        for r in rows:
            matches.append({"match_type": "name", "record": _row_to_dict(r)})
    
    conn.close()
    
    import json
    result = {
        "query_name": name,
        "query_email": email,
        "query_company": company,
        "already_analyzed": len(matches) > 0,
        "match_count": len(matches),
        "matches": matches
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))

def add(name, email, company, analysis_date, report_path, score="", risk_label=""):
    """写入一条分析记录"""
    conn = get_conn()
    # 先查重：优先邮箱匹配，其次公司名匹配，只取第一条匹配
    existing_id = None
    if email and email.strip():
        row = conn.execute(
            "SELECT id FROM analyzed_customers WHERE LOWER(email) = ?", (email.strip().lower(),)
        ).fetchone()
        if row:
            existing_id = row[0]
    if not existing_id and company and company.strip():
        row = conn.execute(
            "SELECT id FROM analyzed_customers WHERE LOWER(company) = ?", (company.strip().lower(),)
        ).fetchone()
        if row:
            existing_id = row[0]
    
    if existing_id:
        # 已存在，只更新这一条
        conn.execute(
            """UPDATE analyzed_customers SET 
               customer_name=?, email=?, company=?, analysis_date=?, report_path=?, score=?, risk_label=?
               WHERE id=?""",
            (name, email or "", company or "", analysis_date, report_path, score, risk_label, existing_id)
        )
        conn.commit()
        conn.close()
        print(f"UPDATED: {name} (id={existing_id})")
        return
    
    conn.execute(
        """INSERT INTO analyzed_customers 
           (customer_name, email, company, analysis_date, report_path, score, risk_label)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (name, email or "", company or "", analysis_date, report_path, score, risk_label)
    )
    conn.commit()
    conn.close()
    print(f"ADDED: {name} — 新增分析记录")

def list_all():
    """列出所有已分析客户"""
    conn = get_conn()
    rows = conn.execute(
        "SELECT customer_name, email, company, analysis_date, score, risk_label, report_path FROM analyzed_customers ORDER BY analysis_date DESC"
    ).fetchall()
    conn.close()
    
    import json
    result = []
    for r in rows:
        result.append({
            "name": r[0], "email": r[1], "company": r[2],
            "date": r[3], "score": r[4], "risk": r[5], "report": r[6]
        })
    print(json.dumps(result, ensure_ascii=False, indent=2))

def search(keyword):
    """按关键词搜索"""
    conn = get_conn()
    kw = f"%{keyword.lower()}%"
    rows = conn.execute(
        """SELECT customer_name, email, company, analysis_date, score, risk_label, report_path 
           FROM analyzed_customers 
           WHERE LOWER(customer_name) LIKE ? OR LOWER(email) LIKE ? OR LOWER(company) LIKE ?
           ORDER BY analysis_date DESC""",
        (kw, kw, kw)
    ).fetchall()
    conn.close()
    
    import json
    result = []
    for r in rows:
        result.append({
            "name": r[0], "email": r[1], "company": r[2],
            "date": r[3], "score": r[4], "risk": r[5], "report": r[6]
        })
    print(json.dumps(result, ensure_ascii=False, indent=2))

def _row_to_dict(row):
    cols = ["id", "customer_name", "email", "company", "analysis_date", "report_path", "score", "risk_label", "created_at"]
    return {cols[i]: row[i] for i in range(len(row))}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法:")
        print('  python customer_db.py check "客户名" "邮箱" "公司名"')
        print('  python customer_db.py add "客户名" "邮箱" "公司名" "分析日期" "报告路径" "评分" "风险标签"')
        print('  python customer_db.py list')
        print('  python customer_db.py search "关键词"')
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == "check":
        name = sys.argv[2] if len(sys.argv) > 2 else ""
        email = sys.argv[3] if len(sys.argv) > 3 else None
        company = sys.argv[4] if len(sys.argv) > 4 else None
        check(name, email, company)
    
    elif cmd == "add":
        try:
            add(*parse_add_arguments(sys.argv[2:]))
        except ValueError as exc:
            print(str(exc))
            sys.exit(1)
    
    elif cmd == "list":
        list_all()
    
    elif cmd == "search":
        kw = sys.argv[2] if len(sys.argv) > 2 else ""
        search(kw)
    
    else:
        print(f"未知命令: {cmd}")
        print("可用命令: check, add, list, search")
        sys.exit(1)
