# PyCWR 文档 · 1.1.0

[中文首页](source/index.rst) · [English](source/en/index.rst) · [术语与单位](source/glossary.rst) · [接口清单](source/_static/api-coverage.csv) · [设计与验收](DESIGN.md) · [更新记录](CHANGELOG.md)

本仓库使用 Sphinx 和 Furo 构建中英文手册。请按[安装指南](source/installation.rst)安装 [PyCWR 1.1.0](https://pypi.org/project/pycwr/1.1.0/)，再用实测资料[绘制第一张 PPI](source/quickstart.rst)。

This manual covers [PyCWR 1.1.0](https://github.com/YvZheng/pycwr/tree/v1.1.0). Start with the [installation guide](source/en/installation.rst) and [first PPI tutorial](source/en/quickstart.rst).

## 本地构建 / Local build

Use a fresh Python 3.11 or 3.12 environment in the documentation root. The site build does not import PyCWR.

```sh
python -m pip install -r requirements.txt
python -m sphinx -W -n -E -b html -d build/doctrees source build/html
python -m http.server 8000 --bind 127.0.0.1 --directory build/html
```

Open [中文](http://127.0.0.1:8000/) or [English](http://127.0.0.1:8000/en/index.html). For offline use, run the last command with `--directory` pointing to the extracted folder containing `index.html`. Both languages use local search indexes. The [first PPI script](source/examples/first_ppi.py) downloads and verifies the ZG170 observation on its first run.

## 文档验收

在文档根目录执行。`tools/check_site.py` 检查链接、语言切换、检索条目和中英文代码的一致性。可在 `build/html` 之后追加历史 HTML 目录，核对已有地址和锚点。`beautifulsoup4` 随 Furo 安装。

```sh
python tools/check_site.py build/html --extract build/guides
```

要核对接口与运行结果，请在另一个虚拟环境中安装 `pycwr[full]==1.1.0`。准备[观测清单](tools/observations.csv)中的原文件。6 份提供固定版本的下载地址，1 份 MDV 实测样本随 Py-ART 2.3.0 安装，另 2 份由维护者提供，未经授权请勿转载。SC/CD 1.0 和 PA 类型 16 使用站内单独标明的[格式测试记录](source/examples/protocol-fixtures.zip)。缺文件、校验值不同、输出缺失或脚本失败时，此轮验收不能通过。

以下为 POSIX 终端示例。`RADAR_PY` 指向完整环境的解释器。`SAMPLES` 是仅存放观测文件的目录。用新的输出路径保存每次运行。查看器测试仅绑定本机 `127.0.0.1:8787`。双站组网案例约需 4.2 GiB 峰值内存。

```sh
RADAR_PY=/path/to/radar-env/bin/python
SAMPLES=/path/to/observations
"$RADAR_PY" -I tools/inventory.py build/inventory.csv
"$RADAR_PY" -I tools/check_examples.py build/html "$SAMPLES" build/runs --guides build/guides
"$RADAR_PY" -I tools/check_examples.py build/html "$SAMPLES" build/trace --guides build/guides --trace build/inventory.csv
python tools/audit_api.py build/html build/inventory.csv build/coverage.csv --clean build/runs --traced build/trace
```

第一次运行未经改写的脚本，第二次跟踪调用和属性读取。两次输入和代码摘要须相同。`present` 仅表明返回实例带有该属性，`protocol-fixture` 仅有构造记录证据。检查覆盖变化后再更新 `source/_static/api-coverage.csv` 并重新构建。

## 维护

同步编辑 `source/` 和 `source/en/` 下的对应页面。新增章节同时检查目录树和 `source/conf.py` 中的导航分组。规范见 [AGENTS.md](AGENTS.md)。

仓库沿用 `readthedocs.yml`。更新后核对[在线手册](https://pycwr.readthedocs.io/en/latest/)的版本、安装命令和双语搜索，并检查 Read the Docs 构建记录。
