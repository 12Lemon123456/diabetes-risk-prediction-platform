import os
import numpy as np
import joblib
from pathlib import Path
from django.conf import settings

_model = None
_scaler = None
_feature_cols = None

def _assets_dir():
    default = getattr(settings, 'MODEL_ASSETS', os.path.join(os.path.dirname(__file__), '..', '..', 'model_assets'))
    # 优先使用项目根下的 kaggle_output（若存在完整模型三件套）
    try:
        root = Path(__file__).resolve().parent.parent.parent.parent  # prediction -> apps -> backend -> portfolio root
        for candidate in (root / 'models', root / 'kaggle_output'):
            if (
                (candidate / 'diabetes_model.keras').is_file()
                and (candidate / 'scaler.joblib').is_file()
                and (candidate / 'feature_cols.joblib').is_file()
            ):
                return str(candidate)
    except Exception:
        pass
    return default

def _model_files_available():
    d = _assets_dir()
    return (
        os.path.isfile(os.path.join(d, 'diabetes_model.keras')) and
        os.path.isfile(os.path.join(d, 'scaler.joblib')) and
        os.path.isfile(os.path.join(d, 'feature_cols.joblib'))
    )

def is_demo_mode():
    """无完整模型文件时为演示模式。"""
    return not _model_files_available()

def get_feature_columns():
    global _feature_cols
    if _feature_cols is not None:
        return _feature_cols
    path = os.path.join(_assets_dir(), 'feature_cols.joblib')
    if os.path.isfile(path):
        _feature_cols = joblib.load(path)
        return _feature_cols
    # 演示模式：使用表单字段顺序
    from .forms import RiskPredictForm
    _feature_cols = list(RiskPredictForm().fields.keys())
    return _feature_cols

def get_model():
    global _model
    if _model is not None:
        return _model
    path = os.path.join(_assets_dir(), 'diabetes_model.keras')
    if not os.path.isfile(path):
        return None
    import tensorflow as tf
    _model = tf.keras.models.load_model(path)
    return _model

def get_scaler():
    global _scaler
    if _scaler is not None:
        return _scaler
    path = os.path.join(_assets_dir(), 'scaler.joblib')
    if not os.path.isfile(path):
        return None
    _scaler = joblib.load(path)
    return _scaler

def _predict_demo(features_dict):
    """无模型时用简单规则给出演示结果（仅用于界面可用）。"""
    # 基于部分指标给一个 0~1 的示例概率
    p = 0.15
    p += 0.12 * float(features_dict.get('HighBP', 0))
    p += 0.10 * float(features_dict.get('HighChol', 0))
    p += 0.08 * float(features_dict.get('Smoker', 0))
    p += 0.05 * float(features_dict.get('Stroke', 0))
    p += 0.05 * float(features_dict.get('HeartDiseaseorAttack', 0))
    bmi = float(features_dict.get('BMI', 25))
    if bmi >= 30:
        p += 0.15
    elif bmi >= 25:
        p += 0.08
    p += 0.02 * (5 - float(features_dict.get('PhysActivity', 0)))  # 无运动略增
    p += 0.03 * (float(features_dict.get('GenHlth', 3)) - 1) / 4.0  # 自评越差略增
    p = max(0.05, min(0.92, p))
    if p < 0.30:
        risk = 'low'
    elif p <= 0.60:
        risk = 'medium'
    else:
        risk = 'high'
    return round(p, 4), risk

def predict(features_dict):
    """
    features_dict: dict, key 为特征名，与 feature_cols 一致。
    返回 (probability, risk_level)。无模型时返回演示结果。
    """
    if _model_files_available():
        cols = get_feature_columns()
        scaler = get_scaler()
        model = get_model()
        if cols and scaler and model:
            X = np.array([[float(features_dict.get(c, 0)) for c in cols]], dtype=np.float32)
            X = scaler.transform(X)
            prob = float(model.predict(X, verbose=0)[0, 0])
            if prob < 0.30:
                risk = 'low'
            elif prob <= 0.60:
                risk = 'medium'
            else:
                risk = 'high'
            return prob, risk
    return _predict_demo(features_dict)
