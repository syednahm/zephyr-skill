FROM ubuntu:26.04
RUN apt-get update && apt-get install -y --no-install-recommends gcc g++ libc6-dev make cmake ninja-build device-tree-compiler gperf ccache git file gdb valgrind iproute2 python3 python3-venv qemu-system-arm mosquitto mosquitto-clients protobuf-compiler \
 && rm -rf /var/lib/apt/lists/* && git config --system --add safe.directory '*'
COPY requirements*.txt /tmp/r/
RUN python3 -m venv /opt/venv && /opt/venv/bin/pip install -q --no-cache-dir west protobuf grpcio-tools \
    -r /tmp/r/requirements-base.txt -r /tmp/r/requirements-build-test.txt -r /tmp/r/requirements-run-test.txt
ENV PATH=/opt/venv/bin:/usr/sbin:/usr/bin:/sbin:/bin ZEPHYR_TOOLCHAIN_VARIANT=host CCACHE_DIR=/cache/ccache HOME=/cache/home PYTHONDONTWRITEBYTECODE=1
