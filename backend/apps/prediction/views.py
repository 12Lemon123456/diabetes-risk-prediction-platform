import json
from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.db.models import Count
from django.conf import settings
from .models import PredictionRecord, CoreFactor, ChatSession, ChatMessage
RISK_LABELS = dict(PredictionRecord.RISK_CHOICES)
from .forms import RiskPredictForm
from .predictor import predict, get_feature_columns, is_demo_mode
from .suggestions import get_suggestions

def home(request):
    if not request.user.is_authenticated:
        return redirect('accounts:login')
    return render(request, 'prediction/home.html')

@login_required(login_url='/accounts/login/')
def risk_predict(request):
    form = RiskPredictForm(request.POST or None)
    result = None
    if request.method == 'POST' and form.is_valid():
        prob, risk = predict(form.to_dict())
        if prob is not None:
            rec = PredictionRecord(
                user=request.user,
                probability=prob,
                risk_level=risk,
                features_json=form.to_dict()
            )
            rec.save()
            result = {
                'probability': prob,
                'risk_level': risk,
                'record_id': rec.pk,
                'suggestions': get_suggestions(risk, prob),
            }
            return render(request, 'prediction/predict.html', {
                'form': RiskPredictForm(),
                'result': result,
                'demo_mode': is_demo_mode(),
            })
    return render(request, 'prediction/predict.html', {
        'form': form,
        'result': result,
        'demo_mode': is_demo_mode(),
    })

@login_required(login_url='/accounts/login/')
def my_history(request):
    try:
        profile = request.user.profile
    except Exception:
        profile = None
    if profile and profile.is_patient:
        qs = PredictionRecord.objects.filter(user=request.user)
    else:
        qs = PredictionRecord.objects.all()
    records = list(qs[:50])
    trend_data = [{'date': r.created_at.strftime('%Y-%m-%d %H:%M'), 'probability': float(r.probability)} for r in reversed(records)]
    trend_data_json = json.dumps(trend_data) if trend_data else None
    return render(request, 'prediction/history.html', {'records': records, 'trend_data_json': trend_data_json})

# 生理指标热力图：参与相关矩阵的数值型特征（取子集保证可读性）
HEATMAP_KEYS = ['BMI', 'HighBP', 'HighChol', 'Smoker', 'PhysActivity', 'GenHlth', 'Age']
HEATMAP_LABELS = {'BMI': 'BMI', 'HighBP': '高血压', 'HighChol': '高胆固醇', 'Smoker': '吸烟', 'PhysActivity': '体育锻炼', 'GenHlth': '自评健康', 'Age': '年龄组'}


def _correlation_matrix_from_records(queryset, keys, max_records=500):
    """从预测记录的 features_json 计算指定键的相关系数矩阵，返回 (dimensions, heatmap_data)。"""
    import math
    records = list(queryset.values_list('features_json', flat=True)[:max_records])
    records = [r for r in records if isinstance(r, dict) and r]
    if len(records) < 3:
        return None, None
    rows = []
    for r in records:
        row = []
        for k in keys:
            v = r.get(k)
            try:
                row.append(float(v) if v is not None else float('nan'))
            except (TypeError, ValueError):
                row.append(float('nan'))
        rows.append(row)
    n = len(rows)
    dims = [HEATMAP_LABELS.get(k, k) for k in keys]
    # 简单相关系数矩阵 (Pearson)
    num_keys = len(keys)
    corr = [[1.0] * num_keys for _ in range(num_keys)]
    for i in range(num_keys):
        for j in range(i + 1, num_keys):
            vi = [rows[r][i] for r in range(n) if not math.isnan(rows[r][i]) and not math.isnan(rows[r][j])]
            vj = [rows[r][j] for r in range(n) if not math.isnan(rows[r][i]) and not math.isnan(rows[r][j])]
            m = len(vi)
            if m < 2:
                c = 0.0
            else:
                mi = sum(vi) / m
                mj = sum(vj) / m
                si = math.sqrt(sum((x - mi) ** 2 for x in vi) / m) or 1e-10
                sj = math.sqrt(sum((x - mj) ** 2 for x in vj) / m) or 1e-10
                c = sum((vi[k] - mi) * (vj[k] - mj) for k in range(m)) / m / (si * sj)
                c = max(-1, min(1, c))
            corr[i][j] = round(c, 3)
            corr[j][i] = corr[i][j]
    heatmap_data = [[j, i, corr[i][j]] for i in range(num_keys) for j in range(num_keys)]
    return dims, heatmap_data


def _lifestyle_disease_rates(queryset):
    """按 PhysActivity / Smoker 分组计算平均患病概率（%），供核心因素页「生活习惯与患病率」柱状图。"""
    records = list(queryset.values_list('features_json', 'probability', flat=False))
    if not records:
        return None
    phys_0 = [p for fj, p in records if (fj or {}).get('PhysActivity') == 0]
    phys_1 = [p for fj, p in records if (fj or {}).get('PhysActivity') == 1]
    smoke_0 = [p for fj, p in records if (fj or {}).get('Smoker') == 0]
    smoke_1 = [p for fj, p in records if (fj or {}).get('Smoker') == 1]
    out = []
    if phys_0:
        out.append({'name': '无体育锻炼', 'value': round(sum(phys_0) / len(phys_0) * 100, 1)})
    if phys_1:
        out.append({'name': '有体育锻炼', 'value': round(sum(phys_1) / len(phys_1) * 100, 1)})
    if smoke_0:
        out.append({'name': '未吸烟', 'value': round(sum(smoke_0) / len(smoke_0) * 100, 1)})
    if smoke_1:
        out.append({'name': '曾吸烟', 'value': round(sum(smoke_1) / len(smoke_1) * 100, 1)})
    return out if out else None


def core_factors(request):
    factors = CoreFactor.objects.all()[:10]
    data = [{'name': f.name, 'weight': f.weight} for f in factors]
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.GET.get('json'):
        return JsonResponse({'factors': data})
    chart_data_json = json.dumps(data)
    qs = PredictionRecord.objects.all()
    heatmap_dims, heatmap_data = _correlation_matrix_from_records(qs, HEATMAP_KEYS)
    heatmap_json = None
    if heatmap_dims is not None and heatmap_data is not None:
        heatmap_json = json.dumps({'dimensions': heatmap_dims, 'data': heatmap_data})
    lifestyle_disease = _lifestyle_disease_rates(qs)
    lifestyle_disease_json = json.dumps(lifestyle_disease) if lifestyle_disease else None
    return render(request, 'prediction/core_factors.html', {
        'factors': factors,
        'chart_data_json': chart_data_json,
        'heatmap_json': heatmap_json,
        'lifestyle_disease_json': lifestyle_disease_json,
    })


def core_factors_export_pdf(request):
    """导出核心因素 Top10 为 PDF 报告。"""
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer, PageBreak
        from io import BytesIO
    except ImportError:
        return HttpResponse(
            '请先安装 reportlab：pip install reportlab',
            content_type='text/plain',
            status=503,
        )
    factors = list(CoreFactor.objects.all()[:10])
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    title = Paragraph('患病核心因素 Top10 报告', ParagraphStyle('Title', parent=styles['Heading1'], fontSize=18, spaceAfter=20))
    flowables = [title, Spacer(1, 0.5*cm)]
    if not factors:
        flowables.append(Paragraph('暂无核心因素数据。', styles['Normal']))
    else:
        table_data = [['因素', '权重']] + [[f.name, '%.4f' % f.weight] for f in factors]
        t = Table(table_data, colWidths=[8*cm, 4*cm])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e4a8a')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
        ]))
        flowables.append(t)
    doc.build(flowables)
    buffer.seek(0)
    response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="core_factors_report.pdf"'
    return response

def _aggregate_lifestyle_phys(queryset):
    """从预测记录的 features_json 聚合生理指标与生活习惯，供患者统计图表使用。"""
    records = list(queryset.values_list('features_json', flat=True))
    n = len(records)
    if n == 0:
        return {}, {}, {}
    high_bp_yes = sum(1 for r in records if (r or {}).get('HighBP') == 1)
    phys_yes = sum(1 for r in records if (r or {}).get('PhysActivity') == 1)
    smoker_yes = sum(1 for r in records if (r or {}).get('Smoker') == 1)
    bmi_vals = [(r or {}).get('BMI') for r in records if (r or {}).get('BMI') is not None]
    bmi_under = sum(1 for v in bmi_vals if v is not None and v < 18.5)
    bmi_normal = sum(1 for v in bmi_vals if v is not None and 18.5 <= v < 24)
    bmi_over = sum(1 for v in bmi_vals if v is not None and 24 <= v < 28)
    bmi_obese = sum(1 for v in bmi_vals if v is not None and v >= 28)
    lifestyle_data = [
        {'name': '有体育锻炼', 'value': round(phys_yes / n * 100, 1)},
        {'name': '无体育锻炼', 'value': round((n - phys_yes) / n * 100, 1)},
        {'name': '曾吸烟(≥100支)', 'value': round(smoker_yes / n * 100, 1)},
        {'name': '未吸烟', 'value': round((n - smoker_yes) / n * 100, 1)},
    ]
    phys_data = [
        {'name': '高血压阳性率(%)', 'value': round(high_bp_yes / n * 100, 1)},
        {'name': '偏瘦(BMI<18.5)', 'value': round(bmi_under / n * 100, 1) if n else 0},
        {'name': '正常(18.5≤BMI<24)', 'value': round(bmi_normal / n * 100, 1) if n else 0},
        {'name': '超重(24≤BMI<28)', 'value': round(bmi_over / n * 100, 1) if n else 0},
        {'name': '肥胖(BMI≥28)', 'value': round(bmi_obese / n * 100, 1) if n else 0},
    ]
    return lifestyle_data, phys_data, n


def statistics(request):
    from django.contrib.auth import get_user_model
    User = get_user_model()
    try:
        profile = request.user.profile
    except Exception:
        profile = None
    if request.user.is_authenticated and profile and profile.is_staff_or_admin:
        pass
    else:
        return redirect('prediction:home')
    qs = PredictionRecord.objects.all()
    by_risk = list(qs.values('risk_level').annotate(count=Count('id')).order_by('-count'))
    total = qs.count()
    risk_chart_data = [{'name': RISK_LABELS.get(r['risk_level'], r['risk_level']), 'value': r['count']} for r in by_risk]
    risk_chart_json = json.dumps(risk_chart_data)
    by_risk_display = [{'risk_level': r['risk_level'], 'label': RISK_LABELS.get(r['risk_level'], r['risk_level']), 'count': r['count']} for r in by_risk]
    lifestyle_data, phys_data, _ = _aggregate_lifestyle_phys(qs)
    lifestyle_chart_json = json.dumps(lifestyle_data) if lifestyle_data else None
    phys_chart_json = json.dumps(phys_data) if phys_data else None
    return render(request, 'prediction/statistics.html', {
        'by_risk': by_risk_display,
        'total': total,
        'risk_chart_json': risk_chart_json,
        'lifestyle_chart_json': lifestyle_chart_json,
        'phys_chart_json': phys_chart_json,
    })


# 个体-群体对比：关键指标（本人最近一次预测 vs 全量预测记录平均）
COMPARE_KEYS = ['BMI', 'HighBP', 'PhysActivity', 'Smoker', 'HighChol', 'GenHlth']
COMPARE_LABELS = {'BMI': 'BMI', 'HighBP': '高血压(0/1)', 'PhysActivity': '体育锻炼(0/1)', 'Smoker': '吸烟(0/1)', 'HighChol': '高胆固醇(0/1)', 'GenHlth': '自评健康(1-5)'}


@login_required(login_url='/accounts/login/')
def compare_individual_group(request):
    my_latest = PredictionRecord.objects.filter(user=request.user).first()
    all_records = list(PredictionRecord.objects.values_list('features_json', flat=True))
    all_records = [r for r in all_records if isinstance(r, dict) and r]
    compare_data = []
    if my_latest and my_latest.features_json and all_records:
        n = len(all_records)
        for key in COMPARE_KEYS:
            my_val = my_latest.features_json.get(key)
            if my_val is None:
                continue
            try:
                my_val = float(my_val)
            except (TypeError, ValueError):
                continue
            group_vals = []
            for r in all_records:
                v = r.get(key)
                if v is not None:
                    try:
                        group_vals.append(float(v))
                    except (TypeError, ValueError):
                        pass
            group_avg = sum(group_vals) / len(group_vals) if group_vals else 0
            compare_data.append({
                'name': COMPARE_LABELS.get(key, key),
                'mine': round(my_val, 2),
                'group': round(group_avg, 2),
            })
    compare_json = json.dumps(compare_data)
    return render(request, 'prediction/compare.html', {
        'compare_json': compare_json,
        'has_my_record': bool(my_latest and my_latest.features_json),
        'has_group': len(all_records) > 0,
    })


# ---------- AI 对话 ----------
def _build_chat_context(user):
    """获取用户最近一次预测摘要，供 AI 上下文。"""
    rec = PredictionRecord.objects.filter(user=user).first()
    if not rec or not rec.features_json:
        return ''
    pct = rec.probability * 100 if rec.probability <= 1 else rec.probability
    return f'该用户最近一次预测：患病概率 {pct:.1f}%，风险等级 {rec.get_risk_level_display()}。'


def _get_or_create_current_session(user):
    """获取用户当前会话：最近一次会话，若无则新建。"""
    session = ChatSession.objects.filter(user=user).order_by('-created_at').first()
    if session is None:
        session = ChatSession.objects.create(user=user)
    return session


@login_required(login_url='/accounts/login/')
def chat_page(request):
    """AI 咨询对话页。当前会话的消息作为历史展示；新对话会新建会话，旧会话保留在历史。"""
    session = _get_or_create_current_session(request.user)
    history = list(
        ChatMessage.objects.filter(user=request.user, session=session).order_by('created_at')[:50]
    )
    history_json = json.dumps([{'role': m.role, 'content': m.content} for m in history])
    history_json = history_json.replace('</script>', '\\u003c/script\\u003e')
    api_configured = bool(getattr(settings, 'XFYUN_SPARK_API_PASSWORD', '').strip())
    return render(request, 'prediction/chat.html', {
        'history_json': history_json,
        'api_configured': api_configured,
        'session_id': session.pk,
    })


@login_required(login_url='/accounts/login/')
def chat_new_session(request):
    """开启新对话：创建新会话并返回 session_id，旧对话已保存在历史中。"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    session = ChatSession.objects.create(user=request.user)
    return JsonResponse({'session_id': session.pk})


@login_required(login_url='/accounts/login/')
def chat_history(request):
    """AI 咨询历史记录页：按会话分组展示，每次「新对话」对应一个会话。"""
    sessions = list(
        ChatSession.objects.filter(user=request.user).order_by('-created_at')[:50]
    )
    by_session = []
    for sess in sessions:
        msgs = list(ChatMessage.objects.filter(session=sess).order_by('created_at'))
        if msgs:
            by_session.append({'session': sess, 'messages': msgs})
    # 未归属会话的旧消息（迁移前数据）按日期展示
    ungrouped = list(
        ChatMessage.objects.filter(user=request.user, session__isnull=True).order_by('-created_at')[:100]
    )
    ungrouped_by_date = {}
    for m in ungrouped:
        key = m.created_at.strftime('%Y-%m-%d')
        if key not in ungrouped_by_date:
            ungrouped_by_date[key] = []
        ungrouped_by_date[key].append(m)
    for key in ungrouped_by_date:
        ungrouped_by_date[key].reverse()
    return render(request, 'prediction/chat_history.html', {
        'by_session': by_session,
        'ungrouped_by_date': ungrouped_by_date,
    })


def _call_xfyun_spark(messages, api_password, chat_url, model=None):
    """调用讯飞星火 HTTP 接口。鉴权：Authorization: Bearer APIPassword。文档：https://www.xfyun.cn/doc/spark/X1http.html"""
    import requests
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    model = model or getattr(settings, 'XFYUN_SPARK_MODEL', 'spark-x')
    session = requests.Session()
    retries = Retry(total=3, backoff_factor=1, status_forcelist=[502, 503, 504])
    session.mount('https://', HTTPAdapter(max_retries=retries))
    resp = session.post(
        chat_url,
        headers={
            'Authorization': f'Bearer {api_password}',
            'Content-Type': 'application/json',
        },
        json={'model': model, 'messages': messages, 'max_tokens': 512},
        timeout=(15, 120),
    )
    resp.raise_for_status()
    data = resp.json()
    return (data.get('choices') or [{}])[0].get('message', {}).get('content', '') or '未获取到回复。'


@login_required(login_url='/accounts/login/')
def chat_send(request):
    """接收用户消息，调用讯飞星火 API，返回助手回复（JSON）。未配置 API 时返回演示回复。"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    try:
        body = json.loads(request.body)
        content = (body.get('content') or '').strip()
        session_id = body.get('session_id')
    except (json.JSONDecodeError, TypeError):
        return JsonResponse({'error': 'Invalid JSON or content'}, status=400)
    if not content:
        return JsonResponse({'reply': '请输入您的问题。'})

    xfyun_password = getattr(settings, 'XFYUN_SPARK_API_PASSWORD', '').strip()
    if not xfyun_password:
        session = _get_or_create_current_session(request.user)
        context = _build_chat_context(request.user)
        demo_reply = (
            '当前为演示模式（未配置讯飞星火 API），以下为示例建议：\n\n'
            '• 饮食：少油少盐、控制主食、适量蔬果，避免高糖饮料。\n'
            '• 运动：每周至少 150 分钟中等强度运动，如快走、骑车。\n'
            '• 监测：定期测血糖，遵医嘱用药。\n\n'
            '管理员配置环境变量 XFYUN_SPARK_API_PASSWORD 后即可获得真实 AI 回复。'
        )
        if context:
            demo_reply = '当前为演示模式。您最近一次预测结果已纳入参考。\n\n' + demo_reply
        ChatMessage.objects.create(user=request.user, session=session, role=ChatMessage.ROLE_USER, content=content)
        ChatMessage.objects.create(user=request.user, session=session, role=ChatMessage.ROLE_ASSISTANT, content=demo_reply)
        return JsonResponse({'reply': demo_reply, 'session_id': session.pk})

    session = None
    if session_id is not None:
        try:
            sid = int(session_id)
            session = ChatSession.objects.filter(user=request.user, pk=sid).first()
        except (ValueError, TypeError):
            pass
    if session is None:
        session = _get_or_create_current_session(request.user)

    context = _build_chat_context(request.user)
    system_content = (
        '你是糖尿病健康咨询助手。仅回答与糖尿病、血糖、饮食、运动、健康管理相关的问题；'
        '若问题与糖尿病无关，请简短说明本助手仅提供糖尿病相关咨询。'
        + (' ' + context if context else '')
    )
    history = list(
        ChatMessage.objects.filter(user=request.user, session=session).order_by('created_at')[:20]
    )
    messages = [{'role': 'system', 'content': system_content}]
    for m in history:
        messages.append({'role': m.role, 'content': m.content})
    messages.append({'role': 'user', 'content': content})

    import requests
    import logging
    logger = logging.getLogger(__name__)
    try:
        chat_url = getattr(settings, 'XFYUN_SPARK_CHAT_URL', 'https://spark-api-open.xf-yun.com/v2/chat/completions')
        reply = _call_xfyun_spark(messages, xfyun_password, chat_url, getattr(settings, 'XFYUN_SPARK_MODEL', None))
    except requests.RequestException as e:
        logger.exception('AI chat API request failed')
        err = str(e).strip()
        if 'spark-api-open.xf-yun.com' in err and ('Max retries' in err or 'Connection' in err or 'timed out' in err.lower()):
            reply = '无法连接讯飞星火服务（请检查本机网络、防火墙或代理是否能访问 spark-api-open.xf-yun.com）。请稍后重试。'
        else:
            reply = f'网络或 API 请求失败，请稍后重试。({err[:80]})'
    except (IndexError, KeyError, TypeError) as e:
        logger.exception('AI chat response parse failed')
        reply = '解析回复失败，请重试。'
    except Exception as e:
        logger.exception('AI chat unexpected error')
        reply = f'服务暂时异常，请重试。({str(e)[:60]})'

    ChatMessage.objects.create(user=request.user, session=session, role=ChatMessage.ROLE_USER, content=content)
    ChatMessage.objects.create(user=request.user, session=session, role=ChatMessage.ROLE_ASSISTANT, content=reply)
    return JsonResponse({'reply': reply, 'session_id': session.pk})


# ---------- 满意度反馈与数据质量 ----------
from .models import Feedback

@login_required(login_url='/accounts/login/')
def feedback_submit(request):
    """提交满意度反馈（GET 展示表单，POST 提交）。"""
    if request.method == 'POST':
        try:
            rating = int(request.POST.get('rating', 0))
            if 1 <= rating <= 5:
                comment = (request.POST.get('comment') or '').strip()
                Feedback.objects.create(user=request.user, rating=rating, comment=comment)
                return redirect(reverse('prediction:feedback_submit') + '?submitted=1')
        except (ValueError, TypeError):
            pass
    return render(request, 'prediction/feedback.html', {'submitted': request.GET.get('submitted') == '1'})


def data_quality_report(request):
    """数据质量报告页：基于预测记录统计完整率等（仅医护人员可看或所有人可看）。"""
    try:
        profile = request.user.profile if request.user.is_authenticated else None
    except Exception:
        profile = None
    if request.user.is_authenticated and profile and profile.is_staff_or_admin:
        pass
    else:
        return redirect('prediction:home')
    qs = PredictionRecord.objects.all()
    total = qs.count()
    if total == 0:
        completeness = {}
        overall = 0
    else:
        from .forms import FEATURE_LABELS
        keys = list(FEATURE_LABELS.keys())
        records = list(qs.values_list('features_json', flat=True)[:2000])
        completeness = {}
        for k in keys:
            cnt = sum(1 for r in records if r and isinstance(r, dict) and r.get(k) is not None)
            completeness[k] = round(cnt / len(records) * 100, 1) if records else 0
        overall = round(sum(completeness.values()) / len(keys), 1) if keys else 0
    return render(request, 'prediction/data_quality.html', {
        'total': total,
        'completeness': completeness,
        'overall': overall,
    })
