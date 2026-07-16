import os
import pandas as pd

def validate_data_and_images(csv_path="data/source_structured/ground_truth_multimodal_240.csv", report_dir="reports"):
    """
    CSV 데이터와 실제 이미지 파일 간의 1:1 매칭 상태를 검증하고 리포트를 생성합니다.
    """
    os.makedirs(report_dir, exist_ok=True)
    report_path = os.path.join(report_dir, "data_image_validation_report.txt")
    
    print(f"[*] 데이터 검증 시작... (대상 파일: {csv_path})")
    
    if not os.path.exists(csv_path):
        error_msg = f"[오류] 정답 데이터 파일({csv_path})을 찾을 수 없습니다. 경로를 확인해주세요."
        print(error_msg)
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(error_msg)
        return False, None
    
    # 1. CSV 데이터 로드
    df = pd.read_csv(csv_path)
    total_records = len(df)
    
    # 2. record_id 중복 검사
    duplicate_ids = df[df.duplicated(subset=['record_id'], keep=False)]
    duplicate_id_count = duplicate_ids['record_id'].nunique()
    
    # 3. 이미지 존재 유무 및 확장자 검사
    missing_images = []
    invalid_extensions = []
    valid_extensions = {'.jpg', '.jpeg', '.png'}
    
    for idx, row in df.iterrows():
        record_id = row['record_id']
        img_relative_path = row['image_filename']
        doc_type = row['document_type']
        
        # 이미지 실제 존재 여부 확인
        # CSV의 image_filename 컬럼은 'data/input_images/...' 형식의 상대경로임
        if not os.path.exists(img_relative_path):
            missing_images.append({
                "record_id": record_id,
                "document_type": doc_type,
                "image_filename": img_relative_path,
                "reason": "파일이 누락됨"
            })
        else:
            # 확장자 검사
            _, ext = os.path.splitext(img_relative_path.lower())
            if ext not in valid_extensions:
                invalid_extensions.append({
                    "record_id": record_id,
                    "document_type": doc_type,
                    "image_filename": img_relative_path,
                    "extension": ext,
                    "reason": f"허용되지 않은 확장자 ({ext})"
                })
                
    # 4. 리포트 텍스트 생성
    report_lines = []
    report_lines.append("=" * 80)
    report_lines.append("           Project 2 OCR 데이터 및 이미지 정밀 유효성 검증 리포트")
    report_lines.append("=" * 80)
    report_lines.append(f"1. 기본 정보")
    report_lines.append(f"   - 정답 데이터 경로: {csv_path}")
    report_lines.append(f"   - 총 레코드 수: {total_records}건")
    report_lines.append(f"   - 문서 유형 분포:")
    doc_counts = df['document_type'].value_counts()
    for dtype, count in doc_counts.items():
        report_lines.append(f"     * {dtype}: {count}건")
    report_lines.append("-" * 80)
    
    report_lines.append(f"2. record_id 중복 검사")
    if duplicate_id_count == 0:
        report_lines.append("   - 결과: [정상] 중복된 record_id가 발견되지 않았습니다.")
    else:
        report_lines.append(f"   - 결과: [경고] 중복된 record_id가 {duplicate_id_count}개 발견되었습니다.")
        report_lines.append("   - 중복 데이터 목록:")
        dup_table = duplicate_ids[['record_id', 'document_type', 'image_filename']].to_string(index=False)
        report_lines.append(dup_table)
    report_lines.append("-" * 80)
    
    report_lines.append(f"3. 이미지 일치 검사")
    total_missing = len(missing_images)
    if total_missing == 0:
        report_lines.append("   - 결과: [정상] CSV의 모든 이미지 파일이 물리적으로 매칭 완료되었습니다.")
    else:
        report_lines.append(f"   - 결과: [경고] 이미지 {total_missing}장 누락됨")
        report_lines.append("   - 누락 이미지 목록:")
        report_lines.append(f"     {'record_id':<12} | {'document_type':<15} | {'image_filename'}")
        report_lines.append(f"     {'-'*12} | {'-'*15} | {'-'*45}")
        for item in missing_images:
            report_lines.append(f"     {item['record_id']:<12} | {item['document_type']:<15} | {item['image_filename']}")
    report_lines.append("-" * 80)
    
    report_lines.append(f"4. 확장자 유효성 검사")
    total_invalid_ext = len(invalid_extensions)
    if total_invalid_ext == 0:
        report_lines.append("   - 결과: [정상] 모든 이미지의 파일 확장자가 유효합니다. (.jpg, .png, .jpeg)")
    else:
        report_lines.append(f"   - 결과: [경고] 부적절한 확장자 이미지 {total_invalid_ext}개 발견됨")
        report_lines.append("   - 부적절한 확장자 목록:")
        report_lines.append(f"     {'record_id':<12} | {'document_type':<15} | {'image_filename':<40} | {'확장자'}")
        report_lines.append(f"     {'-'*12} | {'-'*15} | {'-'*40} | {'-'*6}")
        for item in invalid_extensions:
            report_lines.append(f"     {item['record_id']:<12} | {item['document_type']:<15} | {item['image_filename']:<40} | {item['extension']}")
    report_lines.append("=" * 80)
    
    # 리포트 파일 저장
    report_content = "\n".join(report_lines)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(report_content)
        
    print(f"[+] 유효성 검증 완료! 리포트가 저장되었습니다: {report_path}")
    
    # 터미널용 간략한 출력 요약
    print("\n[검증 결과 요약]")
    print(f" - 전체 데이터: {total_records}행")
    print(f" - 중복 ID 개수: {duplicate_id_count}개")
    print(f" - 누락 이미지: {total_missing}개")
    print(f" - 비정상 확장자: {total_invalid_ext}개")
    print("="*40)
    
    # 이상 항목이 있으면 True(경고 포함 완료), 없으면 True 반환
    return True, df

if __name__ == "__main__":
    validate_data_and_images()
