# Diabetes Health Indicators Dataset 数据集说明

本文档记录 **Diabetes Health Indicators Dataset**（糖尿病健康指标数据集）的出处、结构与字段说明，供本实验数据接入、预处理与建模使用。

---

## 一、数据集概览

| 项目 | 说明 |
|------|------|
| **数据集名称** | Diabetes Health Indicators Dataset（CDC Diabetes Health Indicators） |
| **来源** | CDC BRFSS（Behavioral Risk Factor Surveillance System）2015 年度调查数据 |
| **Kaggle 地址** | [alexteboul/diabetes-health-indicators-dataset](https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset) |
| **UCI 地址** | [UCI ML Repository - Dataset 891](https://archive.ics.uci.edu/dataset/891/cdc+diabetes+health+indicators) |
| **样本量** | **253,680** 条（每人一条记录） |
| **特征数** | **21** 个（与实验要求的「21 个指标」一致） |
| **目标变量** | 是否糖尿病/前期（二分类或多分类，见下文） |
| **缺失值** | **无**（已预处理） |
| **数据类型** | 表格、多变量；特征为分类/整数 |
| **任务类型** | 分类（Classification） |
| **创建目的** | 理解美国居民生活方式与糖尿病之间的关系 |
| **资助方** | CDC（美国疾病控制与预防中心） |

---

## 二、文件说明（Kaggle）

常见文件名与用途：

| 文件名 | 说明 |
|--------|------|
| `diabetes_012_health_indicators_BRFSS2015.csv` | 目标为三分类：0=健康，1=前期糖尿病，2=糖尿病 |
| `diabetes_binary_health_indicators_BRFSS2015.csv` | 目标为二分类：0=无糖尿病，1=前期或糖尿病（**与实验「是否患病」一致，推荐**） |

实验若采用「是否患病」作为标签，请使用 **binary** 版本。

---

## 三、变量与特征说明

### 3.1 目标变量（Target）

| 变量名 | 角色 | 类型 | 说明 | 缺失 |
|--------|------|------|------|------|
| **Diabetes_binary** | Target | Binary | 0 = 无糖尿病；1 = 前期糖尿病或糖尿病 | 无 |

三分类版本中为 **Diabetes_012**：0 = 健康，1 = 前期，2 = 糖尿病。

### 3.2 特征变量（21 个）

#### 生理与健康指标

| 变量名 | 类型 | 说明 | 取值/单位 | 缺失 |
|--------|------|------|-----------|------|
| **HighBP** | Binary | 是否高血压 | 0=否，1=是 | 无 |
| **HighChol** | Binary | 是否高胆固醇 | 0=否，1=是 | 无 |
| **CholCheck** | Binary | 过去 5 年内是否做过胆固醇检查 | 0=否，1=是 | 无 |
| **BMI** | Integer | 体质指数（Body Mass Index） | 数值 | 无 |
| **Smoker** | Binary | 是否曾吸烟≥100 支（约 5 包） | 0=否，1=是 | 无 |
| **Stroke** | Binary | 是否曾被诊断中风 | 0=否，1=是 | 无 |
| **HeartDiseaseorAttack** | Binary | 是否冠心病或心梗 | 0=否，1=是 | 无 |
| **PhysActivity** | Binary | 过去 30 天内是否有体育锻炼（不含工作） | 0=否，1=是 | 无 |

#### 健康状况自评与行动能力

| 变量名 | 类型 | 说明 | 备注 | 缺失 |
|--------|------|------|------|------|
| **GenHlth** | Integer | 自评总体健康状况 | 通常 1–5（1=很好，5=很差） | 无 |
| **MentHlth** | Integer | 过去 30 天心理健康不佳天数 | 0–30 天 | 无 |
| **PhysHlth** | Integer | 过去 30 天身体健康不佳天数 | 0–30 天 | 无 |
| **DiffWalk** | Binary | 步行或爬楼梯是否困难 | 0=否，1=是 | 无 |

#### 人口学与经济社会

| 变量名 | 类型 | 说明 | 备注 | 缺失 |
|--------|------|------|------|------|
| **Sex** | Binary | 性别 | 0=女，1=男 | 无 |
| **Age** | Integer | 年龄（已分桶） | 如 13 个年龄组编码 | 无 |
| **Education** | Integer | 教育程度 | 分级编码 | 无 |
| **Income** | Integer | 收入等级 | 分级编码 | 无 |

#### 就医与行为

| 变量名 | 类型 | 说明 | 备注 | 缺失 |
|--------|------|------|------|------|
| **AnyHealthcare** | Binary | 是否有任何医疗保险/就医渠道 | 0=否，1=是 | 无 |
| **NoDocbcCost** | Binary | 过去 12 个月内是否因费用未看医生 | 0=否，1=是 | 无 |
| **Veggies** | Binary | 是否每天吃蔬菜≥1 次 | 0=否，1=是 | 无 |
| **Fruits** | Binary | 是否每天吃水果≥1 次 | 0=否，1=是 | 无 |
| **HvyAlcoholConsump** | Binary | 是否重度饮酒（男性≥14 杯/周，女性≥7 杯/周） | 0=否，1=是 | 无 |

*注：若实际下载的 CSV 列名与上表略有差异（如大小写、缩写），以 Kaggle/UCI 页面或数据文件内列名为准。*

### 3.3 与实验文档的对应关系

实验准备文档中提到的指标在本数据集中的对应示例：

| 实验文档中的名称/描述 | 本数据集变量 |
|------------------------|-------------|
| 是否患病（目标） | **Diabetes_binary** |
| BMI、BMI 分类 | **BMI**（衍生 BMI 分类需在预处理中自建） |
| HighBP | **HighBP** |
| HeartDiseaseorAttack | **HeartDiseaseorAttack** |
| Smoker | **Smoker** |
| PhysActivity | **PhysActivity** |
| 21 个指标 | 上表 21 个特征（不含 ID 与 target） |

---

## 四、使用建议

1. **数据获取**：从 Kaggle 下载后按实验要求上传至 HDFS，并在 Hive 中建外部表。
2. **目标变量**：个体风险预测与核心因素挖掘建议使用 **Diabetes_binary**（二分类「是否患病」）。
3. **预处理**：数据无缺失，可重点做异常值、标准化与衍生特征（如 BMI 分类）。
4. **划分**：训练集 70% / 测试集 30%，或使用交叉验证。
5. **引用**：若在论文或报告中使用，请按 Kaggle 或 UCI 页面说明进行引用与致谢。

---

## 五、参考链接

- Kaggle 数据集：<https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset>
- UCI 数据集 891：<https://archive.ics.uci.edu/dataset/891/cdc+diabetes+health+indicators>
- CDC BRFSS 2015 年度数据与文档：<https://www.cdc.gov/brfss/annual_data/annual_2015.html>

---

*文档生成日期：2025-02-25。以 Kaggle/UCI 官方描述为准。*
