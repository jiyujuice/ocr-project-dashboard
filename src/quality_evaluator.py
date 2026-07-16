import os
import pandas as pd
import numpy as np

def calculate_string_similarity(s1, s2):
    """
    단순 레벤슈타인 거리 또는 글자 일치 비율을 사용한 텍스트 유사도를 계산합니다.
    """
    if pd.isna(s1) or pd.isna(s2):
        if pd.isna(s1) and pd.isna(s2):
            return 1.0
        return 0.0
    s1, s2 = str(s1).strip(), str(s2).strip()
    if s1 == s2:
        return 1.0
    
    # 공백 제거 후 비교
    s1_clean = "".join(s1.split())
    s2_clean = "".join(s2.split())
    if s1_clean == s2_clean:
        return 0.95
        
    # 간단한 자카드 유사도로 문자 레벨 비교
    set1, set2 = set(s1_clean), set(s2_clean)
    if not set1 or not set2:
        return 0.0
    return len(set1.intersection(set2)) / len(set1.union(set2))

def evaluate_ocr_quality(raw_ocr_path="data/ocr/ocr_extracted_raw.csv",
                         gt_path="data/source_structured/ground_truth_multimodal_240.csv",
                         report_dir="reports"):
    """
    정답 데이터와 OCR 결과를 비교 분석하여 세밀한 정확도 지표를 계산하고 엑셀/텍스트 보고서를 생성합니다.
    """
    os.makedirs(report_dir, exist_ok=True)
    txt_report_path = os.path.join(report_dir, "ocr_quality_summary.txt")
    xlsx_report_path = os.path.join(report_dir, "ocr_quality_report.xlsx")
    
    print(f"[*] OCR 품질 분석 가동... (대상: {raw_ocr_path} vs {gt_path})")
    
    if not os.path.exists(raw_ocr_path) or not os.path.exists(gt_path):
        print("[오류] OCR 원시 데이터 또는 정답 데이터가 존재하지 않습니다.")
        return False
        
    ocr_df = pd.read_csv(raw_ocr_path)
    gt_df = pd.read_csv(gt_path)
    
    # record_id를 기준으로 머지
    merged = pd.merge(gt_df, ocr_df, on="record_id", suffixes=('_gt', '_ocr'))
    
    total_count = len(merged)
    if total_count == 0:
        print("[오류] 분석할 매칭 레코드가 존재하지 않습니다.")
        return False
        
    # --- 핵심 정확도 지표 연산 ---
    
    # 1. OCR 인식 성공률 (에러가 없는 건수)
    ocr_success_mask = merged['error_message'].isna() | (merged['error_message'] == '')
    ocr_success_count = ocr_success_mask.sum()
    ocr_success_rate = ocr_success_count / total_count
    
    # 2. 날짜 일치율 (정확히 일치하는지 여부)
    # NaN은 비정상으로 간주
    date_correct = (merged['doc_date'] == merged['extracted_date']) & merged['extracted_date'].notna()
    date_accuracy = date_correct.sum() / total_count
    
    # 3. 영수증 합계금액 정확도
    receipts = merged[merged['document_type_gt'] == 'receipt'].copy()
    total_receipts = len(receipts)
    
    receipt_amount_correct = 0
    receipt_amount_missed = 0
    receipt_amount_wrong = 0
    
    if total_receipts > 0:
        # float 변환 후 일치 검증 (결측치 조심)
        for idx, row in receipts.iterrows():
            gt_amt = row['total_amount']
            ext_amt = row['extracted_amount']
            
            if pd.isna(ext_amt):
                receipt_amount_missed += 1
            else:
                try:
                    if int(float(gt_amt)) == int(float(ext_amt)):
                        receipt_amount_correct += 1
                    else:
                        receipt_amount_wrong += 1
                except:
                    receipt_amount_wrong += 1
                    
        receipt_amount_accuracy = receipt_amount_correct / total_receipts
        receipt_amount_missing_rate = receipt_amount_missed / total_receipts
        receipt_amount_wrong_rate = receipt_amount_wrong / total_receipts
    else:
        receipt_amount_accuracy, receipt_amount_missing_rate, receipt_amount_wrong_rate = 0, 0, 0
        
    # 4. 설문지 만족도 점수 정확도 (3개 점수 모두 완벽 일치율 및 세부 일치율)
    surveys = merged[merged['document_type_gt'] == 'survey'].copy()
    total_surveys = len(surveys)
    
    survey_all_scores_correct = 0
    survey_scores_partial_correct = 0
    survey_scores_missed = 0
    
    if total_surveys > 0:
        for idx, row in surveys.iterrows():
            gt_scores = [row['satisfaction_score'], row['usability_score'], row['speed_score']]
            ext_scores_str = row['extracted_scores']
            
            if pd.isna(ext_scores_str):
                survey_scores_missed += 1
                continue
                
            try:
                # '5,5,1' 과 같은 문자열 파싱
                ext_parts = ext_scores_str.split(',')
                # 빈 값 제거 후 정수 변환
                ext_scores = [int(p) if p.strip() != "" else None for p in ext_parts]
                
                # 정답과 매칭
                match_count = sum(1 for gt, ext in zip(gt_scores, ext_scores) if pd.notna(gt) and ext is not None and int(gt) == ext)
                
                if match_count == 3:
                    survey_all_scores_correct += 1
                elif match_count > 0:
                    survey_scores_partial_correct += 1
                else:
                    survey_scores_missed += 1
            except:
                survey_scores_missed += 1
                
        survey_scores_accuracy = survey_all_scores_correct / total_surveys
        survey_scores_partial_rate = survey_scores_partial_correct / total_surveys
        survey_scores_missed_rate = survey_scores_missed / total_surveys
    else:
        survey_scores_accuracy, survey_scores_partial_rate, survey_scores_missed_rate = 0, 0, 0
        
    # 5. 수기 메모 추출 성공률 및 유사도
    # 메모가 존재하는 레코드 대상
    notes_df = merged[merged['handwritten_note'].notna()].copy()
    total_notes = len(notes_df)
    
    note_exact_match = 0
    note_avg_similarity = 0.0
    note_missed = 0
    
    if total_notes > 0:
        similarities = []
        for idx, row in notes_df.iterrows():
            gt_n = row['handwritten_note']
            ext_n = row['extracted_note']
            
            if pd.isna(ext_n):
                note_missed += 1
                similarities.append(0.0)
            else:
                sim = calculate_string_similarity(gt_n, ext_n)
                similarities.append(sim)
                if sim >= 0.98:
                    note_exact_match += 1
                    
        note_avg_similarity = np.mean(similarities)
        note_exact_match_rate = note_exact_match / total_notes
        note_missed_rate = note_missed / total_notes
    else:
        note_avg_similarity, note_exact_match_rate, note_missed_rate = 0, 0, 0
        
    # 6. 전처리 유무 / 이미지 해상도 조건별 비교 분석 (보고서용)
    low_res_df = merged[merged['is_low_resolution'] == True]
    high_res_df = merged[merged['is_low_resolution'] == False]
    
    low_res_success_rate = (low_res_df['error_message'].isna() | (low_res_df['error_message'] == '')).sum() / len(low_res_df) if len(low_res_df) > 0 else 0
    high_res_success_rate = (high_res_df['error_message'].isna() | (high_res_df['error_message'] == '')).sum() / len(high_res_df) if len(high_res_df) > 0 else 0
    
    # 텍스트 요약 작성
    sum_lines = []
    sum_lines.append("=" * 80)
    sum_lines.append("                Project 2 OCR 종합 품질 평가 요약 리포트")
    sum_lines.append("=" * 80)
    sum_lines.append(f"1. 전체 성능 요약 (검증 데이터셋: {total_count}건)")
    sum_lines.append(f"   - OCR 추출 가동 모드: {'전처리 완료' if ocr_df['preprocessing_used'].any() else '원시 이미지(전처리 미적용)'}")
    sum_lines.append(f"   - OCR 추출 성공률 (정상 인식): {ocr_success_rate:.2%} ({ocr_success_count}/{total_count}건)")
    sum_lines.append(f"   - 평균 추출 신뢰도 (Confidence): {merged['confidence'].mean():.2%}")
    sum_lines.append(f"   - 일자(Date) 추출 일치율: {date_accuracy:.2%}")
    sum_lines.append("-" * 80)
    
    sum_lines.append(f"2. 문서 유형별 세부 정확도")
    sum_lines.append(f"   [영수증 문서군] (총 {total_receipts}건)")
    sum_lines.append(f"     * 합계 금액 완전 일치율: {receipt_amount_accuracy:.2%}")
    sum_lines.append(f"     * 합계 금액 인식 누락률: {receipt_amount_missing_rate:.2%}")
    sum_lines.append(f"     * 합계 금액 오인식율 (오류): {receipt_amount_wrong_rate:.2%}")
    sum_lines.append(f"   [설문지 문서군] (총 {total_surveys}건)")
    sum_lines.append(f"     * 3대 점수 완전 일치율: {survey_scores_accuracy:.2%}")
    sum_lines.append(f"     * 3대 점수 부분 일치율: {survey_scores_partial_rate:.2%}")
    sum_lines.append(f"     * 점수 추출 실패(누락)율: {survey_scores_missed_rate:.2%}")
    sum_lines.append("-" * 80)
    
    sum_lines.append(f"3. 수기 메모(Handwritten Note) 판독 성능 (대상 {total_notes}건)")
    sum_lines.append(f"   - 수기 메모 평균 글자 유사도: {note_avg_similarity:.2%}")
    sum_lines.append(f"   - 수기 메모 완전 일치율: {note_exact_match_rate:.2%}")
    sum_lines.append(f"   - 수기 메모 인식 누락률: {note_missed_rate:.2%}")
    sum_lines.append("-" * 80)
    
    sum_lines.append(f"4. 이미지 해상도 조건별 판독률 분석")
    sum_lines.append(f"   - 고해상도(정상) 이미지 인식 성공률: {high_res_success_rate:.2%}")
    sum_lines.append(f"   - 저해상도/흐림 이미지 인식 성공률: {low_res_success_rate:.2%}")
    sum_lines.append("=" * 80)
    
    # 텍스트 파일 저장
    summary_text = "\n".join(sum_lines)
    with open(txt_report_path, "w", encoding="utf-8") as f:
        f.write(summary_text)
    print(f"[+] 품질 요약 보고서 저장 완료: {txt_report_path}")
    
    # Excel 세부 보고서 저장
    # Detailed 시트 생성용 가공
    detailed_rows = []
    for idx, row in merged.iterrows():
        rec_id = row['record_id']
        doc_t = row['document_type_gt']
        conf = row['confidence']
        err = row['error_message'] if pd.notna(row['error_message']) else ""
        prep_used = row['preprocessing_used']
        
        # 일치 상태 판정
        is_date_ok = row['doc_date'] == row['extracted_date']
        
        # 영수증 금액 검정
        is_amt_ok = "N/A"
        if doc_t == 'receipt':
            is_amt_ok = str(pd.notna(row['extracted_amount']) and int(float(row['total_amount'])) == int(float(row['extracted_amount'])))
            
        # 설문지 점수 검정
        is_score_ok = "N/A"
        if doc_t == 'survey' and pd.notna(row['extracted_scores']):
            try:
                parts = row['extracted_scores'].split(',')
                ext = [int(p) if p.strip() != "" else None for p in parts]
                gt = [row['satisfaction_score'], row['usability_score'], row['speed_score']]
                match = sum(1 for g, e in zip(gt, ext) if pd.notna(g) and e is not None and int(g) == e)
                is_score_ok = "True" if match == 3 else ("Partial" if match > 0 else "False")
            except:
                is_score_ok = "False"
                
        # 메모 유사도 검정
        note_sim = calculate_string_similarity(row['handwritten_note'], row['extracted_note']) if pd.notna(row['handwritten_note']) else 1.0
        
        detailed_rows.append({
            "record_id": rec_id,
            "document_type": doc_t,
            "is_low_res": row['is_low_resolution'],
            "has_noise": row['has_noise'],
            "preprocessing_used": prep_used,
            "confidence": conf,
            "error": err,
            "date_matched": is_date_ok,
            "amount_matched": is_amt_ok,
            "scores_matched": is_score_ok,
            "note_similarity": round(note_sim, 4),
            "expected_text": row['expected_ocr_text']
        })
        
    detailed_df = pd.DataFrame(detailed_rows)
    
    # Excel Writer 기동 (Summary 시트와 Detailed 시트 생성)
    summary_df = pd.DataFrame({
        "평가 항목": [
            "OCR 인식 성공률", "평균 추출 신뢰도", "일자 추출 일치율",
            "영수증 금액 일치율", "설문지 점수 일치율", "수기 메모 유사도",
            "고해상도 이미지 인식률", "저해상도 이미지 인식률"
        ],
        "지표 수치": [
            ocr_success_rate, merged['confidence'].mean(), date_accuracy,
            receipt_amount_accuracy, survey_scores_accuracy, note_avg_similarity,
            high_res_success_rate, low_res_success_rate
        ]
    })
    
    with pd.ExcelWriter(xlsx_report_path, engine="openpyxl") as writer:
        summary_df.to_excel(writer, sheet_name="Summary", index=False)
        detailed_df.to_excel(writer, sheet_name="Detailed_Analysis", index=False)
        
    print(f"[+] 품질 상세 Excel 보고서 저장 완료: {xlsx_report_path}")
    print(summary_text) # 콘솔 출력
    print("="*40)
    return True

if __name__ == "__main__":
    evaluate_ocr_quality()
