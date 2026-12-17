FROM eclipse-temurin:21-jre-jammy
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-pip && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN python3 -m pip install --no-cache-dir -r requirements.txt && useradd -m -u 10001 analyst
COPY --chown=analyst:analyst education_bi education_bi
COPY --chown=analyst:analyst sql sql
COPY --chown=analyst:analyst dashboard dashboard
RUN mkdir output && chown analyst:analyst output
USER analyst
ENV SPARK_LOCAL_IP=127.0.0.1
CMD ["python3","-m","education_bi","--output","output"]
