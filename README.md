# Grand Luxury Tree v17.6 · 红粉版 · 完全离线版

基于 [Hwescon/christmas-tree-v17.6](https://github.com/Hwescon/christmas-tree-v17.6) 改造。
仍是**单文件应用**（`index.html`），但**所有第三方依赖已本地化** —— 运行时不再需要任何外网。

---

## 一、这一版解决了什么

| # | 需求 | 状态 |
|---|------|------|
| 1 | 开场：种子掉落 + 螺旋炫彩 + 生长成树 | ✅ |
| 2 | 红粉色调 + 挂球 + 玫瑰金灯带 | ✅ |
| 3 | 手势冲突（想聚合却触发了抓图） | ✅ 算法层修复 |
| 4 | 本地部署 + 塞祝福卡 + 分享链接 | ✅ 零后端 |
| 5 | **依赖本地化（断网可用）** | ✅ 本轮新增 |
| 6 | **公网 HTTPS 分享链接** | ✅ 本轮新增 |

---

## 二、依赖本地化

### 目录结构（26.5 MB，全部随包发布）

```
index.html                 主应用（98 KB）
vendor/
  three/pkg/build/three.module.js          1.24 MB   three@0.160.0
  three/pkg/examples/jsm/...                30 KB    后处理 + 环境（9 个文件，按依赖闭包裁剪）
  tasks-vision/pkg/vision_bundle.mjs       861 KB   @mediapipe/tasks-vision@0.10.3
  tasks-vision/pkg/wasm/*.wasm             17.2 MB  SIMD + 非 SIMD 两套
  models/hand_landmarker.task              7.46 MB  手势模型
  fonts/*.woff2 + fonts.css                101 KB   5 款字体（latin 子集）
tools/cloudflared.exe                       55 MB   公网隧道工具（可选）
```

### 顺手修掉的一个原项目 bug

原代码把 Google Fonts 的 `@import` 写在了 `body {...}` **之后**：

```css
body { ... }
#canvas-container { ... }
@import url('https://fonts.googleapis.com/css2?...');   ← 违规位置
```

按 CSS 规范，`@import` 必须出现在所有其他规则之前，**浏览器会直接忽略这条规则**。
也就是说 Cinzel / Great Vibes / Monoton / Abril Fatface / Ma Shan Zheng **一次都没生效过**，
标题一直是系统默认字体在顶替。

本版把本地字体规则挪到了 `<style>` 的**第一行**，字体这才真正加载。

> 字体只打包了 **latin 子集**（5 个 woff2 共 101 KB）。中文标题会回退到系统楷体
> （`KaiTi` / `STKaiti` / `楷体`）。若要完整中文书法字体，Google 把 Ma Shan Zheng 拆成了
> 92 个分片，全量打包要多约 2 MB 且多 92 个请求，权衡后没做。

### 验证方式

用 `--host-resolver-rules` 把**所有 DNS 解析指向失败**（只放行 127.0.0.1），
模拟完全断网：

```
MAP * ~NOTFOUND, EXCLUDE 127.0.0.1
```

结果：页面正常加载，MediaPipe wasm 从**本地路径** `/vendor/tasks-vision/pkg/wasm/vision_wasm_internal.js`
成功启动（`Graph successfully started running.`），无 JS 报错。
渲染耗时从 58 秒（等 CDN）降到 **1 秒**。

⚠️ **副作用**：依赖现在在本地，`file://` 双击打开**彻底不能用**了
（ES module 的 CORS 限制，`file://` 下无法 import 本地相对路径模块）。**必须走 http。**

---

## 三、gzip 静态服务器（`server.py`）

标准 `python -m http.server` 不压缩，首屏要下 18.1 MB。`server.py` 加了 gzip：

| 文件 | 原始 | gzip | 比例 |
|------|------|------|------|
| vision_wasm_internal.wasm | 8.69 MB | **2.69 MB** | 31% |
| hand_landmarker.task | 7.82 MB | **5.83 MB** | 75% |
| three.module.js | 1.27 MB | **259 KB** | 20% |
| vision_bundle.mjs | 881 KB | **116 KB** | 13% |
| **运行时合计** | **18.1 MB** | **8.5 MB** | **-53%** |

同时保证 MIME 正确：`.mjs` → `text/javascript`、`.wasm` → `application/wasm`
（ES module 和 WASM 加载都依赖这个）。

```powershell
python server.py 8123 0.0.0.0
```

> Python 3.14 自带的 `http.server` 已认识这两个 MIME，但**没有 gzip**。

---

## 四、本地部署

### 方式 A：双击 `start.cmd`

本地服务 + 自动开浏览器，并打印手机可用的局域网地址。

### 方式 B：手动

```powershell
cd <本目录>
python server.py 8123 0.0.0.0
start http://127.0.0.1:8123/
```

> Python 3.14 的 `mimetypes` 认识 `.mjs` → `text/javascript` 和 `.wasm` → `application/wasm`，
> 所以标准 `http.server` 就能正确服务 ES module 和 WASM，**不需要自定义服务器**。
> （Python 3.12 及更早版本可能需要自行加 MIME 映射。）

---

## 四、公网 HTTPS（分享给朋友）

### 方式 A：`start-https.cmd` —— 已实测可用 ✅

一键做两件事：起本地服务 + 建立 SSH 隧道，输出一个 `https://xxx.app.lhr.life` 链接。

实测输出：

```
db5810936bd589.app.lhr.life tunneled with tls termination, https://db5810936bd589.app.lhr.life
```

- ✅ 真正的 https → **手机上手势可用**（安全上下文）
- ✅ **无密码拦截页**，朋友点开直接进
- ⚠️ 域名会周期性轮换，断了重跑脚本即可
- ⚠️ 电脑必须保持运行

手动等价命令：

```powershell
python server.py 8123 127.0.0.1
ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=NUL -o ServerAliveInterval=30 -R 80:127.0.0.1:8123 nokey@localhost.run
```

### 方式 B：cloudflared（已安装，但本机被挡）

```powershell
tools\cloudflared.exe tunnel --url http://127.0.0.1:8123
```

⚠️ **本机实测失败**：`api.trycloudflare.com` 被本机 DNS 解析到 `127.0.0.1`（出口白名单拦截），
报 `dial tcp [::1]:443: connectex: No connection could be made`。
换网络环境（手机热点等）再试，或换用方式 A。

### 方式 C：localtunnel（备用，有密码页）

```powershell
npx localtunnel --port 8123
```

实测可用（`https://xxx.loca.lt`），但首次访问会弹 "Tunnel Password" 页，需要填隧道出口 IP，
朋友得手动输一次。**体验不如方式 A。**

### 方式 D：GitHub Pages（永久方案，推荐长期用）

```powershell
cd <本目录>
git init
git add .
git commit -m "red-pink offline v17.6"
git branch -M main
git remote add origin https://github.com/<你的账号>/<仓库名>.git
git push -u origin main
```

仓库 **Settings → Pages** → Source 选 `main` 分支 `/ (root)` → 保存。
访问 `https://<账号>.github.io/<仓库名>/`。

⚠️ 整个仓库约 **82 MB**（vendor 26.5 MB + tools 55 MB 的 cloudflared）。
GitHub 单文件限制 100 MB、仓库建议 < 1 GB，所以能传，但 `tools/cloudflared.exe` 建议别提交。

---

## 五、祝福卡与分享链接

### 用法

1. 左下角「资源管理」→ **祝福卡**
2. 写祝福语、署名、挑配色 → **添加祝福卡**
3. 场景里多出一张立体卡片，**直接点它**看内容
4. 点 **复制分享链接** → 链接已进剪贴板

### 原理

祝福内容编码进 URL 的 **hash**（`#b=<base64url>`）：

```
https://db5810936bd589.app.lhr.life/index.html#b=eyJ2IjoxLCJ0IjoiTWVycnkiLCJzIjoiQ2hyaXN0bWFzIiwiYyI6...
```

- hash **不会发给服务器** → 纯静态、零后端
- 朋友打开 → 祝福语、署名、配色、字幕自动还原，卡片出现在树上，可点可交互
- 卡片同时存本机 IndexedDB（`cards` 表），刷新不丢

### 限制

| 限制 | 说明 |
|------|------|
| 链接是快照 | 朋友看到的是你生成链接那一刻的内容；改了祝福语要重新生成链接 |
| 朋友不能回写祝福 | 只能看和交互。要收集朋友的祝福需要后端 |
| 隧道域名会变 | 用 GitHub Pages 才是永久链接 |

---

## 六、URL 参数

| 参数 | 作用 |
|------|------|
| `?grow=0` | 跳过开场动画，直接显示完整树 |
| `?grow=1` | 强制播放开场动画（默认只首次访问播一次） |

---

## 七、已验证 / 未验证

**已实测通过：**
- 构建产物 `node --check` 通过；构建产物中**已无任何外部 URL**
- **断网测试**：DNS 全解析失败下页面正常加载，MediaPipe wasm 从本地路径启动成功，无 JS 报错
- 隧道测试：`index.html` / `three.module.js` / `UnrealBloomPass.js` / `fonts.css` 经公网 HTTPS
  均 200，且 **MIME 正确**（`text/javascript` / `text/css` / `text/html`）
- 红粉主题 / 玫瑰金灯带 / 挂球 / 开场螺旋 —— 渲染截图确认
- 分享链接 encode→decode **逐字节往返一致**（含中文），URL-safe base64，hash 正则提取正确
- 18 项功能点存在性检查全部通过

**未在真实设备验证：**
- 手势实际手感（需真人手在摄像头前试）
- 祝福卡 3D 点击命中区域
- iOS Safari 表现

---

## 八、仍然存在的问题（继承自原项目）

- **没有加载超时兜底**：万一某个本地资源 404，页面会永远停在 `SYSTEM INITIALIZING`
- **无 `window.onerror` 全局兜底**
- **`URL.createObjectURL` 从不 `revokeObjectURL`** → 反复上传照片/音乐会泄漏
- **照片以 base64 dataURL 存 IndexedDB**（比二进制膨胀约 33%）
- **两个 rAF 死循环永不停**（`renderWebcamPreview` / `predictWebcam`），无摄像头时也在跑
- **`importmap` 里没有 SRI**，不过现在全本地了，风险已消除
- 无 LICENSE（仓库层面）
