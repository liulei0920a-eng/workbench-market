# Daxing Workbench · Plugin community

[简体中文](README.md) · [Browse the marketplace](https://liulei0920a-eng.github.io/workbench-market/) · [Desktop app](https://github.com/liulei0920a-eng/daxing-workbench) · [Plugin development guide](https://github.com/liulei0920a-eng/daxing-workbench/blob/main/docs/plugins.en.md)

Use the marketplace in Daxing Workbench to discover community tools. You can also download the [signed catalog](https://raw.githubusercontent.com/liulei0920a-eng/workbench-market/gh-pages/catalog-v2.json) and import it in the desktop app. Local templates are examples. Publishing requires a separate review and signature.

## Try a plugin

In the marketplace, open **Developer center**. Paste the contents of [profit.json](templates/profit.json) and preview it. At a price of 100 with costs of 60, 2 and 8 and a 5% fee, expected profit is 25 and margin is 25%. A zero price should trigger a division error. You can also try [stock alerts](templates/stock.json) and [title checks](templates/title.json).

These tools only process supplied form values or text on the device. Review permissions before installing. Remove an installed plugin from the marketplace. Check saved local records separately if you also want to clear history.

## Submit a plugin

1. Fork this repository and use Python 3.9 or later. Replace mylogin with your lowercase GitHub login.
2. Run the commands below. Edit the generated JSON before previewing. Use one stable ID and a higher x.y.z version for updates.
3. Open a PR changing only your community/&lt;id&gt;.json file. Provide synthetic examples, expected results, permissions, test results and usage documentation in both languages. Exclude private data and credentials.

```sh
python3 registry.py new --id mylogin.title
python3 registry.py preview --id mylogin.title
python3 registry.py check
```

## Bilingual plugin requirements

All new and updated plugins must include Simplified Chinese and English. Supply both listing descriptions, field labels, instructions, errors, data flows and removal steps. Use compact bilingual strings such as “售价 / Price” in the current JSON format. Keep IDs, field keys and calculations identical. Do not add unsupported language fields. Test both languages and report gaps. Include bilingual usage notes in the PR or link to both guides.

The community accepts restricted JSON only. API 1 supports text checks, text counts, price quotes and image metadata. API 2 supports forms and calculations. Run `python3 registry.py capabilities` for exact limits. API 3, DLLs and worker plugins are outside this public catalog.

## Release process

The base branch validator checks PR ownership, versions and structure. Maintainers sign reviewed submissions offline and publish catalog.json and catalog-v2.json together to gh-pages. Catalogs expire in 30 days. Verify downloaded files with `python3 -I registry.py audit --out <folder>`. Renew with a higher revision and preserve revocations. Never commit signing keys.

Licensed under [Apache-2.0](LICENSE).
