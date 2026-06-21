FROM registry.cn-hangzhou.aliyuncs.com/lkf-images/python:3.13-slim

# 正确安装 uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

# 国内加速
ENV UV_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/

WORKDIR /app

# 👇 关键修复：同时复制 lock 文件！
COPY pyproject.toml  ./

# 👇 关键修复：去掉 --frozen 或确保 lock 文件存在
RUN uv sync --no-dev

COPY . .

EXPOSE 666

CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "666"]