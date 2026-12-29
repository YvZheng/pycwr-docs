本地雷达查看器
==============

本地查看器可逐层浏览基数据、切换观测字段或沿指定路径绘制剖面。按 :doc:`installation` 安装完整依赖，准备好 :doc:`quickstart` 的 ZG170 资料。

启动与浏览
------------

.. raw:: html

   <span id="id4"></span>

.. code-block:: bash

   python -c "from pycwr.GraphicalInterface import launch; launch()"

1. 浏览器应自动打开 ``http://127.0.0.1:8787/``。若页面未打开，在同一台计算机的浏览器输入该地址。也可在源码仓库根目录运行 ``python scripts/LaunchGUI.py`` 启动。
2. 输入保存基数据的目录并扫描，选中 ZG170 的压缩文件。核对体扫开始时刻（2026 年 3 月 29 日 06:48 UTC）和 5 个扫描层。
3. 选首层的 ``dBZ`` 查看雷达反射率因子，再切换到 ``V`` 查看径向速度。首层标称仰角约 1.8°。查看器读取文件中的字段，独立 Python 会话中的订正结果不会自动显示。
4. 核实站址后切换地图，或调整时次与色标、绘制剖面、下载当前 PNG。
5. 返回终端，按 Ctrl+C 停止服务。

访问范围
------------

.. raw:: html

   <span id="id5"></span><span id="ui-api"></span>

内置服务仅监听本机回环地址，网页自动携带访问令牌。默认可浏览当前用户有权访问的本地目录。若需限制范围，使用 ``create_app(allowed_roots=[...])`` 返回的应用提供服务。另行调用 ``launch()`` 会创建新应用。请勿将服务暴露到公网。

文件扫描和元数据接口为 ``/api/files``、``/api/metadata``。图像接口包括 ``/plot/ppi.png``、``/plot/ppi_map.png`` 和 ``/plot/section.png``。直接请求这些接口需要令牌，详见 :doc:`api/web`。
