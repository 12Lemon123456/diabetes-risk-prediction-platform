# 根据风险等级与患病概率返回个性化建议（规则匹配）

def get_suggestions(risk_level, probability):
    suggestions = []
    if risk_level == 'high':
        suggestions.append('您的患病风险较高，建议尽快到医疗机构进行糖化血红蛋白等检查。')
        suggestions.append('注意控制体重、血压，减少高糖高脂饮食，增加规律运动。')
        suggestions.append('如有家族史或既往体检异常，建议遵医嘱定期复查。')
    elif risk_level == 'medium':
        suggestions.append('您的患病风险处于中等水平，建议改善生活方式并定期体检。')
        suggestions.append('保持健康体重（BMI 18.5–24），每周至少 150 分钟中等强度运动。')
        suggestions.append('可每年进行一次空腹血糖或糖化血红蛋白筛查。')
    else:
        suggestions.append('您当前风险等级较低，请继续保持健康生活方式。')
        suggestions.append('建议均衡饮食、适量运动，并每年参加常规体检。')
    if probability and probability > 0.5:
        suggestions.append('本结果仅供参考，不能替代临床诊断，如有不适请就医。')
    return suggestions
