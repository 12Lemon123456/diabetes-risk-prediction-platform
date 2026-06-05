Kaggle 训练结果目录
==================

请将以下 3 个文件从 Kaggle Output 下载并放入本目录，系统将自动加载用于预测：

  1. diabetes_model.keras   - 训练好的模型
  2. scaler.joblib          - 特征标准化器
  3. feature_cols.joblib    - 特征列顺序

当前本目录已有：
  - training_results.txt    - 训练结果摘要
  - metrics.json            - 指标与训练曲线

放齐 3 个模型文件后，重启 Django 服务即可使用真实模型（非演示模式）。
