---
name: instrument-principle-animation
display_name: yijianclass-仪器工作原理-skill
description: 为医学检验仪器（尤其《临床检验仪器与技术》课程）拆解真实工作原理并搭建"结构拆解页/工作原理动画"的技能。先按可复制 SOP 把单台仪器从证据、排除项、真实部件、定量链、state(u) 契约、模块前缀逐层拆出事实包，再生成 single-input 教学页：单一状态机 state(u) 驱动零件位姿、传感器信号、校准曲线、仪表读数；二维动画 + D3 三维拆解 + 分段语音同步；含 79 台真实分层口径、素材准入红线、教学标称值标注与门禁验收。当用户要求"拆解某台检验仪器的工作原理/真实结构/模块清单/工作原理动画/结构拆解页/拆解演示/动画视频/语音解说""批量补齐 79 台仪器动画""按 79 台那套规范给某台仪器补一个原理动画""复用仪器动画模板"时使用。与通用 teaching-animation（具象类比）不同：本技能用于真实仪器结构与定量原理，禁止臆造数值与族模板复用。
description_zh: 先拆真实仪器工作原理，再搭建 state(u) 单一状态机驱动的工作原理动画与 3D 结构拆解页，含 79 台分层口径、素材准入红线与门禁验收。
version: 2.0.0
author: 刘博士（业务规则）/ WorkBuddy（结构整理）
agent_created: true
---

# yijianclass-仪器工作原理-skill

## 一、用途与触发

把一台**真实医学检验仪器**从“名称/外观”拆到“可复核的事实包”，再做成可交互教学页：二维机理动画 + 三维结构拆解 + 可选分段语音解说。所有动态元素必须由同一个状态参数 `u ∈ [0,1]` 驱动。

本 Skill 分两层：

1. **第一层：拆解 SOP**（本 Skill 的核心）——逐台找证据、拆部件、写排除清单、抽定量链、定 `state(u)` 契约、查前缀冲突。
2. **第二层：页面实现规范**——按 `state(u)` 建页、接 3D 引擎、配语音、跑门禁、部署同步。

触发场景：
- “把血气分析仪 / 分光光度计 / HPLC / 流式细胞仪的工作原理做成动画”
- “做这台仪器的结构拆解页 / 拆解演示 / 剖面动画”
- “按 79 台那套规范给某台仪器补一个原理动画”
- “拆解这台仪器的真实结构与定量原理”
- “批量补齐 79 台仪器的结构页”
- “按 `state(u)` 规范做仪器教学页”

不适用：抽象概念的类比动画（如“用传送带讲酶动力学”）→ 用 `teaching-animation`；纯静态图 → 直接出 SVG。

## 二、先读事实，再动手（禁止跳过）

**口径纪律（来自已验收的 79 台平台，不得混报）：**

| 层级 | 真实数量 | 含义 |
|---|---|---|
| `instruments.json` 仪器总数 | **79** | no.1–79，字段 `no/name/model/category/function/images/imgCount/scene` |
| `courseware/*-teardown.html` 结构拆解页 | **79** | 每台一个，白名单 `__STRUCT_READY` 79 条 |
| `courseware/*-immersive.html` 沉浸原理页 | **73** | 不是 79 台都有 |
| `__VIS_READY` 独立单输入工作原理页 | **16** | 逐台重建并验收后才挂入 |
| `__VR_READY_IDS` 真机 VR | **18** | 其余 `pending-real`，不可写成“79 台都有真机 VR” |

对外表述：79 台**都有结构拆解页与二维动态**；三维/VR/独立原理页按白名单分层。禁止宣称“79 台都有等价动画视频”。

**第一动作**：读取 `references/79台仪器工作原理拆解SOP.md`。它定义了一台仪器从证据到上线的十一大步。实现细节再按需读 `references/state-u规范.md`、`references/素材准入与数值标注.md`。

**权威资产位置（先探测，不要凭记忆写路径）：**
- 源码与数据：`D:\Deepseek harness\临床检验仪器教学平台\`
- 仪器清单：`instruments.json`；平台页：`instrument-gallery.html`（三白名单定义处）
- 页面模板：`courseware/*-teardown.html`（黄金样本 `bloodgas-teardown.html`）
- 3D 引擎：`interactive/3d-engine.js`（`D3.create(cfg)`，全局 `window.D3`）
- 门禁脚本：主站窗口 `.workbuddy` 同级 `temp/verify-2d-vr-entry.mjs`、`instrument-structure-audit.mjs`、`audit-2d-vr.mjs`
- 语音样本：`courseware/hplc-voice-drill.html`、`hplc-voice-autodissect.html`
- 本地 ESM three.js 必须走 `vendor/three-esm/`，禁止 CDN

## 三、六条硬红线（违反即返工）

1. **不共用、逐台拆**：每台按自身真实结构建；禁止把 A 型当 B 型族模板。已在平台里废弃 `instrument-profiles.json` 正是这个原因。全站不得出现旧“族”字。
2. **素材准入三类**：①实物拆机照；②教材内部结构图；③可引用公开链接（厂商官网 / 医院 SOP / FDA 510(k) / NMPA 注册技术资料 / 技术手册）。外观照与单纯原理图不计入结构依据。
3. **单一状态机**：零件位姿、仪表、传感器信号、校准曲线、读数卡、部件高亮全部读同一个 `state(u)`。禁止独立 CSS 关键帧、独立 setTimeout 编排、预录帧序列。
4. **数值分三类标注**：公开资料值（来源名 + URL）/ 教学标称值（“按手册填写”）/ 教学示意几何。E⁰、Ksv、k、ε 等官方未给值不得冒充机型参数。
5. **不写成绩**：教学页不上传数据、不计分、不写成绩、不进 SOLO 评分。
6. **语音失败不得推进**：音频 → `zh-CN` TTS → 按字数定时；失败路径本身不推进步骤；`__nzrFinish(tok)` 校验 token，`onend` 距本步开始 ≥2 秒才允许提前推进。

## 四、两阶段工作流程

### 阶段 A：拆解（先完成，禁止跳过）

按 `references/79台仪器工作原理拆解SOP.md` 执行：

1. 锁定 `no/name/model/category`，核对别名与白名单键。
2. 盘点已有 teardown / immersive / VIS / VR / gallery 入口。
3. 建三类素材证据包；站内整理稿不算结构依据。
4. 抽真实部件清单，每个部件绑定证据 ID 或标“教学示意”。
5. 写排除清单：本机不是什么、不能套用什么。
6. 抽 4–5 条定量链，写清公式、变量、来源、数值类别。
7. 写 `state(u)` 契约：相位、变量、手算点 `u=0,0.25,0.37,0.75,1`。
8. 分配独立前缀，与已上线全台按 `startsWith` 做零交集检查。
9. 用 `scripts/new_instrument_breakdown.py` 生成单机工作表，人工补齐后冻结为事实包。
10. 一次只拆一台；完成一台验一台挂一台，不批量攒债。

### 阶段 B：页面实现（只在事实包完整后开始）

1. 若已有 teardown 页 → 先读再改，不从零重建。
2. 照 `assets/teardown-template.html` 搭页面骨架：
   - 顶部仪器名 + 型号 + no./章节 + 三条红线；
   - 3D 拆解视窗 + u 滑块 + ±0.02 单步 + 8 视角；
   - 二维机理 SVG + 每条定量链一个 SVG；
   - 相位条 + 部件分组 + 实时读数 + 来源清单。
3. 接 3D 引擎：`D3.create({ viewport, cfg, voiceDir })`，不重写引擎。`PARTS` 每项 `{name, obj, home, explode, desc, param, chip}`。
4. 写纯函数 `state(u)`：

```js
function state(u) {
  u = Math.max(0, Math.min(1, u));
  var N = PHASES.length;
  var p = u * N;
  var phase = Math.min(N - 1, Math.floor(p));
  var local = p - phase;
  return {
    u: u, phase: phase, local: local,
    parts: {}, signal: 0,
    curve: { x: 0, y: 0 },
    meters: {}, chips: []
  };
}
```

5. 配同步语音（可选）：文件名与相位一一对应；chunked mp3 无 duration 时用 `fallbackMs`；音色 `zh_female_qingxinnvsheng_uranus_bigtts`。
6. 门禁验收：运行 `scripts/verify_instrument_animation.py`；检查唯一 `state(u)`、无独立动画轨、本地 three.js、白名单 triage、三类数值标注、语音失败路径、离线可打开。
7. 同步台账/总览/gallery：`instrument-structure-audit.mjs` 加 `EVIDENCE/ONLINE`，`build-structure-ledger-page.mjs` 更新统计卡与详情卡，`__STRUCT_READY` 挂入，`validate-anim.mjs` 加该台硬校验。
8. 部署：根外备份 → 精确 scp 静态文件 → 双端 MD5 → HTTP 200 → 线上探针。只改静态页时不改 `server.js`、不重启 pm2、不碰 `data/`。

## 五、常用命令

```bash
PY="C:/Users/liuyj/.workbuddy/binaries/python/envs/docx2/Scripts/python.exe"

# 查某台仪器是否已有页面、处于哪一层
"$PY" scripts/audit_instrument.py --root "D:/Deepseek harness/临床检验仪器教学平台" --name "血气分析仪"

# 为一台新仪器生成拆解工作表
"$PY" scripts/new_instrument_breakdown.py \
  --no 46 --name "干式生化分析仪" --model "VITROS 350" \
  --category 生化 --prefix vi --batch sample \
  --output "D:/tmp/no46-breakdown.md"

# 验收单页
"$PY" scripts/verify_instrument_animation.py --page "./xxx-teardown.html" --root "D:/Deepseek harness/临床检验仪器教学平台"
```

## 六、参考资源（按需加载）

- `references/79台仪器工作原理拆解SOP.md` — **先读**；十一大步拆解流程、事实包格式、已验证样例、高频错误
- `references/79台口径与资产地图.md` — 79 台分层口径、白名单含义、路径清单、已验证数字
- `references/state-u规范.md` — `state(u)` 写法、相位切分、手算复核示例、常见错误
- `references/素材准入与数值标注.md` — 三类依据、教学标称值清单、来源写法
- `assets/teardown-template.html` — 从 `bloodgas-teardown.html` 提炼的页面骨架
- `scripts/new_instrument_breakdown.py` — 单机拆解工作表生成器（Markdown + JSON）
- `scripts/audit_instrument.py` / `scripts/verify_instrument_animation.py`

## 七、写作与交付纪律（用户强约束）

- 拒绝“显著/大幅/国内领先”等无数据支撑表述；每个效果都要有可复核的数据或口径。
- 政策/标准引用须完整：文件全称 + 文号 + 年份（如 WS/T 492—2016、YY/T 1784—2021）。
- 数值先核对教材与厂商说明书，无来源不写确定值。
- 交付时如实说明：这台仪器属于 79 台中的哪一层（teardown / VIS / VR），语音是否已配，哪些部件是教学示意。
