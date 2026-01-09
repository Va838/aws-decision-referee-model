# AWS Decision Referee - System Documentation

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Components](#components)
4. [Data Flow](#data-flow)
5. [Performance](#performance)
6. [Security](#security)
7. [Monitoring](#monitoring)
8. [Development](#development)
9. [Testing](#testing)
10. [Troubleshooting](#troubleshooting)

## System Overview

The AWS Decision Referee is a web-based decision support tool that helps users choose between AWS services and architectures through educational trade-off analysis. The system provides structured decision-making guidance without declaring winners, enabling users to learn how to make informed AWS architecture decisions.

### Key Features

- **Educational Focus**: Teaches decision-making principles rather than providing single answers
- **Comprehensive Analysis**: Covers cost, complexity, scalability, and operational considerations
- **Official Documentation**: All information sourced exclusively from AWS documentation
- **Performance Optimized**: Sub-second response times with intelligent caching
- **Production Ready**: Includes monitoring, logging, and deployment configurations

### System Requirements

**Minimum Requirements:**
- CPU: 1 vCPU
- Memory: 512 MB RAM
- Storage: 1 GB
- Network: HTTP/HTTPS access

**Recommended Production:**
- CPU: 2 vCPUs
- Memory: 2 GB RAM
- Storage: 10 GB
- Network: Load balancer with SSL termination

## Architecture

### High-Level Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Load Balancer │    │   Backend API   │
│   (HTML/CSS/JS) │◄──►│   (Nginx)       │◄──►│   (Python/Flask)│
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                                        │
                                               ┌─────────────────┐
                                               │   Decision      │
                                               │   Engine        │
                                               └─────────────────┘
                                                        │
                              ┌─────────────────────────┼─────────────────────────┐
                              │                         │                         │
                    ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
                    │   AWS Service   │    │   Performance   │    │   Documentation │
                    │   Dataset       │    │   Optimizer     │    │   Mapper        │
                    └─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Component Architecture

```
Backend Components:
├── app.py                 # Flask application entry point
├── decision_engine.py     # Core decision logic
├── input_validator.py     # Input validation and sanitization
├── performance_optimizer.py # Caching and performance monitoring
├── documentation_mapper.py # AWS documentation integration
├── comparison_matrix.py   # Service comparison generation
├── aws_service_dataset.py # AWS service metadata
└── models.py             # Data models and types

Frontend Components:
├── index.html            # Main application interface
├── script.js             # Application logic and API integration
├── styles.css            # Styling and responsive design
└── test-runner.html      # Frontend testing interface
```

## Components

### Backend Components

#### Flask Application (app.py)

**Purpose**: Main application entry point and API endpoint definitions

**Key Features**:
- RESTful API endpoints
- Error handling and validation
- CORS configuration
- Performance monitoring integration
- Health check endpoints

**Dependencies**:
- Flask web framework
- Flask-CORS for cross-origin requests
- Decision engine and supporting components

#### Decision Engine (decision_engine.py)

**Purpose**: Core business logic for AWS service analysis and recommendations

**Key Features**:
- Rule-based decision logic (deterministic, no randomness)
- Service filtering based on user constraints
- Option analysis generation with cost breakdowns
- Steering summary creation with conditional guidance
- Integration with AWS service dataset

**Key Classes**:
- `DecisionEngine`: Main processing class
- `SteeringSummaryGenerator`: Creates educational guidance
- `RuleEngine`: Implements scoring and anti-pattern detection

#### Input Validator (input_validator.py)

**Purpose**: Validates and sanitizes user inputs

**Key Features**:
- Dropdown constraint validation
- Structured error responses
- Field value enumeration
- Input compatibility checking

#### Performance Optimizer (performance_optimizer.py)

**Purpose**: Caching, response optimization, and performance monitoring

**Key Features**:
- Response caching with TTL management
- Performance metrics collection
- Memory usage monitoring
- Cache efficiency optimization
- Concurrent request handling

**Key Classes**:
- `PerformanceOptimizer`: Main optimization class
- `ServiceCatalogOptimizer`: AWS service metadata caching

#### Documentation Mapper (documentation_mapper.py)

**Purpose**: Maps AWS services to official documentation sources

**Key Features**:
- Service metadata management
- Documentation URL mapping
- Pricing information integration
- Service currency validation
- Missing information handling

#### AWS Service Dataset (aws_service_dataset.py)

**Purpose**: Comprehensive AWS service metadata and categorization

**Key Features**:
- 31+ AWS services with complete metadata
- Domain-based service categorization
- Free tier eligibility tracking
- Service status management (active/deprecated)
- Performance-optimized data access

### Frontend Components

#### Main Interface (index.html)

**Purpose**: User interface for input collection and result display

**Key Features**:
- Dropdown-only input (no text fields)
- Responsive design for multiple screen sizes
- Progressive disclosure for detailed information
- Accessibility compliance (WCAG 2.1)

#### Application Logic (script.js)

**Purpose**: Frontend application logic and API integration

**Key Features**:
- Input validation and form management
- API communication with error handling
- Dynamic result rendering
- Comparison table generation
- Loading states and user feedback

#### Styling (styles.css)

**Purpose**: Professional styling and responsive design

**Key Features**:
- Clean, premium visual design
- Mobile-responsive layout
- Consistent color scheme and typography
- Interactive element styling
- Print-friendly styles

## Data Flow

### Request Processing Flow

```
1. User Input Collection
   ├── Frontend validates dropdown selections
   ├── JavaScript prepares API request
   └── Request sent to backend API

2. Backend Processing
   ├── Input validation (InputValidator)
   ├── Cache check (PerformanceOptimizer)
   ├── Decision analysis (DecisionEngine)
   │   ├── Service candidate identification
   │   ├── Constraint-based filtering
   │   ├── Option analysis generation
   │   └── Comparison matrix creation
   ├── Response optimization
   └── Cache storage

3. Response Delivery
   ├── JSON response formatting
   ├── Frontend result rendering
   ├── Option card display
   └── Comparison table generation
```

### Data Models

#### Core Data Structures

```python
@dataclass
class UserInput:
    decision_domain: DecisionDomain
    project_type: ProjectType
    budget_constraint: BudgetLevel
    traffic_pattern: TrafficPattern
    team_skill_level: SkillLevel
    latency_sensitivity: LatencyLevel
    operational_preference: OperationalPreference
    growth_expectation: GrowthPattern

@dataclass
class AWSService:
    name: str
    category: str
    description_beginner: str
    description_advanced: str
    advantages: List[str]
    limitations: List[str]
    cost_model: CostModel
    complexity_rating: int
    documentation_urls: List[str]
    current_status: str

@dataclass
class DecisionResponse:
    options: List[OptionAnalysis]
    comparison_matrix: ComparisonMatrix
    steering_summary: SteeringSummary
    documentation_sources: List[str]
    request_id: str
```

## Performance

### Performance Characteristics

**Response Times** (under normal load):
- Health check: < 10ms
- Domain listing: < 50ms
- Decision analysis: < 100ms (cached) / < 500ms (uncached)
- Input validation: < 50ms

**Throughput**:
- Sustained: 2+ requests/second
- Burst: 10+ requests/second
- Concurrent: 15+ simultaneous requests

**Resource Usage**:
- Memory: < 500MB peak usage
- CPU: < 50% utilization under normal load
- Cache: < 100MB memory usage

### Caching Strategy

**Response Caching**:
- Cache key: SHA256 hash of normalized inputs
- TTL: 1 hour (configurable)
- Size limit: 1000 entries (configurable)
- Hit rate: 80-90% typical

**Service Catalog Caching**:
- Pre-loaded AWS service metadata
- Domain-based service mappings
- Initialization time: < 1 second
- Memory efficient storage

### Performance Monitoring

**Metrics Collected**:
- Response times (average, P95, maximum)
- Cache hit/miss rates
- Error rates and counts
- Memory usage patterns
- Concurrent request handling

**Monitoring Endpoints**:
- `/api/health`: Component health status
- `/api/metrics`: Detailed performance metrics

## Security

### Security Measures

**Input Security**:
- Dropdown-only inputs (no free text)
- Input validation and sanitization
- SQL injection prevention (no database)
- XSS prevention through output encoding

**HTTP Security**:
- Security headers (X-Frame-Options, X-Content-Type-Options, etc.)
- CORS configuration
- Rate limiting (10 req/s for API, 30 req/s for static)
- HTTPS support (production)

**Application Security**:
- No authentication required (public tool)
- No sensitive data storage
- Stateless design
- Error message sanitization

### Security Headers

```
X-Frame-Options: DENY
X-Content-Type-Options: nosniff
X-XSS-Protection: 1; mode=block
Referrer-Policy: strict-origin-when-cross-origin
```

## Monitoring

### Health Monitoring

**Health Check Response**:
```json
{
  "status": "healthy",
  "components": {
    "input_validator": "healthy",
    "decision_engine": "healthy",
    "performance_optimizer": "healthy"
  },
  "performance": {
    "cache_hit_rate": 0.85,
    "avg_response_time": 0.045
  }
}
```

**Component Status**:
- `healthy`: Component functioning normally
- `degraded`: Component experiencing issues
- `unhealthy`: Component not functioning

### Performance Monitoring

**Key Metrics**:
- Response time distribution
- Error rate trends
- Cache efficiency
- Memory usage patterns
- Request volume

**Alerting Thresholds**:
- Response time > 1 second
- Error rate > 5%
- Cache hit rate < 70%
- Memory usage > 80%

### Logging

**Log Levels**:
- `INFO`: Normal operations, request processing
- `WARNING`: Performance degradation, cache misses
- `ERROR`: Processing failures, validation errors
- `DEBUG`: Detailed debugging information (development only)

**Log Format**:
```
2024-01-08 12:00:00,123 - decision_engine - INFO - Processing request abc123: compute domain, 2 options generated
```

## Development

### Development Environment Setup

**Prerequisites**:
- Python 3.11+
- Node.js 16+ (for frontend tooling)
- Git
- Docker (optional)

**Backend Setup**:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

**Frontend Development**:
```bash
cd frontend
# Serve static files
python -m http.server 8080
```

### Code Structure

**Backend Organization**:
```
backend/
├── app.py                    # Flask application
├── decision_engine.py        # Core business logic
├── input_validator.py        # Input validation
├── performance_optimizer.py  # Performance optimization
├── documentation_mapper.py   # AWS documentation integration
├── comparison_matrix.py      # Comparison generation
├── aws_service_dataset.py    # Service metadata
├── models.py                 # Data models
├── requirements.txt          # Python dependencies
└── tests/                    # Test files
    ├── test_*.py            # Unit tests
    └── test_integration.py   # Integration tests
```

**Frontend Organization**:
```
frontend/
├── index.html               # Main interface
├── script.js                # Application logic
├── styles.css               # Styling
├── test-runner.html         # Test interface
└── validate-tests.js        # Test validation
```

### Development Guidelines

**Code Style**:
- Python: PEP 8 compliance
- JavaScript: ES6+ standards
- HTML: Semantic markup
- CSS: BEM methodology

**Documentation**:
- Docstrings for all Python functions/classes
- JSDoc comments for JavaScript functions
- README files for major components
- API documentation maintenance

## Testing

### Test Strategy

**Unit Testing**:
- Component isolation testing
- Input validation testing
- Business logic verification
- Error condition handling

**Integration Testing**:
- API endpoint testing
- Frontend-backend integration
- End-to-end workflow testing
- Performance validation

**Property-Based Testing**:
- Universal property validation
- Randomized input testing
- Correctness property verification
- Edge case discovery

### Test Execution

**Backend Tests**:
```bash
cd backend
python -m pytest test_*.py -v
python validate_performance.py
```

**Frontend Tests**:
```bash
cd frontend
# Open test-runner.html in browser
python validate-tests.js
```

**Integration Tests**:
```bash
python test_integration_comprehensive.py
```

### Test Coverage

**Target Coverage**:
- Unit tests: 90%+ code coverage
- Integration tests: All API endpoints
- Property tests: All correctness properties
- Performance tests: All components

## Troubleshooting

### Common Issues

#### Performance Issues

**Symptoms**: Slow response times, high memory usage
**Diagnosis**:
```bash
# Check performance metrics
curl http://localhost:5000/api/metrics

# Run performance validation
cd backend && python validate_performance.py

# Monitor resource usage
docker stats  # If using Docker
```

**Solutions**:
- Increase cache size
- Optimize service filtering logic
- Scale horizontally with load balancer

#### Cache Issues

**Symptoms**: Low cache hit rate, frequent cache misses
**Diagnosis**:
```bash
# Check cache statistics
curl http://localhost:5000/api/metrics | jq '.cache_statistics'
```

**Solutions**:
- Increase cache TTL
- Optimize cache key generation
- Monitor cache eviction patterns

#### Memory Issues

**Symptoms**: High memory usage, out-of-memory errors
**Diagnosis**:
```bash
# Install psutil for detailed monitoring
pip install psutil

# Run memory validation
python validate_performance.py
```

**Solutions**:
- Increase container memory limits
- Optimize cache size
- Implement memory cleanup routines

### Error Diagnosis

#### API Errors

**400 Bad Request**:
- Check input validation
- Verify required fields
- Validate field values

**500 Internal Server Error**:
- Check application logs
- Verify component health
- Run diagnostic tests

**503 Service Unavailable**:
- Check health endpoint
- Verify component status
- Restart services if needed

#### Frontend Issues

**API Connection Errors**:
- Verify backend is running
- Check CORS configuration
- Validate API endpoints

**Rendering Issues**:
- Check browser console for errors
- Verify API response format
- Test with different browsers

### Diagnostic Commands

**Health Check**:
```bash
curl -f http://localhost:5000/api/health
```

**Performance Check**:
```bash
cd backend
python validate_performance.py
```

**Component Test**:
```bash
cd backend
python -c "
from decision_engine import DecisionEngine
engine = DecisionEngine()
print('Decision engine initialized successfully')
"
```

**Log Analysis**:
```bash
# Application logs
tail -f logs/app.log

# Error logs
grep ERROR logs/app.log

# Performance logs
grep "processing time" logs/app.log
```

### Support Resources

**Documentation**:
- API Documentation: `API_DOCUMENTATION.md`
- Deployment Guide: `DEPLOYMENT.md`
- System Documentation: This file

**Monitoring**:
- Health endpoint: `/api/health`
- Metrics endpoint: `/api/metrics`
- Performance validation: `validate_performance.py`

**Community**:
- GitHub Issues: Report bugs and feature requests
- Documentation: Comprehensive guides and examples
- Performance benchmarks: Regular validation results