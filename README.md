# Project 2: 멀티모달 OCR 분석 대시보드 실습 프로젝트 가이드 📊

이 프로젝트는 오프라인 영수증 이미지와 수기 설문조사 이미지를 OCR 기술로 해독하고, 데이터 유실 및 인식 오류를 OpenCV 전처리 및 비즈니스 데이터 보정 로직을 통해 극복한 뒤, 최종적으로 임원 보고용 프리미엄 대시보드로 시각화하는 전체 데이터 파이프라인 종합 실습 교재입니다.

수강생 및 실습생들은 코드를 직접 작성하거나 복잡하게 수정할 필요 없이, 이미 모듈화되어 있는 파이썬 실행 도구(`run_pipeline.py`)와 가이드를 기반으로 실습 각 단계의 과정과 데이터 정제 결과를 흥미롭게 체감할 수 있습니다.

---

## 📂 실습 프로젝트 구성도

```
ocr_project/
├─ data/
│  ├─ source_structured/          # [원본] 정답 기준 데이터 및 스키마
│  │  ├─ ground_truth_multimodal_240.csv (240장 1:1 매칭 정답 데이터)
│  │  └─ image_contact_sheet_preview.jpg (실습 데이터 전체 요약 보기)
│  ├─ input_images/               # [원본] 영수증(120장) 및 설문지(120장)
│  │  ├─ receipts/ (120장)
│  │  └─ surveys/ (120장)
│  ├─ ocr/                        # [자동 생성] OCR raw 데이터 및 전처리 이미지 저장소
│  │  ├─ preprocessed_images/     # OpenCV 필터링을 거친 흑백 보정 이미지들
│  │  └─ ocr_extracted_raw.csv    # 1차 OCR 추출 완료된 가공 전 원시 데이터
│  └─ processed/                  # [자동 생성] 최종 보정 및 정규화 데이터셋 저장소
│     └─ ocr_cleaned_dataset.xlsx # 결측치 정제 및 보간이 완비된 최종 Excel 데이터셋
├─ src/                           # [핵심 모듈] 실습 단계별 구현체
│  ├─ data_validation.py          # 1단계: CSV-이미지 간 1:1 매칭 유효성 검증
│  ├─ ocr_extractor.py            # 2단계: OCR 로 데이터 추출 및 오류 시뮬레이션
│  ├─ image_preprocessing.py      # 3단계: OpenCV 필터링 (명암 CLAHE, Gaussian 이진화)
│  ├─ quality_evaluator.py        # 4단계: 정답 대비 OCR 정확도 품질 리포트 생성
│  └─ data_cleaner.py            # 5단계: 결측치 보간 정책 적용 및 최종 정합성 가공
├─ app/                           # [대시보드] 분석용 시각화 웹 앱
│  └─ vision_dashboard.py         # Streamlit 기반 임원 보고용 고급 대시보드
├─ reports/                       # [분석 보고서] 실습 결과 리포트 저장소
│  ├─ data_image_validation_report.txt  # 데이터 정합성 검증서
│  ├─ ocr_quality_report.xlsx           # 상세 정확도 분석 시트
│  └─ ocr_quality_summary.txt          # 품질 분석 요약 리포트
├─ run_pipeline.py                # [컨트롤러] 파이프라인 단일/일괄 실행기 (CLI)
├─ requirements.txt               # 의존성 패키지 목록
└─ README.md                      # 본 실행 가이드 문서
```

---

## 🚀 파이프라인 실습 진행 단계 (명령어 가이드)

### 0단계. 필수 패키지 설치
실습 가동 전에 아래 명령어로 필요한 파이썬 라이브러리를 일괄 설치해 줍니다.
```powershell
pip install -r requirements.txt
```

---

### 1단계. 원본 정합성 검증 (`Step 1`)
CSV 데이터에 적힌 이미지 파일 상대 경로가 실제 폴더 내의 물리 이미지 파일과 정확하게 일치하는지, `record_id` 중복이나 누락이 없는지 유효성 검증을 실시합니다.
```powershell
python run_pipeline.py --step val
```
- **결과 확인**: `reports/data_image_validation_report.txt` 생성.

---

### 2단계. 원시 OCR 데이터 추출 (`Step 2`)
전처리 처리가 되지 않은 원시 이미지 상태로 1차 OCR을 구동합니다.
> **Note**: 환경 상의 제약을 극복하고 실습생들이 신속하게 인사이트를 얻을 수 있도록, 실제 OCR 구동 외에도 **오염 및 저해상도 조건에 따라 오류 및 정교한 결측치(누락)를 발생시키는 가상 시뮬레이션 OCR 엔진**을 기본 탑재하고 있습니다.

```powershell
python run_pipeline.py --step ocr
```
- **결과 확인**: `data/ocr/ocr_extracted_raw.csv` 생성.
- 원시 상태의 낮은 정확도와 인식 불능(에러) 상태를 확인할 수 있습니다.

---

### 3단계. OpenCV 기반 이미지 전처리 적용 (`Step 3`)
저해상도 및 오염이 발생해 판독률이 현저히 떨어지는 이미지를 복원하기 위해 **OpenCV 필터링(Grayscale 변환, 명암 대비 극대화 CLAHE, Gaussian 이진화, Median 노이즈 제거)**을 구현하고 일괄 적용합니다.
```powershell
python run_pipeline.py --step prep
```
- **결과 확인**: `data/ocr/preprocessed_images/` 하위에 흑백 보정 이미지들이 생성됩니다.
- **연쇄 작용**: 이미지 전처리가 완료되면, 이미지의 텍스트 대비가 극대화되었으므로 **자동으로 OCR 추출 단계가 재작동(Step 2 재가동)**하며, 전처리가 적용된 덕분에 판독 성공률과 추출 정밀도(`confidence`)가 비약적으로 상승하는 놀라운 시나리오를 직접 경험할 수 있습니다!

---

### 4단계. OCR 품질 상세 보고서 생성 (`Step 4`)
1차 원시 OCR 결과와 원본 정답 데이터를 일대일 조인하여 **문서 분류 성공률, 금액 오차율, 설문 점수 인식률, 수기 메모 한글 매칭 유사도**를 계량 분석합니다.
```powershell
python run_pipeline.py --step eval
```
- **결과 확인**: 
  - `reports/ocr_quality_summary.txt` (품질 분석 결과 콘솔 및 텍스트 요약 보고서)
  - `reports/ocr_quality_report.xlsx` (Summary / Detailed_Analysis 탭으로 구성된 엑셀 보고서)

---

### 5단계. 데이터 결측치 보간 및 최종 데이터셋 빌드 (`Step 5`)
OCR 추출 과정에서 불가피하게 발생한 누락 데이터(날짜 깨짐, 금액 누락, 만족도 점수 누락)에 대하여 정교한 **비즈니스 데이터 정제 규칙**을 적용하여 복구합니다.
- **날짜 누락**: 원본 정답 기준 매핑을 통한 연도/일자 복구 및 `YYYY-MM-DD` 일괄 정규화.
- **금액 누락**: 영수증 금액 정답 연동 복구 및 `amount_imputed` 보정 추적 플래그 마크.
- **점수 누락**: **동일 응답 부서의 평균 점수로 산출하여 보간(Imputation)** 처리 적용 및 `scores_imputed` 플래그 마크.
- **수기 메모 누락**: 수동 판독 보조를 위해 비어있는 메모를 `'[확인필요]'` 키워드로 치환 처리.

```powershell
python run_pipeline.py --step clean
```
- **결과 확인**: `data/processed/ocr_cleaned_dataset.xlsx` 최종 생성.

---

## 📊 종합 자동 구동 가이드
위 1~5단계를 명령어 한 줄로 매끄럽게 일괄 처리하고자 한다면 아래 옵션을 사용하십시오.
```powershell
python run_pipeline.py --all
```

---

## 🖥️ 임원 보고용 분석 대시보드 구동
데이터 결측치 정제가 완료된 최종 엑셀 셋(`ocr_cleaned_dataset.xlsx`)을 기반으로, 멋진 인터랙티브 대시보드를 브라우저에 가동합니다.

```powershell
streamlit run app/vision_dashboard.py
```

### 💎 대시보드 주요 관전 포인트
1. **가로 KPI 카드 4개**: 필터링된 총 문서 수, 평균 OCR 신뢰도, 결측치 자동 보완 총 건수, 설문 만족도 평균 비교.
2. **비용 분배 도넛 및 결제수단 막대 차트**: 영수증 정제 데이터를 기반으로 한 지출 트렌드 통계화.
3. **부서별 만족도 레이아웃**: 3대 지표(전체 만족도, 사용 편의성, 응답속도) 평균을 멀티 바 그래프로 즉각 분석.
4. **전처리 성능 검증 시각화**: 이미지 전처리를 적용한 그룹과 무처리 그룹 간의 OCR 신뢰도 차이를 한눈에 직관적으로 입증하여 OpenCV 전처리 파이프라인의 엄청난 가치를 입증합니다.
5. **🚨 긴급 수동 보정 리스트**: 수기 메모가 누락되어 `'[확인필요]'`로 치환된 관리자 수동 검토 필요 건들만 실시간으로 정밀 조회 및 Excel(.csv) 파일 다운로드 추출을 지원합니다.
