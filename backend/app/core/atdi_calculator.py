import os
import numpy as np
import pandas as pd
import logging

# Thử nghiệm import lightgbm, nếu môi trường chưa cài đặt sẽ tự động dùng cơ chế fallback
try:
    import lightgbm as lgb

    LIGHTGBM_AVAILABLE = True
except ImportError:
    LIGHTGBM_AVAILABLE = False

logger = logging.getLogger(__name__)


def count_total_project_loc(project_path_host: str) -> int:
    """
    HÀM STATIC ANALYSIS TÍCH HỢP: Quét mã nguồn tĩnh trên máy host để đếm tổng số dòng code (Total LOC).
    Tự động loại bỏ các dòng trống, dòng comment để số liệu LOC đạt độ chính xác cao nhất.
    """
    total_loc = 0
    if not project_path_host or not os.path.exists(project_path_host):
        logger.warning(f"Không tìm thấy thư mục dự án tại: {project_path_host}. Sử dụng LOC mặc định.")
        return 1000  # Trả về giá trị an toàn dự phòng nếu không tìm thấy thư mục

    for root, dirs, files in os.walk(project_path_host):
        # Bỏ qua các thư mục ẩn hoặc thư mục build hệ thống để tránh đếm nhầm thư viện rác
        if any(part.startswith('.') or part in ['target', 'build', 'node_modules', 'test', 'dist'] for part in
               root.split(os.sep)):
            continue

        for file in files:
            if file.endswith('.java') or file.endswith('.cpp') or file.endswith('.h') or file.endswith('.py'):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        for line in f:
                            cleaned_line = line.strip()
                            # Chỉ đếm những dòng chứa logic code thực tế
                            if cleaned_line and not cleaned_line.startswith('//') and not cleaned_line.startswith(
                                    '*') and not cleaned_line.startswith('/*') and not cleaned_line.startswith('#'):
                                total_loc += 1
                except Exception:
                    pass

    logger.info(f"Static Code Analysis: Tổng số dòng code (Total LOC) đếm được thực tế: {total_loc} dòng.")
    return max(total_loc, 1)  # Tránh lỗi chia cho 0 nếu dự án rỗng


def calculate_atdi_predictions(df_features: pd.DataFrame, model_dir_path: str = None,
                               project_path_host: str = None) -> dict:
    """
    Nạp ma trận đặc trưng trích xuất từ ETL, sử dụng mô hình LightGBM để dự đoán độ nghiêm trọng (Severity).
    Tính toán chỉ số ATDI cuối cùng theo công thức: ATDI = Severity * Size
    Đồng thời đếm tổng LOC và tính mật độ nợ kiến trúc: ATDI Density = (Tổng ATDI / LOC) * 1000

    Trả về: Một Dictionary gồm bảng chi tiết và Metadata Dashboard tổng quan hệ thống.
    """
    # Phòng vệ an toàn nếu hệ thống sạch lỗi (0 smells)
    if df_features.empty:
        logger.warning("Bảng đặc trưng đầu vào trống rỗng. Không thể tính toán ATDI.")
        total_loc = count_total_project_loc(project_path_host)
        return {
            "detailed_smells": df_features,
            "total_atdi": 0.0,
            "total_loc": total_loc,
            "atdi_density": 0.0
        }

    # Danh sách 7 đặc trưng cốt lõi bắt buộc phải khớp thứ tự huấn luyện của mô hình LightGBM
    feature_columns = ["Size", "PageRank", "MeanContTreeDepth", "StDContTreeDepth", "FanIn", "FanOut",
                       "InstabilityMetric"]

    # Kiểm tra và tách riêng ma trận X
    X = df_features[feature_columns].copy()

    # Khởi tạo mảng lưu điểm Severity dự đoán s(xi)
    severity_scores = []

    model_file_path = None
    if model_dir_path:
        model_file_path = os.path.join(model_dir_path, "atdi_lightgbm_model.txt")

    # LUỒNG 1: SỬ DỤNG MÔ HÌNH LIGHTGBM THẬT (Nếu có thư viện và file trọng số)
    if LIGHTGBM_AVAILABLE and model_file_path and os.path.exists(model_file_path):
        logger.info(f"AI Engine: Đang nạp trọng số mô hình LightGBM từ {model_file_path}")
        try:
            bst = lgb.Booster(model_file_path=model_file_path)
            # Dự đoán ra điểm liên tục (Regressor / LambdaMART output)
            preds = bst.predict(X)
            # Chuẩn hóa điểm về đoạn [0, 1] sử dụng hàm Sigmoid an toàn
            severity_scores = 1 / (1 + np.exp(-preds))
            logger.info("AI Engine: Dự đoán Severity bằng LightGBM hoàn tất.")
        except Exception as e:
            logger.error(f"Lỗi khi thực thi dự đoán với LightGBM: {str(e)}. Chuyển sang cơ chế toán học dự phòng.")
            severity_scores = []

    # LUỒNG 2: CƠ CHẾ GIẢ LẬP TOÁN HỌC (Fallback Algorithm Approximation)
    if len(severity_scores) == 0:
        logger.info("AI Engine: Kích hoạt thuật toán giải tích phi tuyến tính (Learning-to-Rank Approximation).")
        for _, row in X.iterrows():
            # Quy mô mùi (Size) và độ sâu cấu trúc cây hệ thống đóng góp lớn vào độ nghiêm trọng
            base_score = (row["Size"] * 0.15) + (row["MeanContTreeDepth"] * 0.10)
            # Mức độ kết dính không ổn định (Instability) tác động tiêu cực đến kiến trúc
            dependency_impact = row["InstabilityMetric"] * 0.25 + (row["PageRank"] * 1.5)

            # Phép kích hoạt hàm Phi tuyến tính bảo vệ ngưỡng [0.0, 1.0]
            raw_score = base_score + dependency_impact
            severity = 1.0 / (1.0 + np.exp(-raw_score + 1.5))  # Sigmoid shift
            severity_scores.append(round(severity, 4))

    # 3. ĐÓNG GÓI KẾT QUẢ VÀ TÍNH TOÁN CHỈ SỐ ATDI TỪNG MÙI
    df_result = df_features.copy()
    df_result["severity"] = severity_scores

    # Công thức cốt lõi: ATDI = Severity * Size
    df_result["atdi"] = df_result["severity"] * df_result["Size"]

    # Phân loại mức độ cảnh báo (Alert Level) để hiển thị trực quan trên giao diện Vue.js
    def classify_severity(atdi_val):
        if atdi_val < 2.0:
            return "Low (Nợ nhẹ - Theo dõi)"
        elif atdi_val < 5.0:
            return "Medium (Nợ vừa - Cần lên kế hoạch Refactor)"
        else:
            return "High (Nợ nghiêm trọng - Nguy cơ sụp đổ kiến trúc!)"

    df_result["alert_level"] = df_result["atdi"].apply(classify_severity)

    # 4. TÍNH CHỈ SỐ MẬT ĐỘ KIẾN TRÚC TOÀN CỤC (ATDI DENSITY)
    total_project_atdi = float(df_result["atdi"].sum())

    # Kích hoạt bộ đếm dòng code vật lý thực tế của dự án host
    total_loc = count_total_project_loc(project_path_host)

    # Áp dụng công thức khoa học chuẩn hóa: Density = (Total ATDI / LOC) * 1000
    atdi_density = (total_project_atdi / total_loc) * 1000

    logger.info(f"=== KẾT QUẢ PHÂN TÍCH LIÊN HOÀN CỦA DỰ ÁN ===")
    logger.info(f"-> Tổng chỉ số nợ tích lũy (Total ATDI): {total_project_atdi:.4f}")
    logger.info(f"-> Tổng số dòng code dự án (Total LOC)  : {total_loc} dòng")
    logger.info(f"-> Mật độ nợ kiến trúc (ATDI Density)    : {atdi_density:.4f} / 1K LOC")

    # Trả về cấu trúc dữ liệu dạng Object tổng hợp
    return {
        "detailed_smells": df_result,
        "total_atdi": round(total_project_atdi, 4),
        "total_loc": total_loc,
        "atdi_density": round(atdi_density, 4)
    }