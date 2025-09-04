FROM python:3.12.7-slim-bookworm AS builder
RUN apt-get update && apt-get install -y build-essential --no-install-recommends && rm -rf /var/lib/apt/lists/*
ENV TZ=UTC \
    PIP_DEFAULT_TIMEOUT=90
COPY requirements.txt /home/root/app/
RUN pip wheel --no-cache-dir --wheel-dir /home/root/wheels --requirement /home/root/app/requirements.txt

FROM python:3.12.7-slim-bookworm
ARG USERNAME=appuser
ARG GROUPNAME=appgroup
ARG HOMEDIR=/home/${USERNAME}
ARG WORKDIR=${HOMEDIR}/app
ARG VENVDIR=${HOMEDIR}/venv
ARG WHEELDIR=${WORKDIR}/wheels
ARG PLAYWRIGHT_AGENT_PATH=${HOMEDIR}/agent
ENV PYTHONDONTWRITEBYTECODE=1           \
    PYTHONUNBUFFERED=1                  \
    TZ=UTC                              \
    PATH="${VENVDIR}/bin:${PATH}"       \
    PLAYWRIGHT_BROWSERS_PATH=${HOMEDIR}/browsers
WORKDIR ${WORKDIR}
COPY --from=builder /home/root/wheels ${WHEELDIR}
COPY requirements.txt .
RUN python -m venv ${VENVDIR}                                                                     && \
    pip install --no-cache-dir --no-index --find-links=${WHEELDIR} --requirement requirements.txt && \
    rm -rf ${WHEELDIR}                                                                            && \
    groupadd --gid 10001 ${GROUPNAME} && useradd --uid 10000 --gid ${GROUPNAME} ${USERNAME}       && \
    mkdir ${PLAYWRIGHT_BROWSERS_PATH} && mkdir ${PLAYWRIGHT_AGENT_PATH}                           && \
    cd ${PLAYWRIGHT_AGENT_PATH}                                                                   && \
    playwright install --with-deps && rm -rf /var/lib/apt/lists/*                                 && \
    rm -rf ${PLAYWRIGHT_AGENT_PATH}
COPY . .
RUN chmod 700 certs/import-certs.sh && ./certs/import-certs.sh                    && \
    rm -rf requirements.txt logging.yml certs && mv logging-cloud.yml logging.yml && \
    chown -R ${USERNAME}:${GROUPNAME} ${HOMEDIR} && chmod -R 700 ${HOMEDIR}
USER ${USERNAME}:${GROUPNAME}
ENTRYPOINT ["gunicorn", "--config", "gunicorn.conf.py", "app:app"]
