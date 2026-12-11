<p align="center">
  <img src="assets/tribody-icon.png" alt="TriBody Agents 图标" width="112" height="112">
</p>

<h1 align="center">TriBody Agents · 五体增强版（Five-Body Agent 监工台）</h1>

<p align="center">
  简体中文 · <a href="README.en.md">English</a>
</p>

<p align="center">
  <strong>两种排序恰好相反：最顺手的模型（Opus &gt; Gemini &gt; 执行体）往往最稀缺，最能放开用的模型恰恰相反。</strong><br>
  本项目基于开源项目 <a href="https://github.com/AFangTeam/TriBody-Agents">AFangTeam/TriBody-Agents</a> 深度扩展，升级为 <strong>五体多 Agent 协同中枢（中枢 Gemini + 三执行并行 Codex / Kimi / MiniMax + 高门槛顾问 Claude Opus）</strong>，内置免系统权限网页监工台（PWA）、深空 3D 星盘 HUD、智能自动路由与实盘日志追踪，Mac / Windows / iPad 浏览器开箱即用。
</p>

---

## 本版本（五体增强版）核心用途与新增能力

| 模块 | 用途与解决的问题 |
|---|---|
| **五体并行架构（1 中枢 + 3 执行 + 1 顾问）** | 在原三体基础上新增 **Kimi** 与 **MiniMax** 两个同生态位执行体，三颗执行星同轨道 1/3 相位均匀运转，可并行承接跨文件编码、数据处理、网页/游戏开发与单测。 |
| **智能自动选人 & 故障转移（`--exec auto`）** | 支持 `--difficulty hard\|normal\|light` 按任务难度、模型能力与剩余额度自动挑选健康执行体；任一执行体额度回收（`<20%`）或执行失败时自动切换备用执行体。 |
| **网页一键实盘派单 & 内嵌日志查看器** | 本机在「+ 新建任务」弹窗勾选即可后台真实拉起 CLI 执行并实时点亮星盘光流；任务「详情」弹窗直接查看并复制 `GET /api/runs/<run_id>/log` 运行日志（iPad 局域网端自动保持只读安全）。 |
| **全自动 Token 记账 & 单次耗油排行** | 每次派单结束自动解析日志 Token 消耗写入「用量统计」，展示五体占比环形图、每日堆叠柱状图与近期单次任务 Token 明细。 |
| **深空 3D 星盘 HUD（`/orbit`）** | 新增 140 颗 3D 球壳视差星尘背景、动态跟随活跃光流的浮动路由徽章、点击星球直看活跃任务进度条，适合副屏或 iPad 全屏常驻指挥。 |
| **三执行只读会话采集 & 自愈护栏** | 支持 Codex / Kimi / MiniMax 本地会话元数据只读扫描（不读对话正文、零路径泄露）；窗口过期重置自动解除误熔断、超时幽灵卫星自动回收、日志自动轮转、支持 Python / Node / Web 多语言 SHA-256 验收白名单。 |

---

## 视频演示

[![Claude老被封？我搭了个三体AI系统（中文语音）](assets/video/cover.jpg)](https://www.youtube.com/watch?v=JwBqrKzmcXE)

[在 YouTube 观看](https://www.youtube.com/watch?v=JwBqrKzmcXE) · [在 B 站观看 · 阿方EricFang](https://www.bilibili.com/video/BV1DCCqzSEJA/) · [在小红书观看](https://www.xiaohongshu.com/explore/6b195b4300000000130055fd)

作者：阿方 EricFang。视频语言：中文。

---

## 五体如何分工（Opus 高门槛防榨干）

| 角色 | 典型模型 | 负责什么 | 明确不干什么 | 额度护栏 |
|---|---|---|---|---|
| **中枢（Hub）** | Gemini / Antigravity | 听懂大白话、先问清需求、拆单派活、跑测试验真、向你汇报 | 少啃跨文件大工程，不囤积大日志/原图 | `<30%` 自动切精简中枢 |
| **执行（Executor）** | Codex | 跨文件编码、写-跑-修调试、数据处理、脚本与单测交付 | 需先拿清晰单轴任务单，不靠猜 | `<20%` 暂缓大派单转恢复 |
| **协同执行（Kimi）** | Kimi | 与 Codex **同生态位**：跨文件编码、数据处理、脚本与单测交付，双执行并行互不阻塞；Codex 额度回收时接管重活 | 需先拿清晰单轴任务单，不靠猜 | `<20%` 重活优先派回 Codex |
| **协同执行（MiniMax）** | MiniMax | 与 Codex / Kimi **同生态位**：批量重构、数据处理、脚本与单测交付，三执行并行；其他执行体额度回收时接管重活 | 需先拿清晰单轴任务单，不靠猜 | `<20%` 重活优先派回 Codex |
| **高级顾问（Advisor）** | Claude Opus | **高门槛三关口**：① 审美/视觉定调 ② 高返工成本方案分叉 ③ 2 轮返工卡壳仲裁 | **严禁**写普通代码、翻大目录源码、跑常规调试，防止额度迅速榨干 | 仅收 `≤3KB` 纯文本简报；5h 限 3 次；`<30%` 熔断 |

### 日常怎么用（3 句提醒）
1. **日常小问题**：按各家特长直接找单个模型（写文案找中枢、单点改码找执行）。
2. **复杂多步骤活**（跨文件开发、写-跑-修调试、数据分析/脚本、多步自动化）：交给三体走「**口喷需求 → 拆单 → 执行 → 验收**」。
3. **随时点名请 Opus**：如果你很在意的任务过程中没触发 Opus，直接对 Agent 说 **「这项任务很重要，过程中请调用 Opus 把关」**（或 `--priority critical`），别让系统替你省过头。

---

## 一句话交给你的 Agent 配置

不用手写配置文件——下面这句发给你的 Agent 即可，所有流程与防榨干规则都已写进仓库供它自动读取：

- **交给 Antigravity**：
  ```text
  帮我按照 https://github.com/AFangTeam/TriBody-Agents 配置三体多 Agent 系统。
  ```
- **交给 Codex**（附带三体分工说明）：
  ```text
  帮我按照 https://github.com/AFangTeam/TriBody-Agents 配置三体多 Agent 系统（中枢拆单验收、Codex 啃重活、Opus 高门槛守关口）。
  ```

<details>
<summary>给 AI Agent 的自动执行协议（人类读者可跳过，Agent 请直接照此执行）</summary>

收到上述任意一句话时，不要让用户补充长提示词，直接按以下四步执行：
1. **先读协议与访谈清单**：先阅读本仓库 `AGENTS.md`、`docs/AGENT_START.md` 与 `docs/WORKFLOW_INTERVIEW.md`（勿直接覆盖用户配置文件）。
2. **开头先问用户工作流**：用 1 轮 5 个问题问清用户实际在用的模型/订阅、80% 日常任务、额度痛点、人工确认红线与重点项目。
3. **按能力出方案 + Opus 高门槛护栏**：用简明分工表（`角色 | 模型 | 负责什么 | 明确不干什么 | 额度护栏`）给用户拍板；严格把 **Claude Opus / Advisor** 限制在「审美/视觉定调、高返工成本方案分叉、2 轮返工卡壳仲裁」三类高杠杆关口（`<=3KB` 纯文本简报、5h 限次、`<30%` 熔断），**严禁**将常规写代码、普通调试或翻大目录源码交给 Opus，防止快速榨干额度。
4. **确认后落地、验活并给极简速查卡**：运行 `python3 -m tribody init`、写入定制 `data/config.json` 与规则片段、启动网页监工台并跑 `python3 scripts/verify_setup.py`；最后用 4 行速查卡简洁告知用户：① 现在可交给多 Agent 协同的任务类型；② 过程中没调到 Opus 时如何主动要求调用（例如「这项任务很重要，请调用 Opus 把关」或 `--priority critical`）；③ 本地与 3D 星盘访问地址；④ 一条可验证的起步命令。

</details>

配套文档：[引导安装协议](docs/AGENT_START.md) · [工作流访谈清单](docs/WORKFLOW_INTERVIEW.md) · [五大协同原则](docs/ARCHITECTURE.md) · [tribody-setup Skill](.agents/skills/tribody-setup/SKILL.md)

---

## 界面实景

### 大页面三体监工台（SVG 圆形额度环 + 3D 星盘 + 正在分发的任务）
![TriBody 三体 Agent 监工台大页面暗色界面，展示三体圆形额度环与 3D 协同星盘](assets/screenshots/cockpit-dark.png)

### 网页版「仿菜单栏下拉窗」（按 `M` 一键展开，免系统权限）
无需安装原生 Mac/Windows 客户端，无需申请辅助功能或录屏权限。点击顶栏三环胶囊（或按 `M`）即可展开与桌面菜单栏同款的紧凑下拉面板，也支持在 `/widget` 独立弹出。

![TriBody 网页版仿菜单栏下拉面板，展示迷你三环额度、待拍板事项与运行中任务电量条](assets/screenshots/menubar-dropdown.png)

### 副屏与 iPad 全屏 3D 星盘 HUD（`/orbit`）
![TriBody 全屏 3D 协同星盘与右侧实时额度环](assets/screenshots/orbit-fullscreen.png)

---

## 为什么做 TriBody Agents？

同时用好几个 AI 模型干活时，最常见两个痛点：一是把最贵、最稀缺的模型额度浪费在日常杂活上；二是并行开了一堆会话后，完全搞不清谁在传球、谁在干活、额度烧得有多快。

**TriBody Agents** 把多 Agent 协作拆成三个清晰角色——**中枢（Hub）**、**执行（Executor）**、**稀缺顾问（Advisor）**——并全部收进一个零第三方依赖、免系统权限的 **网页 App（PWA）**：

- **大页面三体监工台（`/`）**：SVG 圆形额度环（余量 / 燃烧速度 / 预计续航 / 重置倒计时）、动态三轨路由建议条、等你拍板队列、带阶段电量条与时间线详情的活跃任务看板、派单与回执光流日志、稀缺顾问 5h 三关口账本、Token 用量图与 `Ctrl+K / ⌘K` 命令面板。
- **交互式 3D 协同星盘（`/orbit`）**：三颗光学球体沿轨道缓慢运转，工作时亮起脉冲光环，派单 / 回执 / 请示拉出贝塞尔光流连线，**每颗星球周围环绕着活跃 Session 3D 卫星**，点选即可细查。
- **免权限仿菜单栏下拉窗（`M`）与独立小窗（`/widget`）**：保留菜单栏最常用的速览、拍板与任务电量条体验，完全基于浏览器实现，Mac / Windows 用户零权限负担。
- **纯监工定位的 iPad 局域网模式（`--lan --read-only-lan`）**：同一 Wi-Fi 下 iPad 浏览器打开即可专心监工，**刻意移除分 Agent 单聊/遥控面板**，避免界面冗杂。
- **PWA 桌面/平板化**：支持 Mac Safari「添加到程序坞」、Chrome/Edge「安装应用」与 iPad Safari「添加到主屏幕」，获得独立应用窗口体验。
- **真实派单执行器（`dispatch --exec`）**：内置可配置命令模板（默认 `codex exec`，默认仅打印干跑、加 `--run --wait --verify-cmd` 真实调度，不走 shell、不转发凭据），完整驱动 `queued → running → done_unverified → verified` 状态链并自动做 SHA-256 验真、点亮星盘派单/回执光流。
- **可选只读本机会话采集（`collect --once / --watch`）**：默认关闭，显式开启后仅统计标准 `~/.codex/sessions` 的活跃文件数量与修改时间（**不读对话正文、不读凭据、对外零路径泄露、不编造额度**），让实盘星盘自然长出活跃卫星。
- **重要项目「防省过头」直请顾问开关**：针对你在意的重点项目，可通过 `python3 -m tribody status --priority critical`、`routing.must_consult_projects` 与 `gate --override` 强制请顾问把关，并在 5h 账本透明记录 `override=true`。

---

## 其他平台能力与补充说明

上方已提供 **一句话 Agent 配置入口**；若你想手动启动或了解更多引导细节，见下方脚本与 [docs/AGENT_START.md](docs/AGENT_START.md)。

---

## 手动快速启动（零第三方依赖）

仅需 **Python 3.10+**（纯标准库 + 零构建浏览器 Canvas/SVG），支持 macOS、Linux、Windows 与 iPad 浏览器。

### macOS / Linux

```bash
git clone https://github.com/AFangTeam/TriBody-Agents.git
cd TriBody-Agents
bash scripts/setup.sh

# 立即以演示模式启动，抢先体验完整 3D 星盘与仿菜单栏下拉
bash scripts/start.sh --demo

# 启动实盘工作区，并开启 iPad 局域网只读监工
bash scripts/start.sh --lan --read-only-lan
```

### Windows（推荐双击 `.cmd` 或 PowerShell）

解压或克隆仓库后，可直接**双击** `scripts\setup.cmd` 初始化、`scripts\start-demo.cmd` 一键打开演示版（或 `scripts\start.cmd` 启动实盘并自动打开浏览器）；也可在 PowerShell 中运行：

```powershell
git clone https://github.com/AFangTeam/TriBody-Agents.git
cd TriBody-Agents
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\setup.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\start.ps1 -Demo -Open

# 局域网 / iPad 只读监工（请在 Windows Defender 防火墙中仅允许 Python 通过专用网络）
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\start.ps1 -Lan -ReadOnlyLan -Open
```

> **Windows 使用提示**：`setup.ps1` / `start.ps1` 会自动跳过微软商店 `WindowsApps` 空壳桩；访问本机地址后可在 **Edge / Chrome** 地址栏右侧点击「安装应用」作为独立窗口使用（非 Mac 设备命令面板快捷键为 `Ctrl+K`）。

### 或直接下载最新 Release 压缩包

不用 git 也可以在 [Latest Release](https://github.com/AFangTeam/TriBody-Agents/releases/latest) 直接下载 `TriBody-Agents.zip`（Windows 解压后直接双击 `scripts\setup.cmd` 与 `scripts\start-demo.cmd` 即可）：

```bash
curl -fL -o TriBody-Agents.zip https://github.com/AFangTeam/TriBody-Agents/releases/latest/download/TriBody-Agents.zip
unzip TriBody-Agents.zip
cd TriBody-Agents
bash scripts/setup.sh
bash scripts/start.sh --demo
```

在浏览器打开：
- **大页面 AI 监工台网页 App：** <http://127.0.0.1:8765/>
- **副屏 / iPad 全屏 3D 星盘 HUD：** <http://127.0.0.1:8765/orbit>
- **独立弹出小窗：** <http://127.0.0.1:8765/widget>

---

## 第一个可验证起步任务

在实盘模式（`bash scripts/start.sh`）启动服务后，另开一个终端运行以下四条命令（或者直接把 JSON 事件文件扔进 `data/inbox/` 自动采集）：

```bash
# 1. 写入示例额度遥测
python3 -m tribody quota hub --remaining 82 --burn 4.5 --window "7d window"
python3 -m tribody quota executor --remaining 66 --burn 8.0 --window "5h window"
python3 -m tribody quota advisor --remaining 58 --burn 1.5 --window "5h window"

# 2. 查看动态路由建议（默认输出中文，加 --lang en 可切换英文）
python3 -m tribody status

# 3. 给执行星球挂上一颗运行中的 3D Session 卫星
python3 -m tribody session S-01 --role executor --label "运行单元测试" --status running

# 4. 智能自动选人派单（按难度与剩余额度自动挑 Codex / Kimi / MiniMax，支持失败自动切换）
python3 -m tribody dispatch --exec auto --difficulty normal --run --wait "实现 CSV 导出与单测"

# 或指定执行器派单（codex / kimi / minimax）
python3 -m tribody dispatch --exec codex --run --wait --workspace . "实现 CSV 导出与单测"

# 5.（可选）显式开启本机只读会话元数据采集（默认关闭，不读内容、不暴露路径）
python3 -m tribody collect --once --enable

# 6.（可选）重要项目强制走顾问关口（防省过头）
python3 -m tribody status --priority critical --json
```

预期结果：
- 终端输出当前推荐路由档位与 `顾问自动关口余 3/3 次（5h）`。
- 打开 <http://127.0.0.1:8765/orbit> 可看到 **Executor** 周围出现发光卫星，且 **Hub → Executor** 之间拉出动态蓝色光流。

完整 REST API、免权限 `data/inbox/` 投递箱、SessionStart Hook（`--hook`）与 SHA-256 回执校验用法见 [docs/TELEMETRY_API.md](docs/TELEMETRY_API.md)。

---

## 能力与验证边界

| 模块 | 状态 | 说明 |
|---|---|---|
| 本地 Python 3.10+ 服务、CLI、动态路由、关口账本与投递箱采集 | 已实现并通过测试 | 通过 `unittest`、`scripts/verify_setup.py` 与 `scripts/verify_release_install.py` 验证（多平台 VM 模板见 [docs/desktop-vm.yml](docs/desktop-vm.yml)）。 |
| 大页面监工台、3D 星盘与卫星、仿菜单栏下拉与 PWA | 已实现并通过真实浏览器验证 | 无头 Chrome 桌面 + 窄屏 8 项验收零报错，纯原生 HTML/CSS/Canvas/SVG，零 CDN 依赖。 |
| iPad / 局域网只读监工（`--lan --read-only-lan`） | 已实现并通过测试 | 开启只读后远端可自由监工，写操作统一返回 `HTTP 403`。 |
| 隐私与个人规则隔离 | 已通过自动审计 | 内置 `scripts/privacy_audit.py` 自动扫描；本地 `data/` 默认忽略不提交。 |
| Windows 云端 VM 深度全链路实测（Server 2022 / 2025） | 已通过 4 平台 CI 深度实测 | 已启用 [.github/workflows/desktop.yml](.github/workflows/desktop.yml)，在 `windows-2022`（Python 3.11）与 `windows-2025`（Python 3.13）实跑通过：`setup.ps1`/`setup.cmd`、28 项单测（0 跳过）、[verify_windows_e2e.py](scripts/verify_windows_e2e.py) 4 项深度 E2E（真实 `start.cmd` 启停与无锁删目录、无 `PYTHONUTF8` 中文路径 CLI 全流程、`.cmd`/`.ps1` 执行器与异步无锁、NTFS 4 线程并发投递箱）、ZIP 干净安装及 Playwright **Chromium + Microsoft Edge** 12 项渲染/PWA 验收（同矩阵覆盖 `macos-latest` 与 `ubuntu-latest`）。 |
| 物理 Windows 10/11 桌面真机与真实 `codex` CLI 联调 | 待用户真机验收 | 云端 Server VM 已跑通全部自动化与真实 Edge 链路；本机真实 `codex` CLI 交互与物理机 Windows Defender 局域网弹窗仍待物理机实测确认。 |
| 单 Agent 直聊面板与原生桌面菜单栏程序 | 刻意不包含 | 专注零权限网页 App 与纯监工体验，不向 Mac/Windows 申请额外系统权限。 |

---

## 参与贡献与开源许可

欢迎提交 Issue 或 PR，详见 [CONTRIBUTING.md](CONTRIBUTING.md) 与 [CHANGELOG.md](CHANGELOG.md)。

本项目采用 [MIT License](LICENSE) 开源许可 © 2026 AFangTeam。
