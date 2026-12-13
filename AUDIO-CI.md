# 红果音效版 · GitHub Actions 自动构建套件

用你自己的 GitHub 仓库，让 CI 自动把「音效增强」打进上游最新源码并发布 APK；App 内置的更新入口指向你的仓库，之后上游更新你只需在手机上点“检查更新”，不需要我再打包。

## 它能做到什么 / 做不到什么

能做到：
- 上游一有提交，CI 自动同步 + 打音效补丁 + 编译 + 用固定密钥签名 + 发 Release；
- App 检查更新时读你仓库的 `update.json`，下载、校验、覆盖安装（同签名，数据保留）；
- 上游和补丁都没变化时自动跳过，不会每天刷版本号。

做不到：
- 代码级改动无法“热应用”，每次仍需安装一次 APK（这是 Android 的规则）；
- 上游改到我们动过的 6 个文件时，补丁可能冲突，CI 会失败，需要我重做一版补丁。

## 目录

```
.github/workflows/audio-build.yml   # CI 流程
audio-enhance.patch                 # 音效补丁（6 个文件）
scripts/make_update_manifest.py     # 生成 update.json
keystore/hongguo.keystore           # 签名密钥（切勿上传到公开仓库！）
keystore/README.txt                 # 密钥说明
.gitignore                          # 忽略 keystore
```

## 一次性配置（约 10 分钟）

### 1. 建一个公开仓库
- 可以直接 Fork `OOIUa/hongguo-android`，也可以新建空仓库；
- **必须是 Public**：App 是匿名请求 `releases/latest/download/update.json`，私有仓库下载不了。

### 2. 上传套件文件
把本目录下的 `.github/`、`audio-enhance.patch`、`scripts/`、`.gitignore` 传到仓库根目录。
**不要上传 `keystore/`**（`.gitignore` 已忽略，但仍请确认）。

### 3. 添加 4 个 Secrets
仓库 → Settings → Secrets and variables → Actions → New repository secret：

| 名称 | 值 |
|---|---|
| `KEYSTORE_BASE64` | 本地 `keystore/hongguo.keystore` 的 base64 单行文本 |
| `KEYSTORE_PASSWORD` | 见本地 `keystore/README.txt`（未上传） |
| `KEY_ALIAS` | `hongguo`（别名不是秘密） |
| `KEY_PASSWORD` | 见本地 `keystore/README.txt`（未上传） |

生成 base64：
- Windows PowerShell：
  ```powershell
  [Convert]::ToBase64String([IO.File]::ReadAllBytes("keystore\hongguo.keystore")) | Set-Content keystore.b64
  ```
- macOS / Linux：
  ```bash
  base64 -w0 keystore/hongguo.keystore > keystore.b64
  ```

> 这把密钥和你现在装的 `红果短剧_0.9.2_音效增强版.apk` 是同一把（证书 SHA-256 `3f7a4c8b…`），所以 CI 出的包可以**直接覆盖安装**，不用卸载、数据保留。
> 如果你换成自己新生成的密钥，就必须先卸载现有音效版再装，且之后只能用新密钥的包更新。

### 4. 启用 Actions
- 仓库 → Actions 标签页 → 如果提示，点 “I understand my workflows, go ahead and enable them”；
- 左侧选「音效版自动构建」→ 右侧 “Enable workflow”；
- Fork 仓库的**定时任务默认是关闭的**，需要这样手动启用一次。

### 5. 手动跑第一次
Actions → 音效版自动构建 → Run workflow → Run。
约 5–8 分钟，产物在 Releases 里：`hongguo-audio.apk`、`update.json`、`SHA256SUMS.txt`。

## 安装与之后的更新

1. 第一次：下载最新 Release 里的 `hongguo-audio.apk` 安装（会覆盖现有音效版，数据保留）；
2. 之后：App →「我的」→「关于软件」→「检查更新」，它会读
   `https://github.com/<你的账号>/<仓库名>/releases/latest/download/update.json`；
3. 上游有更新时，CI 每天 04:00（北京时间）自动检查一次，也可以随时手动 Run workflow。

> 注意：你现在装的 0.9.2 音效版里，更新地址还写着官方仓库，所以第一次必须先手动装一次 CI 出的包；装完之后更新地址就变成你的仓库了。

## 版本号规则

- `versionCode = 1000000 + GitHub Run Number`（保证永远大于已装版本）
- `versionName = 上游版本-audio.<Run Number>`，例如 `0.9.3-beta.4-audio.7`
- 上游没变化时 workflow 会对比 Release 描述里的 `upstream=<sha> patch=<sha>` 指纹并跳过

## 常见问题

**构建失败在“拉取上游源码并打音效补丁”**
上游改了 `VideoPlayer.kt` / `HongguoViewModel.kt` / `MyScreen.kt` / `TvFeed.kt` / `build.gradle.kts` 中我们动过的位置。把失败日志发我，我重做补丁（只改 `audio-enhance.patch`，workflow 不用动）。

**Release 里没有 update.json**
确认 workflow 最后一步“发布 Release”成功，且 Release 不是 draft/prerelease；App 读的是 `releases/latest/download/update.json`。

**App 提示“更新包签名与当前应用不一致”**
说明你装的还是旧包（官方或旧密钥）。装一次 CI 的包即可对齐。

**想固定在上游某个版本**
把 workflow 里 `git clone --depth 1 https://github.com/OOIUa/hongguo-android.git src` 改成 `git clone --depth 1 --branch v0.9.3 https://github.com/OOIUa/hongguo-android.git src`（需该 tag 的源码与补丁兼容）。

## 安全

- `keystore/hongguo.keystore` 是**私钥**，只放在本地和仓库 Secrets 里，不要提交、不要发群；
- 一旦泄露，别人可以签出能覆盖安装你 App 的包。泄露后请换密钥（需卸载重装）。
