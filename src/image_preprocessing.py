import os
import cv2
import numpy as np

def preprocess_single_image(img_path, output_path):
    """
    OpenCV를 사용하여 단일 이미지에 대한 Grayscale 변환, 대비 향상, 이진화, 노이즈 제거 전처리를 수행합니다.
    """
    try:
        # 1. 이미지 로드
        img = cv2.imread(img_path)
        if img is None:
            return False, "이미지 로드 실패 (파일 깨짐 또는 경로 오류)"
        
        # 2. Grayscale 변환
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # 3. 대비 향상 (CLAHE 적용)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(gray)
        
        # 4. 이진화 (Adaptive Thresholding) - 수기 설문지 및 영수증 텍스트 강조
        binary = cv2.adaptiveThreshold(
            enhanced, 255, 
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 15, 9
        )
        
        # 5. 노이즈 제거 (Median Blur)
        denoised = cv2.medianBlur(binary, 3)
        
        # 저장할 상위 폴더 생성
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # 6. 결과 저장
        cv2.imwrite(output_path, denoised)
        return True, "성공"
    except Exception as e:
        return False, str(e)

def run_preprocessing_pipeline(csv_path="data/source_structured/ground_truth_multimodal_240.csv", 
                             output_dir="data/ocr/preprocessed_images", 
                             limit=None):
    """
    전체 이미지 목록을 순회하며 OpenCV 기반의 전처리를 일괄 적용합니다.
    """
    import pandas as pd
    
    print(f"[*] OpenCV 이미지 전처리 파이프라인 가동... (대상 폴더: {output_dir})")
    
    if not os.path.exists(csv_path):
        print(f"[오류] 데이터 파일({csv_path})이 존재하지 않아 전처리를 진행할 수 없습니다.")
        return False
        
    df = pd.read_csv(csv_path)
    
    # 처리할 이미지 수 제한 (제한이 걸려있을 때 일부만 빠르게 테스트하기 위함)
    if limit is not None:
        df = df.head(limit)
        print(f"[*] 테스트 모드: 앞부분 {limit}개의 이미지만 전처리합니다.")
        
    success_count = 0
    fail_count = 0
    
    for idx, row in df.iterrows():
        record_id = row['record_id']
        img_path = row['image_filename']
        
        # 출력 경로 설정 (원본 파일명을 유지하여 전처리 폴더 아래 저장)
        filename = os.path.basename(img_path)
        doc_type = row['document_type'] # receipt 또는 survey
        
        # data/ocr/preprocessed_images/receipts/파일명.jpg 형태로 구성
        out_path = os.path.join(output_dir, f"{doc_type}s", filename)
        
        success, msg = preprocess_single_image(img_path, out_path)
        if success:
            success_count += 1
            if success_count % 30 == 0:
                print(f"   - 이미지 전처리 진행 중... ({success_count}/{len(df)} 완료)")
        else:
            fail_count += 1
            print(f"   - [오류] {record_id} ({img_path}) 전처리 실패: {msg}")
            
    print(f"[+] 전처리 프로세스 종료!")
    print(f"   - 성공: {success_count}건")
    print(f"   - 실패: {fail_count}건")
    print(f"   - 결과물 저장 위치: {output_dir}")
    print("="*40)
    return True

if __name__ == "__main__":
    run_preprocessing_pipeline(limit=10) # 테스트로 10개만 실행
