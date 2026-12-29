本地查看器
========================

.. raw:: html

   <span id="web-viewer-api"></span>

.. py:currentmodule:: pycwr.GraphicalInterface

按 :doc:`../installation` 安装完整依赖。浏览资料和下载图像的操作步骤见 :doc:`../GUI`。

本机启动
------------------------

.. py:function:: launch(host='127.0.0.1', port=8787, open_browser=True)

   创建本机 Flask 服务并阻塞当前进程，停止后返回 ``None``。``host`` 仅接受 ``"127.0.0.1"`` 或 ``"localhost"``，``port`` 为整数端口。``open_browser`` 控制是否自动打开浏览器。默认可浏览当前用户有权访问的本地目录。

运行脚本后访问 ``http://127.0.0.1:8787/``，用 Ctrl+C 停止。

:download:`下载 viewer_launch.py </examples/api/viewer_launch.py>`

.. literalinclude:: /examples/api/viewer_launch.py
   :language: python

限制浏览目录
------------------------

.. py:function:: create_app(allowed_roots=None, auth_token=None)

   返回 Flask 应用。``allowed_roots`` 接收已有目录的路径序列，默认不限制目录。列表中没有有效目录时会回退到默认目录，调用前请先检查。``auth_token`` 为字符串，省略时生成随机令牌。两个入口也可从 ``pycwr.GraphicalInterface.web_app`` 导入。

在资料目录运行以下程序，直接启动返回的应用。另行调用 ``launch()`` 会新建一个应用。

:download:`下载 viewer_restricted.py </examples/api/viewer_restricted.py>`

.. literalinclude:: /examples/api/viewer_restricted.py
   :language: python

HTTP 请求
------------------------

首页 ``GET /`` 包含访问令牌。向下列接口发送 GET 请求时，在 ``X-Pycwr-Token`` 请求头中传入令牌。也接受 ``token`` 查询参数，但网址可能进入日志。令牌随首页提供，请将服务限于本机。

``/api/files``、``/api/tree``、``/api/catalog``
   ``dir`` 为目录路径，分别返回文件列表、目录树和资料目录的 JSON。

``/api/metadata``
   ``path`` 为单个文件路径，返回站址、可用字段、层号、标称仰角等元数据。

``/plot/ppi.png``、``/plot/ppi_map.png``
   给出 ``path``、``field``、``sweep`` （从 0 开始）、``range_mode`` （默认 ``"native"``）和可选的 ``max_range_km``，返回 PNG。地图需要站址经纬度。

``/plot/section.png``
   除文件和字段外，需给出剖面端点 ``start_x_km``、``start_y_km``、``end_x_km``、``end_y_km`` （向东、向北为正，km）。

使用 :doc:`快速入门 <../quickstart>` 的 ZG170 单文件目录。下例通过 Flask 测试客户端检查未携带令牌时的响应和全部七个接口，生成三幅 PNG。

:download:`下载 viewer.py </examples/api/viewer.py>`

.. literalinclude:: /examples/api/viewer.py
   :language: python

文件缓存与绘图样式
------------------------

.. py:currentmodule:: pycwr.GraphicalInterface.web_app

.. py:class:: RadarFileCache(max_items=6)

   创建进程内缓存，``max_items`` 为最多保留的体积扫描数（非负整数）。

.. py:attribute:: RadarFileCache.max_items

   缓存容量，按文件数计。

.. py:method:: RadarFileCache.get(file_path)

   按路径读取文件并返回 ``PRD``。文件标识、大小和时间戳不变时复用同一对象。超过容量时移除最久未使用的对象。

.. py:currentmodule:: pycwr.GraphicalInterface.web_colors

.. py:data:: PALETTES
             SPECIAL_COLORS

   按字段名存放 ``FieldPalette`` 的字典，以及文字、背景、距离折叠等元素的颜色字典。

.. py:function:: get_palette(field_name)

   从字段名查找色标记录，也能识别标准色标别名。无法匹配时返回 ``None``。

.. py:class:: FieldPalette(levels, labels, colors)

   用三个等长元组创建色标记录。

.. py:attribute:: FieldPalette.levels
                  FieldPalette.labels
                  FieldPalette.colors

   依次为各档的数值、文字标签与颜色。

.. py:method:: FieldPalette.boundaries()

   按末两档间距补出上界，返回长度为档数加一的一维数组。带符号速度的分界请取 :doc:`draw` 中的 ``get_color_scale("V").ticks``。

.. py:method:: FieldPalette.discrete_cmap(field_name)
               FieldPalette.continuous_cmap(field_name)

   传入字段名作为色图名称的一部分，分别返回 Matplotlib ``ListedColormap`` 和 ``LinearSegmentedColormap``。

.. py:function:: build_web_style(radar, sweep, field_key, field_data, *, continuous=False, preset='standard', clabel=None, colorbar_visible=True, colorbar_orientation='vertical', range_mode=None, source_gates=False, **color_options)

   用 ``PRD``、层号、字段名及二维场创建 :doc:`PlotStyle <arrays>`。``continuous`` 控制连续着色，``preset`` 取 ``"standard"``、``"weak_echo"`` 或 ``"fine_detail"``。径向速度和水凝物类别保留离散分档。
   ``clabel``、``colorbar_visible`` 和 ``colorbar_orientation`` 控制色标标题、显示和方向。``source_gates=True`` 时，``range_mode`` 应与所绘原始距离库一致。其他配色参数见 :doc:`draw`。

:download:`下载 viewer_style.py </examples/api/viewer_style.py>`

.. literalinclude:: /examples/api/viewer_style.py
   :language: python
