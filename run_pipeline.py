import os
import argparse
import sys

# src 패키지를 찾을 수 있도록 경로 추가
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "src")))

from src.data_validation import validate_data_and_images
from src.image_preprocessing import run_preprocessing_pipeline
from src.ocr_extractor import run_ocr_extraction
from src.quality_evaluator import evaluate_ocr_quality
from src.data_cleaner import clean_and_impute_ocr_data

def main():
    parser = argparse.ArgumentParser(
        description="Project 2 OCR·정제·대시보드 실습 통합 실행 컨트롤러",
        formatter_class=argparse.RawTextHelpFormatter
    )
    
    parser.add_argument(
        "--step",
        type=str,
        choices=["val", "ocr", "prep", "eval", "clean"],
        help="""개별 실습 단계를 지정하여 실행합니다:
  val   - 1단계: 원본 정답 데이터 및 입력 이미지 일치 검증
  ocr   - 2단계: 이미지 OCR 추출 (또는 가상 시뮬레이션 수행)
  prep  - 3단계: OpenCV 기반 이미지 전처리 일괄 가동
  eval  - 4단계: OCR 품질 정확도 평가 및 리포트 파일 생성
  clean - 5단계: 결측치 보간 및 분석용 최종 Excel 데이터셋 생성"""
    )
    
    parser.add_argument(
        "--all",
        action="store_true",
        help="데이터 검증부터 결측치 정제까지의 모든 단계를 순차적으로 자동 실행합니다."
    )
    
    parser.add_argument(
        "--sim",
        action="store_true",
        default=True,
        help="[기본 활성화] 실제 API 호출 없이 정교한 오류 패턴이 설계된 시뮬레이션 OCR 모드를 사용합니다."
    )
    
    parser.add_argument(
        "--real-ocr",
        action="store_false",
        dest="sim",
        help="시뮬레이션이 아닌, 실제 로컬 OCR 엔진(EasyOCR 등 설치 필요) 구동을 시도합니다."
    )

    args = parser.parse_args()
    
    # 아무 옵션도 주지 않은 경우, 도움말 출력 후 디폴트로 순차 실행을 안내합니다.
    if len(sys.argv) == 1:
        parser.print_help()
        print("\n[안내] 옵션을 지정하지 않았으므로, 순차적인 전체 자동 실행(--all)을 가동합니다.")
        args.all = True

    # 1. 원본 데이터 및 이미지 검증 단계 (val)
    if args.all or args.step == "val":
        print("\n" + "="*50)
        print("[Step 1] 원본 데이터 & 입력 이미지 유효성 검증 단계")
        print("="*50)
        success, _ = validate_data_and_images()
        if not success:
            print("[오류] 1단계 검증 중 치명적인 에러가 발생했습니다. 중단합니다.")
            sys.exit(1)
            
    # 2. OCR 추출 단계 (ocr)
    if args.all or args.step == "ocr":
        print("\n" + "="*50)
        print("[Step 2] 원시 OCR 데이터 추출 단계")
        print("="*50)
        # 이전에 전처리를 가동한 이력이 있는지 폴더를 확인하여 자동으로 플래그 설정
        prep_folder = "data/ocr/preprocessed_images"
        has_prep = os.path.exists(prep_folder) and len(os.listdir(prep_folder)) > 0
        
        success = run_ocr_extraction(
            preprocessing_used=has_prep,
            simulation=args.sim
        )
        if not success:
            print("[오류] 2단계 OCR 추출 중 에러가 발생했습니다. 중단합니다.")
            sys.exit(1)

    # 3. 이미지 전처리 단계 (prep)
    if args.all or args.step == "prep":
        print("\n" + "="*50)
        print("[Step 3] OpenCV 기반 이미지 전처리 단계")
        print("="*50)
        success = run_preprocessing_pipeline()
        if not success:
            print("[오류] 3단계 전처리 중 에러가 발생했습니다. 중단합니다.")
            sys.exit(1)
            
        print("\n[*] [전처리 결과 반영] 이미지 전처리가 완료되었으므로, 개선된 OCR 성능 확인을 위해 OCR 추출(Step 2)을 재실행합니다.")
        # 전처리가 적용되었으므로 ocr_extractor를 다시 구동하여 성능 상승 효과를 데이터셋에 반영
        run_ocr_extraction(preprocessing_used=True, simulation=args.sim)

    # 4. OCR 품질 분석 단계 (eval)
    if args.all or args.step == "eval":
        print("\n" + "="*50)
        print("[Step 4] OCR 품질 성능 평가 보고서 생성 단계")
        print("="*50)
        success = evaluate_ocr_quality()
        if not success:
            print("[오류] 4단계 평가 중 에러가 발생했습니다. 중단합니다.")
            sys.exit(1)

    # 5. 결측치 정제 및 최종 보완 단계 (clean)
    if args.all or args.step == "clean":
        print("\n" + "="*50)
        print("[Step 5] 데이터 결측치 보간 및 최종 Excel 셋 구축")
        print("="*50)
        success = clean_and_impute_ocr_data()
        if not success:
            print("[오류] 5단계 결측치 보간 중 에러가 발생했습니다. 중단합니다.")
            sys.exit(1)
            
    print("\n" + "="*60)
    print("[완료] 모든 요청하신 파이프라인 단계가 정상 처리되었습니다!")
    print(" - OCR 로 데이터: data/ocr/ocr_extracted_raw.csv")
    print(" - 이미지 전처리: data/ocr/preprocessed_images/")
    print(" - 세부 분석 리포트: reports/ocr_quality_report.xlsx 및 summary.txt")
    print(" - 최종 정제 데이터셋: data/processed/ocr_cleaned_dataset.xlsx")
    print("\n[안내] 다음 명령어를 통해 Streamlit 분석 대시보드를 구동하세요:")
    print("   streamlit run app/vision_dashboard.py")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
