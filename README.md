# compressor_calc

`compressor_calc` 是一个面向压缩机流体仿真前期理论计算的 Python 桌面工具。当前版本使用 `tkinter + ttk` 构建 GUI，保留独立的计算模块，适合做工况核算、参数校核和后续功能扩展。

## 安装

建议使用 Python 3.10 或以上版本。安装依赖：

```bash
python -m pip install -r requirements.txt
```

依赖包括：

- `CoolProp>=7.0`：工质热物性和输运性质计算
- `pytest>=8.0`：基础测试

## 启动方式

```bash
python main.py
```

程序启动后会打开桌面 GUI 窗口，标题为“压缩机流体仿真理论计算工具”。

## 功能页面

### 1. 工质物性查询

输入：

- 工质：`R32`、`R410A`、`R290`、`水蒸气`
- 压力：`MPa`
- 温度：`℃`

输出：

- 压力 `MPa`
- 温度 `℃`
- 密度 `kg/m3`
- 焓 `kJ/kg`
- 熵 `kJ/(kg·K)`
- 定压比热 `kJ/(kg·K)`
- 定容比热 `kJ/(kg·K)`
- 动力黏度 `Pa·s`
- 导热系数 `W/(m·K)`
- 相态

### 2. 气缸排量计算

输入：

- 气缸内径 `mm`
- 滚子外径 `mm`
- 偏心量 `mm`
- 气缸高度 `mm`
- 气缸数

输出：

- 理论排量 `cm3/rev`
- 理论排量 `m3/rev`

### 3. 理论质量流量计算

输入：

- 理论排量 `cm3/rev`
- 转速 `rpm`
- 吸气密度 `kg/m3`
- 容积效率

输出：

- 理论质量流量 `kg/s`
- 理论质量流量 `kg/h`

### 4. 制冷量计算

输入：

- 质量流量 `kg/s`
- 蒸发器出口焓 `kJ/kg`
- 蒸发器入口焓 `kJ/kg`

输出：

- 制冷量 `W`
- 制冷量 `kW`

当出口焓小于入口焓时，程序仍会给出结果，同时提示当前焓差为负。

## 工质名称映射

GUI 选择项和底层计算映射如下：

- `R32 -> R32`
- `R410A -> R410A`
- `R290 -> Propane`
- `水蒸气 / Water / 水 -> Water`

所有物性统一由 CoolProp 提供，不在项目中硬编码物性表。

## 单位说明

程序界面使用工程单位输入，内部统一转换到 SI 单位后计算。

| 项目 | 输入单位 | 内部单位 | 输出单位 |
| --- | --- | --- | --- |
| 压力 | MPa | Pa | MPa |
| 温度 | ℃ | K | ℃ |
| 长度 | mm | m | cm3/rev, m3/rev |
| 排量 | cm3/rev | m3/rev | cm3/rev, m3/rev |
| 转速 | rpm | rpm | rpm |
| 焓 | kJ/kg | J/kg | kJ/kg |
| 质量流量 | kg/s | kg/s | kg/s, kg/h |
| 制冷量 | W | W | W, kW |

## 理论假设

### 滚动转子压缩机理论排量

第一版采用近似公式：

```text
V_disp = pi * (D_cyl - D_roller) * e * H * cylinders
```

其中：

- `D_cyl`：气缸内径，m
- `D_roller`：滚子直径，m
- `e`：偏心量，m
- `H`：气缸高度，m
- `cylinders`：气缸数量

### 理论质量流量

```text
m_dot = V_disp * speed_rpm / 60 * rho_suction * eta_v
```

### 制冷量

```text
Q = m_dot * (h_out - h_in)
```

当前版本用于理论估算，不包含完整阀流、泄漏、换热器和整机系统仿真。

## 测试

运行测试：

```bash
python -m pytest
```

当前测试覆盖：

- 滚动转子压缩机理论排量计算
- 理论质量流量计算
- 基础制冷量计算

## 项目结构

```text
compressor_calc/
├─ README.md
├─ requirements.txt
├─ main.py
├─ compressor_calc/
│  ├─ __init__.py
│  ├─ fluids.py
│  ├─ geometry.py
│  ├─ performance.py
│  ├─ units.py
│  └─ gui.py
└─ tests/
   ├─ test_geometry.py
   └─ test_performance.py
```
