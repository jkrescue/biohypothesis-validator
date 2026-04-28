FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV NVIDIA_API_KEY=""
ENV PUBMED_API_KEY=""
ENV NVIDIA_NIM_BASE_URL=https://integrate.api.nvidia.com/v1
ENV BIONEMO_NIM_BASE_URL=https://health.api.nvidia.com/v1
ENV LLM_MODEL=meta/llama-3.1-70b-instruct

EXPOSE 8000

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
