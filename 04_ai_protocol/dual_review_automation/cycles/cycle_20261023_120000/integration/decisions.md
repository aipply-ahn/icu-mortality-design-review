# 통합 판정

입력 SHA-256: 31e4e10e5a2a46c09f1eb2b4b320b0b4dfe85f2819f2887ddf767e01dd646650

두 보고서·전체 로그·수정 워크북과 스냅샷을 확인했다. 현 입력으로 재기준화했으며 구 283셀 감사를 적용하지 않았다. 첫 입력 사본과 미결 산출물을 저장한 후 원문으로 확정한 1셀만 반영했다. 15개 제안 중 1개 적용, 14개 보류이다. 각 제안의 관련 반론 ID·개별 판단·근거는 proposal_decisions.json에 있다. Codex 제안은 0개이며 합의로 해석하지 않는다.

R19: EHM009.txt L841–847 'after being discharged from the hospital' 대 L3475–3480 'between INTIME and DOD'가 충돌하므로 discharge 변경하지 않음. R56 평가: EHM043.txt L625–637 'complete time-series', 'between −120 hours and 0 hours', 'all time-steps'의 집계 모집단 동일성을 확정 못함. R56 종료점: 같은 파일 L252–254 'ICU mortality label'/'during the ICU stay' 대 L540 'in-hospital mortality', L911 'Time to hospital discharge/mortality'가 충돌. endpoint 및 weighted-average는 별도 미결. 반복과 종료 기준 상대 배치는 공존하며 현 코드북 supplement.tex L68,80–83의 end-anchored 우선 규칙을 보존.

기존 614개 ID 및 양쪽 미결 ID는 open_items 또는 resolved_items에 전부 보존했다. P-0088 보고 여부만 원문 근거로 종결했고 다른 검토자 해결 주장은 독립 재검증 전까지 미결 보존했다. 기존 제안이 이번 보고서에서 빠졌다는 이유로 해결 처리하지 않았다.

- claude Tasks!AC28 (R12-T01): deferred — 보류: 인용된 수치만으로 과제·코호트 단위·검증 경로·최대값 포함 범위와 기존 반론을 독립 종결하지 못했다. 현 값을 유지하며 미확인을 오류 부재로 해석하지 않는다.
  근거: references/fulltext_html/johnson2017realtime.html (SHA-256 e96fbf2d…f851 = Sources D13; HTML이라 물리 쪽 없음; 줄 번호 = 태그 제거 텍스트 additional_file_review/automation/cycle_20261023_110000/claude/work/text/johnson2017realtime.txt); L148 'The LR, LASSO, L2, and GB models were trained using features extracted as detailed for the benchmarking experiment. A total of 50,488 patients were included (the full cohort). Five fold cross-validation was used to obtain heldout estimates of model performance.'; L150 Table 3 caption 'Models utilize data from the first 24 hours of a patient's ICU stay for predicting in-hospital mortality ... For models trained in this work the average, minimum, and maximum performance across five folds of cross-validation is reported.'; L178-182 'GB | 0.927 [0.925, 0.929]' (L2 0.897, LASSO 0.892, LR 0.896; SAPS II 0.809); 초록 L70 'Gradient Boosting model greatly outperformed ... SAPS II (AUROC = 0.927 vs. 0.809)'
  반론 판정: 전체 미결 집합과 행 키·연구 ID·광범위 규칙 쟁점을 대조. 관련 반론의 범위·최대값 적격성을 독립 종결하지 못했으므로 보류.

- claude Tasks!S28 (R12-T01): deferred — 보류: 인용된 수치만으로 과제·코호트 단위·검증 경로·최대값 포함 범위와 기존 반론을 독립 종결하지 못했다. 현 값을 유지하며 미확인을 오류 부재로 해석하지 않는다.
  근거: references/fulltext_html/johnson2017realtime.html (SHA-256 e96fbf2d…f851 = Sources D13; HTML이라 물리 쪽 없음; 줄 번호 = 태그 제거 텍스트 additional_file_review/automation/cycle_20261023_110000/claude/work/text/johnson2017realtime.txt); L148 'The LR, LASSO, L2, and GB models were trained using features extracted as detailed for the benchmarking experiment. A total of 50,488 patients were included (the full cohort). Five fold cross-validation was used to obtain heldout estimates of model performance.'; L150 Table 3 caption 'Models utilize data from the first 24 hours of a patient's ICU stay for predicting in-hospital mortality ... For models trained in this work the average, minimum, and maximum performance across five folds of cross-validation is reported.'; L178-182 'GB | 0.927 [0.925, 0.929]' (L2 0.897, LASSO 0.892, LR 0.896; SAPS II 0.809); 초록 L70 'Gradient Boosting model greatly outperformed ... SAPS II (AUROC = 0.927 vs. 0.809)'
  반론 판정: 전체 미결 집합과 행 키·연구 ID·광범위 규칙 쟁점을 대조. 관련 반론의 범위·최대값 적격성을 독립 종결하지 못했으므로 보류.

- claude Tasks!AC30 (R12-T03): deferred — 보류: 인용된 수치만으로 과제·코호트 단위·검증 경로·최대값 포함 범위와 기존 반론을 독립 종결하지 못했다. 현 값을 유지하며 미확인을 오류 부재로 해석하지 않는다.
  근거: references/fulltext_html/johnson2017realtime.html (SHA-256 e96fbf2d…f851 = Sources D13; HTML이라 물리 쪽 없음; 줄 번호 = 태그 제거 텍스트 additional_file_review/automation/cycle_20261023_110000/claude/work/text/johnson2017realtime.txt); L210 Table 4 caption 'AUROC and AUPRC of models trained and evaluated on distinct patients using a single window of data occurring at a random time during a patient's ICU stay (N=50,488). The average AUROC/AUPRC across 5-folds of cross-validation is reported'; L220-224 'GB | 0.920 [0.918, 0.924]' (L2 0.892, LASSO 0.888, LR 0.892); 초록 L70 'The AUROC of a Gradient Boosting model was high (AUROC=0.920)'
  반론 판정: 전체 미결 집합과 행 키·연구 ID·광범위 규칙 쟁점을 대조. 관련 반론의 범위·최대값 적격성을 독립 종결하지 못했으므로 보류.

- claude Tasks!S30 (R12-T03): deferred — 보류: 인용된 수치만으로 과제·코호트 단위·검증 경로·최대값 포함 범위와 기존 반론을 독립 종결하지 못했다. 현 값을 유지하며 미확인을 오류 부재로 해석하지 않는다.
  근거: references/fulltext_html/johnson2017realtime.html (SHA-256 e96fbf2d…f851 = Sources D13; HTML이라 물리 쪽 없음; 줄 번호 = 태그 제거 텍스트 additional_file_review/automation/cycle_20261023_110000/claude/work/text/johnson2017realtime.txt); L210 Table 4 caption 'AUROC and AUPRC of models trained and evaluated on distinct patients using a single window of data occurring at a random time during a patient's ICU stay (N=50,488). The average AUROC/AUPRC across 5-folds of cross-validation is reported'; L220-224 'GB | 0.920 [0.918, 0.924]' (L2 0.892, LASSO 0.888, LR 0.892); 초록 L70 'The AUROC of a Gradient Boosting model was high (AUROC=0.920)'
  반론 판정: 전체 미결 집합과 행 키·연구 ID·광범위 규칙 쟁점을 대조. 관련 반론의 범위·최대값 적격성을 독립 종결하지 못했으므로 보류.

- claude Studies!AC13 (R12): deferred — 보류: 인용된 수치만으로 과제·코호트 단위·검증 경로·최대값 포함 범위와 기존 반론을 독립 종결하지 못했다. 현 값을 유지하며 미확인을 오류 부재로 해석하지 않는다.
  근거: references/fulltext_html/johnson2017realtime.html (SHA-256 e96fbf2d…f851 = Sources D13; HTML이라 물리 쪽 없음; 줄 번호 = 태그 제거 텍스트 additional_file_review/automation/cycle_20261023_110000/claude/work/text/johnson2017realtime.txt); L148 'The LR, LASSO, L2, and GB models were trained using features extracted as detailed for the benchmarking experiment. A total of 50,488 patients were included (the full cohort). Five fold cross-validation was used to obtain heldout estimates of model performance.'; L150 Table 3 caption 'Models utilize data from the first 24 hours of a patient's ICU stay for predicting in-hospital mortality ... For models trained in this work the average, minimum, and maximum performance across five folds of cross-validation is reported.'; L178-182 'GB | 0.927 [0.925, 0.929]' (L2 0.897, LASSO 0.892, LR 0.896; SAPS II 0.809); 초록 L70 'Gradient Boosting model greatly outperformed ... SAPS II (AUROC = 0.927 vs. 0.809)'
  반론 판정: 전체 미결 집합과 행 키·연구 ID·광범위 규칙 쟁점을 대조. 관련 반론의 범위·최대값 적격성을 독립 종결하지 못했으므로 보류.

- claude Tasks!AC55 (R21-T01): deferred — 보류: 인용된 수치만으로 과제·코호트 단위·검증 경로·최대값 포함 범위와 기존 반론을 독립 종결하지 못했다. 현 값을 유지하며 미확인을 오류 부재로 해석하지 않는다.
  근거: references/pdf/aperstein2019improved.pdf (SHA-256 17c3a720…f586 = Sources D22; 쪽 = PDF 물리 쪽, 줄 = pdftotext -layout 텍스트 additional_file_review/automation/cycle_20261023_050000/claude/work/text/R21.txt); p.8 L460-463 'Table 6. Performance of all inspected inputs (with GIF).' Poly SVM 행 '0.9066 0.9076 0.9146'(SOFA / SOFA + Zb / SOFA + Gastrointestinal with Zb); p.8 L424-431 'Table 5. Full results comparison (without GI parameter).' SVM 0.9066, Ensemble 2 0.9113; p.8 L442-444 'found the combination of the latest three SOFA scores, the addition of the GI failure tool as well as the penalty function (Zb) to yield the best results (AUC = 0.9146). This performance analysis is presented in Table 6.'; p.1 L56-59 '36 different models ... relatively large AUC (between 0.8645 and 0.9146)'
  반론 판정: 전체 미결 집합과 행 키·연구 ID·광범위 규칙 쟁점을 대조. 관련 반론의 범위·최대값 적격성을 독립 종결하지 못했으므로 보류.

- claude Studies!AC22 (R21): deferred — 보류: 인용된 수치만으로 과제·코호트 단위·검증 경로·최대값 포함 범위와 기존 반론을 독립 종결하지 못했다. 현 값을 유지하며 미확인을 오류 부재로 해석하지 않는다.
  근거: references/pdf/aperstein2019improved.pdf (SHA-256 17c3a720…f586 = Sources D22; 쪽 = PDF 물리 쪽, 줄 = pdftotext -layout 텍스트 additional_file_review/automation/cycle_20261023_050000/claude/work/text/R21.txt); p.8 L442-444 '(AUC = 0.9146)'
  반론 판정: 전체 미결 집합과 행 키·연구 ID·광범위 규칙 쟁점을 대조. 관련 반론의 범위·최대값 적격성을 독립 종결하지 못했으므로 보류.

- claude Tasks!AC117 (R59-T01): deferred — 보류: 인용된 수치만으로 과제·코호트 단위·검증 경로·최대값 포함 범위와 기존 반론을 독립 종결하지 못했다. 현 값을 유지하며 미확인을 오류 부재로 해석하지 않는다.
  근거: references/md/sung2021event.md (SHA-256 9f31137c…371f = Sources D60; 저장 전문 Markdown, 물리 쪽 없음, 파일 줄 번호); L226 'First, 5-fold cross-validation was performed using the development cohort ... Then, the model was externally validated in the independent validation cohort.'; L323 'For the development cohort, the AUROC values of the death prediction model 3, 6 and 12 hours in advance were 0.990, 0.984, and 0.982, respectively. For the validation cohort, the model achieved AUROC values of 0.960, 0.964, and 0.938'
  반론 판정: 전체 미결 집합과 행 키·연구 ID·광범위 규칙 쟁점을 대조. 관련 반론의 범위·최대값 적격성을 독립 종결하지 못했으므로 보류.

- claude Tasks!S117 (R59-T01): deferred — 보류: 인용된 수치만으로 과제·코호트 단위·검증 경로·최대값 포함 범위와 기존 반론을 독립 종결하지 못했다. 현 값을 유지하며 미확인을 오류 부재로 해석하지 않는다.
  근거: references/md/sung2021event.md (SHA-256 9f31137c…371f = Sources D60; 저장 전문 Markdown, 물리 쪽 없음, 파일 줄 번호); L226 'First, 5-fold cross-validation was performed using the development cohort ... Then, the model was externally validated in the independent validation cohort.'; L323 'For the development cohort, the AUROC values of the death prediction model 3, 6 and 12 hours in advance were 0.990, 0.984, and 0.982, respectively. For the validation cohort, the model achieved AUROC values of 0.960, 0.964, and 0.938'
  반론 판정: 전체 미결 집합과 행 키·연구 ID·광범위 규칙 쟁점을 대조. 관련 반론의 범위·최대값 적격성을 독립 종결하지 못했으므로 보류.

- claude Tasks!AC118 (R59-T02): deferred — 보류: 인용된 수치만으로 과제·코호트 단위·검증 경로·최대값 포함 범위와 기존 반론을 독립 종결하지 못했다. 현 값을 유지하며 미확인을 오류 부재로 해석하지 않는다.
  근거: references/md/sung2021event.md (SHA-256 9f31137c…371f = Sources D60; 저장 전문 Markdown, 물리 쪽 없음, 파일 줄 번호); L226 'First, 5-fold cross-validation was performed using the development cohort ... Then, the model was externally validated in the independent validation cohort.'; L323 'For the development cohort, the AUROC values of the death prediction model 3, 6 and 12 hours in advance were 0.990, 0.984, and 0.982, respectively. For the validation cohort, the model achieved AUROC values of 0.960, 0.964, and 0.938'
  반론 판정: 전체 미결 집합과 행 키·연구 ID·광범위 규칙 쟁점을 대조. 관련 반론의 범위·최대값 적격성을 독립 종결하지 못했으므로 보류.

- claude Tasks!S118 (R59-T02): deferred — 보류: 인용된 수치만으로 과제·코호트 단위·검증 경로·최대값 포함 범위와 기존 반론을 독립 종결하지 못했다. 현 값을 유지하며 미확인을 오류 부재로 해석하지 않는다.
  근거: references/md/sung2021event.md (SHA-256 9f31137c…371f = Sources D60; 저장 전문 Markdown, 물리 쪽 없음, 파일 줄 번호); L226 'First, 5-fold cross-validation was performed using the development cohort ... Then, the model was externally validated in the independent validation cohort.'; L323 'For the development cohort, the AUROC values of the death prediction model 3, 6 and 12 hours in advance were 0.990, 0.984, and 0.982, respectively. For the validation cohort, the model achieved AUROC values of 0.960, 0.964, and 0.938'
  반론 판정: 전체 미결 집합과 행 키·연구 ID·광범위 규칙 쟁점을 대조. 관련 반론의 범위·최대값 적격성을 독립 종결하지 못했으므로 보류.

- claude Tasks!AC119 (R59-T03): deferred — 보류: 인용된 수치만으로 과제·코호트 단위·검증 경로·최대값 포함 범위와 기존 반론을 독립 종결하지 못했다. 현 값을 유지하며 미확인을 오류 부재로 해석하지 않는다.
  근거: references/md/sung2021event.md (SHA-256 9f31137c…371f = Sources D60; 저장 전문 Markdown, 물리 쪽 없음, 파일 줄 번호); L226 'First, 5-fold cross-validation was performed using the development cohort ... Then, the model was externally validated in the independent validation cohort.'; L323 'For the development cohort, the AUROC values of the death prediction model 3, 6 and 12 hours in advance were 0.990, 0.984, and 0.982, respectively. For the validation cohort, the model achieved AUROC values of 0.960, 0.964, and 0.938'
  반론 판정: 전체 미결 집합과 행 키·연구 ID·광범위 규칙 쟁점을 대조. 관련 반론의 범위·최대값 적격성을 독립 종결하지 못했으므로 보류.

- claude Tasks!S119 (R59-T03): deferred — 보류: 인용된 수치만으로 과제·코호트 단위·검증 경로·최대값 포함 범위와 기존 반론을 독립 종결하지 못했다. 현 값을 유지하며 미확인을 오류 부재로 해석하지 않는다.
  근거: references/md/sung2021event.md (SHA-256 9f31137c…371f = Sources D60; 저장 전문 Markdown, 물리 쪽 없음, 파일 줄 번호); L226 'First, 5-fold cross-validation was performed using the development cohort ... Then, the model was externally validated in the independent validation cohort.'; L323 'For the development cohort, the AUROC values of the death prediction model 3, 6 and 12 hours in advance were 0.990, 0.984, and 0.982, respectively. For the validation cohort, the model achieved AUROC values of 0.960, 0.964, and 0.938'
  반론 판정: 전체 미결 집합과 행 키·연구 ID·광범위 규칙 쟁점을 대조. 관련 반론의 범위·최대값 적격성을 독립 종결하지 못했으므로 보류.

- claude Studies!AC60 (R59): deferred — 보류: 인용된 수치만으로 과제·코호트 단위·검증 경로·최대값 포함 범위와 기존 반론을 독립 종결하지 못했다. 현 값을 유지하며 미확인을 오류 부재로 해석하지 않는다.
  근거: references/md/sung2021event.md (SHA-256 9f31137c…371f = Sources D60; 저장 전문 Markdown, 물리 쪽 없음, 파일 줄 번호); L226 'First, 5-fold cross-validation was performed using the development cohort ... Then, the model was externally validated in the independent validation cohort.'; L323 'For the development cohort, the AUROC values of the death prediction model 3, 6 and 12 hours in advance were 0.990, 0.984, and 0.982, respectively. For the validation cohort, the model achieved AUROC values of 0.960, 0.964, and 0.938'
  반론 판정: 전체 미결 집합과 행 키·연구 ID·광범위 규칙 쟁점을 대조. 관련 반론의 범위·최대값 적격성을 독립 종결하지 못했으므로 보류.

- claude Reporting!O66 (R28-T01): applied — R28의 AUROC 수치 보고 존재를 원문에서 독립 확인. Reporting O는 연구 단위 보고 여부이므로 Not stated는 해당 명시적 수치와 불일치.
  근거: references/pdf/shickel2019deepsofa.pdf 물리 PDF p.1 및 p.2; integration/R28.txt L23: 'and validated in a single institutional cohort had a mean AUC for the entire ICU stay of 0.90 (95% CI'; L117: 'admission to 0.94, 95% CI 0.93–0.94'. Sources D29 SHA-256 일치.
  반론 판정: P-0088의 독립 검증 부족은 원문 재독으로 해소. OI-005 최대값·OI-029 차이 CI 및 R28 모델 비교/단계 관련 반론은 보고 존재 여부와 별개여서 미결 유지. 임상 점수의 비교 적격성이나 수치 최대 선택은 이번 변경의 전제 아님.

전체 관련 범위와 변경하지 않은 항목의 전수 근거 확인은 미완료. validation_passed=false. 두 독립 검토자의 동일 버전 최종 완료 판단이 남아 있다. 원고·정본·공유 원장·다른 검토자 산출물은 수정하지 않았다.

무결성 검증 통과: 실제 변경 1셀=선언 변경 1셀, 12개 시트·행열수·스타일·수식 보존. ZIP 변경은 sheet6.xml뿐. 고유 연구 ID 183개·과제 ID 324개 및 참조 25177개 확인. AUROC 수치 범위 확인. artifact_validation_passed=true, validation_passed=false.
