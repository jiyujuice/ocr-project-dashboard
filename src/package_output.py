import os
import shutil

def package_final_deliverables(output_dir="final_output", zip_name="final_output"):
    """
    최종 결과물들을 final_output 폴더에 일목요연하게 복사 및 정돈하고, ZIP 파일로 패키징합니다.
    """
    print(f"[*] 최종 산출물 정리 패키징 가동... (대상 폴더: {output_dir})")
    
    # 1. 대상 폴더 클린 재생성
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir, exist_ok=True)
    
    # 2. 복사할 대상 자산 정의 (원본 경로, 저장될 대상 파일명)
    assets_to_copy = [
        # 정제된 OCR 데이터 Excel
        ("data/processed/ocr_cleaned_dataset.xlsx", "ocr_cleaned_dataset.xlsx"),
        # OCR 품질 리포트 (상세 Excel 및 요약본)
        ("reports/ocr_quality_report.xlsx", "ocr_quality_report.xlsx"),
        ("reports/ocr_quality_summary.txt", "ocr_quality_summary.txt"),
        # 대시보드 실행 파일 및 부속 코드들
        ("app/vision_dashboard.py", "vision_dashboard.py"),
        ("run_pipeline.py", "run_pipeline.py"),
        ("requirements.txt", "requirements.txt"),
        # 화면 검증 리포트
        ("reports/dashboard_visual_check.txt", "dashboard_visual_check.txt"),
        # 실행 방법 README
        ("README.md", "README.md")
    ]
    
    copied_count = 0
    for src, dest_name in assets_to_copy:
        if os.path.exists(src):
            dest_path = os.path.join(output_dir, dest_name)
            shutil.copy2(src, dest_path)
            copied_count += 1
            print(f"   - 복사 완료: {src} -> {dest_path}")
        else:
            print(f"   - [경고] 산출물 누락: {src} 파일을 찾을 수 없어 복사하지 못했습니다.")
            
    # 3. ZIP 파일로 압축 진행
    # shutil.make_archive는 지정 폴더를 zip으로 압축하며, 결과로 {zip_name}.zip을 생성함
    try:
        zip_output_path = shutil.make_archive(zip_name, "zip", output_dir)
        print(f"[+] 최종 산출물 패키징 성공!")
        print(f"   - 복사된 자산 수: {copied_count}개")
        print(f"   - 배포 폴더 경로: {os.path.abspath(output_dir)}")
        print(f"   - 압축 배포본 파일: {os.path.abspath(zip_output_path)}")
        print("="*60)
        return True
    except Exception as e:
        print(f"[오류] 압축 파일 생성 중 실패하였습니다: {e}")
        return False

if __name__ == "__main__":
    package_final_deliverables()
