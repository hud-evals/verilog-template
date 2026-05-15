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
COPY tasks/ /donotaccess/tasks/

RUN pip install --no-cache-dir -e /donotaccess && \
    for task_dir in /donotaccess/tasks/*; do \
      task_id="$(basename "$task_dir")"; \
      mkdir -p "/workdir/$task_id" "/donotaccess/$task_id/baseline"; \
      if [ -d "$task_dir/donotaccess" ]; then \
        cp -a "$task_dir/donotaccess/." "/donotaccess/$task_id/"; \
      fi; \
      for item in README.md Makefile filelist.f prompt.md rtl dv synth scripts formal vendor; do \
        if [ -e "$task_dir/$item" ]; then \
          cp -a "$task_dir/$item" "/donotaccess/$task_id/baseline/"; \
        fi; \
      done; \
      cp -a "/donotaccess/$task_id/baseline/." "/workdir/$task_id/"; \
    done && \
    chown -R agent:agent /workdir && \
    chown -R root:root /donotaccess && \
    chmod -R 755 /workdir && \
    chmod -R go-rwx /donotaccess && \
    echo "root ALL=(agent) NOPASSWD: ALL" >> /etc/sudoers

WORKDIR /donotaccess
CMD ["python3", "-m", "hud", "dev", "env:env", "--stdio"]
