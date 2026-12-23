"""Round 38 (author decision 2026-12-23): Table 1 = machine learning development and evaluation practices by temporal design;
Table 2 = the design specifications of the former Table 1 without the observed rows (they duplicated Figure 3).

Unit: study. A study counts in every design group in which it has a classified task (374, 50, 73) and in 'All studies' (621);
its coded values of the codebook item (study-wide, from the same analysis export as numbers621.py) are read by the keyword rules
below. One study can count in several categories of a row. Studies whose report does not state the item are not counted in any
category; their share is the 'not stated' part of the matching bar in Figure 5B, so the table gives no 'not stated' line.
Output: paper/src/generated621/table1_ml.tex, table1_ml_ko.tex, table2_spec.tex, table2_spec_ko.tex, table_ml621.json
Usage: NUMBERS621_LINKAGE=v3 python -I table_ml621.py"""
import json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numbers621 as M

OUT = M.OUTD
COLS = ('all',) + M.DES
SS = {d: (M.STUDIES if d == 'all' else [f for f in M.STUDIES if d in M.G[f]]) for d in COLS}
txt = lambda f, item: ' '.join(t['value'] for t in M.est(M.BY[f].get(item))).lower()


def grid(v):
    for m in re.finditer(r'(\d+(?:\.\d+)?)\s*-?\s*(min(?:ute)?s?|h(?:ours?|r)?|days?)\b', v):
        if 'not_reported' in v[:m.start()]: return set()
        n = float(m.group(1)); u = m.group(2); h = n / 60 if u.startswith('min') else n * 24 if u.startswith('d') else n
        return {'1 h' if abs(h - 1) < 1e-9 else 'finer' if h < 1 else 'coarser'}   # first stated width, as in numbers621.py
    return set()


def filling(v):
    out = set()
    if re.search(r'carry|forward.?fill|last observ|most recent', v): out.add('carry forward')
    if re.search(r'\b(mean|median|average)', v) and not re.search(r'model-based|multiple imput|chained', v): out.add('mean or median')
    if re.search(r'model-based|multiple imput|chained|mice|nearest neighbo|knn|regression imput|missforest|autoencoder', v): out.add('model-based imputation')
    if re.search(r'complete.case', v): out.add('complete-case exclusion')
    return out


def scaling(v):
    out = set()
    if re.search(r'standardi[sz]|z-?score|z-normal|zero mean|unit variance', v): out.add('standardization')
    if re.search(r'min-?max|\[0, ?1\]|range (between|of) (0|-1)', v): out.add('min-max scaling')
    return out


def imbalance(v):
    out = set()
    if re.search(r'oversampl|over-sampl|smote|adasyn|upsampl|up-sampl', v): out.add('oversampling')
    if re.search(r'undersampl|under-sampl|down-?sampl', v): out.add('undersampling')
    if re.search(r'class weight|weighted (loss|cross)|scale_pos_weight|cost-sensitive|focal loss|balanced class', v): out.add('class weights or weighted loss')
    return out


def algos(f):
    fam = {M.NORM.get(v, v) for v in M.families(f).values()}
    v = txt(f, 'model.algorithms'); out = set()
    if fam & M.DEEP or re.search(r'recurrent|lstm|gru|convolution|transformer|neural', v): out.add('deep learning')
    if 'tree_ensemble' in fam or re.search(r'boost|random forest|tree_ensemble|xgb|lightgbm|catboost', v): out.add('tree ensemble')
    if 'logistic_regression' in fam or 'logistic' in v: out.add('logistic regression')
    return out


def tuning(v):
    out = set()
    if 'grid search' in v or 'grid-search' in v: out.add('grid search')
    if re.search(r'random(ized)? search|bayesian|optuna|hyperopt|parzen', v): out.add('random or Bayesian search')
    return out


def route(v):
    out = set()
    if 'random_split' in v: out.add('random hold-out')
    if 'cross_validation' in v: out.add('cross-validation')
    if re.search(r'other_database|geographic_or_other_site', v): out.add('another site or database')
    if 'temporal' in v: out.add('later period')
    return out


def uncert(v):
    out = set()
    if re.search(r'confidence interval|\bci\b|\bcis\b|95%', v): out.add('confidence interval')
    if re.search(r'\bsd\b|standard deviation|standard error|\bse\b', v): out.add('SD or SE over runs or folds')
    return out


yes = lambda item: (lambda f: {'y'} if txt(f, item).startswith('yes') else set())
ROWS = [   # (section EN, section KO, [(label EN, label KO, f -> categories, category)])
    ('Data representation and preprocessing', '데이터 표현과 전처리', [
        ('1 h time grid', '1시간 시간 격자', lambda f: grid(txt(f, 'predictors.grid_width')), '1 h'),
        ('time grid finer than 1 h', '1시간보다 촘촘한 시간 격자', lambda f: grid(txt(f, 'predictors.grid_width')), 'finer'),
        ('time grid coarser than 1 h', '1시간보다 성긴 시간 격자', lambda f: grid(txt(f, 'predictors.grid_width')), 'coarser'),
        ('missing values: mean or median', '결측값: 평균 또는 중앙값', lambda f: filling(txt(f, 'processing.missing_values')), 'mean or median'),
        ('missing values: last value carried forward', '결측값: 마지막 값 앞으로 채움', lambda f: filling(txt(f, 'processing.missing_values')), 'carry forward'),
        ('missing values: model-based imputation', '결측값: 모델 기반 대치', lambda f: filling(txt(f, 'processing.missing_values')), 'model-based imputation'),
        ('missing values: complete-case exclusion', '결측값: 완전 사례만 사용', lambda f: filling(txt(f, 'processing.missing_values')), 'complete-case exclusion'),
        ('standardization', '표준화', lambda f: scaling(txt(f, 'processing.scaling_coding')), 'standardization'),
        ('min--max scaling', '최소--최대 척도화', lambda f: scaling(txt(f, 'processing.scaling_coding')), 'min-max scaling'),
        ('a preprocessing step fitted on data outside the training set', '훈련 자료 밖의 자료로 적합한 전처리 단계', lambda f: {M.fit_all_train(txt(f, 'processing.fit_scope'))}, 'a step fitted on data outside the training set'),
    ]),
    ('Training data', '훈련 자료', [
        ('class imbalance: oversampling', '클래스 불균형: 과대표집', lambda f: imbalance(txt(f, 'processing.class_imbalance')), 'oversampling'),
        ('class imbalance: undersampling', '클래스 불균형: 과소표집', lambda f: imbalance(txt(f, 'processing.class_imbalance')), 'undersampling'),
        ('class imbalance: class weights or weighted loss', '클래스 불균형: 클래스 가중치 또는 가중 손실', lambda f: imbalance(txt(f, 'processing.class_imbalance')), 'class weights or weighted loss'),
    ]),
    ('Model development', '모델 개발', [
        ('deep learning', '딥러닝', algos, 'deep learning'),
        ('tree ensemble', '트리 앙상블', algos, 'tree ensemble'),
        ('logistic regression', '로지스틱 회귀', algos, 'logistic regression'),
        ('hyperparameters: grid search', '하이퍼파라미터: 격자 탐색', lambda f: tuning(txt(f, 'model.tuning')), 'grid search'),
        ('hyperparameters: random or Bayesian search', '하이퍼파라미터: 무작위 또는 베이즈 탐색', lambda f: tuning(txt(f, 'model.tuning')), 'random or Bayesian search'),
    ]),
    ('Validation', '검증', [
        ('random hold-out split', '무작위 보류 분할', lambda f: route(txt(f, 'validation.route')), 'random hold-out'),
        ('cross-validation', '교차검증', lambda f: route(txt(f, 'validation.route')), 'cross-validation'),
        ('external: another site or database', '외부: 다른 기관 또는 데이터베이스', lambda f: route(txt(f, 'validation.route')), 'another site or database'),
        ('external: later period', '외부: 이후 기간', lambda f: route(txt(f, 'validation.route')), 'later period'),
    ]),
    ('Performance assessment', '성능 평가', [
        ('AUROC', 'AUROC', lambda f: {'y'} if 'yes' in txt(f, 'performance.auroc')[:4] else set(), 'y'),
        ('AUPRC with the death rate', '사망률과 함께 제시한 AUPRC', lambda f: {'y'} if re.search(r'auprc: yes.*prevalence[^;]*: printed', txt(f, 'performance.auprc_prevalence')) else set(), 'y'),
        ('calibration', '보정', lambda f: {'y'} if M.est(M.BY[f].get('performance.calibration')) and not txt(f, 'performance.calibration').strip().startswith('no') else set(), 'y'),
        ('Brier score', 'Brier 점수', yes('performance.brier'), 'y'),
        ('confidence interval of performance', '성능의 신뢰구간', lambda f: uncert(txt(f, 'performance.uncertainty')), 'confidence interval'),
        ('SD or SE over runs or folds', '반복·폴드 간 표준편차 또는 표준오차', lambda f: uncert(txt(f, 'performance.uncertainty')), 'SD or SE over runs or folds'),
        ('test or CI of the difference between models', '모델 간 차이의 검정 또는 신뢰구간', yes('performance.comparison_test'), 'y'),
    ]),
]


def compute():
    res = []
    for sec, seck, rows in ROWS:
        out = [dict(label=lab, label_ko=labk, n={d: sum(cat in fn(f) for f in SS[d]) for d in COLS}) for lab, labk, fn, cat in rows]
        res.append(dict(section=sec, section_ko=seck, rows=out))
    return res


pct = lambda k, n: math.floor(100 * k / n + .5)
cell = lambda k, n: (f"{k} ({pct(k, n)}\\%)" if pct(k, n) >= 1 else f"{k} ($<$1\\%)") if k else '0'


def table1(res, ko=False):
    n = {d: len(SS[d]) for d in COLS}
    if ko:
        cap = '시간적 설계군별 기계학습 모델 개발 및 평가 방식'
        head = f"방식 & 전체 연구 ({n['all']}편) & 시작 기준 예측 ({n['single_time_point']}편) & 재원 중 예측 ({n['repeated']}편) & 종료 기준 예측 ({n['end_anchored']}편) \\\\"
        note = ('값은 각 열의 연구 중 해당 방식을 보고한 연구 수(\\%)이며, 한 연구가 여러 범주에 포함될 수 있고 여러 설계의 과제가 있는 연구는 각 설계 열에 포함된다. '
                '해당 항목을 보고하지 않은 연구는 어느 범주에도 포함하지 않았으며, 항목별 미보고 비율은 그림~\\ref{fig:report}B에 제시하였다. '
                '종료 기준 예측 연구 73편 중 47편(64\\%)은 종료 기준 레코드만으로 모델을 훈련하였다. AUROC, 수신자 조작 특성 곡선 아래 면적; AUPRC, 정밀도-재현율 곡선 아래 면적; SD, 표준편차; SE, 표준오차.')
    else:
        cap = 'Machine learning development and evaluation practices by temporal design'
        head = f"Practice & All studies ({n['all']}) & Start-anchored prediction ({n['single_time_point']}) & Within-stay prediction ({n['repeated']}) & End-anchored prediction ({n['end_anchored']}) \\\\"
        note = ('Values are the number (\\%) of the studies in each column that reported the practice; one study can count in several categories, and a study with tasks of several designs counts in each design column. '
                'Studies that did not report an item are counted in no category; the share not stating each item is shown in Figure~\\ref{fig:report}B. '
                'Of the 73 end-anchored studies, 47 (64\\%) trained models on end-anchored records only. AUROC, area under the receiver operating characteristic curve; AUPRC, area under the precision-recall curve; SD, standard deviation; SE, standard error.')
    L = ['\\begin{table}[tbp]', '\\setstretch{1}\\centering', f'\\caption{{{cap}}}', '\\label{tab:ml}',
         '\\fontsize{7.2}{8.4}\\selectfont\\setlength{\\tabcolsep}{4pt}\\renewcommand{\\arraystretch}{1.0}',
         '\\begin{tabular}{@{}p{.36\\textwidth}P{.13\\textwidth}P{.14\\textwidth}P{.14\\textwidth}P{.14\\textwidth}@{}}', '\\toprule', head, '\\midrule']
    for i, s in enumerate(res):
        if i: L.append('\\addlinespace[3pt]')
        L.append(f"\\multicolumn{{5}}{{@{{}}l}}{{\\itshape {s['section_ko' if ko else 'section']}}} \\\\")
        for r in s['rows']:
            L.append(f"\\quad {r['label_ko' if ko else 'label']} & " + ' & '.join(cell(r['n'][d], n[d]) for d in COLS) + ' \\\\')
    L += ['\\bottomrule', '\\end{tabular}', f'\\par\\vspace{{2pt}}{{\\raggedright\\scriptsize {note}\\par}}', '\\end{table}']
    return '\n'.join(L) + '\n'


SPEC = [   # former Table 1 specification cells, wording unchanged (round 37)
 ('Clinical context', 'Early prognostic assessment', 'Continuous risk monitoring', 'Records placed relative to the observed end: specification and reporting'),
 ('Patient selection', 'Alive and in the ICU at the prediction time', 'Alive and in the ICU at each update time', 'State the end-anchored and outcome-dependent patient selection rules'),
 ('Prediction time', 'Once, at a set time after admission', 'From the first prediction time, at a set repeat interval (for example, hourly) or by a stated update rule', 'State the position of each record relative to the end event and the rule that selects it'),
 ('Observation history', 'A set observation period up to the prediction time (for example, the first 24 hours)', 'Cumulative history since admission or a moving window of set length', 'State whether a fixed-length window or the whole history up to the end of the stay is used'),
 ('Mortality outcome', 'An outcome window that fits the clinical purpose (for example, death before hospital discharge)', 'An outcome window tied to each update time (for example, death within the next 24 hours); state how live discharge, censoring, and competing events are handled', 'Define the end event used for record selection separately from the predicted outcome'),
 ('Input processing', 'Use values available at the prediction time; fit imputation and scaling on training data only', 'The same principles at each update time', 'State whether information from after the reference time of the record was used'),
 ('Evaluation records', 'One record per eligible ICU stay; training and evaluation data split by patient', 'Records at every scheduled eligible update time; if records are sampled, state an outcome-independent rule and the scope of evaluation; compute uncertainty at the patient level', 'State the end-anchored selection rule and the scope of evaluation; distinguish the selection rules for decedents and survivors'),
 ('Training records', 'State the eligible training stays and the sampling rule', 'State how training records are selected and sampled; report outcome-dependent sampling for training separately', 'State the selection rule for training records and how it differs from the evaluation dataset'),
 ('Metrics', 'AUROC with CI; AUPRC with the death rate; calibration', 'The same metrics, plus the share of deaths alerted, false alerts per 100 patient-days, and warning time', 'AUROC with CI; AUPRC with the death rate; calibration; state the scope of the retrospective evaluation'),
]


def ko_spec():
    """KO cells taken from the current KO Table 1 of main_jamia_ko.tex (backup of round 37) so that the wording stays the author's."""
    src = os.path.join(M.ROOT, 'paper_backup', '20261223_v38_before', 'main_jamia_ko.tex')
    s = open(src).read(); a = s.index('\\label{tab:reference}'); b = s.index('\\end{tabular}', a); body = s[a:b]
    rows = []
    for ln in body.split('\n'):
        if '&' not in ln or '\\rowcolor' in ln or ln.strip().startswith('\\begin') or ln.strip().startswith('설계 질문'): continue
        cells = [c.strip() for c in re.sub(r'\\\\.*$', '', ln).split('&')]
        if len(cells) == 4: rows.append(tuple(cells))
    return rows


def table2(ko=False):
    if ko:
        cap = '의도한 임상적 활용 목적에 맞는 시간적 예측 데이터셋의 명세'
        rows = ko_spec()
        head = '설계 질문 & 시작 기준 예측 & 재원 중 예측 & 종료 기준 예측 \\\\'
        note = ('시작 기준 및 재원 중 예측 열의 명세는 조기 예후 평가와 지속적 모니터링에 부합하는 예시이며, 실증적으로 최적임이 입증된 설계는 아니다. 지속적 모니터링 권고는 반복 갱신을 하는 재원 중 설계에 적용된다. '
                '종료 기준 열은 회고적 예측 실험의 명세와 보고에 관한 것이다. 퇴실 시점의 전체 재원 입력으로 퇴실 후 사망을 예측하는 경우(그림~\\ref{fig:framework}A, C2)는 의사결정 시점에 적용할 수 있다. '
                '종료 전 고정 길이 관측 창에서는 고정 시각 선정을 민감도 분석으로 고려할 수 있으나, 이는 종료까지의 간격도 바꾸며 전체 재원 입력에는 적용되지 않는다. 관찰된 관행은 그림~\\ref{fig:design}과 표~\\ref{tab:ml}에 제시하였다. CI, 신뢰구간; AUPRC, 정밀도-재현율 곡선 아래 면적.')
    else:
        cap = 'Specifications of temporal prediction datasets for the intended clinical use'
        head = 'Design question & Start-anchored prediction & Within-stay prediction & End-anchored prediction \\\\'
        rows = SPEC
        note = ('The specifications in the start-anchored and within-stay columns are examples consistent with early prognostic assessment and continuous monitoring, not designs shown empirically to be optimal; the recommendations for continuous monitoring apply to within-stay designs with repeated updates. '
                'The end-anchored column concerns the specification and reporting of retrospective prediction experiments; a whole-stay input used at ICU discharge to predict death after discharge (Figure~\\ref{fig:framework}A, C2) can instead be applied at the decision time. '
                'For fixed-length windows before the end, fixed-clock selection can be considered as a sensitivity analysis, but it also changes the interval to the end and does not apply to whole-stay inputs. Observed practice is shown in Figure~\\ref{fig:design} and Table~\\ref{tab:ml}. CI, confidence interval; AUPRC, area under the precision-recall curve.')
    L = ['\\begin{table}[tbp]', '\\setstretch{1}\\centering', f'\\caption{{{cap}}}', '\\label{tab:reference}',
         '\\fontsize{6.6}{7.4}\\selectfont\\setlength{\\tabcolsep}{3pt}\\renewcommand{\\arraystretch}{1.05}',
         '\\begin{tabular}{@{}P{.14\\textwidth}P{.27\\textwidth}P{.29\\textwidth}P{.27\\textwidth}@{}}', '\\toprule', head, '\\midrule']
    for i, r in enumerate(rows):
        L.append(' & '.join(r) + (' \\\\ \\specialrule{0.2pt}{1pt}{1pt}' if i < len(rows) - 1 else ' \\\\'))
    L += ['\\bottomrule', '\\end{tabular}', f'\\par\\vspace{{2pt}}{{\\raggedright\\scriptsize {note}\\par}}', '\\end{table}']
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    res = compute()
    json.dump(dict(n={d: len(SS[d]) for d in COLS}, sections=res), open(os.path.join(OUT, 'table_ml621.json'), 'w'), indent=1, ensure_ascii=False)
    open(os.path.join(OUT, 'table1_ml.tex'), 'w').write(table1(res)); open(os.path.join(OUT, 'table1_ml_ko.tex'), 'w').write(table1(res, True))
    open(os.path.join(OUT, 'table2_spec.tex'), 'w').write(table2()); open(os.path.join(OUT, 'table2_spec_ko.tex'), 'w').write(table2(True))
    for s in res:
        print('--', s['section'])
        for r in s['rows']: print(f"   {r['label']:62s}", ' '.join(f"{r['n'][d]:4d}" for d in COLS))
