# yijianclass-仪器工作原理-skill

面向《临床检验仪器与技术》课程的 WorkBuddy Skill：把一台真实医学检验仪器，从“名称/外观”拆成可复核的工作原理事实包，再生成由单一状态机 `state(u)` 驱动的结构拆解页与工作原理动画。

> 仓库对外名称：`yijianclass-仪器工作原理-skill`  
> Skill 内部 `name` 保持 `instrument-principle-animation`：WorkBuddy 的技能标识要求 ASCII 小写连字符，避免安装与校验失败；`display_name` 已改为本仓库的完整中文名。

## 核心方法

这个 Skill 沉淀的不是“动画页模板”，而是实际用于 79 台仪器的拆解顺序：

1. 锁定仪器身份、机型、别名和白名单键。
2. 盘点已有 teardown / immersive / VIS / VR / gallery 入口。
3. 只认三类结构依据：实物拆机照、教材内部结构图、可引用公开链接。
4. 抽真实部件清单，每个部件绑定证据或标记为教学示意。
5. 写排除清单，主动排除相似机型和错误机制。
6. 抽 4–5 条定量链，写清公式、变量、来源和数值类别。
7. 先写 `state(u)` 契约，再写页面。
8. 分配模块 id 专属前缀，与已上线全台做 `startsWith` 零交集检查。
9. 模板可共用，模型不可共用；完成一台、验一台、挂一台。
10. 同步台账、总览、白名单、门禁与部署记录。

完整十一大步见 [`references/79台仪器工作原理拆解SOP.md`](references/79台仪器工作原理拆解SOP.md)。

## 目录结构

```text
.
├── SKILL.md
├── README.md
├── references/
│   ├── 79台仪器工作原理拆解SOP.md      # 核心：逐台拆解 SOP
│   ├── 79台口径与资产地图.md            # 79/73/16/18 分层口径
│   ├── state-u规范.md                   # 单一状态机规范
│   └── 素材准入与数值标注.md            # 三类依据与三类数值
├── assets/
│   └── teardown-template.html           # 结构拆解页骨架
└── scripts/
    ├── new_instrument_breakdown.py      # 生成单机拆解工作表（md + json）
    ├── audit_instrument.py              # 审计单台仪器资产层级
    └── verify_instrument_animation.py   # 单页动画门禁验收
```

## 安装到 WorkBuddy

将本仓库复制到用户级 Skill 目录即可：

```bash
git clone <本仓库地址> yijianclass-仪器工作原理-skill
cp -R yijianclass-仪器工作原理-skill ~/.workbuddy/skills/instrument-principle-animation
```

Windows PowerShell：

```powershell
git clone <本仓库地址> yijianclass-仪器工作原理-skill
Copy-Item -Recurse -Force .\yijianclass-仪器工作原理-skill "$env:USERPROFILE\.workbuddy\skills\instrument-principle-animation"
```

安装后建议新开会话，再触发 Skill。

## 使用示例

直接对 WorkBuddy 说：

```text
用 instrument-principle-animation 拆解 no.46 干式生化分析仪
```

或：

```text
按 79 台那套规范，给血气分析仪补一个 single-input 工作原理页
```

先生成拆解工作表：

```bash
python scripts/new_instrument_breakdown.py \
  --no 46 --name "干式生化分析仪" --model "VITROS 350" \
  --category 生化 --prefix vi --batch sample \
  --output "no46-breakdown.md"
```

## 硬红线

- 不共用：每台按本机真实结构拆，禁止族模板复用。
- `instrument-profiles.json` 只是站内整理稿，不作为结构依据。
- 外观照和单纯原理图不计入真机结构依据。
- 所有动态元素必须来自同一个 `state(u)`。
- 数值必须落入“公开资料值 / 教学标称值 / 教学示意几何”三类之一。
- 教学页不上传数据、不计分、不写成绩。
- 对外表述必须区分：79 台都有结构拆解页；VIS 16 台；真机 VR 18 台。不能说“79 台都有等价动画视频”。

## 校验状态

发布前已通过：

- Skill 结构校验：通过。
- 单机拆解工作表脚本：自测通过（Markdown + JSON 输出）。
- 79 台资产审计脚本：实测 `__STRUCT_READY=79 / __VIS_READY=16 / __VR_READY_IDS=18`。
- 动画门禁脚本：黄金样本 `bloodgas-teardown.html` 实测 9/9 通过。

## 来源

从刘博士《临床检验仪器与技术》智慧教改项目的长期实践中沉淀，尤其参考 79 台真实结构拆解批次、核心 10 台与后续多批代表仪器的实施记录。
