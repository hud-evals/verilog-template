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
        git \
        locales \
        make \
        sudo \
        verilator \
        yosys \
        z3 && \
    sed -i '/en_US.UTF-8/s/^# //g' /etc/locale.gen && \
    locale-gen && \
    rm -rf /var/lib/apt/lists/*

RUN git clone --depth 1 --branch yosys-0.47 https://github.com/YosysHQ/sby /tmp/sby && \
    make -C /tmp/sby install PREFIX=/usr/local && \
    sed -i 's/read_ilang/read_rtlil/g' /usr/local/share/yosys/python3/sby_core.py && \
    rm -rf /tmp/sby

RUN groupadd -g 1000 agent && \
    useradd -u 1000 -g agent -s /bin/bash -m -d /home/agent agent

WORKDIR /donotaccess
COPY pyproject.toml env.py tasks.py task_catalog.py grader.py scenario_helpers.py /donotaccess/
COPY tasks/ /donotaccess/tasks/

RUN pip install --no-cache-dir -e /donotaccess && \
    mkdir -p /workdir && \
    for task_dir in /donotaccess/tasks/*; do \
      task_id="$(basename "$task_dir")"; \
      mkdir -p "/donotaccess/$task_id/baseline"; \
      if [ -d "$task_dir/donotaccess" ]; then \
        cp -a "$task_dir/donotaccess/." "/donotaccess/$task_id/"; \
      fi; \
      for item in Makefile filelist.f prompt.md rtl dv synth scripts formal vendor; do \
        if [ -e "$task_dir/$item" ]; then \
          cp -a "$task_dir/$item" "/donotaccess/$task_id/baseline/"; \
        fi; \
      done; \
      rm -f "/donotaccess/$task_id/baseline/scripts/check_calibration.py"; \
      find "/donotaccess/$task_id/baseline" -type d -name "__pycache__" -prune -exec rm -rf {} +; \
    done && \
    chown -R agent:agent /workdir && \
    chown -R root:root /donotaccess && \
    chmod -R 755 /workdir && \
    chmod -R go-rwx /donotaccess && \
    echo "root ALL=(agent) NOPASSWD: ALL" >> /etc/sudoers

WORKDIR /donotaccess
CMD ["python3", "-m", "hud", "dev", "env:env", "--stdio"]
