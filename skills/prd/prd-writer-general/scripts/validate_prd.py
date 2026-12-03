#!/usr/bin/env python3
"""Markdown 格式 PRD 自动化结构校验脚本。

用法：python3 validate_prd.py <prd.md>
校验项：七段章节完整性、编号连续性、五要素完整性、AC 用例覆盖度、模糊描述提示。
退出码：0 表示通过（可含警告），1 表示存在结构错误。
"""

import re
import sys
from pathlib import Path

# 七段骨架关键词，按章节顺序
CHAPTERS = ["文档说明", "产品概述", "用户角色与权限", "功能需求", "非功能需求", "附录", "待确认事项"]
REQUIREMENT_FIELDS = ["用户场景", "功能描述", "优先级", "输入", "需求描述", "界面示意"]
VAGUE_WORDS = ["提升体验", "高效处理", "支持相关能力", "方便操作", "快速响应", "适当处理"]


def check(title, ok, errors, warnings=None, msg_ok="", msg_bad=""):
    """记录一条检查结果。"""
    if ok:
        print(f"  [OK] {title}{'; ' + msg_ok if msg_ok else ''}")
    else:
        errors.append(msg_bad or title)
        print(f"  [FAIL] {title}{'; ' + msg_bad if msg_bad else ''}")
    if warnings:
        for w in warnings:
            print(f"  [WARN] {w}")


def main():
    if len(sys.argv) != 2:
        print("用法: python3 validate_prd.py <prd.md>")
        sys.exit(1)

    path = Path(sys.argv[1])
    if not path.exists():
        print(f"错误: 文件不存在: {path}")
        sys.exit(1)

    text = path.read_text(encoding="utf-8")
    errors = []
    all_warnings = []

    print(f"\n=== PRD 结构校验: {path.name} ===\n")

    # 1. 七段章节完整性（按顺序出现）
    print("[1/5] 章节完整性")
    positions = []
    for chapter in CHAPTERS:
        match = re.search(r"^#{1,4}\s+.*" + re.escape(chapter), text, re.MULTILINE)
        positions.append(match.start() if match else -1)
        check(f"章节「{chapter}」", bool(match), errors, msg_bad=f"缺少章节: {chapter}")
    ordered = all(p >= 0 for p in positions) and positions == sorted(positions)
    check("七段章节顺序", ordered, errors, msg_bad="章节顺序不符合 文档说明→...→待确认事项")

    # 2. 需求编号连续性 F-Mxx-xx
    print("\n[2/5] 需求编号连续性")
    req_ids = re.findall(r"F-M(\d{2})-(\d{2})", text)
    req_by_module = {}
    for module, seq in req_ids:
        req_by_module.setdefault(module, set()).add(int(seq))
    if not req_ids:
        check("存在需求条目", False, errors, msg_bad="未发现任何 F-Mxx-xx 需求编号")
    else:
        for module in sorted(req_by_module):
            seqs = sorted(req_by_module[module])
            expected = list(range(1, len(seqs) + 1))
            ok = seqs == expected
            check(f"模块 M{module} 需求序号连续", ok, errors,
                  msg_bad=f"M{module} 序号 {seqs}，期望 {expected}")

    # 3. 五要素完整性
    print("\n[3/5] 五要素完整性")
    # 以需求标题切分每个需求块
    blocks = re.split(r"(?=^#{3,5}\s+F-M\d{2}-\d{2})", text, flags=re.MULTILINE)
    req_blocks = [b for b in blocks if re.match(r"^#{3,5}\s+F-M\d{2}-\d{2}", b)]
    if not req_blocks:
        check("可解析的需求块", False, errors, msg_bad="未找到需求条目小节标题")
    else:
        for block in req_blocks:
            req_id = re.search(r"F-M\d{2}-\d{2}", block).group(0)
            missing = [f for f in REQUIREMENT_FIELDS if f not in block]
            check(f"{req_id} 五要素齐全", not missing, errors,
                  msg_bad=f"{req_id} 缺少: {', '.join(missing)}")

    # 4. AC 用例覆盖度
    print("\n[4/5] AC 用例覆盖度")
    ac_ids = re.findall(r"AC-(\d{2})-(\d{2})", text)
    if not ac_ids:
        check("存在 AC 用例", False, errors, msg_bad="未发现任何 AC-xx-xx 验收用例编号")
    else:
        ac_by_module = {}
        for module, seq in ac_ids:
            ac_by_module.setdefault(module, set()).add(int(seq))
        for module in sorted(ac_by_module):
            seqs = sorted(ac_by_module[module])
            expected = list(range(1, len(seqs) + 1))
            check(f"模块 {module} AC 序号连续", seqs == expected, errors,
                  msg_bad=f"AC-{module} 序号 {seqs}，期望 {expected}")
        # 每条需求至少被一条 AC 用例引用
        ac_text = " ".join(re.findall(r"AC-\d{2}-\d{2}[^\n]*", text))
        all_reqs = sorted({f"F-M{m}-{s}" for m, s in req_ids})
        uncovered = [r for r in all_reqs if r not in ac_text]
        check("每条需求至少对应 1 条 AC 用例", not uncovered, errors,
              msg_bad="以下需求未发现 AC 引用: " + ", ".join(uncovered) if uncovered else "")

    # 5. 模糊描述提示（警告，不阻断）
    print("\n[5/5] 模糊描述检查（警告）")
    for word in VAGUE_WORDS:
        if word in text:
            all_warnings.append(f"发现模糊描述「{word}」，建议替换为可验证指标")

    print("\n=== 校验结果 ===")
    if errors:
        print(f"未通过：共 {len(errors)} 项错误")
        for e in errors:
            print(f"  - {e}")
        sys.exit(1)
    else:
        print("结构校验通过")
        for w in all_warnings:
            print(f"  - 警告: {w}")
        sys.exit(0)


if __name__ == "__main__":
    main()
