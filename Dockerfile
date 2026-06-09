FROM python:3.10-slim

WORKDIR /app

COPY shared-core/ /shared-core/
RUN pip install -e /shared-core

COPY ai-support-simulator/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ai-support-simulator/src/ ./src/

CMD ["uvicorn", "src.support_sim.main:app", "--host", "0.0.0.0", "--port", "8000"]
