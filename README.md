# AI Powered API Gateway

The AI Powered API Gateway analyzes incoming API requests in real time, assigns a dynamic risk score using machine learning, and blocks potentially malicious traffic.  
It combines Node.js and FastAPI microservices to deliver a scalable, intelligent, and secure backend gateway.  
The system continuously learns from traffic logs, retrains its model automatically, and applies JWT-based authentication and Redis rate limiting for performance and security.

---

## Installation and Setup

### 1. Clone the repository
git clone https://github.com/iremnurgocer/ai-api-gateway.git  
cd ai-api-gateway

### 2. Create environment files

**gateway/.env**
JWT_SECRET=my_super_secret_key_123

**ai-service/.env**
MODEL_PATH=model.pkl  
LOG_FILE=logs.json  
AI_SERVICE_PORT=8000

### 3. Build and start the services
docker-compose up --build

Once started:  
- Gateway: http://localhost:3000  
- AI Service (FastAPI): http://localhost:8000/docs  
- Redis, Prometheus, and Grafana are automatically started for caching and monitoring.

---

## How It Works

1. Clients send API requests through the Node.js Gateway.  
2. The Gateway authenticates each request using JWT and applies rate limiting via Redis.  
3. Metadata such as IP, path, user agent, and request count is sent to the AI Service.  
4. The AI Service evaluates the request using an Isolation Forest model and returns a risk score.  
5. The Gateway decides to allow or block the request based on the score.  
6. All requests are logged in logs.json for future model retraining.

To manually retrain the AI model:
cd ai-service  
python train_model.py

---

## Contact

LinkedIn: https://linkedin.com/in/iremnurgocer  
GitHub: https://github.com/iremnurgocer  
Email: iremnurgocer99@gmail.com
