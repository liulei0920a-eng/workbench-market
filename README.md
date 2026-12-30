# 大星工作台社区插件目录

[English guide](README.en.md) · [提交 PR](https://github.com/liulei0920a-eng/workbench-market/pulls) · [反馈问题](https://github.com/liulei0920a-eng/workbench-market/issues)

[插件社区](https://github.com/liulei0920a-eng/workbench-market) 接收社区插件投稿。合并后需另行审核、签名和发布才会上架。下方命令均在本仓库根目录执行。

[浏览市场](https://liulei0920a-eng.github.io/workbench-market/) · [下载签名目录](https://raw.githubusercontent.com/liulei0920a-eng/workbench-market/gh-pages/catalog-v2.json) · [工作台](https://github.com/liulei0920a-eng/daxing-workbench)

工作台默认在进入插件市场时核验最新目录。也可在「社区目录与开发者」导入下载的签名目录。开发者只需 Python 3.9+ 和 Git，安装插件的用户无需安装 Python。

## 中英文双语交付要求 / Bilingual plugin requirements

每个新增或更新的插件必须同时提供简体中文（zh-CN）和英文（en）两个版本，功能、版本号和权限保持一致。交付前逐项核对以下内容。

- **界面与市场**。插件名称、介绍、按钮、表单、占位符、空状态、确认框、错误提示和权限说明均需覆盖两种语言。保留用户输入、文件路径、品牌名、ID、字段键、RPC 名和计算公式。
- **使用文档**。同时提供 README.md 与 README.en.md 并互链，或在同一份文档中提供完整的中文和英文两节。两版都写清安装、权限与数据去向、样例输入输出、失败处理和卸载。市场仅接收 JSON 的目录中不要混入文档，改在 PR 中提供双语说明或链接。
- **声明式 JSON**。当前清单的名称和标签是单个字符串，使用简短双语文案，如「毛利 / Margin」。不要添加未声明的 i18n 字段、改动 ID 或重复上架。严格遵守长度限制，用校验器检查。原生 UI 插件使用成对资源，在页面打开时读取 CurrentUICulture，必要时提供自己的语言切换控件。独立 worker 和后端不能假设与宿主共享语言状态。
- **验收**。切换中文和英文，分别测试正常、空输入、错误和窄窗口，核对文字截断、数据保留和结果一致性。PR 写明两种语言的实测结果和未测项。

Every new or updated plugin must ship in **Simplified Chinese (zh-CN) and English (en)** with the same features, version and permissions.

- Translate the listing, controls, fields, placeholders, empty states, confirmations, errors and permission explanations. Preserve user data, paths, brands, IDs, keys, RPC names and formulas.
- Link README.md and README.en.md or include two complete sections. Cover installation, permissions, data flows, examples, troubleshooting and removal. For JSON-only submissions, include both guides or links in the PR.
- A declarative manifest has single-string labels. Use compact bilingual copy such as “毛利 / Margin”. Respect length limits, validate the file and keep one ID. Do not add unsupported i18n properties. Native UI plugins should use paired resources and read CurrentUICulture on page creation. Provide an explicit switch as needed. Worker processes do not inherit live host language changes.
- Test both languages with valid, empty and invalid input and a narrow window. Verify layout, retained input and matching results. Report what you tested and any gaps in the PR.

## 在本机试用

带「导入插件」按钮的客户端可离线安装单个 JSON。无需账号或提交 PR。在「插件市场 → 开发者中心」先试跑[毛利模板](templates/profit.json)。默认利润应为 25 元，利润率为 25%，把售价改为 0 后应提示除零。开发者也能执行 `python3 registry.py validate --file templates/profit.json`，这里只校验格式。运行 `python3 registry.py capabilities` 可输出机器可读的能力清单。公开分享请使用「准备上架」，检查描述与默认值中没有真实数据。

## 第一个工具

假设 GitHub 用户名是 mylogin。在仓库根目录执行下列命令，将 mylogin 换成自己的小写用户名。

```sh
python3 registry.py new --id mylogin.title
python3 registry.py preview --id mylogin.title
python3 registry.py check
```

编辑 community/mylogin.title.json，把作者改为自己，设置名称、说明、分类和 limit。用两行样例「白色 纯棉 短袖」和「短袖 短袖」说明预期结果，第二行应提示重复词。preview 预览清单与权限，实际动作由工作台执行。新建分支提交这一个 JSON 文件，在 PR 中附示例和预期结果。不需要工作台源码、数据库或签名密钥。

| 动作 | 权限 | limit | 可用输入 |
| --- | --- | --- | --- |
| text.check | text.input | 1 到 500 | 按行输入标题 |
| text.count | text.input | 0 | 粘贴文案 |
| price.quote | numbers.input | 0 | 进价和毛利率，如 60 40 |
| images.inspect | images.metadata.selected | 0 | 文件选择器中选中图片的名称和尺寸 |
| form.calculate（API 2） | form.input | 0 | 表单、十进制计算和条件判断 |

前四项使用 API 1。ID 为「作者.工具」，两段各 2 到 31 个小写英文字母、数字或短横线，首字符为字母。daxing 保留给官方。其他用户名暂需联系维护者。API 1 上限 8192 字节，API 2 上限 32768 字节、24 个字段、64 个步骤，不允许重复键、额外字段、可执行脚本、URL 动作、RPC 或 DLL。更改规则必须提升三段数字版本号，不允许替换同版本内容。不同 API 请使用不同 ID。字段及长度以 registry.py 为准。

## PR 和发布

- PR 工作流用目标分支的校验器检查变更范围、作者命名空间、版本和权限差异。只接受 community 中普通文件。线上使用发布者命名空间。人审确认作者身份、描述准确、输入最小化、示例可复现与内容授权。禁止通过插件 PR 修改工作流。仓库维护、撤回及作者转让走维护者审核流程。
- 维护者从已审核的 main 生成静态目录。签名密钥离线保存，日常 PR 校验无需签名权限。发布前检查来源、变更范围和撤回记录。合并 PR 后由维护者签发，未签名的内容不会进入工作台。
- 目录有效期 30 天，过期前须用更高序号续签。发布到 gh-pages 后回读 catalog.json 和 catalog-v2.json 核验签名和摘要。签名目录包含完整 JSON 工具，静态站单独保留按版本命名的文件。历史版本也可在 Git 中查看。
- 例行下架经维护者审核删除条目，旧版已安装用户仍可继续用。紧急撤回要把详情页的 64 位大写清单摘要追加到 revoked.json，保留以前的撤回项，再签发更高序号的目录。客户端下次成功刷新后阻止使用或回退到问题版本。离线客户端无法即时接收撤回。
- 反馈使用插件详情中的「反馈」或仓库 Issues。请带上插件 ID、版本、系统和脱敏复现步骤。不要上传真实图片、配置、密钥或登录信息。

### 离线验收

```sh
python3 registry.py check --root ../proposed --base . --author mylogin
python3 registry.py release --key "$MARKET_TEST_KEY_FILE" --revision "$(date +%s)" --origin "liulei0920a-eng/workbench-market@$(git rev-parse HEAD)"
```

第二步只供拥有相应测试私钥的维护者执行，需 OpenSSL 及配套测试公钥。执行 `python3 registry.py audit --out dist`，再在相应测试客户端导入签名目录并安装。脱机目录未指定公开仓库时不生成外部链接。升级后验证回退与停用，确认宿主版本不变。

## 兼容、续签与恢复

- 一次签发生成两个目录，序号、来源、撤回列表和过期时间一致。catalog.json 仅含 API 1，供原版 2.0.1 使用。catalog-v2.json 包含 API 1 和 API 2。旧目录继续随每次签发更新，停止支持前需单独公告。严禁在旧目录添加新字段。
- 两个文件应在 gh-pages 同一次提交。发布后将该分支下载到单独目录，执行 `python3 -I registry.py audit --out ../deployed`，对照签发时的摘要。启用每日检查工作流后，签名失败、文件缺失、差异或有效期不足 7 天时，工作流会失败。维护者需订阅失败通知并手动续签。
- 如误发，保留所有撤回摘要并使用更高的序号重签。不要退回旧序号。计划换钥时先发布带新信任材料的客户端，旧客户端继续使用原公钥验证的旧渠道。切换前单独演练新渠道和迁移路径，当前客户端只有一个内置市场公钥。密钥泄漏时停止签发并通过可信客户端更新替换信任材料。
