FROM ubuntu:22.04 AS builder

RUN apt-get update && \
apt-get install -y build-essential cmake git libtool iproute2 python3 sudo && \
rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN git clone https://github.com/lx-1234/MPSU.git

WORKDIR /app/MPSU

RUN git clone https://github.com/Visa-Research/volepsi.git

WORKDIR /app/MPSU/volepsi

RUN python3 build.py -DVOLE_PSI_ENABLE_BOOST=ON -DVOLE_PSI_ENABLE_GMW=ON -DVOLE_PSI_ENABLE_CPSI=OFF -DVOLE_PSI_ENABLE_OPPRF=OFF && \
python3 build.py --install=../libvolepsi && \ 
cp out/build/linux/volePSI/config.h ../libvolepsi/include/volePSI/

WORKDIR /app/MPSU
RUN mkdir build
WORKDIR /app/MPSU/build
RUN cmake .. && \
make

FROM ubuntu:22.04
WORKDIR /app  
COPY --from=builder /app/MPSU/build /app/MPSU/build  
WORKDIR /app/MPSU/build 