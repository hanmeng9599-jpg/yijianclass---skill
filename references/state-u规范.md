# state(u) 单一状态机规范

## 一、核心定义

`u ∈ [0,1]` 表示仪器完成一次测量周期的相对进度。整个页面的每一个动态元素——零件位姿、传感器信号、校准曲线点、仪表读数、高亮部件、说明文字——都必须是 `u` 的纯函数。

平台原文表述（写进页面顶部说明）：
> "唯一输入 `state(u)` 同源驱动零件位姿 / 传感器信号 / 校准曲线 / 仪表 / 核算卡。没有独立编排的动画轨。"

## 二、标准骨架

```js
function state(u) {
  u = Math.max(0, Math.min(1, u));          // 钳位
  var N = PHASES.length;                     // 相位数
  var p = u * N;                             // 连续相位
  var phase = Math.min(N - 1, Math.floor(p));// 当前相位
  var local = p - phase;                     // 相位内进度 [0,1]

  return {
    u: u,
    phase: phase,
    local: local,
    parts: {
      inlet:    lerpPose(PARTS.inlet.home,  PARTS.inlet.work,  smooth(local)),
      pump:     lerpPose(PARTS.pump.home,   PARTS.pump.work,   smooth(local)),
      detector: lerpPose(PARTS.detector.home,PARTS.detector.work,smooth(local))
    },
    signal:  sensorSignal(u),                // 由公式算，不预存数组
    curve:   { x: conc(u), y: signal(u) },   // 校准曲线上的当前点
    meters:  { absorbance: A(u), conc: conc(u) },
    chips:   chipsForPhase(phase)
  };
}

function smooth(t){ return t*t*(3-2*t); }    // 可选缓动，仍是 u 的纯函数
```

## 三、六条写法规则

1. **纯函数**：相同 u 永远返回相同结果；不得读 `Date.now()` / `Math.random()` / 全局变量的可变状态。
2. **相位用 u 分段**：`phase = floor(u*N)`，边界由 u 决定，不用 `setTimeout` / `animationend` 事件推进相位。
3. **量从公式来**：信号、读数、曲线点由页面上写明的公式计算（如 `A = εbc`、`E = E⁰ + (2.303RT/nF)·lg a`），禁止硬编码一串读数轮流播放。
4. **手算可复核**：验收时取 u=0.37，按页面公式手工算一遍 `meters`，必须与屏幕一致。做不到就是没实现单输入。
5. **渲染层只读**：渲染函数在每帧/每次 u 变化时调用 `state(u)` 并应用结果；渲染函数本身不改状态。
6. **相位边界闭合**：u=0 与 u=1 都要有定义且行为合理（通常 u=1 对应报告输出完成）。

## 四、常见错误（必须避免）

| 错误 | 表现 | 修法 |
|---|---|---|
| 独立动画轨 | CSS `@keyframes` 各自跑，零件与读数不同步 | 全部删掉，改由 `state(u)` 输出 |
| 硬编码读数 | `readouts = ['0.12','0.35',...]` 按 index 播 | 改成 `A(u)` 公式计算 |
| 事件推进 | `setTimeout(advance, 120)` 改相位 | 相位只由 u 决定，定时器只改 u |
| 预录帧 | 一串 PNG 轮播 | 改 SVG/DOM 实时绘制 |
| 双份真相 | 3D 用一套状态、SVG 用另一套 | 统一读取同一个 `state(u)` 返回值 |

## 五、语音驱动的 u 映射

二维（`hplc-voice-drill.html` 口径）：
```js
var d = voAudio.duration;
var denom = (isFinite(d) && d > 0) ? d*1000 : fallbackMs;  // chunked mp3 无 duration
var frac = Math.min(1, voAudio.currentTime*1000/denom);
var u = (from + frac*(to-from));                            // 映射到本段 u 区间
```

三维（`hplc-voice-autodissect.html`）：每组音频 `onended` → 推进下一组，替换旧的 3.6 秒抢翻页逻辑。

失败路径三条硬约束：
1. 音频失败 → `zh-CN` TTS → 再失败按字数定时推进；但失败路径本身**不得推进相位**。
2. `__nzrFinish(tok)` 必须校验 token，token 不匹配直接 return。
3. `onend` 距本步开始 ≥2 秒才允许提前推进；切步 `__nzrCancel()` 递增 token 作废旧回调。
4. `onloadedmetadata` 用真实 `duration+1800ms`，取消 14 秒封顶。

## 六、验收取点建议

至少测 5 个点：`u = 0, 0.25, 0.37, 0.75, 1`。其中 0.37 是手算复核点。
检查：零件位姿是否连续、读数是否随公式变化、相位高亮是否与 u 一致、u=1 是否闭环。
