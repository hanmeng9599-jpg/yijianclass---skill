#!/usr/bin/env python
"""审计某台仪器在 79 台平台中的资产层级与页面存在情况。

用法：
  python audit_instrument.py --root "D:/Deepseek harness/临床检验仪器教学平台" --name "血气分析仪"
  python audit_instrument.py --root <root> --no 37
"""
import argparse, json, os, re, sys


def read(path):
    with open(path, encoding="utf-8", errors="ignore") as f:
        return f.read()


def extract_object_literal(src, key):
    """从 JS 源码里抓 window.KEY = { ... } 的键名列表。"""
    m = re.search(key + r"\s*=\s*\{", src)
    if not m:
        return []
    i, depth, j = m.end(), 1, m.end()
    while depth and j < len(src):
        if src[j] == "{":
            depth += 1
        elif src[j] == "}":
            depth -= 1
        j += 1
    body = src[i:j - 1]
    # 先去掉块内注释，避免注释里的"xxx:"被误计
    body = re.sub(r"/\*.*?\*/", "", body, flags=re.S)
    body = re.sub(r"//[^\n]*", "", body)
    # 两类键：引号内（可含括号/斜杠/空格）与裸标识符；覆盖逐行与紧凑写法
    quoted = re.findall(r"['\"]([^'\"]+)['\"]\s*:", body)
    bare = re.findall(r"(?:^|[,{])\s*([A-Za-z_][A-Za-z0-9_]*)\s*:", body)
    return quoted + bare


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--name")
    ap.add_argument("--no", type=int)
    args = ap.parse_args()

    root = args.root
    inst_path = os.path.join(root, "instruments.json")
    gallery_path = os.path.join(root, "instrument-gallery.html")
    if not os.path.exists(inst_path):
        sys.exit("找不到 instruments.json：%s" % inst_path)

    instruments = json.loads(read(inst_path))
    hit = None
    if args.no:
        hit = next((x for x in instruments if x.get("no") == args.no), None)
    elif args.name:
        hit = next((x for x in instruments if args.name in str(x.get("name", ""))), None)
    else:
        sys.exit("需给 --name 或 --no")

    if not hit:
        sys.exit("未找到仪器：%s" % (args.name or args.no))

    name = hit.get("name", "")
    print("仪器：no.%s %s" % (hit.get("no"), name))
    print("型号：%s" % hit.get("model", ""))
    print("分类：%s" % hit.get("category", ""))
    print("图片数：%s" % hit.get("imgCount", ""))

    cw = os.path.join(root, "courseware")
    files = os.listdir(cw) if os.path.isdir(cw) else []
    stem = re.sub(r'[\\/:*?"<>|]', "", name)
    print("\n[页面存在性]")
    print("  teardown  : %s" % ("有" if any("teardown" in f for f in files if stem in f) else "未匹配到文件名（需人工核对别名）"))
    print("  immersive : %s" % ("有" if any("immersive" in f for f in files if stem in f) else "未匹配到"))

    if os.path.exists(gallery_path):
        src = read(gallery_path)
        vis = extract_object_literal(src, "__VIS_READY")
        struct = extract_object_literal(src, "__STRUCT_READY")
        vr = extract_object_literal(src, "__VR_READY_IDS")
        print("\n[白名单层级]")
        print("  __STRUCT_READY (%d 条): %s" % (len(struct), "在" if name in struct else "不在"))
        print("  __VIS_READY    (%d 条): %s" % (len(vis), "在" if name in vis else "不在"))
        print("  __VR_READY_IDS (%d 条): 需按 vrId 判定，gallery 用 id 非名称" % len(vr))
    else:
        print("\n[警告] 未找到 instrument-gallery.html")

    print("\n[口径提醒] 79 台都有结构拆解页；VIS 16 台、真机 VR 18 台、immersive 73 台，不得混报。")


if __name__ == "__main__":
    main()
