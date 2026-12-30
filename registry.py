"""Community package registry. Only data is read from a contributor's tree."""
import argparse
import base64
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unicodedata

ROOT = Path(__file__).resolve().parent
ACTIONS = {"images.inspect": "images.metadata.selected", "text.check": "text.input",
           "text.count": "text.input", "price.quote": "numbers.input"}
FORM_OPS = ("add","sub","mul","div","min","max","lt","eq","if")
FORM_TYPES = ("text","money","number","percent","select")
FIELDS = set("id name version author category description api action permission limit".split())


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), "重复 JSON 字段")
    return dict(pairs)


def read(path, limit=8192):
    require(not path.is_symlink() and path.is_file() and path.stat().st_size <= limit, "文件无效或过大")
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()


def version(p):
    return tuple(map(int, p["version"].split(".")))



def text_field(value, size):
    return (isinstance(value, str) and value.strip() and len(value.encode("utf-16-le"))//2 <= size
            and not any(unicodedata.category(c) in ("Cc", "Cf") for c in value))


def number(value):
    return isinstance(value, str) and len(value) <= 28 and re.fullmatch(r"-?[0-9]+(?:\.[0-9]{1,8})?", value)


def validate_form(form):
    require(isinstance(form, dict) and set(form) == {"fields", "steps"}, "form 必须只有 fields 和 steps")
    fields, steps = form["fields"], form["steps"]
    require(isinstance(fields, list) and 1 <= len(fields) <= 24, "字段数量无效")
    require(isinstance(steps, list) and 1 <= len(steps) <= 64, "步骤数量无效")
    keys, numbers = set(), set()

    def add(item):
        k = item["key"]
        require(isinstance(k, str) and re.fullmatch("[a-z][a-z0-9_]{0,30}", k) and k not in keys, "key 非法或重复")
        keys.add(k)
        return k

    for f in fields:
        required = {"key","type","value","label"}
        require(isinstance(f, dict) and required <= f.keys() <= required | {"choices"}, "字段格式错误")
        key = add(f)
        kind, value = f["type"], f["value"]
        require(text_field(f["label"],32) and text_field(value,120), "字段标签或默认值无效")
        if kind=="select":
            choices = f.get("choices")
            require(isinstance(choices,list) and 2 <= len(choices) <= 16 and all(text_field(x,32) for x in choices)
                    and len(set(choices)) == len(choices) and value in choices, "选项无效")
        else:
            require(f.get("choices") is None and kind in FORM_TYPES, "字段类型无效")
            if kind!="text":
                require(number(value) and (kind!="percent" or 0 <= float(value) <= 100), "数值无效")
        if kind!="text":
            numbers.add(key)

    def known(x):
        return isinstance(x,str) and (x in numbers or number(x))

    for s in steps:
        required = {"key","op","left","right"}
        require(isinstance(s,dict) and required <= s.keys() <= required | {"label","unit","when"}, "步骤格式错误")
        key = add(s)
        require(s["op"] in FORM_OPS and known(s["left"]) and known(s["right"])
                and (known(s.get("when")) if s["op"]=="if" else s.get("when") is None), "运算或引用无效")
        for name,size in (("label",32),("unit",10)):
            require(s.get(name,"")=="" or text_field(s[name],size), "输出标签或单位无效")
        numbers.add(key)
    require(any(s.get("label") for s in steps), "缺少输出")

def validate(p):
    require(isinstance(p, dict) and type(p.get("api")) is int and p["api"] in (1,2), "API 版本不兼容")
    require(set(p) == (FIELDS | {"form"} if p["api"]==2 else FIELDS), "字段不全或包含额外字段")
    for name in FIELDS - {"limit", "api"}:
        v = p[name]
        require(isinstance(v, str) and v.strip() and not any(unicodedata.category(c) in ("Cc","Cf") for c in v),
                "文本不能为空或包含控制字符")
        require(len(v.encode("utf-16-le"))//2 <= dict(author=48, name=32, category=12, description=240).get(name,64),
                "字段过长")
    require(re.fullmatch(r"[a-z][a-z0-9-]{1,30}\.[a-z][a-z0-9-]{1,30}", p["id"])
            and not p["id"].startswith("daxing."), "插件 ID 不合法或使用官方前缀")
    require(re.fullmatch(r"(0|[1-9][0-9]{0,4})(\.(0|[1-9][0-9]{0,4})){2}",p["version"]), "版本必须是 x.y.z")
    if p["api"] == 2:
        require(p["action"]=="form.calculate" and p["permission"]=="form.input"
                and type(p["limit"]) is int and p["limit"]==0, "表单权限或参数错误")
        validate_form(p["form"])
        return
    require(ACTIONS.get(p["action"]) == p["permission"], "未批准的动作或权限")
    require(type(p["limit"]) is int and (1 <= p["limit"] <= 500 if p["action"]=="text.check"
            else p["limit"] == 0), "参数错误")


def validate_file(path):
    p = read(path,32768)
    validate(p)
    require(p["api"]!=1 or path.stat().st_size<=8192, "API 1 文件过大")
    return p


def catalog(root):
    folder = root / "community"
    require(not root.is_symlink() and not folder.is_symlink(), "不接受目录链接")
    packages = {}
    for path in sorted(folder.iterdir()):
        if path.name == ".gitkeep" and not path.is_symlink() and path.is_file() and path.stat().st_size == 0:
            continue
        p = validate_file(path)
        require(path.name == p["id"]+".json", "文件名与 ID 不匹配")
        packages[p["id"]] = p
    require(len(packages) <= 500, "插件过多")
    return packages


def check(root, base=None, author=None):
    items = catalog(root)
    if base:
        old = catalog(base)
        require(old.keys() <= items.keys(), "下架需维护者单独处理")
        for key, p in items.items():
            before = old.get(key)
            if before == p:
                continue
            if author:
                require(key.split(".")[0] == author.lower(), "只有该发布者可以新增或升级此插件")
            if before:
                require(p["api"]==before["api"],"跨 API 升级请使用新 ID")
                require(version(p)>version(before) and p["author"]==before["author"], "更新须升版本，作者变更须单独审核")
            print(key, p["version"], "权限", before["permission"] if before else "无", "→", p["permission"])
    print(len(items),"个社区插件通过校验")
    return list(items.values())


def release(root, out, key, revision, origin=None):
    items = check(root)
    revoked = read(root / "revoked.json", 65536)
    require(isinstance(revoked,list) and all(re.fullmatch("[A-F0-9]{64}",x) for x in revoked), "撤回摘要格式错误")
    require(0 < revision < 2**63, "无效序号")
    expires = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=30)
    feed = dict(revision=revision,expires=expires.isoformat(),packages=items,revoked=revoked)
    if origin is not None:
        require(re.fullmatch(r"[a-zA-Z0-9_-]{1,40}/[a-zA-Z0-9_-][a-zA-Z0-9_.-]{0,99}@[a-f0-9]{40}", origin),
                "来源应为 GitHub 上的 owner/repo@commit")
        feed["origin"] = origin
    catalogs = {"catalog.json": sign(dict(feed,packages=[p for p in items if p["api"]==1]),key),
                "catalog-v2.json": sign(dict(feed,protocol=2),key)}
    out.mkdir(parents=True,exist_ok=True)
    for p in items:
        f = out / (p["id"]+"-"+p["version"]+".json")
        require(not f.exists() or f.read_bytes()==encode(p), "不能覆盖同名版本")
        f.write_bytes(encode(p))
    for name, data in catalogs.items():
        staged = out/(name+".tmp")
        staged.write_bytes(data)
        os.replace(staged,out/name)
        print(name,"目录序号",revision,"SHA-256",hashlib.sha256(data).hexdigest())


def sign(feed,key):
    payload = encode(feed)
    b64 = lambda x: base64.b64encode(x).decode("ascii")
    if not key:
        raise ValueError("必须指定目录签名密钥")
    signature = subprocess.run(["openssl","dgst","-sha256","-sign",str(key)],input=payload,
                               check=True,stdout=subprocess.PIPE).stdout
    with tempfile.TemporaryDirectory() as d:
        sig = Path(d)/"signature"
        sig.write_bytes(signature)
        subprocess.run(["openssl","dgst","-sha256","-verify",str(ROOT/"trust.pub"),
                        "-signature",str(sig)], input=payload, check=True)
    encoded = encode(dict(payload=b64(payload), signature=b64(signature)))
    require(len(encoded) <= 1024*1024, "目录超过 1 MB")
    return encoded


def audit(out):
    # Verify what was downloaded, not the working copy of the source JSON.
    for name in ("catalog.json","catalog-v2.json"):
        doc=read(out/name,1024*1024)
        payload=base64.b64decode(doc["payload"],validate=True)
        with tempfile.TemporaryDirectory() as d:
            sig=Path(d)/"sig"
            sig.write_bytes(base64.b64decode(doc["signature"],validate=True))
            subprocess.run(["openssl","dgst","-sha256","-verify",str(ROOT/"trust.pub"),"-signature",str(sig)],
                           input=payload,check=True)
        feed=json.loads(payload,object_pairs_hook=unique)
        now=datetime.datetime.now(datetime.timezone.utc)
        expires=datetime.datetime.fromisoformat(feed["expires"])
        require(expires > now+datetime.timedelta(days=7), "目录已过期或一周内到期，请续签")
        print(name,feed["revision"],expires,hashlib.sha256((out/name).read_bytes()).hexdigest())
        for item in feed["packages"]:
            validate(item)
        if name=="catalog.json":
            require("protocol" not in feed and all(p["api"]==1 for p in feed["packages"]), "旧版目录不能包含表单")
            legacy=feed
        else:
            require(feed.get("protocol")==2 and dict(legacy,protocol=2,packages=feed["packages"])==feed
                    and legacy["packages"]==[p for p in feed["packages"] if p["api"]==1], "两个目录的签发内容不一致")


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("cmd",choices=["check","new","preview","release","audit","validate","capabilities"])
    cli.add_argument("--file",type=Path)
    cli.add_argument("--root",type=Path,default=ROOT)
    cli.add_argument("--base",type=Path)
    cli.add_argument("--author")
    cli.add_argument("--id")
    cli.add_argument("--out",type=Path,default=ROOT/"dist")
    cli.add_argument("--origin")
    cli.add_argument("--key",type=Path)
    cli.add_argument("--revision",type=int,default=0)
    args=cli.parse_args()
    if args.cmd=="capabilities":
        print(json.dumps({
            "format":"dxplugin.json","keys":sorted(FIELDS),"reserved":["daxing."],
            "api1":{"maxBytes":8192,"permissions":ACTIONS,"templates":["title"]},
            "api2":{"maxBytes":32768,"extraKeys":["form"],"permissions":{"form.calculate":"form.input"},
                    "maxFields":24,"maxSteps":64,"fieldTypes":FORM_TYPES,"operators":FORM_OPS,
                    "templates":["profit","stock"]},
            "arbitraryCode":False,"network":False,"unrestrictedRpc":False
        },indent=2))
    elif args.cmd=="validate":
        if not args.file:
            cli.error("validate 需要 --file")
        p=validate_file(args.file)
        print(p["id"],p["version"],p["permission"],"清单校验通过，请在工作台试跑")
    elif args.cmd=="audit":
        audit(args.out)
    elif args.cmd=="new":
        p=dict(id=args.id, name="标题检查 / Title check", version="1.0.0", author="示例作者", category="商品",
               description="按行检查标题长度。 Checks the length of each title.",api=1,action="text.check",permission="text.input",limit=60)
        validate(p)
        with (args.root/"community"/(args.id+".json")).open("x",encoding="utf-8") as f:
            print(json.dumps(p,ensure_ascii=False,indent=2),file=f)
    elif args.cmd=="release":
        release(args.root,args.out,args.key,args.revision,args.origin)
    else:
        for p in check(args.root,args.base,args.author):
            if args.cmd=="preview" and (not args.id or args.id==p["id"]):
                print(p["name"],"·",p["author"],"v"+p["version"],"\n",p["description"],"\n",p["action"],p["permission"])


if __name__=="__main__":
    main()
