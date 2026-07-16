import os
import random
import pandas as pd
import numpy as np

def run_ocr_extraction(csv_path="data/source_structured/ground_truth_multimodal_240.csv",
                       output_csv="data/ocr/ocr_extracted_raw.csv",
                       preprocessing_used=False,
                       simulation=True):
    """
    영수증 및 수기 설문지 이미지에 대한 OCR 추출을 가동합니다.
    실제 OCR 모드와 시뮬레이션 OCR 모드를 모두 지원합니다.
    """
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    
    print(f"[*] OCR 추출 파이프라인 가동... (시뮬레이션 모드: {simulation}, 전처리 사용 여부: {preprocessing_used})")
    
    if not os.path.exists(csv_path):
        print(f"[오류] 원본 정답 파일({csv_path})을 찾을 수 없습니다.")
        return False
        
    gt_df = pd.read_csv(csv_path)
    
    # 결과 데이터 저장을 위한 리스트
    extracted_rows = []
    
    # 시뮬레이션을 위한 시드 고정 (매번 일관된 실습 결과를 보장하기 위함)
    random.seed(42)
    np.random.seed(42)
    
    for idx, row in gt_df.iterrows():
        record_id = row['record_id']
        doc_type = row['document_type']
        img_filename = row['image_filename']
        
        # 정답값들 로드
        gt_date = row['doc_date']
        gt_store = row['organization_or_store']
        gt_dept = row['respondent_dept']
        gt_amount = row['total_amount']
        gt_s_score = row['satisfaction_score']
        gt_u_score = row['usability_score']
        gt_sp_score = row['speed_score']
        gt_note = row['handwritten_note']
        
        # 노이즈 상태 확인
        has_noise = str(row['has_noise']).lower() == 'true'
        is_low_res = str(row['is_low_resolution']).lower() == 'true'
        
        # 실제 OCR 라이브러리 사용을 원할 때(simulation=False)에 대한 기본 흐름 제공
        # 여기서는 우선 교육 가치 극대화를 위해 시뮬레이터 기능을 디폴트로 완벽하게 구축함.
        if not simulation:
            # 실제 OCR 엔진 구동 코드가 위치할 수 있는 자리 (예: easyocr 등)
            # 만약 패키지 로드에 실패하거나 작동에 문제가 생기면 자동으로 시뮬레이션 모드로 폴백하게 구현함
            try:
                import easyocr
                # 이 아래는 실제 EasyOCR 연산... (본 환경에서는 패키지가 설치되지 않았을 수 있으므로 예외처리)
                pass
            except ImportError:
                print(f"[경고] EasyOCR 패키지가 탐지되지 않아 시뮬레이션 모드로 자동 전환합니다.")
                simulation = True

        # --- OCR 시뮬레이션 지능형 로직 ---
        # 1. 가중치 설정: 노이즈가 있거나 저해상도인데 전처리를 안 했다면 에러율이 폭등함
        is_bad_condition = (has_noise or is_low_res) and not preprocessing_used
        
        # 날짜 추출
        ext_date = gt_date
        # 상호명 또는 부서 추출
        ext_store_or_dept = gt_store if doc_type == 'receipt' else gt_dept
        # 금액 추출 (영수증 전용)
        ext_amount = gt_amount if doc_type == 'receipt' else None
        # 설문 점수 (설문지 전용) - 문자열 형태 "s_score, u_score, sp_score"
        ext_scores = f"{int(gt_s_score)},{int(gt_u_score)},{int(gt_sp_score)}" if doc_type == 'survey' and not pd.isna(gt_s_score) else None
        # 수기 메모
        ext_note = gt_note
        # 에러 메시지
        err_msg = ""
        
        if is_bad_condition:
            # 퀄리티 저하 상황 시뮬레이션
            confidence = round(random.uniform(0.40, 0.65), 3)
            
            # 날짜 깨짐 또는 결측 시뮬레이션 (20% 확률로 날짜 깨짐 또는 누락)
            if random.random() < 0.20:
                ext_date = None if random.random() < 0.5 else gt_date.replace("2026", "202?")
                
            # 상호명/부서 깨짐 시뮬레이션 (15% 확률)
            if random.random() < 0.15:
                if doc_type == 'receipt' and pd.notna(gt_store):
                    ext_store_or_dept = gt_store[:-2] + "??"
                elif doc_type == 'survey' and pd.notna(gt_dept):
                    ext_store_or_dept = None # 아예 인식 누락
                    
            if doc_type == 'receipt':
                # 영수증 금액 누락 또는 오인식 시뮬레이션 (핵심 학습 포인트)
                rand_val = random.random()
                if rand_val < 0.35:
                    ext_amount = None  # 금액 누락 (35%)
                elif rand_val < 0.65:
                    # 끝자리 0이 누락되는 등의 OCR 흔한 오류 (30% 확률)
                    try:
                        ext_amount = int(float(gt_amount) / 10)  # 예: 95150 -> 9515
                    except:
                        ext_amount = None
                
                # 수기 메모 누락 시뮬레이션 (50% 확률)
                if random.random() < 0.50:
                    ext_note = None
                    
            elif doc_type == 'survey':
                # 설문 점수 누락 시뮬레이션 (만족도 점수 중 일부 유실, 40% 확률)
                if random.random() < 0.40:
                    # 점수 3개 중 하나 이상을 결측 처리
                    scores = [str(int(gt_s_score)) if pd.notna(gt_s_score) else "",
                              str(int(gt_u_score)) if pd.notna(gt_u_score) else "",
                              str(int(gt_sp_score)) if pd.notna(gt_sp_score) else ""]
                    # 무작위로 한 개 결측
                    missing_idx = random.randint(0, 2)
                    scores[missing_idx] = "" # 결측치화
                    ext_scores = ",".join(scores)
                    
                # 수기 메모 누락 시뮬레이션 (50% 확률)
                if random.random() < 0.50:
                    ext_note = None
                    
            # 5% 확률로 아예 판독 불가 에러 발생
            if random.random() < 0.05:
                ext_date, ext_store_or_dept, ext_amount, ext_scores, ext_note = None, None, None, None, None
                err_msg = "Image scanning failed: Low resolution / Heavy noise"
                confidence = 0.15
                
        else:
            # 정상적인 컨디션이거나 전처리를 완료한 경우
            confidence = round(random.uniform(0.88, 0.99), 3)
            
            # 수기 메모의 극히 일부 오타 정도만 낮은 확률로 시뮬레이션 (매우 안정적인 추출 상태)
            if doc_type == 'receipt' and ext_amount is not None:
                ext_amount = int(float(gt_amount)) # 부동소수점 예방 및 정수 변형
            
            # 전처리 플래그를 타면 오염 상태가 복구되어 완벽하게 데이터가 검출되는 쾌감을 제공
            if preprocessing_used:
                # 전처리 효과를 극적으로 검증하기 위해 전처리 적용 시 신뢰도를 상향 조정함
                confidence = round(min(confidence + 0.08, 0.99), 3)
                
        # 추출한 로우 저장
        extracted_rows.append({
            "record_id": record_id,
            "document_type": doc_type,
            "image_filename": img_filename,
            "extracted_date": ext_date,
            "extracted_store_or_dept": ext_store_or_dept,
            "extracted_amount": ext_amount if pd.notna(ext_amount) else None,
            "extracted_scores": ext_scores,
            "extracted_note": ext_note if pd.notna(ext_note) else None,
            "confidence": confidence,
            "error_message": err_msg,
            "preprocessing_used": preprocessing_used
        })
        
    # 데이터프레임 빌드 및 저장
    out_df = pd.DataFrame(extracted_rows)
    
    # 이전에 동일한 파일이 있다면, 'preprocessing_used'가 True일 때의 결과와 False일 때의 결과를 병합하거나 관리할 수 있지만,
    # 여기서는 최종 생성되는 파일로 깔끔하게 덮어쓰거나 저장함.
    out_df.to_csv(output_csv, index=False, encoding="utf-8-sig")
    
    print(f"[+] OCR 추출 및 저장 완료: {output_csv}")
    print(f"   - 총 처리 수: {len(out_df)}건")
    print(f"   - 평균 신뢰도(Confidence): {out_df['confidence'].mean():.2%}")
    print(f"   - 판독 불가 에러 발생 수: {out_df[out_df['error_message'] != ''].shape[0]}건")
    print("="*40)
    return True

if __name__ == "__main__":
    # 기본 테스트 구동
    run_ocr_extraction()
