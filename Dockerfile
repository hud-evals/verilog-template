FROM python:3.12-slim

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV LANG=en_US.UTF-8
ENV LC_CTYPE=en_US.UTF-8
ENV HUD_ENV_NAME=verilog-template

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        bash \
        build-essential \
        ca-certificates \
        locales \
        make \
        sudo \
        verilator \
        yosys && \
    sed -i '/en_US.UTF-8/s/^# //g' /etc/locale.gen && \
    locale-gen && \
    rm -rf /var/lib/apt/lists/*

RUN groupadd -g 1000 agent && \
    useradd -u 1000 -g agent -s /bin/bash -m -d /home/agent agent

WORKDIR /donotaccess
COPY pyproject.toml env.py tasks.py task_catalog.py grader.py scenario_helpers.py /donotaccess/
COPY tasks/stream_arb_fifo_repair/ /donotaccess/tasks/stream_arb_fifo_repair/

RUN pip install --no-cache-dir -e /donotaccess && \
    mkdir -p /workdir/stream_arb_fifo_repair /donotaccess/stream_arb_fifo_repair/baseline && \
    cp -a /donotaccess/tasks/stream_arb_fifo_repair/donotaccess/. /donotaccess/stream_arb_fifo_repair/ && \
    cp -a \
      /donotaccess/tasks/stream_arb_fifo_repair/README.md \
      /donotaccess/tasks/stream_arb_fifo_repair/Makefile \
      /donotaccess/tasks/stream_arb_fifo_repair/filelist.f \
      /donotaccess/tasks/stream_arb_fifo_repair/prompt.md \
      /donotaccess/tasks/stream_arb_fifo_repair/rtl \
      /donotaccess/tasks/stream_arb_fifo_repair/dv \
      /donotaccess/tasks/stream_arb_fifo_repair/synth \
      /donotaccess/tasks/stream_arb_fifo_repair/scripts \
      /donotaccess/stream_arb_fifo_repair/baseline/ && \
    cp -a /donotaccess/stream_arb_fifo_repair/baseline/. /workdir/stream_arb_fifo_repair/ && \
    chown -R agent:agent /workdir && \
    chown -R root:root /donotaccess && \
    chmod -R 755 /workdir && \
    chmod -R go-rwx /donotaccess && \
    echo "root ALL=(agent) NOPASSWD: ALL" >> /etc/sudoers

WORKDIR /donotaccess
CMD ["python3", "-m", "hud", "dev", "env:env", "--stdio"]
