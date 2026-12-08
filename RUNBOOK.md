
# Day 18 - AI Deployment and Reliability Runbook

## 1. Project Overview

This project is a Dockerized FastAPI-based RAG application.
It retrieves relevant information from company documents and provides answers through an API.

## 2. Service Details

- Application: AI RAG API
- Framework: FastAPI
- Container: day18-rag-container
- Docker Image: day18-rag-api
- Host URL: http://localhost:8080
- Health Endpoint: /health
- Question Endpoint: /ask

## 3. Health Monitoring

Check whether the application is running:

```powershell
docker ps
```

Check the health endpoint:

```powershell
Invoke-RestMethod http://localhost:8080/health
```

Expected response:

```json
{
  "status": "healthy"
}
```

## 4. Logs and Alerts

View application logs:

```powershell
docker logs day18-rag-container
```

Monitor these conditions:

- API error rate increases.
- API response time becomes high.
- Container stops unexpectedly.
- Health endpoint fails.
- Retrieval returns no relevant documents.

Recommended alert conditions:

- Health check failure.
- Repeated HTTP 500 errors.
- Repeated HTTP 401 errors.
- High response latency.

## 5. Common Problems and Recovery

### Container is stopped

Check:

```powershell
docker ps -a
```

Restart:

```powershell
docker start day18-rag-container
```

### API is not responding

Check logs:

```powershell
docker logs day18-rag-container
```

Restart the container if required:

```powershell
docker restart day18-rag-container
```

### Authentication failure

Verify that the client is sending the correct X-API-Key header. Never share API keys in logs or screenshots.

## 6. Rollback Procedure

If a new application version causes failures:

1. Stop the affected container.
2. Identify the previously working Docker image.
3. Start a container using that image.
4. Check the health endpoint.
5. Test the question endpoint.

Example:

```powershell
docker stop day18-rag-container
docker rm day18-rag-container
docker run -d --name day18-rag-container -p 8080:8000 -e API_KEY="$env:API_KEY" day18-rag-api:previous
```

Note: The previous image must exist locally or be available in a registry. Replace the example image tag with the actual previous version.

## 7. CI/CD Monitoring

GitHub Actions automatically performs:

- Python dependency installation.
- API unit tests.
- Evaluation tests.
- Docker image build.

Check the Actions tab in GitHub to verify workflow results.

If a workflow fails, inspect the failed step, fix the issue, run tests locally, and push the correction.

## 8. Security Guidelines

- Keep API keys in environment variables.
- Never commit .env files or secrets.
- Use authentication for protected API endpoints.
- Apply rate limits to prevent excessive requests.
- Use timeouts to prevent long-running requests.

## 9. Reliability and Graceful Degradation

The application uses BM25 keyword search when FAISS vector search is unavailable.

This allows document retrieval to continue in a degraded mode.

If the service fails, inspect logs, restore the previous working image, and verify the health endpoint.

## 10. Recovery Checklist

- [ ] Check container status.
- [ ] Inspect application logs.
- [ ] Verify health endpoint.
- [ ] Test API authentication.
- [ ] Test document retrieval.
- [ ] Check GitHub Actions workflow.
- [ ] Restore the previous working version if required.
