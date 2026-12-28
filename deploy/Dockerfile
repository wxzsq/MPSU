# Build from the submitted source tree. The context must be the repository root.
FROM ubuntu:22.04
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential gcc-11 g++-11 cmake git python3 ca-certificates curl wget \
    autoconf automake libtool pkg-config libssl-dev libgmp-dev unzip bzip2 \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY . .
RUN BUILD_TESTING=OFF JOBS=2 bash build/scripts/build_native.sh
USER 65534:65534
CMD ["python3","-B","test/testcase/run_mpsu.py","--exe","build/native/main"]
