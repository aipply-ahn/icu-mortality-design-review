"""Supplementary tables of the 621-study manuscript (2026-11-29; replaces the 183-study tables that tools/jamia_build.py
generated). Writes paper/src/generated621/supp_{search,codebook,aurocsens,cases}.tex, read by supplement_jamia.tex.
  S1 search: the expressions as executed (stored with the records in search_v3/raw_v6) and the yields of flow621.json.
  S2 codebook: the 78 extraction items of items/ehr_items_v2.json and the answer categories used in Figure 3 / Table 1.
  S4 AUROC sensitivity: N['ladder'] and N['ladder_sensitivity'] of numbers621.json.
  S5 examples: for each design, the two studies whose Figure 3 answers match the most common answers of Table 1 most
     often; ties broken by a checked internal AUROC (best reported for the design) and then by the most recent year.
Usage: CODING_ITEMS=v2 python -I supp621.py"""
import collections, json, os, re, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numbers621 as M
import ladder621 as L
import value_classify as VCL

ROOT = M.ROOT; OUTD = M.OUTD
N = json.load(open(os.path.join(OUTD, 'numbers621.json'))); FL = json.load(open(os.path.join(OUTD, 'flow621.json')))
RAW = os.path.join(ROOT, 'results/derived/search_v3/raw_v6')
ITEMS = json.load(open(os.path.join(M.CV, 'items', 'ehr_items_v2.json')))
# round 27 (2026-12-14): design labels by record placement (codes unchanged; the codebook keeps the original wording)
DGN = {'single_time_point': 'Start-anchored prediction', 'repeated': 'Within-stay prediction', 'end_anchored': 'End-anchored prediction'}


def tex(s):
    s = str(s)
    for a, b in (('\\', r'\textbackslash{}'), ('&', r'\&'), ('%', r'\%'), ('$', r'\$'), ('#', r'\#'), ('_', r'\_'),
                 ('{', r'\{'), ('}', r'\}'), ('~', r'\textasciitilde{}'), ('^', r'\textasciicircum{}'), ('>=', r'$\geq$'),
                 ('<=', r'$\leq$'), ('->', r'$\rightarrow$'), ('–', '--'), ('—', '---'), ('≥', r'$\geq$'), ('≤', r'$\leq$'),
                 ('×', r'$\times$'), ('→', r'$\rightarrow$'), ('±', r'$\pm$')):
        s = s.replace(a, b)
    return s


def brk(s):   # allow line breaks after OR / commas in long expressions
    return s.replace(' OR ', r' OR\allowbreak{} ').replace(',', r',\allowbreak{}')


def f3(x): return f'{x:.3f}'.replace('-', '$-$')


def ci(d): return f"{f3(d['median'])} ({f3(d['lo'])}--{f3(d['hi'])})"


# ------------------------------------------------------------------ S1 search
def search():
    pm = json.load(open(os.path.join(RAW, 'pubmed_records.json'))); ep = json.load(open(os.path.join(RAW, 'europepmc_records.json')))
    oa = json.load(open(os.path.join(RAW, 'openalex_records.json')))
    rows = [('PubMed', pm['query'], f"{FL['pubmed']:,}")]
    rows.append(('Europe PMC', ep['query'], f"{FL['europepmc']:,}"))
    for k, s in oa['searches'].items():
        flt = urllib.parse.unquote(s['filter']).replace('title_and_abstract.search.exact:', 'title/abstract: ').replace('title.search.exact:', 'title: ')
        flt = flt.replace(',title', ' AND title')
        rows.append((f'OpenAlex, search {k}', flt, f"{s['count']:,}" + (' (searches A and B united: ' + f"{FL['openalex']:,})" if k == 'B' else '')))
    o = [r'{\footnotesize\begin{longtable}{@{}P{0.13\textwidth}P{0.63\textwidth}P{0.16\textwidth}@{}}',
         r'\caption{Search strategy and yield of each source. All searches were run on November 2, 2026, with the expressions shown, as executed, without date, language or publication-type limits. OpenAlex filters cannot combine fields with OR, so two searches were run and united: (A) model terms in the title or abstract and (B) prediction or model words in the title.}\label{tab:s-search}\\',
         r'\toprule Source & Search expression & Records \\ \midrule\endfirsthead', r'\toprule Source & Search expression & Records \\ \midrule\endhead\bottomrule\endfoot']
    for a, b, c in rows: o.append(f'{a} & {brk(tex(b))} & {c} \\\\ \\addlinespace[2pt]')
    o.append(r'\midrule')
    for lab, v in ((f"Records identified ({FL['pubmed']:,} + {FL['europepmc']:,} + {FL['openalex']:,})", FL['identified']),
                   ('Duplicates removed (DOI, PMID or normalized title)', FL['duplicates']),
                   ('Removed by the publication-type rules (reviews, editorials, letters, errata, preprints, theses, abstract-only records, retracted articles)', FL['type_rule'] + FL['type_update']),
                   ('Records screened on title and abstract', FL['screened'])):
        o.append(f'\\multicolumn{{2}}{{@{{}}P{{0.78\\textwidth}}}}{{{lab}}} & {v:,} \\\\ \\addlinespace[2pt]')
    o.append(r'\end{longtable}}')
    return '\n'.join(o)


# ------------------------------------------------------------------ S2 codebook
GN = {'A_data_participants': 'Data and participants', 'B_task_design': 'Prediction task', 'C_inputs_processing': 'Inputs and processing',
      'D_models_validation': 'Models and validation', 'E_performance': 'Performance', 'F_use_reporting': 'Use and reporting'}
FIG = {'task.risk_set': '3A', 'task.later_event_selection': '3A', 'task.prediction_time': '3B', 'task.schedule': '3B', 'task.end_gap': '3B',
       'task.history': '3C', 'outcome.event_scope': '3D', 'outcome.horizon': '3D', 'task.evaluation_records': '3E',
       'task.training_records': 'Table 1', 'task.record_clock_time': '3F'}


def codebook():
    o = [r'{\scriptsize\begin{longtable}{@{}P{0.2\textwidth}P{0.77\textwidth}@{}}',
         r'\caption{Extraction codebook: the 78 items coded for every report (03\_extraction/codebook\_items\_v2.json in the public repository), and the answer categories into which the coded values of the items in Figure 3 and Table 1 were classified. Every item was coded with a status (reported, not reported, unclear, not applicable), the value as printed and the numbered pieces of the report that state it; the unit in brackets is the object the item describes. Item definitions are reproduced as worded in the instructions given to the language models; the historical design rule v11 and the current rule v13 are given as separate rows below task.design.}\label{tab:s-codebook}\\',
         r'\toprule Item & Definition \\ \midrule\endfirsthead', r'\toprule Item & Definition \\ \midrule\endhead\bottomrule\endfoot']
    for g, its in ITEMS['groups'].items():
        o.append(f'\\multicolumn{{2}}{{@{{}}l}}{{\\textit{{{GN.get(g, g)}}}}} \\\\')
        for it in its:
            o.append(f'{tex(it)} & {tex(ITEMS["items"][it])} \\\\ \\addlinespace[1pt]')
            if it == 'task.design':   # round9: the original wording above is kept as given to the models; the revised rule (v9) applied in the final analysis follows
                o.append(r'\textit{task.design, rule v11 (historical, used in the coding)} & \textit{Revised after coding (rule v9, step 6a; extended in rule v10, step 6b, and analysis rule v11, step 6c, Supplementary Table~\ref{tab:s-verify-protocol}) and applied in blind re-codings:} the design is classified by the temporal placement of the input windows used in the evaluated analysis. single\_time\_point: one fixed input window or time point per stay, defined from ICU or hospital admission (e.g. the first 24 h); repeated: input windows formed at several times during the stay (sliding or expanding) and used in the evaluated analysis; end\_anchored: the input can be built only with knowledge of the observed end of the stay, with one subtype, fixed\_history (a fixed-length window placed relative to the end) or whole\_stay (the stay from admission to its end, built once), and the end used (ICU or hospital stay); in rule v10 a third subtype, end\_dependent\_other (an admission window combined with information known only at or after the end), was withdrawn in the analysis rule v11 (step 6c): information known only at or after the end (total length of stay, discharge diagnoses, events during the stay, a value or image selected at the end, the discharge note) is recorded as post-prediction input beside the design of the input window; placement of decedents relative to death and of survivors by another rule is end\_anchored and flagged outcome-conditioned. The outcome horizon, the number of model outputs, the model type and the evaluation records are coded in their own items and do not decide the design. unclassified (missing: ...) when the report does not give the time placement of the input; unclassified (other structure: ...) when it is given but fits none of the three (e.g. one window at a random time for every patient, or windows anchored to a calendar day). \\ \addlinespace[1pt]')
                # round28: rule v12 (current) defines the designs by the temporal placement rule; applied in the re-adjudication
                o.append(r'\textit{task.design, rule v13 (current)} & \textit{Current rule (Supplementary Tables~\ref{tab:s-design-defs}--\ref{tab:s-design-chars}; rules in Supplementary Table~\ref{tab:s-design-rules} and Supplementary Figure~\ref{fig:s-design-rules}):} the design is classified by the temporal placement rule, the rule that determines the placement and observation range of the evaluated records, not their physical time point. start\_anchored: an independent prognostic landmark or initial observation window defined relative to a start event (ICU or hospital admission or another stated event), also later in the stay (e.g. an assessment on day 7); within\_stay: records built by a sampling or risk-updating rule over the course of the stay (one or several sampled times, regular or event-triggered updates); the observed end may bound the sampling range but does not define the placement of the records; end\_anchored: the observed end (death, ICU or hospital discharge) determines the placement of an evaluated record or a boundary of one of its observation windows (end-relative snapshot, fixed or variable window, whole stay). Rule v13 extracts facts (Supplementary Table~\ref{tab:s-design-chars}) and derives the design by code; rule v13 was applied in the final fact-based extraction of all included studies (Supplementary Table~\ref{tab:s-verify-protocol}, step 11), and every temporal design reported in the manuscript was derived under it. Under v13, items of this codebook are read with these distinctions: task.gap holds the outcome gap $g_o = u - t$, the input-to-index lag $\ell = t - b$ being a separate field; for single-time-point tasks the evaluation records are taken from the report, not set by design; task.evaluation\_records separates aggregation (maximum or mean risk per patient) from selection of the last record (category one\_summary\_per\_patient of v11 is split); task.end\_gap separates exact, minimum and range offsets. \\ \addlinespace[1pt]')
    o.append(r'\midrule')
    o.append(r'\multicolumn{2}{@{}l}{\textit{Answer categories (Figure 3 and Table 1)}} \\')
    for it, (cats, guide) in VCL.CATS.items():
        g = tex(guide)
        if it == 'task.evaluation_records':   # v33 review: historical category; under rule v13 (R11) the last score and a summary over repeated predictions differ
            g += r' (Category of the earlier coding. In the final extraction under rule v13, Figure 3E is derived from the facts F08b and F09: the last score of the completed stay is an end-anchored selection, and a maximum or mean over repeated predictions is one summary per patient of a within-stay task; rule R11, Supplementary Table~\ref{tab:s-design-rules}.)'
        o.append(f'{tex(it)} ({FIG[it]}) & {tex(", ".join(c.replace("_", " ") for c in cats))}. {g} \\\\ \\addlinespace[1pt]')
    o.append(r'\end{longtable}}')
    return '\n'.join(o)


# ------------------------------------------------------------------ S4 AUROC sensitivity
def aurocsens():
    rows = [('Main analysis: each family represented by its largest AUROC in each study, task and split', N['ladder']),
            ('Each family represented by the median of its AUROCs instead of the largest', N['ladder_sensitivity']['family_median']),
            ('Level 2 and 3 pairs only between studies with the same death definition', N['ladder_sensitivity']['same_outcome']),
            ('and the same type of internal evaluation (held-out split, cross-validation or bootstrap)', N['ladder_sensitivity']['same_outcome_evaltype']),
            ('and the same database', N['ladder_sensitivity']['same_outcome_evaltype_db']),
            None,
            ('Main analysis', N['ladder_sensitivity_paired']['main']),
            ('Same death definition', N['ladder_sensitivity_paired']['same_outcome']),
            ('and the same type of internal evaluation', N['ladder_sensitivity_paired']['same_outcome_evaltype']),
            ('and the same database', N['ladder_sensitivity_paired']['same_outcome_evaltype_db'])]
    o = [r'{\footnotesize\setlength{\LTcapwidth}{\textwidth}\begin{longtable}{@{}P{0.21\textwidth}P{0.12\textwidth}P{0.15\textwidth}P{0.15\textwidth}P{0.11\textwidth}P{0.11\textwidth}@{}}',
         r'\caption{Sensitivity analyses of the three-level AUROC comparison (Results, Variation in reported AUROC; Figure 4B).}\label{tab:s-aurocsens}\\',
         r'\toprule Analysis & Level 1 & Level 2 & Level 3 & Level 2 $-$ level 1 & Level 3 $-$ level 2 \\ \midrule\endfirsthead',
         r'\toprule Analysis & Level 1 & Level 2 & Level 3 & Level 2 $-$ level 1 & Level 3 $-$ level 2 \\ \midrule\endhead\bottomrule\endfoot']
    o.append(r'\multicolumn{6}{@{}p{0.98\textwidth}}{\emph{A. Level 1 from all studies with two or more families; levels 2 and 3 from the pairs of each analysis}} \\ \addlinespace[2pt]')
    for x in rows:
        if x is None:
            o.append(r'\multicolumn{6}{@{}p{0.98\textwidth}}{\emph{B. Matched study set: in each row all three levels come from the same studies (those with a level-1 value and a level-2 pair); level 1 from the cells meeting the restriction}} \\ \addlinespace[2pt]'); continue
        lab, r = x
        c = lambda l: ci(r[l]) + (f"; {r[l]['n']:,} studies" if l == '1' else f"; {r[l]['studies']:,} studies, {r[l]['n']:,} pairs")
        d = lambda k: f"{f3(r[k]['est'])} ({f3(r[k]['lo'] + 0.0)} to {f3(r[k]['hi'])})" if r[k]['lo'] < 0 else f"{f3(r[k]['est'])} ({f3(r[k]['lo'] + 0.0)}--{f3(r[k]['hi'])})"
        o.append(f"{lab} & {c('1')} & {c('2')} & {c('3')} & {d('diff12')} & {d('diff23')} \\\\ \\addlinespace[3pt]")
    DP = N.get('auroc_design_pairs')
    if DP:   # v33 review: same comparison by the three designs
        o.append(r'\multicolumn{6}{@{}p{0.98\textwidth}}{\emph{C. Between-study pairs of the same family by the designs of the two studies (median absolute difference; studies; pairs)}} \\ \addlinespace[2pt]')
        DN = {'single_time_point': 'Start-anchored', 'repeated': 'Within-stay', 'end_anchored': 'End-anchored'}
        for k, r in DP.items():
            a_, b_ = k.split('|')
            o.append(f"{DN[a_]} vs {DN[b_].lower()} & \\multicolumn{{5}}{{@{{}}l}}{{{ci(r)}; {r['studies']:,} studies, {r['pairs']:,} pairs}} \\\\ \\addlinespace[2pt]")
    o.append(r'\end{longtable}}')
    s2, s3 = N['ladder']['2']['largest_study_share'], N['ladder']['3']['largest_study_share']
    o.append(r'\par\noindent{\footnotesize Median absolute difference in reported internal AUROC (95\% confidence interval from a study-cluster bootstrap, 2,000 resamples of studies; a study enters many level-2 and level-3 pairs, so pairs are not treated as independent observations). Level 1, two algorithm families within the same study, task and split (one value per study, the median of its pair differences); level 2, the same family in two studies in the same broad design group (start-anchored prediction, or within-stay and end-anchored prediction combined); level 3, the same family in two studies in different broad design groups. At levels 2 and 3, the AUROCs of a study were first summarized by their median within each algorithm family and broad design group, and between-study pairs were formed from these medians; each study pair is weighted by the resample counts of both studies. Every row used was checked against the report by both language models (value, task, model, split, evaluation role, metric and eligibility of the experiment). '
             + f"The study contributing most pairs contributed {s2['share']*100:.1f}\\% of level-2 and {s3['share']*100:.1f}\\% of level-3 pairs. "
             + r'Death definition: hospital, ICU, fixed number of days or a window after the prediction; database: MIMIC-IV, MIMIC-III, eICU, PhysioNet 2012 or another MIMIC version, read from the split and task. In part A the level-1 value is the same in every row, so the restricted level-2 values are compared with level 1 of a different set of studies; part B (matched study set) computes the three levels within one set of studies. Part B matches the set of studies, not individual values: a level-1 value is not paired with a particular level-2 pair. The restrictions remove studies as well as pairs, so the change across rows reflects both the restriction and the studies that remain. Part C repeats the level-2 and level-3 comparison by the three designs instead of the two broad groups (one value per study, family and design); pairs of two within-stay or two end-anchored studies are few. The sensitivity analyses were added after the main analysis and were not prespecified.}')
    return '\n'.join(o)


# ------------------------------------------------------------------ S5 examples
ITEMS5 = [('A', 'task.risk_set', M.risk, 'Inclusion'), ('B', 'task.prediction_time', M.ptime_item, 'Prediction time'),
          ('C', 'task.history', M.hist, 'History'), ('D', 'outcome.event_scope', M.death, 'Death'),
          ('E', 'task.evaluation_records', M.evalrec, 'AUROC records')]
SKIP = {'Not stated', 'Pending', M.DIFFER, '__none'}


def labels(item, classify):
    out = collections.defaultdict(set)
    for f in M.STUDIES:
        if not M.G[f]: continue
        for t in M.est(M.BY[f].get(item)):
            for d in M.groups_of(f, t.get('unit')):
                r = M.vc(item, t['value'], d, f, classify.__name__)
                cs = [M.DIFFER] if r == 'differ' else M.ai_labels(item, classify.__name__, r, d) if r else classify(t['value'], d)
                out[f, d].update(cs or [])
    return out


def cases():
    P = N['panels']; mode = {}
    for pk, it, fn, _ in ITEMS5:
        for d in M.DES:
            c = collections.Counter({k: v for k, v in P[pk][d].items() if k not in SKIP}); mode[pk, d] = c.most_common(1)[0][0]
    LB = {pk: labels(it, fn) for pk, it, fn, _ in ITEMS5}
    # prediction time as in Figure 3B: repeat interval for within-stay (repeated) prediction, placement before the end for end-anchored
    def sched(v, d): return M.ptime(v, d) if d == 'repeated' else []
    def egap(v, d): return M.ptime(v, d) if d == 'end_anchored' else []
    for it, fn in (('task.schedule', sched), ('task.end_gap', egap)):
        for k, v in labels(it, fn).items(): LB['B'][k] |= v
    au = collections.defaultdict(float)
    for i, x, fam, v in L.rows_ok():
        d = M.task_design(x['paper_id'], x['task'])
        if d: au[x['paper_id'], d] = max(au[x['paper_id'], d], v)
    meta = {}
    for l in open(os.path.join(ROOT, 'results/derived/search_v3/screening_ft/ft_input.jsonl')):
        x = json.loads(l); meta[x['id']] = x
    yr = {f: int((meta.get(M.IDS.get(f, {}).get('record_id'), {}) or {}).get('year') or 0) for f in M.STUDIES}
    dbs = lambda f: ', '.join(sorted({m.group(0) for t in M.est(M.BY[f].get('data_source.databases')) for m in re.finditer(r'MIMIC-I{2,3}V?|MIMIC-IV|eICU|HiRID|AmsterdamUMCdb|SICdb|PhysioNet', t['value'])})) or 'other'
    dbt = lambda f: tex(dbs(f)).replace('AmsterdamUMCdb', 'Amsterdam' + chr(92) + '-UMCdb')
    o = [r'\begin{table}[tbp]\centering', r'\caption{Included studies closest to the most common answers of each design}\label{tab:s-cases}',
         r'\fontsize{6.4}{7.15}\selectfont\setlength{\tabcolsep}{2.5pt}',
         r'\begin{tabular}{@{}P{.09\textwidth}P{.17\textwidth}P{.115\textwidth}P{.1\textwidth}P{.1\textwidth}P{.07\textwidth}P{.09\textwidth}P{.1\textwidth}P{.05\textwidth}@{}}',
         r'\toprule Design & Study & Database & Inclusion & Prediction time & History & Death & AUROC records & AUROC \\ \midrule']
    for d in M.DES:
        sc = []
        for f in M.STUDIES:
            if d not in M.G[f]: continue
            m = sum(mode[pk, d] in LB[pk].get((f, d), ()) for pk, *_ in ITEMS5)
            sc.append((m, au[f, d] > 0, yr[f], f))
        top = sorted(sc, reverse=True)[:2]
        for j, (m, _, y, f) in enumerate(top):
            cells = []
            for pk, *_ in ITEMS5:
                ls = sorted(LB[pk].get((f, d), set()) - {'__none'}); mo = mode[pk, d]
                cells.append(tex((mo if mo in ls else '; '.join(ls[:2]) + ('; others' if len(ls) > 2 else '') if ls else 'not stated')).replace('Coders differ (not classified)', 'coders differ'))
            ttl = tex(M.IDS[f]['title'].rstrip('.'))
            o.append(f"{DGN[d] if j == 0 else ''} & {ttl} ({y}) & {dbt(f)} & " + ' & '.join(c[0].lower() + c[1:] if c else c for c in cells)
                     + f" & {au[f, d]:.3f} \\\\" if au[f, d] else f"{DGN[d] if j == 0 else ''} & {ttl} ({y}) & {dbt(f)} & " + ' & '.join(c[0].lower() + c[1:] if c else c for c in cells) + ' & --- \\\\')
        o.append(r'\midrule' if d != M.DES[-1] else r'\bottomrule')
    o += [r'\end{tabular}', r'\par\vspace{2pt}{\raggedright\scriptsize For each design, the two studies whose answers (Figure 3A--E) matched the most common answer of the design most often; ties were broken by a checked internal AUROC and then by the most recent year. AUROC, best reported internal AUROC of the study for the design (largest over the models tested); ---, no checked internal AUROC. Where a study has several answers, the most common one is shown when present. The studies show common published practice, not recommended designs or models.\par}', r'\end{table}']
    return '\n'.join(o)


if __name__ == '__main__':
    for k, fn in (('search', search), ('codebook', codebook), ('aurocsens', aurocsens), ('cases', cases)):
        open(os.path.join(OUTD, f'supp_{k}.tex'), 'w').write(fn() + '\n'); print('wrote', k, flush=True)
