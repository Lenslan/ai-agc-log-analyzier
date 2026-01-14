---
name: wifi-log-analysis
description: "解析 Wi‑Fi 芯片 RF 测试日志（灵敏度 / ACR / AACR），并与参考指标进行自动比对，输出按 band 与 path 维度的差距分析结果。日志文件名包含time/sens/acr等关键词可用来识别。适用于芯片验证、RF 调试与量产测试分析流程。不用于通用日志搜索或非 Wi‑Fi 测试数据。"
---

# Wi‑Fi Log Analysis Skill

## 技能概述

该 Skill 面向 **Wi‑Fi 芯片测试日志分析** 场景，自动读取测试日志文件（TXT 或 Excel），识别并解析以下三类 RF 测试项：

- **Sensitivity（灵敏度）**
- **ACR（Adjacent Channel Rejection，邻道抑制）**
- **AACR（Alternate Adjacent Channel Rejection，隔道抑制）**

解析后的测试结果将与 `reference/` 目录下提供的 **目标指标** 进行逐项比对，并输出结构化的比对总结，明确：

- 是否满足参考指标
- 未达标点位（band / path / format / bandwidth / rate / channel）
- 与参考指标的 **差距值（dB）**

该 Skill 主要服务于 **RF 能力评估、芯片 bring‑up、问题定位与回归分析**，而非简单的数据查看或格式转换。

---

## 支持的测试项定义

### 1. Sensitivity（灵敏度）

- **定义**：
  在指定 **带宽（BW）/ 信号格式 / 速率 / 信道** 条件下，
  芯片仍可正常解调的 **最小输入信号功率（dBm）**。

- **判据**：
  - Packet Error Rate (**PER**) = **10%**

- **物理意义**：
  表征接收链路的整体 RF + Baseband 解调能力，数值越小（越负）表示性能越好。

- **格式解释**：
  - MODE: 共有11a/11b/11g/11n/11ac/11ax 几种format
  - BW： 共有20MHz/40MHz/80MHz/160MHz 几种带宽
  - rate：MCS0-MCS11(或者6Mbps-54Mbps) 不同格式、带宽下会有不同
  - 标准（dBm）： 忽略

---

### 2. ACR（邻道抑制）

- **定义**：
  在指定 **格式 / 带宽 / 速率** 的目标信号存在时，
  芯片仍可正常解调目标信号的情况下，
  **邻道干扰信号允许的最大功率（dBm）**。

- **判据**：
  - PER = **10%**

- **物理意义**：
  衡量芯片在邻道干扰下的抗干扰能力。

- **格式解释**：
  - Mode: 0/2/4/5 分别对应：11abg/11n/11ac/11ax 几种format
  - BW： 
      - 0/1 => 20MHz
      - 2   => 40MHz
      - 3   => 80MHz
      - 4   => 160MHz
  - Rate: 0-11 分别对应MCS0-MCS11
  - Channel/Center_Freq/ACR_Freq： 对应主20信道/中心频点/ACR 干扰功率频点
  - Input Power: 表示信号的功率（dBm）
  - ACR Power: 干扰功率，表征该点的测试性能
  - PER: 该功率点的per，可忽略
  - Value: ACR Power - Input Power 的差值
  - Standard: 协议要求的Valued 值
  - Difference: Value - Standard 的差值
  - ACR_result: Difference > 0 的布尔值
---

### 3. AACR（隔道抑制）

- **定义**：
  与 ACR 类似，但干扰源位于 **更远的邻道（隔道）** 频谱位置。

- **差异点**：
  - 干扰能量更大
  - 反映接收滤波与线性度的综合能力

- **格式解释**：
  - Mode: 0/2/4/5 分别对应：11abg/11n/11ac/11ax 几种format
  - BW： 
      - 0/1 => 20MHz
      - 2   => 40MHz
      - 3   => 80MHz
      - 4   => 160MHz
  - Rate: 0-11 分别对应MCS0-MCS11
  - Channel/Center_Freq/ACR_Freq： 对应主20信道/中心频点/ACR 干扰功率频点
  - Input Power: 表示信号的功率（dBm）
  - ACR Power: 干扰功率，表征该点的测试性能
  - PER: 该功率点的per，可忽略
  - Value: ACR Power - Input Power 的差值
  - Standard: 协议要求的Valued 值
  - Difference: Value - Standard 的差值
  - ACR_result: Difference > 0 的布尔值

---

## 输入数据说明

### 1. 日志文件格式

- 支持格式：
  - `*.txt`
  - `*.xlsx`

- 文件命名大致包含以下元素之一：

```
{sens|acr|aacr}_#{board_id}_{test_time}.{txt|excel}
```

**示例**：

```
sens_#A12_20250105.txt
acr_#B07_20250106.xlsx
aacr_#A12_20250107.txt
```

> Skill 将通过文件名自动识别测试类型、板卡 ID 与测试时间。

---

### 2. Reference 目录

`reference/` 目录中存放 **官方 / 目标测试指标**，特点如下：

- 按 **测试项** 分类：
  - sensitivity
  - acr
  - aacr

- 按 **Band** 分类：
  - LB（Low Band）
  - HB（High Band）

- 每个 reference 文件中包含：
  - format
  - bandwidth
  - rate
  - channel（如适用）
  - target value（dBm）

---

## Path 与 Band 处理规则

- 同一次测试中，可能存在：
  - **不同 RF path（如 path0 / path1）**
  - **不同 band（HB / LB）**

- Skill 行为：
  - 自动区分 **band**
  - 自动区分 **path**
  - 对每个 `(band, path)` 组合 **独立进行比对与输出结果**

---

## Skill 功能清单

### 核心能力

- 解析 TXT / Excel 格式的 Wi‑Fi 测试日志
- 自动识别测试类型（sens / acr / aacr）
- 按 band / path / format / BW / rate / channel 结构化抽取数据
- 加载 reference 目标指标
- 逐行逐列的与 reference 目标指标进行比对
- 如果测试结果中的频点在 reference 中找不到，那就取均值来作为 reference 的目标指标

### 输出能力

- 不达标点位清单
- 与 reference 的 **dB 差距**（测试值 − 目标值）
- 按以下维度分组输出：
  - Test item
  - Band
  - Path

---

## 输出示例（概念）

```
[Test Item] Sensitivity
Band: LB
Path: Path0

- OFDM - HT | 20MHz | MCS7 | CH6
  Target : -72.0 dBm
  Result : -69.5 dBm
  Gap    : +2.5 dB  (FAIL)

```

---

## Scripts 目录说明

`Scripts/` 目录中提供可直接调用的 Python 脚本：

- `excel_to_markdown.py`
  - 将excel 日志文件转为 markdown 格式输出

- `txt_to_markdown.py`
  - 将txt 日志文件转为 markdown 格式输出

Skill 将：

- 根据文件后缀自动选择脚本
- 统一转换为大模型可以更好识别的markdown 格式

---

## 使用边界（Important）

- 仅适用于 **Wi‑Fi 芯片 RF 测试日志**
- 仅支持 **Sensitivity / ACR / AACR** 三类测试
- 不用于：
  - 通用日志搜索
  - 非 RF / 非 Wi‑Fi 测试
  - 原始数据绘图或波形分析

---

## 典型使用场景

- 芯片测试的日志分析

---

## 关键词

`Wi‑Fi` · `RF` · `Sensitivity` · `ACR` · `AACR` · `PER` · `Log Analysis`

