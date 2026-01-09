# AWS Decision Referee - API Documentation

## Overview

The AWS Decision Referee API provides endpoints for analyzing AWS service decisions based on user requirements. The API follows REST principles and returns JSON responses.

**Base URL:** `http://localhost:5000/api` (development) or `https://your-domain.com/api` (production)

## Authentication

Currently, the API does not require authentication. All endpoints are publicly accessible.

## Rate Limiting

- API endpoints: 10 requests per second per IP
- Static assets: 30 requests per second per IP

## Response Format

All API responses follow this structure:

```json
{
  "data": {},
  "error": null,
  "timestamp": "2024-01-08T12:00:00Z"
}
```

Error responses:

```json
{
  "error": "Error type",
  "message": "Human-readable error message",
  "details": {
    "field": "Additional error context"
  }
}
```

## Endpoints

### Health Check

Check the health and status of the API service.

**Endpoint:** `GET /api/health`

**Response:**

```json
{
  "status": "healthy",
  "service": "aws-decision-referee",
  "version": "1.0.0",
  "components": {
    "input_validator": "healthy",
    "decision_engine": "healthy",
    "performance_optimizer": "healthy",
    "service_catalog_cache": "healthy"
  },
  "performance": {
    "cache_hit_rate": 0.85,
    "cached_responses": 150,
    "requests_last_hour": 1250,
    "avg_response_time": 0.045,
    "service_catalog_entries": 31
  }
}
```

**Status Codes:**
- `200 OK`: Service is healthy
- `503 Service Unavailable`: Service is unhealthy

---

### Performance Metrics

Get detailed performance metrics for monitoring and optimization.

**Endpoint:** `GET /api/metrics`

**Response:**

```json
{
  "performance_metrics": {
    "cache_size": 150,
    "cache_hit_rate": 0.85,
    "total_requests_last_hour": 1250,
    "average_response_time": 0.045,
    "cache_entries": 150,
    "uptime_seconds": 86400,
    "total_requests": 5000,
    "error_count": 10,
    "error_rate": 0.002,
    "memory_usage_mb": 125.5,
    "cache_efficiency": 0.82
  },
  "cache_statistics": {
    "service_count": 31,
    "domain_count": 10,
    "initialized": true
  },
  "timestamp": 1704715200.0
}
```

**Status Codes:**
- `200 OK`: Metrics retrieved successfully

---

### Decision Domains

Get available decision domains for AWS service analysis.

**Endpoint:** `GET /api/domains`

**Response:**

```json
{
  "domains": [
    {
      "value": "compute",
      "name": "COMPUTE",
      "display_name": "Compute"
    },
    {
      "value": "storage",
      "name": "STORAGE", 
      "display_name": "Storage"
    },
    {
      "value": "database",
      "name": "DATABASE",
      "display_name": "Database"
    },
    {
      "value": "networking",
      "name": "NETWORKING",
      "display_name": "Networking"
    },
    {
      "value": "security_iam",
      "name": "SECURITY_IAM",
      "display_name": "Security Iam"
    },
    {
      "value": "application_architecture",
      "name": "APPLICATION_ARCHITECTURE",
      "display_name": "Application Architecture"
    },
    {
      "value": "cost_optimization",
      "name": "COST_OPTIMIZATION",
      "display_name": "Cost Optimization"
    },
    {
      "value": "scalability_strategy",
      "name": "SCALABILITY_STRATEGY",
      "display_name": "Scalability Strategy"
    },
    {
      "value": "reliability_dr",
      "name": "RELIABILITY_DR",
      "display_name": "Reliability Dr"
    },
    {
      "value": "migration_strategy",
      "name": "MIGRATION_STRATEGY",
      "display_name": "Migration Strategy"
    }
  ],
  "count": 10
}
```

**Status Codes:**
- `200 OK`: Domains retrieved successfully

---

### Analyze Decision

Analyze AWS service options based on user requirements and constraints.

**Endpoint:** `POST /api/analyze`

**Request Headers:**
- `Content-Type: application/json`

**Request Body:**

```json
{
  "decision_domain": "compute",
  "project_type": "startup_mvp",
  "budget_constraint": "low",
  "traffic_pattern": "medium",
  "team_skill_level": "intermediate",
  "latency_sensitivity": "medium",
  "operational_preference": "fully_managed",
  "growth_expectation": "rapid_growth"
}
```

**Request Parameters:**

| Parameter | Type | Required | Description | Valid Values |
|-----------|------|----------|-------------|--------------|
| `decision_domain` | string | Yes | AWS service domain | `compute`, `storage`, `database`, `networking`, `security_iam`, `application_architecture`, `cost_optimization`, `scalability_strategy`, `reliability_dr`, `migration_strategy` |
| `project_type` | string | Yes | Type of project | `student_project`, `startup_mvp`, `saas_application`, `enterprise_system`, `ai_ml_workload`, `internal_tool` |
| `budget_constraint` | string | Yes | Budget limitations | `free_tier_only`, `low`, `medium`, `high`, `no_constraint` |
| `traffic_pattern` | string | Yes | Expected traffic pattern | `low`, `medium`, `spiky`, `high`, `global` |
| `team_skill_level` | string | Yes | Team's AWS expertise | `beginner`, `intermediate`, `advanced` |
| `latency_sensitivity` | string | Yes | Latency requirements | `low`, `medium`, `high` |
| `operational_preference` | string | Yes | Management preference | `fully_managed`, `some_operations_ok`, `full_control_required` |
| `growth_expectation` | string | Yes | Expected growth pattern | `stable`, `unpredictable`, `rapid_growth` |

**Response:**

```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "options": [
    {
      "service": {
        "name": "Lambda",
        "category": "Compute",
        "description_beginner": "Run code without managing servers. You upload your code and AWS runs it automatically.",
        "description_advanced": "Event-driven, serverless computing platform that runs code in response to events and automatically manages the underlying compute resources.",
        "advantages": [
          "No server management required",
          "Automatic scaling",
          "Pay only for compute time consumed",
          "Built-in fault tolerance",
          "Integrates with many AWS services"
        ],
        "limitations": [
          "15-minute maximum execution time",
          "Limited runtime environments",
          "Cold start latency for infrequent functions"
        ],
        "cost_model": {
          "pricing_model": "pay_per_use",
          "cost_factors": ["requests", "duration", "memory"],
          "hidden_costs": ["VPC configuration", "provisioned concurrency"],
          "free_tier_eligible": true
        },
        "complexity_rating": 2,
        "documentation_urls": [
          "https://docs.aws.amazon.com/lambda/",
          "https://aws.amazon.com/lambda/pricing/"
        ],
        "current_status": "active"
      },
      "suitability_score": 0.85,
      "cost_breakdown": {
        "base_costs": ["Request charges", "Duration charges"],
        "variable_costs": ["Memory allocation", "Provisioned concurrency"],
        "hidden_costs": ["VPC configuration costs", "CloudWatch Logs storage", "X-Ray tracing"],
        "cost_optimization_tips": [
          "Optimize memory allocation to balance cost and performance",
          "Use ARM-based architecture for better price-performance",
          "Start with minimal resources and scale as needed",
          "Consider AWS Activate credits for startups"
        ]
      },
      "common_mistakes": [
        "Setting memory too high or too low",
        "Not handling cold starts properly",
        "Creating functions that run too long",
        "Not using environment variables for configuration",
        "Not understanding security group rules",
        "Forgetting to stop instances when not in use"
      ],
      "when_not_to_use": [
        "Lambda cold starts can impact latency-sensitive applications"
      ],
      "beginner_explanation": "Run code without managing servers. You upload your code and AWS runs it automatically. This service can help you build and launch your MVP quickly. This service is beginner-friendly and easy to get started with.",
      "advanced_explanation": "Event-driven, serverless computing platform that runs code in response to events and automatically manages the underlying compute resources. Consider provisioned concurrency to minimize cold start latency."
    }
  ],
  "comparison_matrix": {
    "dimensions": [
      {
        "name": "Cost Model",
        "values": ["Pay-per-use", "Instance-based"]
      },
      {
        "name": "Scalability", 
        "values": ["Automatic", "Manual/Auto Scaling"]
      },
      {
        "name": "Operational Complexity",
        "values": ["Very Low", "Medium"]
      },
      {
        "name": "Performance Characteristics",
        "values": ["Event-driven", "Persistent"]
      },
      {
        "name": "Reliability Model",
        "values": ["Built-in", "User-managed"]
      },
      {
        "name": "Skill Requirement",
        "values": ["Low", "Medium"]
      }
    ],
    "service_names": ["Lambda", "EC2"]
  },
  "steering_summary": {
    "conditional_guidance": [
      "If your priority is minimal operational overhead, Lambda is usually preferred",
      "If your priority is cost optimization for variable workloads, Lambda is usually preferred",
      "If your priority is getting started quickly with minimal complexity, Lambda is usually preferred",
      "If your priority is rapid development and deployment, consider services with minimal setup requirements",
      "If your priority is avoiding operational complexity, consider fully managed services over self-managed alternatives",
      "If your priority is handling unpredictable scaling, consider services with automatic scaling capabilities"
    ],
    "decision_principles": [
      "Consider your team's expertise level when evaluating service complexity",
      "Evaluate total cost of ownership, including hidden costs and operational overhead",
      "Think about operational requirements and management preferences",
      "Consider current and future scalability needs based on growth patterns",
      "Consider the learning curve and time-to-value for your team"
    ],
    "trade_off_highlights": [
      "Trade-off between control/flexibility (EC2) and operational simplicity (Lambda)",
      "Trade-off between simplicity (Lambda) and advanced features (EC2)"
    ]
  },
  "documentation_sources": [
    "https://docs.aws.amazon.com/lambda/",
    "https://aws.amazon.com/lambda/pricing/",
    "https://docs.aws.amazon.com/ec2/",
    "https://aws.amazon.com/ec2/pricing/"
  ],
  "metadata": {
    "option_count": 2,
    "timestamp": null
  }
}
```

**Status Codes:**
- `200 OK`: Analysis completed successfully
- `400 Bad Request`: Invalid input parameters
- `500 Internal Server Error`: Analysis processing failed

**Error Examples:**

```json
{
  "error": "Validation error",
  "message": "Invalid decision_domain value",
  "details": {
    "field": "decision_domain",
    "received": "invalid_domain",
    "expected": ["compute", "storage", "database", "..."]
  }
}
```

---

### Input Validation

Validate user inputs without processing the full analysis.

**Endpoint:** `POST /api/validate`

**Request Headers:**
- `Content-Type: application/json`

**Request Body:**
Same as `/api/analyze` endpoint

**Response:**

```json
{
  "is_valid": true,
  "errors": [],
  "warnings": []
}
```

Or for invalid input:

```json
{
  "is_valid": false,
  "errors": [
    {
      "field": "decision_domain",
      "message": "Invalid value 'invalid_domain'",
      "expected_values": ["compute", "storage", "database"]
    }
  ],
  "warnings": [
    {
      "field": "budget_constraint",
      "message": "Free tier may have limitations for high traffic patterns"
    }
  ]
}
```

**Status Codes:**
- `200 OK`: Validation completed (check `is_valid` field)

---

### Field Values

Get valid values for a specific input field.

**Endpoint:** `GET /api/fields/{field_name}/values`

**Path Parameters:**
- `field_name`: Name of the input field

**Example:** `GET /api/fields/project_type/values`

**Response:**

```json
{
  "field": "project_type",
  "valid_values": [
    "student_project",
    "startup_mvp", 
    "saas_application",
    "enterprise_system",
    "ai_ml_workload",
    "internal_tool"
  ]
}
```

**Status Codes:**
- `200 OK`: Field values retrieved successfully
- `404 Not Found`: Field name not recognized

## Error Handling

### HTTP Status Codes

- `200 OK`: Request successful
- `400 Bad Request`: Invalid request format or parameters
- `404 Not Found`: Resource not found
- `405 Method Not Allowed`: HTTP method not supported
- `500 Internal Server Error`: Server processing error
- `503 Service Unavailable`: Service temporarily unavailable

### Error Response Format

```json
{
  "error": "Error Type",
  "message": "Human-readable error description",
  "details": {
    "additional": "context",
    "field_name": "specific error details"
  }
}
```

### Common Error Types

- `Validation error`: Input validation failed
- `Bad request`: Malformed request
- `Not found`: Resource not found
- `Method not allowed`: HTTP method not supported
- `Internal server error`: Unexpected server error

## Rate Limiting

When rate limits are exceeded, the API returns:

**Status Code:** `429 Too Many Requests`

**Response:**
```json
{
  "error": "Rate limit exceeded",
  "message": "Too many requests. Please try again later.",
  "details": {
    "limit": "10 requests per second",
    "retry_after": 60
  }
}
```

## CORS Support

The API supports Cross-Origin Resource Sharing (CORS) with the following configuration:

- **Allowed Origins:** `*` (all origins)
- **Allowed Methods:** `GET`, `POST`, `OPTIONS`
- **Allowed Headers:** `Content-Type`, `Authorization`
- **Max Age:** 86400 seconds (24 hours)

## Performance Considerations

### Response Times

Expected response times under normal load:

- `/api/health`: < 10ms
- `/api/domains`: < 50ms
- `/api/analyze`: < 100ms (cached) / < 500ms (uncached)
- `/api/validate`: < 50ms

### Caching

The API implements intelligent caching:

- **Cache Duration:** 1 hour (configurable)
- **Cache Key:** Based on input parameters
- **Cache Hit Rate:** Typically 80-90%

Responses include cache status in development mode.

### Pagination

Currently, the API does not implement pagination as response sizes are manageable. Future versions may include pagination for large datasets.

## SDK and Client Libraries

### JavaScript/TypeScript

```javascript
class AWSDecisionRefereeClient {
  constructor(baseUrl = 'http://localhost:5000/api') {
    this.baseUrl = baseUrl;
  }

  async analyze(inputs) {
    const response = await fetch(`${this.baseUrl}/analyze`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(inputs),
    });
    
    if (!response.ok) {
      throw new Error(`API Error: ${response.status}`);
    }
    
    return response.json();
  }

  async getHealth() {
    const response = await fetch(`${this.baseUrl}/health`);
    return response.json();
  }

  async getDomains() {
    const response = await fetch(`${this.baseUrl}/domains`);
    return response.json();
  }
}

// Usage
const client = new AWSDecisionRefereeClient();
const result = await client.analyze({
  decision_domain: 'compute',
  project_type: 'startup_mvp',
  // ... other parameters
});
```

### Python

```python
import requests
from typing import Dict, Any

class AWSDecisionRefereeClient:
    def __init__(self, base_url: str = "http://localhost:5000/api"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def analyze(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        response = self.session.post(
            f"{self.base_url}/analyze",
            json=inputs,
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        return response.json()
    
    def get_health(self) -> Dict[str, Any]:
        response = self.session.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()
    
    def get_domains(self) -> Dict[str, Any]:
        response = self.session.get(f"{self.base_url}/domains")
        response.raise_for_status()
        return response.json()

# Usage
client = AWSDecisionRefereeClient()
result = client.analyze({
    "decision_domain": "compute",
    "project_type": "startup_mvp",
    # ... other parameters
})
```

## Testing

### Health Check Test

```bash
curl -X GET http://localhost:5000/api/health
```

### Analysis Test

```bash
curl -X POST http://localhost:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "decision_domain": "compute",
    "project_type": "startup_mvp",
    "budget_constraint": "low",
    "traffic_pattern": "medium",
    "team_skill_level": "intermediate",
    "latency_sensitivity": "medium",
    "operational_preference": "fully_managed",
    "growth_expectation": "rapid_growth"
  }'
```

### Load Testing

```bash
# Using Apache Bench
ab -n 100 -c 10 -H "Content-Type: application/json" \
   -p test_payload.json \
   http://localhost:5000/api/analyze

# Using curl for simple load test
for i in {1..10}; do
  curl -X POST http://localhost:5000/api/analyze \
    -H "Content-Type: application/json" \
    -d @test_payload.json &
done
wait
```

## Changelog

### Version 1.0.0
- Initial API release
- Core analysis endpoints
- Health monitoring
- Performance metrics

### Version 1.1.0
- Enhanced caching
- Improved error handling
- Performance optimizations

### Version 1.2.0
- Field validation endpoint
- Enhanced documentation
- Rate limiting improvements