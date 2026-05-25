import subprocess
import os
import logging

logger = logging.getLogger(__name__)


def run_arcan_analysis(project_name: str, project_path_host: str, output_dir_host: str, filter_dir: str):
    """
    Tự động kích hoạt ARCAN Docker để phân tích mã nguồn.
    - project_name: Tên dự án (ví dụ: 'EventTicketBooking')
    - project_path_host: Đường dẫn tuyệt đối tới thư mục code Java trên máy host
    - output_dir_host: Đường dẫn tuyệt đối tới thư mục output trên máy host
    """
    # Đảm bảo đường dẫn tuyệt đối sạch sẽ
    abs_project_path = os.path.abspath(project_path_host)
    abs_output_dir = os.path.abspath(output_dir_host)
    abs_filter_dir = os.path.abspath(filter_dir)

    # Thư mục DB cục bộ bên trong thư mục output
    db_dir_inside_container = "/app/output/db"

    # Xây dựng câu lệnh y hệt như bạn đã test thành công trên PowerShell
    command = [
        "docker", "run", "--rm",
        "-v", f"{abs_project_path}:/app/project",
        "-v", f"{abs_output_dir}:/app/output",
        "-v", f"{abs_filter_dir}:/app/filter",
        "arcan-engine:latest",
        "analyse",
        "--projectName", project_name,
        "--inputDirs", "/app/project",
        "--language", "JAVA",
        "--ignoreVCS",
        "--all",
        "-f", f"/app/filter/{project_name}-filters.yaml",
        "-out", "/app/output",
        "output.writeDependencyGraph=true",
        "output.outputDirPath=/app/output"
    ]

    logger.info(f"Starting ARCAN analysis for project {project_name}...")

    try:
        # Chạy ngầm tiến trình và chặn (block) cho đến khi ARCAN chạy xong (khoảng 15-20s)
        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=True
        )
        logger.info("ARCAN engine finished successfully.")

        # Trả về đường dẫn thư mục chứa DB để module ETL tiếp quản
        return os.path.join(abs_output_dir, "arcanOutput", project_name)

    except subprocess.CalledProcessError as e:
        logger.error(f"ARCAN engine crashed. Error: {e.stderr}")
        raise RuntimeError(f"ARCAN analysis failed: {e.stderr}")