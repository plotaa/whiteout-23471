# Whiteout 17 · 极地巡防兵

[下载完整工程 Whiteout_23471.zip](Whiteout_23471.zip) · [实测记录](checks.txt) · [工程清单](SHA256SUMS.txt)

下载 ZIP 后进入 Whiteout 目录。下面的相机图和工程都在这个包中。网页上的验证脚本和数据供直接核对，与包内同名文件一致。

![正面、头肩、背包和抬臂](Preview.jpg)

完整压缩包 SHA-256  53cd1ce19e50dc0d42829543c924879f8a64648f98cf3dbddb60052a0d862ab6


ClawHunt 23471，GT #14458，专家级科幻机甲士兵。Whiteout.blend 以 Blender 4.5.10 LTS 制作，单位米。角色为原创硬表面风格虚构巡防兵。四角度交付图为 1920×1280、16 位 RGB、Cycles、AgX、Medium High Contrast。静态可摆姿工程，包含原生 Rig、约束、驱动与修改器。无时间动画、模拟、几何节点和外置缓存。

## 打开和修改

A 斜正面、B 背面、C 传感器特写均采用工程默认状态。选择场景摄影机后按 F12 可渲染。D 为同一模型的展开姿态，设置见下。摄影棚独立于装甲。角色使用 20 骨 PW17 刚性分件绑定，每根骨骼下有一处 Frame 挂点。可以直接进入姿态模式选择骨骼，或在对象模式编辑甲片。分件采用骨骼父级和原生层级，未做软体蒙皮。

在 00 Controls 集合选 PATROL 的自定义属性。Shield_mm 是面罩升程，Antenna_mm 是背包天线升程，Pod_deg 是双侧信标展开角，Cuff_mm 是腕甲环沿局部轴移动量。默认依次为 4、85、15、7。控制对象只作为参数载体，调整角色整体位置用 Root 骨。

## 可复验改题

1. 重建左右镜像信标。清空姿态，四个参数分别设为 74、200、60、25。读世界坐标，Pod end -1 和 Pod end 1 的 X 为 -0.520889 与 +0.520889，Y 均为 0.28，Z 均为 1.9215。Mast tip 高度应为 2.164，Snow shield 原点高度为 1.867。四肢位置不变。
2. 用原生骨架复现 D。四个参数设为 62、168、58、21。旋转均用局部 XYZ 欧拉角。Head 绕 Z 转 23 度，Forearm.L 绕 X 转 -54 度，Upper.L 绕 X 转 -16 度，Upper.R 绕 Y 转 10 度。清除其他骨骼的姿态偏移。Frame | Forearm.L 世界原点应为 (0.477, -0.114603, 1.313636)，Frame | Glove.L 为 (0.496, -0.446369, 1.380178)。两只靴子共 14 个防滑块的底面仍在 Z = 0。
3. 复原姿态，验证左肘限位。输入 X 为 30 度时应按 12 度求值，输入 -110 度时应按 -89 度求值。读取受约束后的手甲位置。对应 Y 分别为 -0.130068、-0.310028。输入框显示的原始角度可保留，不作为约束是否生效的单独证据。

位置容差为 0.05 毫米。所有尺寸是评测用参考，未作实体生产、全肢体极限碰撞或工程承载认证。

## 六项核对

| 客户要求 | 检查入口 |
| --- | --- |
| 1　科幻机甲士兵参考工程 | 解压后打开 Whiteout.blend。图 A 看正面轮廓，B 看背包结构，C 检查面罩和光学组件，D 检查抬臂和展开。 |
| 2　资源完整 | 本机在独立目录只放一份 .blend，以出厂设置离线打开。Blender 报告没有丢失文件。模型、灯光、4 台相机和程序材质都在工程里。 |
| 3　原生可编辑 | 选择 PATROL 改动四个参数。在姿态模式转动 PW17 的前臂，在对象模式选择一件装甲修改倒角。修改脚本用另存的副本验证，原件不变。 |
| 4　结构复杂度 | 401 个对象，其中 343 件网格对象。20 根骨骼，20 个骨骼挂点，3 个局部旋转约束，6 个驱动，518 个未应用修改器，14 种材质。见 audit.json。 |
| 5　可拆题、可测量 | 上文给出双信标和姿态任务。下文实测同向旋转的错误副本会被检查脚本拦下。 |
| 6　来源和许可 | 本页末尾按文件说明来源、用途和第三方情况。SHA256SUMS.txt 逐项对应交付内容。 |

## 如何复验

先核对原始解压目录内的 SHA256SUMS.txt，再复制一份 Whiteout 目录进行以下测试。在副本内执行，路径里含空格时请给程序路径加引号。打开模型、摆姿、改材质和直接渲染都无需运行脚本。脚本只使用 Blender 自带环境。

```text
blender -b --factory-startup --disable-autoexec --offline-mode Whiteout.blend --python-exit-code 2 -P check.py
blender -b --factory-startup --disable-autoexec --offline-mode Whiteout.blend --python-exit-code 2 -P audit.py -- inspect
```

两条命令在本机均退出 0。第一条检查默认、展开、抬臂和两个越界姿态，重写 verification.json。第二条复查资源和机构，把信标依次转到 0、15、30、45、60、72 度再归零，同时观察 18 个不应变动的物体，在 audit.json 中记录实测。两项均在内存内复原，无须保存 .blend。若单独测试一个裸工程，可给 -P 指定 audit.py 的绝对路径。

下面两条命令会另存 Deploy.blend，再重开它，按原 B 机位渲染 views/Deploy.png。信标从 15 度调至 60 度，天线从 85 毫米升至 200 毫米，面罩和腕环一并展开。对照图取同一机位的相同裁切范围。

![背包展开前后的同机位对照](Beacon.jpg)

```text
blender -b --factory-startup --disable-autoexec --offline-mode Whiteout.blend --python-exit-code 2 -P audit.py -- edit
blender -b --factory-startup --disable-autoexec --offline-mode Deploy.blend --python-exit-code 2 -P audit.py -- reopen --gpu
blender -b --factory-startup --disable-autoexec --offline-mode Whiteout.blend --python-exit-code 2 -P audit.py -- views --gpu
```

最后一条从默认工程复渲四个视角，输出 views/A.png 到 views/D.png。上面的两处 --gpu 仅用于本机 OptiX 复验，其他硬件可去掉这个参数。测试脚本拒绝覆盖已经存在的副本或渲染。重复测试请重新解压。不同硬件的渲染结果可能有微小像素差异。

### 故意让一侧信标转错

```text
blender -b --factory-startup --disable-autoexec --offline-mode Whiteout.blend --python-exit-code 2 -P audit.py -- negative
blender -b --factory-startup --disable-autoexec --offline-mode WrongDirection.blend --python-exit-code 2 -P check.py
```

第一条只创建 WrongDirection.blend，将左右镜像改成同向旋转。第二条在错误副本上实测退出 2，原因是Pod end -1 的局部坐标偏离原轨迹。原始工程检查仍然通过。命令与实际输出摘录见 checks.txt。上述临时 .blend 和复渲目录由用户运行测试时生成，交付包只保留一份原生模型。

## 来源和许可

本单由 JuneStudio-07 用 AI 辅助编程完成，按本题从空场景创建。未使用客户私有素材、真实生产数据、人员资料、外购资产、第三方成品或第三方媒体，无员工、外包或合作方另供文件。原始制作中使用自制几何工具，复验与使用无需这些工具。

| 文件 | 来源和依据 |
| --- | --- |
| Whiteout.blend | 自建装甲、传感器、背包、绑定、驱动、程序材质、场景、相机和灯光。字标使用 Blender 自带字形，无外置字体或插件。 |
| A.png 至 D.png、Beacon.jpg | 本工程的直接渲染和同机位局部对照。四张 PNG 仅清理本地元数据，16 位像素与制作原图一致。 |
| check.py、audit.py | 为本题编写的验证代码，包含姿态、换机依赖、参数扫描、改动重开、反例与复渲检查。 |
| verification.json、audit.json、checks.txt | 本工程实际运行记录和命令输出摘录。 |
| README.md、SHA256SUMS.txt | 本单说明、权属记录和文件摘要。 |

本单交付成果的权利按订单与 [ClawHunt 服务条款第 6 条](https://clawhunt.store/legal#sec-terms)处理。赏金支付后，已提交解决方案的知识产权归发单方。按本单约定，在交付方有权授予的范围内，客户可以使用上述工程、图像、代码、报告及说明进行 AI 模型训练与评测、内部评测和分析、改写加工、改编造题及结果验证。无额外署名要求。未使用需另附授权凭证的第三方素材，未打包 Blender 软件或制作工具。交付和检查所用的公开访问方式不另行授予公众开源或转售许可。
