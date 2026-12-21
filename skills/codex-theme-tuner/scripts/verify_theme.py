#!/usr/bin/env python3
"""对照本地主题和指定交付物。只读，不执行脚本，不解压到文件系统。"""

import argparse
import base64
import hashlib
import json
import re
import sys
import zipfile
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def document(path):
    value = json.loads(path.read_bytes())
    require(isinstance(value, dict), "预期 JSON 对象")
    return value


def package(path):
    value = document(path)
    require(value.get("format") == "codex-theme", "安装包格式不符")
    require(isinstance(value.get("manifest"), dict), "安装包缺少清单")
    require(isinstance(value.get("css"), str) and value["css"].strip(), "安装包缺少 CSS")
    return value


class StyleBlocks(HTMLParser):
    def __init__(self, wanted):
        super().__init__(convert_charrefs=False)
        self.wanted = wanted
        self.blocks = []
        self.active = False

    def handle_starttag(self, tag, attrs):
        if tag == "style" and dict(attrs).get("id") == self.wanted:
            self.blocks.append("")
            self.active = True

    def handle_endtag(self, tag):
        if tag == "style":
            self.active = False

    def handle_data(self, data):
        if self.active:
            self.blocks[-1] += data


def verify_previous(path, manifest):
    prior = package(path)["manifest"]
    for key in ("id", "author", "displayName"):
        require(prior.get(key) and prior[key] == manifest.get(key), f"历史安装包的 {key} 不匹配")

    def version(m):
        v = m.get("version")
        require(isinstance(v, str) and re.fullmatch(r"\d+\.\d+\.\d+", v),
                "无法自动比较版本，请人工核对非三段数字版本")
        return tuple(map(int, v.split(".")))

    require(version(manifest) > version(prior), "版本没有高于历史安装包")
    return prior["version"]


def verify_launcher(path, css):
    with zipfile.ZipFile(path) as z:
        matches = [item for item in z.infolist()
                   if PurePosixPath(item.filename.replace("\\", "/")).name == "theme.css"
                   and not item.is_dir()]
        require(len(matches) == 1, "启动器 ZIP 必须能唯一定位 theme.css")
        require(matches[0].file_size == len(css), "启动器内的 CSS 长度不一致")
        require(z.read(matches[0]) == css, "启动器内的 CSS 内容不一致")


def verify(args):
    root = args.directory.resolve()
    manifest = document(root / "theme.json")
    for key in ("id", "version", "css"):
        require(isinstance(manifest.get(key), str) and manifest[key].strip(), f"清单缺少 {key}")
    css_path = (root / manifest["css"]).resolve()
    require(root in css_path.parents, "清单指向主题目录之外的 CSS")
    css = css_path.read_bytes()
    text = css.decode("utf-8")
    require(text.strip(), "CSS 为空")
    report = {"id": manifest["id"], "version": manifest["version"], "cssSha256": digest(css)}
    if args.preview:
        parser = StyleBlocks(args.style_id)
        parser.feed(args.preview.read_text(encoding="utf-8"))
        parser.close()
        require(len(parser.blocks) == 1 and not parser.active, "未找到唯一且完整的预览样式块")
        require(parser.blocks[0] == text.replace("\r\n", "\n").replace("\r", "\n"),
                "HTML 内嵌 CSS 与源码不一致")
        report["previewCss"] = "matched"
    if args.previous:
        report["previousVersion"] = verify_previous(args.previous, manifest)
    if args.package:
        content = package(args.package)
        require(content["manifest"] == manifest, "安装包清单与源码不一致")
        require(content["css"].encode("utf-8") == css, "安装包 CSS 与源码不一致")
        report["packageSha256"] = digest(args.package.read_bytes())
        if args.cover:
            preview = content.get("preview")
            require(isinstance(preview, dict) and isinstance(preview.get("base64"), str),
                    "安装包缺少内嵌预览")
            embedded = base64.b64decode(preview["base64"], validate=True)
            require(embedded and embedded == args.cover.read_bytes(), "安装包封面不一致")
            report["coverSha256"] = digest(embedded)
    for index, path in enumerate(args.launcher, 1):
        try:
            verify_launcher(path, css)
        except (ValueError, zipfile.BadZipFile, OSError, RuntimeError) as error:
            raise ValueError(f"启动器 {index} 校验失败，{error}") from error
    if args.launcher:
        report["launcherCssMatched"] = len(args.launcher)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="包含 theme.json 的目录")
    parser.add_argument("--preview", type=Path, help="含内嵌 CSS 的 HTML")
    parser.add_argument("--style-id", default="release-css", help="目标 style 标签的 ID")
    parser.add_argument("--previous", type=Path, help="原条目的上一版安装包")
    parser.add_argument("--package", type=Path, help="本次导出的 .codex-theme 文件")
    parser.add_argument("--cover", type=Path, help="安装包应内嵌的封面")
    parser.add_argument("--launcher", type=Path, action="append", default=[],
                        help="含单份 theme.css 的启动器 ZIP，可重复指定")
    args = parser.parse_args()
    if args.cover and not args.package:
        parser.error("--cover 需要搭配 --package")
    try:
        print(json.dumps(verify(args), ensure_ascii=False, indent=2))
    except (OSError, ValueError, RuntimeError, RecursionError) as error:
        print(f"校验失败，{error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
