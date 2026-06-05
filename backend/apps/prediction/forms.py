from django import forms

# 与数据集说明一致的 21 个特征（顺序以 feature_cols.joblib 为准，此处仅做标签与校验）
FEATURE_LABELS = {
    'HighBP': '是否高血压 (0否1是)',
    'HighChol': '是否高胆固醇 (0否1是)',
    'CholCheck': '5年内是否做过胆固醇检查 (0否1是)',
    'BMI': '体质指数 BMI',
    'Smoker': '是否曾吸烟≥100支 (0否1是)',
    'Stroke': '是否曾诊断中风 (0否1是)',
    'HeartDiseaseorAttack': '是否冠心病或心梗 (0否1是)',
    'PhysActivity': '过去30天是否有体育锻炼 (0否1是)',
    'Fruits': '是否每天吃蔬菜≥1次 (0否1是)',
    'Veggies': '是否每天吃水果≥1次 (0否1是)',
    'HvyAlcoholConsump': '是否重度饮酒 (0否1是)',
    'AnyHealthcare': '是否有医疗保险/就医渠道 (0否1是)',
    'NoDocbcCost': '过去12月是否因费用未看医生 (0否1是)',
    'GenHlth': '自评总体健康状况 (1-5)',
    'MentHlth': '过去30天心理健康不佳天数 (0-30)',
    'PhysHlth': '过去30天身体健康不佳天数 (0-30)',
    'DiffWalk': '步行或爬楼梯是否困难 (0否1是)',
    'Sex': '性别 (0女1男)',
    'Age': '年龄组 (编码)',
    'Education': '教育程度 (编码)',
    'Income': '收入等级 (编码)',
}

class RiskPredictForm(forms.Form):
    HighBP = forms.FloatField(label=FEATURE_LABELS['HighBP'], min_value=0, max_value=1, initial=0)
    HighChol = forms.FloatField(label=FEATURE_LABELS['HighChol'], min_value=0, max_value=1, initial=0)
    CholCheck = forms.FloatField(label=FEATURE_LABELS['CholCheck'], min_value=0, max_value=1, initial=1)
    BMI = forms.FloatField(label=FEATURE_LABELS['BMI'], min_value=10, max_value=60, initial=25)
    Smoker = forms.FloatField(label=FEATURE_LABELS['Smoker'], min_value=0, max_value=1, initial=0)
    Stroke = forms.FloatField(label=FEATURE_LABELS['Stroke'], min_value=0, max_value=1, initial=0)
    HeartDiseaseorAttack = forms.FloatField(label=FEATURE_LABELS['HeartDiseaseorAttack'], min_value=0, max_value=1, initial=0)
    PhysActivity = forms.FloatField(label=FEATURE_LABELS['PhysActivity'], min_value=0, max_value=1, initial=1)
    Fruits = forms.FloatField(label=FEATURE_LABELS['Fruits'], min_value=0, max_value=1, initial=0)
    Veggies = forms.FloatField(label=FEATURE_LABELS['Veggies'], min_value=0, max_value=1, initial=0)
    HvyAlcoholConsump = forms.FloatField(label=FEATURE_LABELS['HvyAlcoholConsump'], min_value=0, max_value=1, initial=0)
    AnyHealthcare = forms.FloatField(label=FEATURE_LABELS['AnyHealthcare'], min_value=0, max_value=1, initial=1)
    NoDocbcCost = forms.FloatField(label=FEATURE_LABELS['NoDocbcCost'], min_value=0, max_value=1, initial=0)
    GenHlth = forms.FloatField(label=FEATURE_LABELS['GenHlth'], min_value=1, max_value=5, initial=3)
    MentHlth = forms.FloatField(label=FEATURE_LABELS['MentHlth'], min_value=0, max_value=30, initial=0)
    PhysHlth = forms.FloatField(label=FEATURE_LABELS['PhysHlth'], min_value=0, max_value=30, initial=0)
    DiffWalk = forms.FloatField(label=FEATURE_LABELS['DiffWalk'], min_value=0, max_value=1, initial=0)
    Sex = forms.FloatField(label=FEATURE_LABELS['Sex'], min_value=0, max_value=1, initial=0)
    Age = forms.FloatField(label=FEATURE_LABELS['Age'], min_value=1, max_value=13, initial=5)
    Education = forms.FloatField(label=FEATURE_LABELS['Education'], min_value=1, max_value=6, initial=4)
    Income = forms.FloatField(label=FEATURE_LABELS['Income'], min_value=1, max_value=8, initial=5)

    def to_dict(self):
        return {k: float(v) for k, v in self.cleaned_data.items()}
