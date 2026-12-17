#!/usr/bin/env python
"""单页门禁验收：检查 state(u) 单一状态机、本地引擎、数值标注、语音失败路径。

用法：
  python verify_instrument_animation.py --page ./xxx-teardown.html --root "D:/Deepseek harness/临床检验仪器教学平台"
"""
import argparse, os, re, sys


def read(path):
    with open(path, encoding="utf-8", errors="ignore") as f:
        return f.read()


def check(name, ok, detail=""):
    flag = "PASS" if ok else "FAIL"
    print("[%s] %s%s" % (flag, name, (" — " + detail) if detail else ""))
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", required=True)
    ap.add_argument("--root", required=True)
    args = ap.parse_args()

    page = args.page
    if not os.path.exists(page):
        sys.exit("找不到页面：%s" % page)
    src = read(page)
    results = []

    # 1. 单一状态机：有 state(u)，无独立动画轨
    has_state = bool(re.search(r"function\s+state\s*\(\s*u\s*\)", src))
    indep = re.findall(r"@keyframes|setTimeout\s*\([^)]*animate|requestAnimationFrame\s*\([^)]*pose", src)
    results.append(check("存在 state(u) 纯函数", has_state))
    results.append(check("无独立动画轨", not indep, ",".join(indep[:3]) if indep else ""))

    # 2. 引擎来源：本地，非 CDN
    cdn = re.findall(r"<script[^>]+src=[\"']https?://[^\"']*three", src, re.I)
    local = "three.min.js" in src or "three-esm" in src or "3d-engine.js" in src or "D3.create" in src
    results.append(check("无 CDN three.js", not cdn))
    results.append(check("使用本地引擎/3D create", local))

    # 3. 数值标注：红线块 + 来源块 + 教学标称值
    redline = ("三条不能越" in src) or ("教学示意" in src)
    has_src = bool(re.search(r'class=["\']src["\']|id=["\']src["\']', src))
    nominal = "教学标称值" in src
    results.append(check("红线/教学示意声明", redline))
    results.append(check("来源清单块", has_src))
    results.append(check("教学标称值标注", nominal))

    # 4. 不写成绩
    bad = re.findall(r"/api/grade|submitScore|writeScore|write.*成绩", src, re.I)
    results.append(check("不上传/不计分/不写成绩", not bad, ",".join(bad[:3]) if bad else ""))

    # 5. 语音失败路径（若页面含语音）
    if "audio" in src.lower() or "voice" in src.lower():
        fallback = "fallbackMs" in src
        token = "__nzrFinish" in src and "tok" in src
        gate = re.search(r">=\s*2\s*\*\*?\s*1000|2000|\+1800", src) is not None or "onloadedmetadata" in src
        results.append(check("音频无 duration 回退", fallback))
        results.append(check("切步 token 校验", token))
        results.append(check("≥2秒门槛/真实duration", gate))
    else:
        print("[INFO] 未检测到语音，跳过语音失败路径检查")

    # 6. 离线可用：无必须联网的资源
    remote = re.findall(r"<(?:script|link|img)[^>]+(?:src|href)=[\"']https?://", src, re.I)
    results.append(check("无强制联网资源", not remote, ",".join(remote[:2]) if remote else ""))

    print("\n合计：%d/%d 通过" % (sum(results), len(results)))
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
