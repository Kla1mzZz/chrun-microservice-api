# 🔮 Churn Prediction Microservice

A production-ready FastAPI microservice for customer churn prediction using classic machine learning models. Features Redis caching for optimal performance and scalability.

## ✨ Features

- 🚀 **FastAPI** - High-performance async API framework
- 🤖 **ML Model Serving** - Classic scikit-learn model inference
- 💾 **Redis Caching** - Intelligent result caching to reduce computation overhead
- 🐳 **Dockerized** - Easy deployment with Docker Compose
- 📊 **Health Monitoring** - Comprehensive health checks for service, Redis, and model status
- 📈 **Prometheus Metrics** - Comprehensive metrics collection for monitoring
- 📉 **Grafana Dashboards** - Pre-configured dashboards for visualization
- 🔄 **Fallback Mechanism** - Graceful degradation when model files are unavailable
- 📝 **Structured Logging** - Production-ready logging with Loguru

## 🛠️ Tech Stack

- **Python** 3.12+
- **FastAPI** - Modern web framework
- **scikit-learn** - Machine learning model serving
- **Redis** - Caching layer
- **Gunicorn + Uvicorn** - Production ASGI server
- **Pydantic** - Data validation
- **Docker** - Containerization
- **Prometheus** - Metrics collection and monitoring
- **Grafana** - Metrics visualization and dashboards

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose installed
- (Optional) Python 3.12+ and `uv` package manager for local development

### Using Docker Compose (Recommended)

1. Clone the repository:
```bash
git clone https://github.com/Kla1mzZz/chrun-microservice-api
cd chrun-microservice-api
```

2. Start the services:
```bash
docker compose up --build
```

The following services will be available:
- **API:** `http://localhost:8000`
- **Prometheus:** `http://localhost:9090`
- **Grafana:** `http://localhost:3000` (admin/admin)

### Local Development

1. Install dependencies using `uv`:
```bash
uv sync
```

2. Set up environment variables (see `.env.example`):
```bash
cp .env.example .env
```

3. Start Redis (if not using Docker):
```bash
docker run -d -p 6379:6379 redis:7-alpine
```

4. Run the application:
```bash
uv run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

## 📡 API Endpoints

### Health Check

Check the status of the service, Redis connection, and ML model.

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "ok",
  "redis": "ok",
  "model_loaded": true
}
```

### Predict Churn

Predict customer churn probability with automatic Redis caching.

**Endpoint:** `POST /api/v1/predict`

**Request Body:**
```json
{
  "features": {
      "OnlineBackup": "No",
      "Contract": "Month-to-month",
      "InternetService": "Fiber optic",
      "TechSupport": "No",
      "TotalCharges": 1234.56,
      "MonthlyCharges": 70.5,
      "tenure": 12
  }
}
```

**Response:**
```json
{
  "request_id": "e318fd1f84bd2878609a48a4a5d8ce59",
  "churn_probability": 0.7683358100611017,
  "churn": true
}
```

### Batch Predict Churn

Predict churn probability for multiple customers in a single request. The endpoint intelligently checks Redis cache for each item and only processes uncached predictions, making it highly efficient for bulk operations.

**Endpoint:** `POST /api/v1/predict/batch`

**Request Body:**
```json
[
  {
    "features": {
      "OnlineBackup": "No",
      "Contract": "Month-to-month",
      "InternetService": "Fiber optic",
      "TechSupport": "No",
      "TotalCharges": 1234.56,
      "MonthlyCharges": 70.5,
      "tenure": 12
    }
  },
  {
    "features": {
      "OnlineBackup": "Yes",
      "Contract": "Two year",
      "InternetService": "DSL",
      "TechSupport": "Yes",
      "TotalCharges": 4567.89,
      "MonthlyCharges": 50.0,
      "tenure": 24
    }
  }
]
```

**Response:**
```json
[
  {
    "request_id": "e318fd1f84bd2878609a48a4a5d8ce59",
    "churn_probability": 0.7683358100611017,
    "churn": true
  },
  {
    "request_id": "a1b2c3d4e5f6789012345678901234ab",
    "churn_probability": 0.12345678901234567,
    "churn": false
  }
]
```

**Features:**
- ✅ **Intelligent Caching** - Automatically checks cache for each request and only predicts uncached items
- ✅ **Batch Processing** - Uses optimized batch prediction method for better performance
- ✅ **Order Preservation** - Results are returned in the same order as input requests
- ✅ **Efficient** - Reduces computation overhead by leveraging cached results

## ⚙️ Configuration

The service can be configured using environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `REDIS_URL` | Redis connection URL | `redis://localhost:6379/0` |
| `REDIS_TTL_SECONDS` | Cache TTL in seconds | `300` |
| `MODEL_PATH` | Path to the ML model file | `artifacts/model.joblib` |
| `MODEL_NAME` | Model identifier name | `classic-churn-model` |
| `THRESHOLD` | Churn prediction threshold | `0.5` |

## 📁 Project Structure

```
chrun-microservice-api/
├── src/
│   ├── api/           # API routes and endpoints
│   ├── core/          # Core configuration, logging, and metrics
│   ├── ml/            # ML model loading and inference
│   ├── schemas/       # Pydantic models for request/response
│   ├── storage/       # Redis client and caching logic
│   └── main.py        # FastAPI application entry point
├── artifacts/         # ML model files
├── prometheus/        # Prometheus configuration
│   └── prometheus.yml
├── grafana/           # Grafana configuration
│   ├── provisioning/  # Datasources and dashboards provisioning
│   └── dashboards/    # Grafana dashboard definitions
├── docker-compose.yml # Docker Compose configuration
├── Dockerfile         # Container image definition
├── pyproject.toml     # Python project configuration
└── README.md          # This file
```

## 🤖 Model

The service expects a scikit-learn estimator/pipeline saved as a joblib file (`.joblib` or `.pkl`) with a `predict_proba` method.

**Default Model Path:** `artifacts/model.joblib`

If the model file is not found, the service will use a fallback scorer to ensure the API remains operational, allowing for graceful degradation.

## 📊 Monitoring

The microservice includes comprehensive monitoring with Prometheus and Grafana.

### Prometheus Metrics

The service exposes metrics at `/metrics` endpoint. Available metrics include:

**HTTP Metrics:**
- `http_requests_total` - Total HTTP requests by method, endpoint, and status code
- `http_request_duration_seconds` - HTTP request duration histogram

**Business Metrics:**
- `churn_predictions_total` - Total churn predictions by churn status
- `churn_prediction_duration_seconds` - Prediction duration histogram
- `churn_probability` - Distribution of churn probabilities
- `cache_hits_total` - Cache hits by cache type
- `cache_misses_total` - Cache misses by cache type
- `batch_predictions_total` - Batch predictions by batch size

**System Metrics:**
- `model_loaded` - Whether the ML model is loaded (1) or not (0)
- `redis_connected` - Whether Redis is connected (1) or not (0)

### Accessing Monitoring Tools

**Prometheus:**
- URL: `http://localhost:9090`
- Query metrics using PromQL
- View targets at `http://localhost:9090/targets`

**Grafana:**
- URL: `http://localhost:3000`
- Default credentials: `admin` / `admin`
- Pre-configured dashboard: "Churn Microservice Dashboard"
- Prometheus datasource is automatically configured

### Grafana Dashboard

The included dashboard provides:
- HTTP request rate and duration (p50, p95)
- Churn prediction metrics and distribution
- Cache hit rate
- Prediction duration
- Model and Redis status indicators
- HTTP status code breakdown
- Batch prediction statistics

## 🔍 API Documentation

Once the service is running, interactive API documentation is available at:

- **Swagger UI:** `http://localhost:8000/docs`
- **ReDoc:** `http://localhost:8000/redoc`


