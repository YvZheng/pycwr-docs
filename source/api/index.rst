API 参考
================

首次绘图请看 :doc:`../quickstart`。按 **/** 键搜索函数名或别名。输入 ``pycwr.read_auto`` 即可定位到 ``pycwr.io.read_auto``。名称仅大小写不同时，优先显示拼写完全匹配的条目。

以下接口均以 PyCWR 1.1.0 为准。

资料与体积扫描
---------------------------------

:doc:`io`
   识别基数据格式，按体扫或仰角读取观测量，导出基数据

:doc:`prd`
   查看站址、扫描参数、距离库位置和体扫产品

:doc:`exchange`
   在 Py-ART、xradar 和文件格式之间交换资料

:doc:`compat`
   使用内置 Radar 对象访问观测量及坐标

:doc:`readers`
   检查逐径向记录、文件头、扫描层配对和编码


空间坐标与科学计算
---------------------------------

:doc:`coordinates`
   波束传播、站心坐标、投影与反算

:doc:`grid`
   单站插值、组合反射率、回波顶高与垂直积分液态水含量

:doc:`network`
   多雷达选时、组网、网格配置和输出

:doc:`qc_interp`
   处理双偏振参量及传播衰减

:doc:`retrieve`
   根据双偏振观测判别水凝物类别

:doc:`wind`
   分析速度方位分布、局地水平风与风廓线


绘图与查看器
---------------------------------

:doc:`draw`
   绘制 PPI、RHI、剖面与风场，查询色标

:doc:`display`
   在已有 Matplotlib 或 Cartopy 坐标轴上作图

:doc:`arrays`
   从二维场绘图，设置距离圈和色标

:doc:`legacy`
   维护使用 RadarGraph 或 VerticalSection 的脚本

:doc:`web`
   限制本机查看器的访问目录，获取元数据和图像

:doc:`config`
   核对站点表、元数据、缺测码与默认值

识别本地版本
------------------------

.. py:currentmodule:: pycwr

.. py:data:: __version__

   包的版本字符串。请按 :doc:`../installation` 核对安装版本和实际导入路径。 用 :download:`tables.py </examples/api/tables.py>` 核对本地版本、字段单位与映射。脚本需要完整依赖和 ZG170 样本。

接口与示例清单
------------------------

:download:`下载接口清单（CSV） </_static/api-coverage.csv>`，按函数名、方法名或属性名查找签名、别名、中英文页面和示例脚本。页面地址以文档根目录为起点。``example`` 列对应本页或分册中可直接下载的脚本。

``called``、``read`` 分别记录直接调用和读取。``returned`` 表示由其他接口返回实例，``present`` 仅确认实例含有该属性。``entered`` 用于启动后接受 HTTP 请求的查看器，``raised`` 表示示例捕获到相应异常。``protocol-fixture`` 仅用按格式说明构造的记录验证，尚缺对应布局的实测资料。

.. toctree::
   :hidden:
   :maxdepth: 1

   io
   prd
   exchange
   compat
   readers
   coordinates
   grid
   network
   qc_interp
   retrieve
   wind
   draw
   display
   arrays
   legacy
   web
   config
