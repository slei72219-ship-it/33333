# 街角别墅 · 图 8-165

## 使用模型

打开 Villa-8165.skp，起始相机为“01 街角”。正立面场景隐藏了围墙、灯具和场地，便于看门洞。切回街角场景可恢复。图 8-165 中的街道和建筑按两张已确认示意图估算。所有尺寸均为 mm。场地底面在 −330，建筑高度从地坪 ±0 算至 +8700。

首层、二层、屋顶、门廊与挑板、门窗、百叶、栏杆、砖墙、围栏与庭院门、建筑灯具、铺装、街灯、乔木分开组织。可在大纲中逐层编辑。共用的门扇、栏杆、灯具和树修改定义后会联动。如只改其中一件，请先使该组件唯一。院墙和屋面按部位独立分组。此为静态外观模型，室内未分间，大门与推拉门未设开合动画。背面和右后部按推测收口，后部一层低体多出 1200，后墙无窗。

## 预览

- Villa-8165.png 使用最终 SKP 的街角相机、网格、UV、贴图和透明度，另行计算简化天空光、阴影和玻璃反射。灯罩为浅色材质，不含夜景灯光。
- final-street.png、final-front.png、final-site.png、final-roof.png、final-plan.png 为 SAIE 直接读取交付文件得到的街角、正立面、鸟瞰、屋顶和首层水平剖切图。此类视图使用材质代表色。东侧、背面、门廊、西侧和二层剖切见 stages/s6b-*.png。
- Villa-8165-review.pdf 含关键尺寸、阶段对照与复核范围。图中材质和光照为离线预览。没有在 SketchUp 桌面版实际重开或试编辑。
- 可回退版次依次为 stages/s1b.skp、s2c.skp、s3a.skp、s4a.skp、s5c.skp，以及文件夹顶层的 Villa-8165.skp（s6b）。各版有对应的 source/*.json。

## 素材与回读记录

本次先用 SAIE 在 Poly Haven 和 ambientCG 检索灯、树与贴图，并尝试下载。命令行网络受限，已连接接口在 TLS 建连时失败，未取得可用于离线建模的站点文件。source/assets 内的六张平铺贴图由 source/materials.py 本地生成。球形灯和立体树由 source/villa.py 建立，树以三维枝叶构件表达，无需跟随相机。均为本地仿建，没有引用两站的资产或教材原版组件。检索记录在 source/search/。

checks/s6b/ 中 info.json 为文件摘要，tree.json 为全部 680 个实体路径，verify.json 为二次核验。按出现路径计数为 59934 面，按定义计数为 4312 面。100 个带直接几何的定义在 SAIE 构建校验中未报告未闭合几何、重面或重复实例。回读时，全部 639 个末级实例均为实体。另 41 个含子件的装配体保留可编辑层级，按 SketchUp 的实体判定不视为单个实体，例如含 17 根独立竖杆的车门扇。该检查不等同于逐对检测所有构件间的碰撞，不作为工程审查结论。

## 复用方案

保留 source/s6b.json 与它旁边的 assets 目录。SAIE 安装在本环境的 ~/workspace/tools/saie/。从本目录执行下列命令可校验及重建到另一文件。write_skp.py 通过 SAIE 的文件构建流程把第一个场景同步为 VFF 启动相机，不改动 SAIE 安装。直接使用常规 saie file build 也会写入 8 个保存场景，启动相机可能不同。

```bash
S="$HOME/workspace/tools/saie/.venv/bin"
"$S/saie" file build source/s6b.json --dry-run --json
"$S/python" source/write_skp.py file build source/s6b.json Villa-copy.skp --json
```

source/villa.py 是六阶段参数化生成脚本。另存修改时使用新的版本后缀，例如 python3 source/villa.py 6 c 会生成 source/s6c.json。既有版本 JSON 是各阶段的实际输入文件。source/readback.py 可用 SAIE 环境的 Python 结合当前文件和 checks/s6b 复核。更改模型后需重做相应的 info、tree、inspect 及断言。
