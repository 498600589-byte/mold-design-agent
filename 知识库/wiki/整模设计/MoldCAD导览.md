# 配对模具设计案例导览 · 133 套

[九个工程师与工厂案例](资深设计师案例.md) · [复核方法和验证边界](24-设计数据怎样收和验证.md) · [单套复核怎么跑](MoldCAD单套复验.md)

每个案例都有产品、上模和下模的原始清单。已核对 **133 套清单**，其中 **131 件产品**通过 STEP 单实体与有效性检查。另有 **2 套**仅核清单，无法据此判断几何是否重复。

[下载 UTF-8 案例索引](MoldCAD案例索引.csv)可按辅助件数、产品尺寸、曲面类型和核查范围筛选。下表点击案例编号可到原始目录。表内长度取三位小数以内，CSV 保留更多位。空白和横线表示未核验。

## 建议的读法

1. 先选一个不含辅助件的例子，找出两半模各自成形的表面，判断开模时哪边可能留件。再选同类面较多、含辅助件的例子，比较退让方向。
2. 用原始坐标读产品。以下问题暂按 Z 轴作为开模假设，须在图档中复核。纵轴圆柱面指轴线平行 Z，横轴指垂直 Z。一个孔可由多个面组成，圆柱面也可能属于外圆或圆角。
3. 逐个确认辅助件与产品的接触面，再画出退出行程和动作顺序。不能仅以 part 编号判定滑块、斜顶或镶件。

## 全件静态抽查

在首 12 个候选中补齐 9 套小型分件。下表只统计脚本返回完整报告的 7 套，共 56 组，其中 1 组出现正的相交体积。零体积允许面、边接触，无法证明运动无碰撞。另两套有布尔运算异常，未计入求交统计。

| 案例 | 总件数 | 两两求交组数 | 正体积组数 | 联合包络最大偏差（mm） | 需要复查的内容 |
|---|---:|---:|---:|---:|---|
| [MC002](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020035_48bc31d9ca4e494a91d35432_step_000_step) | 5 | 10 | 0 | 1e-07 | 未检出静态重叠，仍需核运动 |
| [MC004](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020069_3496be29222c4e95b478264a_step_002_step) | 6 | 15 | 1 | 1e-07 | part01 × part03 相交 180.800228 mm³ |
| [MC005](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020096_b07e4bf3a461437e845a104c_step_000_step) | 3 | 3 | 0 | 4.763e-07 | 两种余量算法相差 2.8518e-06 mm³ |
| [MC006](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020210_f0847ade6bd94383a7ae1489_step_000_step) | 4 | 6 | 0 | 0.000771 | 元数据包络差异 |
| [MC008](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020241_7cfdabe86e62480d81f9fed9_step_000_step) | 5 | 10 | 0 | 1.111e-07 | 两种余量算法相差 0.0026135 mm³ |
| [MC009](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020251_c3cc9ce9a57844718d08a7c7_step_000_step) | 4 | 6 | 0 | 0 | 两种余量算法相差 8.497e-05 mm³ |
| [MC010](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020264_fda49c6714904e93b7de80ef_step_000_step) | 4 | 6 | 0 | 0 | 两种余量算法相差 0.0010019 mm³ |

**MC004 的交叠在哪里？** 按文件坐标，两个辅助件共同部分的包络约从 (5.850, −2.275, −30.650) 到 (11.650, 4.025, −24.350) mm。交换两件的求交顺序，并分别用各件体积减去差集体积，四个结果都约为 180.800228 mm³。复查时先对这里做剖切，再查两件是否处于同一装配状态。尚不能据此认定真实模具发生碰撞。

**未完成的两套。** MC001 在逐件求差时未取得有效结果，另行将产品与上模换序求交也遇到异常。MC003 的产品与 part01 求交未通过检查。两条的求交数字留空，不记为零。

余量分别按元数据包络逐件求差、包络体积减各件体积和两种算法计算。绝对差超过 0.000001 mm³ 且相对差超过 10⁻⁹ 才作提示。边界舍入与几何内核精度都可能影响结果，微小差异请回到几何检查，不能直接解释为生产缺陷。

## 无辅助件 · 31 套

| 案例 | 辅助件数 | 联合包络跨度（原值） | 产品包络（mm） | 工程核查题 |
|---|---:|---|---|---|
| [MC005](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020096_b07e4bf3a461437e845a104c_step_000_step) | 0 | 188.104 × 179.056 × 65.4 | 148.104 × 139.056 × 25.4 | 包络逐件差集和体积相减的结果不同，哪一步布尔运算需要重算？ |
| [MC012](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020285_33d5f444e6e548d1b06cf28d_step_001_step) | 0 | 133 × 65 × 87 | 83 × 15 × 37 | 2 个纵轴圆柱面，区分凸台与孔壁，并核查侧壁拔模。能由两半模直接脱开吗？ |
| [MC015](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020429_90b58da1905d4b369de1556a_step_000_step) | 0 | 324 × 222.4 × 152.075 | 254 × 152.4 × 92.075 | 1 个纵轴圆柱面，区分凸台与孔壁，并核查侧壁拔模。能由两半模直接脱开吗？ |
| [MC016](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020457_06ff51bad74944768bfc45f5_step_000_step) | 0 | 155.25 × 136.2 × 85.4 | 95.25 × 76.2 × 25.4 | 2 个纵轴圆柱面，区分凸台与孔壁，并核查侧壁拔模。能由两半模直接脱开吗？ |
| [MC017](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020478_5415a161baf0433fb1d8e3f3_step_000_step) | 0 | 232.4 × 172.507 × 176.326 | 152.4 × 66.308 × 96.326 | 4 个其他曲面，画截面，找法向翻转和零拔模位置。能由两半模直接脱开吗？ |
| [MC021](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020821_6b3fae2e02ee4c6f904f1faa_step_000_step) | 0 | 71.336 × 59.525 × 59.525 | 21.336 × 9.525 × 9.525 | 5 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。能由两半模直接脱开吗？ |
| [MC022](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020847_951bb1e1d1c4419a9db6967e_step_000_step) | 0 | 194.359 × 195.518 × 100 | 44.5 × 23 × 50 | 3 个纵轴圆柱面，区分凸台与孔壁，并核查侧壁拔模。能由两半模直接脱开吗？ |
| [MC031](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021185_e62b774f18b2481e97f912dd_step_000_step) | 0 | 136.2 × 72.7 × 72.7 | 76.2 × 12.7 × 12.7 | 3 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。能由两半模直接脱开吗？ |
| [MC034](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021307_0c45e0e6f2e9447681d481c9_step_000_step) | 0 | 90 × 64 × 50 | 40 × 14 × 10 | 2 个斜轴圆柱面，逐面追踪侧向遮挡和退让方向。能由两半模直接脱开吗？ |
| [MC036](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021427_77ec903a0f584af0a3a80e47_step_000_step) | 0 | 151.6 × 65.739 × 64.939 | 101.6 × 15.739 × 14.939 | 6 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。能由两半模直接脱开吗？ |
| [MC049](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030007_6ae03b5b62304dbea43be8aa_step_001_step) | 0 | 122.5 × 75 × 72.913 | 72.5 × 25 × 22.913 | 1 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。能由两半模直接脱开吗？ |
| [MC051](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030058_09e5ddbe0a5649a9ab26e199_step_001_step) | 0 | 105.45 × 70.901 × 55 | 65.45 × 30.901 × 15 | 3 个纵轴圆柱面，区分凸台与孔壁，并核查侧壁拔模。能由两半模直接脱开吗？ |
| [MC052](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030099_daeda2bbb5774f95bf7e73cb_step_000_step) | 0 | 148.401 × 94.973 × 52.019 | 108.401 × 54.973 × 12.019 | 8 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。能由两半模直接脱开吗？ |
| [MC053](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030116_29aad439b6674d6c8d5769cf_step_000_step) | 0 | 75.4 × 95.72 × 80.48 | 25.4 × 45.72 × 30.48 | 1 个纵轴圆柱面，区分凸台与孔壁，并核查侧壁拔模。能由两半模直接脱开吗？ |
| [MC054](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030157_77ff589b629b4a28a05a07ec_step_020_step) | 0 | 132.55 × 132.55 × 80.988 | 82.55 × 82.55 × 30.988 | 15 个纵轴圆柱面，区分凸台与孔壁，并核查侧壁拔模。能由两半模直接脱开吗？ |
| [MC056](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030187_80a2a41b50a1414e97c9c4fb_step_000_step) | 0 | 97.234 × 97.155 × 68.796 | 47.234 × 47.155 × 18.796 | 1 个其他曲面，画截面，找法向翻转和零拔模位置。能由两半模直接脱开吗？ |
| [MC077](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031057_f25ba059a90b429c93722aaf_step_000_step) | 0 | 145 × 160 × 80 | 85 × 100 × 20 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。能由两半模直接脱开吗？ |
| [MC086](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031349_56784cf38628400395aaa144_step_004_step) | 0 | 117 × 117 × 103 | 67 × 67 × 53 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。能由两半模直接脱开吗？ |
| [MC093](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031634_e6f5af2642ae499fa0d064da_step_000_step) | 0 | 99.05 × 92.7 × 83.81 | 19.05 × 12.7 × 3.81 | 7 个纵轴圆柱面，区分凸台与孔壁，并核查侧壁拔模。能由两半模直接脱开吗？ |
| [MC097](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031703_d4c8a2ad40ad40c68d63b3d0_step_000_step) | 0 | 238.751 × 156.201 × 99.051 | 158.75 × 76.2 × 19.05 | 4 个其他曲面，画截面，找法向翻转和零拔模位置。能由两半模直接脱开吗？ |
| [MC103](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031855_5d4729f4e2444f6b8851e037_step_000_step) | 0 | 227.093 × 150.566 × 115.877 | 126.764 × 50.564 × 15.875 | 10 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。能由两半模直接脱开吗？ |
| [MC106](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032009_bb83634ff76b4bc19601ba85_step_000_step) | 0 | 164.997 × 94.959 × 74.179 | 103.473 × 33.435 × 12.655 | 16 个其他曲面，画截面，找法向翻转和零拔模位置。能由两半模直接脱开吗？ |
| [MC107](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032154_f8b665dae69f4e3694f1665a_step_000_step) | 0 | 150 × 129.7 × 70 | 90 × 69.7 × 10 | 9 个纵轴圆柱面，区分凸台与孔壁，并核查侧壁拔模。能由两半模直接脱开吗？ |
| [MC111](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032251_92dd0703e3e64f2da0a0e931_step_001_step) | 0 | 85.4 × 83 × 66 | 25.4 × 23 × 6 | 27 个平面，标出平行于开模方向的侧面并检查拔模。能由两半模直接脱开吗？ |
| [MC113](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032289_a7ad2548603f4a929967867a_step_000_step) | 0 | 361.285 × 212.4 × 136.2 | 301.285 × 152.4 × 76.2 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。能由两半模直接脱开吗？ |
| [MC115](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032383_c5810a3baf554e5a9108ba18_step_001_step) | 0 | 87.496 × 80.638 × 64.763 | 27.496 × 20.638 × 4.763 | 12 个平面，标出平行于开模方向的侧面并检查拔模。能由两半模直接脱开吗？ |
| [MC118](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032484_7bc101b2b2074d1898b55926_step_000_step) | 0 | 123.897 × 62.7 × 62.383 | 73.897 × 12.7 × 12.383 | 8 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。能由两半模直接脱开吗？ |
| [MC121](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032578_d9fccab8c8a34e8aab5fc835_step_001_step) | 0 | 110.001 × 110.001 × 109.001 | — | 联合包络沿 X 最大，跨度 110.000682。找齐 3 件，先用同一单位和坐标复核包络，能否逐项对齐？ |
| [MC127](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032863_a6468a2c1a1349ebbe89b74b_step_001_step) | 0 | 60.088 × 45.088 × 31.088 | 40 × 25 × 11 | 1 个斜轴圆柱面，逐面追踪侧向遮挡和退让方向。能由两半模直接脱开吗？ |
| [MC130](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00033086_9412b644af2240c3ab6b6248_step_001_step) | 0 | 146.665 × 133.965 × 83.241 | 86.665 × 73.965 × 23.241 | 1 个圆锥面，逐面标出锥度方向和分型位置。能由两半模直接脱开吗？ |
| [MC133](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00033272_4694b79c869b49c8b3d54f95_step_003_step) | 0 | 190.701 × 187 × 187.059 | 130.701 × 127 × 127.059 | 5 个斜轴圆柱面，逐面追踪侧向遮挡和退让方向。能由两半模直接脱开吗？ |

## 单辅助件 · 35 套

| 案例 | 辅助件数 | 联合包络跨度（原值） | 产品包络（mm） | 工程核查题 |
|---|---:|---|---|---|
| [MC001](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020020_2711e246d17847f4818196c0_step_000_step) | 1 | 141.6 × 141.6 × 90.817 | 101.6 × 101.6 × 50.817 | 交换布尔运算顺序并核对几何容差，哪一对实体产生了无效结果？ |
| [MC006](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020210_f0847ade6bd94383a7ae1489_step_000_step) | 1 | 110.002 × 50.856 × 50.002 | 70 × 10.854 × 10 | 包络偏差 0.000771 mm，哪个坐标边界贡献最大？原始导出精度如何？ |
| [MC007](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020226_81162816152e4454b761d62c_step_000_step) | 1 | 59.05 × 56 × 59.561 | — | 联合包络沿 Z 最大，跨度 59.561063。找齐 4 件，先用同一单位和坐标复核包络，能否逐项对齐？ |
| [MC009](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020251_c3cc9ce9a57844718d08a7c7_step_000_step) | 1 | 187.95 × 143.5 × 156.2 | 107.95 × 63.5 × 76.2 | 包络逐件差集和体积相减的结果不同，哪一步布尔运算需要重算？ |
| [MC010](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020264_fda49c6714904e93b7de80ef_step_000_step) | 1 | 170.65 × 103.5 × 116.2 | 120.65 × 63.5 × 76.2 | 包络逐件差集和体积相减的结果不同，哪一步布尔运算需要重算？ |
| [MC011](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020274_ae1a8175572b4731a26307d0_step_000_step) | 1 | 177.5 × 125 × 130 | 117.5 × 75 × 80 | 12 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。该辅助件对应哪处成形面？ |
| [MC014](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020400_9efeb3e4aa8b4156930bd1b2_step_000_step) | 1 | 263.652 × 175.768 × 93.782 | 76.2 × 50.8 × 33.782 | 4 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。该辅助件对应哪处成形面？ |
| [MC019](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020631_2d483957ab5043daa47d43dd_step_000_step) | 1 | 1270 × 508 × 67.432 | 127 × 50.8 × 27.432 | 3 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。该辅助件对应哪处成形面？ |
| [MC023](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020873_3686c0f0109b4c3c99097fc9_step_000_step) | 1 | 150 × 97 × 92 | 100 × 47 × 42 | 5 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。该辅助件对应哪处成形面？ |
| [MC025](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020954_461c0240c39549d58db2750e_step_003_step) | 1 | 74.92 × 61.15 × 55 | 24.92 × 11.15 × 5 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。该辅助件对应哪处成形面？ |
| [MC030](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021111_8f423faa860f4e6f9517fa87_step_000_step) | 1 | 269.55 × 250.5 × 105.847 | 209.55 × 190.5 × 45.847 | 14 个纵轴圆柱面，区分凸台与孔壁，并核查侧壁拔模。该辅助件对应哪处成形面？ |
| [MC032](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021252_37243ccb382a49dfb731f1f1_step_000_step) | 1 | 88.365 × 88.365 × 60.299 | 38.365 × 38.365 × 10.299 | 1 个圆锥面，逐面标出锥度方向和分型位置。该辅助件对应哪处成形面？ |
| [MC033](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021272_8b0d4dace1064d53a394f654_step_000_step) | 1 | 90 × 67.75 × 67.75 | 65 × 27.75 × 27.75 | 4 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。该辅助件对应哪处成形面？ |
| [MC037](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021443_2a9bab60d0ba4be39c97ed89_step_008_step) | 1 | 127.624 × 85 × 125 | 77.624 × 35 × 75 | 2 个斜轴圆柱面，逐面追踪侧向遮挡和退让方向。该辅助件对应哪处成形面？ |
| [MC038](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021473_0fc0395183574839ab79438e_step_006_step) | 1 | 129 × 74.3 × 108.617 | 51.2 × 37.6 × 39.6 | 10 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。该辅助件对应哪处成形面？ |
| [MC040](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021518_23800810f1ab463696fc88cb_step_002_step) | 1 | 74 × 60 × 52 | 34 × 20 × 12 | 1 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。该辅助件对应哪处成形面？ |
| [MC041](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021568_7776f9f29ffb45ba9c9a4615_step_000_step) | 1 | 151.6 × 167.887 × 75.4 | 101.6 × 82.709 × 25.4 | 1 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。该辅助件对应哪处成形面？ |
| [MC043](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021618_75b863b1b99b44a9adfe592b_step_004_step) | 1 | 97 × 85 × 79.05 | 37 × 25 × 19.05 | 1 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。该辅助件对应哪处成形面？ |
| [MC050](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030014_0ef34aa1b15748a5b4ad7c0e_step_004_step) | 1 | 109.85 × 71.75 × 156.75 | 69.85 × 31.75 × 31.75 | 4 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。该辅助件对应哪处成形面？ |
| [MC059](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030235_45143e50d3114fd38404fd60_step_000_step) | 1 | 212.5 × 75 × 84.375 | 162.5 × 25 × 34.375 | 1 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。该辅助件对应哪处成形面？ |
| [MC060](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030242_db7b9f34f66e446b807772d9_step_000_step) | 1 | 164.985 × 131.2 × 151.6 | 114.985 × 76.225 × 101.6 | 4 个纵轴圆柱面，区分凸台与孔壁，并核查侧壁拔模。该辅助件对应哪处成形面？ |
| [MC062](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030362_8ff9449eccc64885baa58838_step_004_step) | 1 | 46.434 × 43 × 44.463 | 6.434 × 3 × 4.463 | 1 个纵轴圆柱面，区分凸台与孔壁，并核查侧壁拔模。该辅助件对应哪处成形面？ |
| [MC070](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030840_712a22adadae4e0d9fc08e59_step_000_step) | 1 | 91.324 × 102.4 × 80 | 21.324 × 17.4 × 10 | 16 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。该辅助件对应哪处成形面？ |
| [MC072](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030956_5f083f02add64f3981e3b32a_step_023_step) | 1 | 8700 × 5000 × 4900 | 7000 × 3200 × 3100 | 16 个平面，标出平行于开模方向的侧面并检查拔模。该辅助件对应哪处成形面？ |
| [MC080](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031177_e380de022b3a4f84a725ef6d_step_016_step) | 1 | 87 × 75 × 75 | 17 × 35 × 35 | 5 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。该辅助件对应哪处成形面？ |
| [MC081](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031188_94d7a443e81447829c2721d7_step_002_step) | 1 | 96 × 104 × 303 | 46 × 54 × 218 | 5 个纵轴圆柱面，区分凸台与孔壁，并核查侧壁拔模。该辅助件对应哪处成形面？ |
| [MC087](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031377_800cbee5130b4394860582bf_step_001_step) | 1 | 8960 × 9525 × 7430 | 2960 × 3525 × 1430 | 15 个平面，标出平行于开模方向的侧面并检查拔模。该辅助件对应哪处成形面？ |
| [MC101](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031825_61c38a1f819e4c2a99a173f1_step_000_step) | 1 | 421.625 × 122.164 × 122.164 | 301.625 × 42.164 × 42.164 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。该辅助件对应哪处成形面？ |
| [MC114](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032322_83581540e7d744b09f75ff7d_step_009_step) | 1 | 90 × 84 × 66 | 30 × 24 × 6 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。该辅助件对应哪处成形面？ |
| [MC116](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032401_e004922dd88548079de299a7_step_000_step) | 1 | 133.682 × 133.33 × 78.52 | 83.682 × 83.33 × 28.52 | 9 个纵轴圆柱面，区分凸台与孔壁，并核查侧壁拔模。该辅助件对应哪处成形面？ |
| [MC117](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032421_095b76d250434e5f9b78d520_step_000_step) | 1 | 157.95 × 94.45 × 192.498 | 107.95 × 44.45 × 72.898 | 8 个纵轴圆柱面，区分凸台与孔壁，并核查侧壁拔模。该辅助件对应哪处成形面？ |
| [MC119](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032509_406ce83213ec4060b081d3ba_step_000_step) | 1 | 134.182 × 69.05 × 62.7 | 59.182 × 19.05 × 12.7 | 1 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。该辅助件对应哪处成形面？ |
| [MC122](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032600_5adab9b5ff2245eea082d4a1_step_000_step) | 1 | 170 × 145.85 × 135 | 110 × 85.85 × 75 | 8 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。该辅助件对应哪处成形面？ |
| [MC125](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032830_027473c6461b4cf4ad900e6e_step_000_step) | 1 | 204 × 164 × 100.5 | 112 × 104 × 40.5 | 5 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。该辅助件对应哪处成形面？ |
| [MC126](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032836_79544e0a6dd746ae8a8a2b2d_step_000_step) | 1 | 60.25 × 49 × 46.75 | 20.25 × 9 × 6.75 | 5 个纵轴圆柱面，区分凸台与孔壁，并核查侧壁拔模。该辅助件对应哪处成形面？ |

## 双辅助件 · 44 套

| 案例 | 辅助件数 | 联合包络跨度（原值） | 产品包络（mm） | 工程核查题 |
|---|---:|---|---|---|
| [MC002](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020035_48bc31d9ca4e494a91d35432_step_000_step) | 2 | 126.2 × 135.25 × 65.4 | 76.2 × 95.25 × 25.4 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC003](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020063_64ab415398dc46bb87149990_step_000_step) | 2 | 138 × 85 × 60 | 98 × 45 × 20 | 交换布尔运算顺序并核对几何容差，哪一对实体产生了无效结果？ |
| [MC008](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020241_7cfdabe86e62480d81f9fed9_step_000_step) | 2 | 167 × 184.249 × 70.4 | 127 × 144.249 × 25.4 | 包络逐件差集和体积相减的结果不同，哪一步布尔运算需要重算？ |
| [MC018](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020534_91ca5b69240445dd895212f7_step_021_step) | 2 | 86.75 × 86.75 × 64 | 22.5 × 22.5 × 9.9 | 9 个纵轴圆柱面，区分凸台与孔壁，并核查侧壁拔模。两件的退出次序会互相遮挡吗？ |
| [MC026](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020972_8138cc66342b443c8406aeac_step_000_step) | 2 | 192.877 × 217.42 × 173.058 | 142.875 × 79.375 × 108.055 | 8 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC028](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021017_3c31a35367f64d418da54f23_step_000_step) | 2 | 145.25 × 126.2 × 75.4 | 95.25 × 76.2 × 25.4 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC029](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021037_4cbbbd40902f41a2927bdd79_step_000_step) | 2 | 129.53 × 195.846 × 168.425 | 79.53 × 145.846 × 98.425 | 18 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC035](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021330_047cecf5b339400d89c6699f_step_000_step) | 2 | 63 × 70 × 70 | 13 × 20 × 20 | 3 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC039](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021494_898283f3cbd6415398252a36_step_003_step) | 2 | 59 × 66 × 66 | 9 × 16 × 16 | 6 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC042](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021593_75c82c6b0696455f940b2758_step_009_step) | 2 | 70.574 × 70.574 × 59.525 | 20.574 × 20.574 × 9.525 | 1 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC046](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021807_2bf836a39b044fcba535f549_step_000_step) | 2 | 140 × 111 × 80 | 70 × 61 × 30 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC047](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021812_f4cd92b45f3145989bc409b3_step_000_step) | 2 | 87.5 × 88 × 65 | 25 × 38 × 15 | 4 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC048](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021822_b2a06d1f489e4a9497945f79_step_000_step) | 2 | 157.95 × 113.5 × 126.2 | 107.95 × 63.5 × 76.2 | 11 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC055](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030173_ef959d9b019e4d03852de75f_step_001_step) | 2 | 136.131 × 81.75 × 91.75 | 86.131 × 31.75 × 31.75 | 1 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC057](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030220_45a9dfe8b9264a9ea12be9a7_step_000_step) | 2 | 75.4 × 75.4 × 75.4 | 25.4 × 25.4 × 25.4 | 1 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC058](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030226_7084adcf92644cc2922ee786_step_002_step) | 2 | 151.6 × 88.1 × 88.1 | 101.6 × 38.1 × 38.1 | 9 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC061](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030284_d8248cfd1009442ebd83fb29_step_001_step) | 2 | 131.231 × 110 × 85 | 81.231 × 40 × 35 | 6 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC065](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030580_310fa206b8a14e5ea8b3f62d_step_001_step) | 2 | 121.59 × 75.4 × 84.29 | 25.4 × 25.4 × 34.29 | 4 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC066](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030616_0caf9a60f396484cbe6083c7_step_000_step) | 2 | 201.731 × 113.5 × 126.2 | 116.731 × 63.5 × 76.2 | 12 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC067](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030657_af6db794c4824215ad36ea04_step_006_step) | 2 | 92 × 115 × 130 | 42 × 30 × 80 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC068](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030754_b625b446a44b49cead87a8e9_step_044_step) | 2 | 78 × 67 × 57.9 | 28 × 12 × 7.9 | 4 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC074](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031016_24af5d4675864b72bf740f33_step_001_step) | 2 | 337.8 × 225.548 × 225.548 | 177.8 × 145.548 × 145.548 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC076](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031052_834c0e277d14477582b83c52_step_000_step) | 2 | 166.09 × 170.053 × 70 | 54.591 × 82.022 × 10 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC078](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031142_ef9900d1de364f24a1218d6b_step_001_step) | 2 | 122.418 × 193.218 × 99.05 | 42.418 × 93.218 × 19.05 | 6 个纵轴圆柱面，区分凸台与孔壁，并核查侧壁拔模。两件的退出次序会互相遮挡吗？ |
| [MC079](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031157_0764a5ca75844989aa33630d_step_000_step) | 2 | 144.5 × 118.1 × 101 | 64.5 × 38.1 × 21 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC082](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031191_1f79be668ed94b6f91c15557_step_001_step) | 2 | 186 × 108.641 × 70 | 86 × 58.641 × 20 | 3 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC084](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031210_9643da4778ab413381cc7038_step_002_step) | 2 | 102 × 102.3 × 102.445 | 32 × 32.3 × 32.445 | 24 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC085](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031301_e68fb4c6f15942f588535752_step_001_step) | 2 | 75.4 × 75.4 × 88.1 | 25.4 × 25.4 × 38.1 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC088](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031427_ad0c3962b7b24a738b8e7dd9_step_000_step) | 2 | 216.275 × 191.275 × 136.2 | 92.075 × 92.075 × 76.2 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC089](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031443_8d1f8d8848e44213ba8a6a98_step_000_step) | 2 | 200 × 150 × 350 | 100 × 100 × 250 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC090](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031587_80e17c7b74d54df0b1a9ad45_step_007_step) | 2 | 137 × 113 × 73 | 77 × 53 × 13 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC095](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031656_facc34e50c7b402296931b57_step_000_step) | 2 | 266 × 306 × 90 | 146 × 146 × 30 | 8 个圆锥面，逐面标出锥度方向和分型位置。两件的退出次序会互相遮挡吗？ |
| [MC096](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031663_ce78d5b454af405ebc1534be_step_000_step) | 2 | 157 × 80 × 106.536 | 97 × 20 × 46.536 | 27 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC099](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031759_89677ee8ff2d4ebfb2da6646_step_009_step) | 2 | 183.5 × 216.068 × 130.8 | 63.5 × 63.5 × 50.8 | 9 个纵轴圆柱面，区分凸台与孔壁，并核查侧壁拔模。两件的退出次序会互相遮挡吗？ |
| [MC100](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031775_13928620fb0d4180a32277ef_step_000_step) | 2 | 175.725 × 130.8 × 99.05 | 85.725 × 50.8 × 19.05 | 4 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC102](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031849_ce64ab67a5024490ba772e75_step_000_step) | 2 | 188.9 × 149.213 × 125.4 | 88.9 × 49.213 × 25.4 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC105](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031987_5a6dee15407343a7b86a93fc_step_000_step) | 2 | 167.275 × 156.275 × 136.2 | 92.075 × 92.075 × 76.2 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC108](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032158_71bc9095c6a84db6b3b0fcef_step_000_step) | 2 | 119 × 102 × 49.6 | 39 × 42 × 9.6 | 4 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC112](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032276_07ebd941e0a64605b1148f1c_step_004_step) | 2 | 768 × 314 × 412.4 | 508 × 254 × 152.4 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC123](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032724_2b7445d46e814948b903425d_step_057_step) | 2 | 178.981 × 99 × 86 | 113.981 × 39 × 26 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC124](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032757_85fbc2bddb3c429183c4ad17_step_002_step) | 2 | 106 × 105 × 85 | 46 × 25 × 25 | 16 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC128](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032932_ad246cd578784a469754984a_step_002_step) | 2 | 70 × 87 × 69.836 | 20 × 37 × 19.836 | 4 个斜轴圆柱面，逐面追踪侧向遮挡和退让方向。两件的退出次序会互相遮挡吗？ |
| [MC129](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00033006_701a6de652e54e0ca249f3ce_step_001_step) | 2 | 63.19 × 73.782 × 65.4 | 23.19 × 33.782 × 25.4 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |
| [MC132](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00033265_0ab75d6d398a4cb4831154c0_step_001_step) | 2 | 263.2 × 246.508 × 85.4 | 203.2 × 146.508 × 25.4 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。两件的退出次序会互相遮挡吗？ |

## 三件及以上 · 23 套

| 案例 | 辅助件数 | 联合包络跨度（原值） | 产品包络（mm） | 工程核查题 |
|---|---:|---|---|---|
| [MC004](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020069_3496be29222c4e95b478264a_step_002_step) | 3 | 67.5 × 61.75 × 55 | 27.5 × 21.75 × 15 | part01 × part03 出现 180.800228 mm³ 静态相交，剖切后能否定位重叠区域并核对坐标？ |
| [MC013](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020343_f739a49e305c4d45baef4f21_step_000_step) | 3 | 74.568 × 82.899 × 65 | 29.568 × 29.568 × 25 | 6 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。3 件各需怎样的退让空间与先后次序？ |
| [MC020](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020710_223ae8753e3a4c048e306600_step_001_step) | 5 | 100 × 75 × 70 | 50 × 25 × 20 | 4 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。5 件各需怎样的退让空间与先后次序？ |
| [MC024](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020929_b4a0c96106ff47289861eeb8_step_000_step) | 3 | 100 × 100 × 100 | 50 × 50 × 50 | 4 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。3 件各需怎样的退让空间与先后次序？ |
| [MC027](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021011_f62133dc7a4d4a85b8f328a9_step_001_step) | 3 | 157.95 × 81.75 × 81.75 | 107.95 × 31.75 × 31.75 | 4 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。3 件各需怎样的退让空间与先后次序？ |
| [MC044](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021724_e7cc1c108d7b4d27a26dc960_step_001_step) | 3 | 183.148 × 141 × 82 | 113.148 × 71 × 12 | 7 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。3 件各需怎样的退让空间与先后次序？ |
| [MC045](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00021768_40e18390c50b4ecbaa52a92d_step_003_step) | 8 | 344 × 324 × 222.4 | 254 × 254 × 152.4 | 9 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。8 件各需怎样的退让空间与先后次序？ |
| [MC063](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030432_67fa986d56e74ad2a1edd5de_step_001_step) | 3 | 89.3 × 74 × 64.3 | 14.3 × 24 × 14.3 | 7 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。3 件各需怎样的退让空间与先后次序？ |
| [MC064](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030573_57abd35243c54fbcbbe7433a_step_005_step) | 4 | 228.366 × 182.866 × 135.001 | 99.922 × 94.422 × 75 | 4 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。4 件各需怎样的退让空间与先后次序？ |
| [MC069](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030839_14e2682471b14ce1bda59a40_step_000_step) | 5 | 237.4 × 139.85 × 139.85 | 152.4 × 69.85 × 69.85 | 5 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。5 件各需怎样的退让空间与先后次序？ |
| [MC071](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00030905_eed5392852444b70aff7636c_step_000_step) | 3 | 518.3 × 396.035 × 214.3 | 368.3 × 246.035 × 114.3 | 4 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。3 件各需怎样的退让空间与先后次序？ |
| [MC073](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031008_ffcf022241254f19af43ccd4_step_001_step) | 3 | 181.6 × 130.48 × 118.1 | 101.6 × 30.48 × 38.1 | 3 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。3 件各需怎样的退让空间与先后次序？ |
| [MC075](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031022_92638d6c81eb4b8e9a8d8821_step_000_step) | 18 | 167.757 × 89.398 × 94.859 | 87.757 × 9.398 × 14.859 | 22 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。18 件各需怎样的退让空间与先后次序？ |
| [MC083](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031203_9ff10c1845794d49b186482f_step_003_step) | 4 | 135 × 86 × 81 | 65 × 16 × 11 | 11 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。4 件各需怎样的退让空间与先后次序？ |
| [MC091](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031596_68af6f40d47e4d7e9496796b_step_000_step) | 3 | 56 × 58 × 70 | 16 × 18 × 10 | 3 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。3 件各需怎样的退让空间与先后次序？ |
| [MC092](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031611_29a27ec3bf1243c1a6054900_step_002_step) | 5 | 230 × 205 × 155 | 95 × 125 × 75 | 5 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。5 件各需怎样的退让空间与先后次序？ |
| [MC094](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031646_e68455859f3d48208823e2c0_step_000_step) | 4 | 844 × 754 × 454 | 254 × 254 × 254 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。4 件各需怎样的退让空间与先后次序？ |
| [MC098](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031738_99f395c5176c4fe494add5d1_step_000_step) | 4 | 141.232 × 200 × 132 | 61.232 × 75 × 52 | 6 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。4 件各需怎样的退让空间与先后次序？ |
| [MC104](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031886_ccfe20c177d54b38a045ef44_step_000_step) | 4 | 328.252 × 489.412 × 356.422 | 228.252 × 206.885 × 208.63 | 8 个斜轴圆柱面，逐面追踪侧向遮挡和退让方向。4 件各需怎样的退让空间与先后次序？ |
| [MC109](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032190_8d73aaf44d9645b887efee79_step_001_step) | 4 | 175 × 101.2 × 80.2 | 135 × 61.2 × 40.2 | 10 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。4 件各需怎样的退让空间与先后次序？ |
| [MC110](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032226_cbb11e732cc642be85636ef2_step_000_step) | 3 | 107 × 78 × 82 | 47 × 18 × 22 | 2 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。3 件各需怎样的退让空间与先后次序？ |
| [MC120](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00032512_5d1d5bfbcab84594a7304e86_step_000_step) | 4 | 114.61 × 110.326 × 87.361 | 54.61 × 45.326 × 27.361 | 9 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。4 件各需怎样的退让空间与先后次序？ |
| [MC131](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00033171_1783f7f816af44c8aec37e26_step_014_step) | 4 | 69.988 × 60.848 × 50 | 21.443 × 20.848 × 10 | 4 个横轴圆柱面，区分外圆、圆角和孔壁，逐处检查遮挡。4 件各需怎样的退让空间与先后次序？ |

## 取样方法及证据边界

- 来源为 [AIMold 项目页](https://tb2-sy.github.io/aimold/)所列的 [MoldCAD 数据集](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee)。本次固定提交为 `9278af2d0965497d064eac5828465dfc58c3e6ee`，复核日期为 2026-12-29（北京时间）。原件按来源方条件获取，本索引只附链接、派生统计和核查题。
- 读取[首批 1,000 条目录](https://huggingface.co/api/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee?limit=1000)。限取“8 位编号、24 位十六进制键、step、序号、step”的标准命名，跳过增强版、改名后缀及已单独演示的 00020000 所在来源键。每个来源键只取第一例，在剩余 665 个候选中按目录顺序取前 138 个核查。来源键是保守分组依据，不能证明不同客户、商用产品或几何完全独立。
- 核实 metadata.txt 中声明数量、成功数、逐项名称和共同前缀，要求产品、上模、下模各一件，辅助件连续编号。联合包络为 Max 减 Min，顺序为 X、Y、Z。元数据未单列长度单位，独立的产品包络来自毫米制 STEP。两类数据均不能直接当作模架规格。
- 产品 STEP 按单件 330,000 字节和批次总量限制抽取。以 Python 3.12.8 和 OCP 7.9.3.1 读入，检查单一根、单一实体和 BRepCheck 有效性，再按原坐标计算包络、闭合体积、表面积及分面统计。分面方向以圆柱轴向量与 Z 轴点积绝对值判别，接近 0 或 1 的阈值为 10⁻⁷。其他曲面指平面、圆柱面和圆锥面以外的面。
- 体积和表面积分别保留三位小数后同时相等的产品先按疑似重复处理，仅保留前例。两组候选按包络最小点平移对齐后，双向差集都还有非零体积，尚未证实为同一几何。若缺产品 STEP，联合包络三向跨度排序后保留三位相同的重复项也暂不收录。外形近似、变换比例和未取得几何的隐性重复仍可能存在。
- 完整抽查时用原坐标做实体布尔交集。联合包络最大偏差取六个边界相对元数据差值的绝对值最大项。超过 0.000001 mm 列为复核项，作为数值差异提示。它不能代替公差、配合或设计批准。产品几何通过的条目也没有验证材料、充填、冷却、抽芯、顶出、加工、装机或试模。

## 排除及待核 · 5 条

以下条目均未计入案例总数。异常标签只说明自动解析无法确认，仍需查看原图。

| 原目录 | 原因 |
|---|---|
| [00020088](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020088_73ac1ea05f424210ba4a4ef1_step_000_step) | 含未识别标签 .prt |
| [00020108](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020108_b27a1602d1d44a3d89140ce4_step_008_step) | 含未识别标签 _part02d |
| [00020360](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020360_150938821f8c4113a28551a7_step_000_step) | 面积体积均相同，疑似重复 MC002 |
| [00020878](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00020878_762456bbc4514f5f93c8a8c3_step_000_step) | 产品读到一个实体，但未通过 BRepCheck 有效性检查 |
| [00031111](https://huggingface.co/datasets/bruno428/mold_data/tree/9278af2d0965497d064eac5828465dfc58c3e6ee/00031111_764d5bdca66f4c46b687214a_step_011_step) | 面积体积均相同，疑似重复 MC042 |
