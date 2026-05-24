# Sử dụng trực tiếp môi trường chạy Java ổn định
FROM eclipse-temurin:17-jre-focal
WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends libgomp1 && \
    rm -rf /var/lib/apt/lists/*

# Sao chép file JAR chính và TOÀN BỘ thư mục libs phụ thuộc từ máy host vào container
COPY arcan.jar /app/arcan.jar
COPY libs/ /app/libs/

# Cấu hình Classpath nạp cả file arcan.jar VÀ toàn bộ các file jar trong thư mục libs/
ENTRYPOINT ["java", \
            "--add-opens=java.base/java.util=ALL-UNNAMED", \
            "--add-opens=java.base/java.util.concurrent.atomic=ALL-UNNAMED", \
            "--add-opens=java.base/java.lang=ALL-UNNAMED", \
            "-cp", "/app/arcan.jar:/app/libs/*", \
            "com.arcan.Main"]

# Lệnh mặc định hiển thị hướng dẫn
CMD ["--help"]