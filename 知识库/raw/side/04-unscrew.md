# DME 液压旋退装置 Mold Saver 盖件算例｜来源笔记

[DME HUD 应用指南](https://www.dme.net/wp-content/uploads/InstallationInstructions/HUD-Application-Guide.pdf)

指南 A.1–A.4 给出盖外径 1.206 英寸、螺纹大径 1.106 英寸、导程 0.157 英寸和牙段长 0.422 英寸。B.1 方案一把牙段长度除以导程，再按本算例加至少半圈，取 3.2 圈。方案二让推板完成剩余分离，须考虑芯子仍在盖内的重叠。

F、H、I 节继续核对齿轮节径、行程、腔距与驱动力。L 节还涉及主推板和防转推板。不能把圈数单独当作油缸选型结论。

[Siemens NX 模具设计验证](https://www.siemens.com/en-us/products/nx-manufacturing/tooling-fixture-design/mold-design/)介绍了倒扣识别、不同位置的间隙检查及动态碰撞检测。对应条目的 UG 检查步骤是针对案例拟定的验证建议，未对用户模型执行。

## 公式与两种脱开状态复核

[DME 指南第 2 页 B.1](https://www.dme.net/wp-content/uploads/InstallationInstructions/HUD-Application-Guide.pdf#page=2) 的第一方案按牙段长 0.422 英寸除以导程 0.157 英寸每转，算得 2.687898089 圈。按本例加至少 0.5 圈，得到 3.187898089 圈，保留两位为 3.19 圈，手册实际采用 3.2 圈。对应相对轴向行程 3.2 × 0.157 = 0.5024 英寸，手册注明该方案芯子完全退出盖内。

第二方案依据该盖实际脱牙所需的 1.25 圈加 0.5 圈，得 1.75 圈，芯子仍有一段位于盖内，交由推板完成分离。两方案条件不同，不能把第二方案的剩余搭接套到第一方案。每转 360°，故旋转角度除以 360° 后乘导程即得相对轴向位移大小。

[返回专题](../../wiki/side/04-unscrew.md) · [专题与规则索引](../../wiki/index.md)
