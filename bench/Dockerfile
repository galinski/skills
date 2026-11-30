# Runs bench/run.py without installing anything on the host: Python and the
# Claude Code CLI live in the image, the repository is mounted at /repo.
#
#   docker build -t galinski-bench bench/
#   docker run --rm -it --env-file .env -v "$PWD":/repo galinski-bench --validate
#
# Everything after the image name is passed to bench/run.py.
FROM python:3.13-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends bash curl git ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --create-home bench
USER bench
ENV PATH="/home/bench/.local/bin:${PATH}" \
    DISABLE_AUTOUPDATER=1
# Native installer, the method the Claude Code docs recommend. It needs no
# Node.js. To pin a version, end the line with `bash -s <version>`.
RUN curl -fsSL https://claude.ai/install.sh | bash \
 && claude --version
WORKDIR /repo
ENTRYPOINT ["python3", "bench/run.py"]
