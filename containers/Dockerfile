FROM mambaorg/micromamba:1.5.8
USER root
RUN micromamba install -y -n base -c conda-forge -c bioconda --override-channels --strict-channel-priority \
    python=3.10 pip perl stringtie transdecoder=5.5.0 samtools procps-ng && micromamba clean --all --yes
ENV PATH=/opt/conda/bin:$PATH LANG=C.UTF-8 LC_ALL=C.UTF-8
ARG GAPMS_REVISION=3f4e8f0
RUN python3 -m pip install --no-cache-dir https://github.com/qussai96/GAP-MS/archive/${GAPMS_REVISION}.tar.gz
WORKDIR /data
