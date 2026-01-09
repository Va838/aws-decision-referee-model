"""
AWS Decision Referee Flask Application
Main application entry point with REST API endpoints for decision processing.
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from dataclasses import asdict
import logging
import uuid
import time
from typing import Dict, Any
from functools import wraps

from input_validator import InputValidator
from decision_engine import DecisionEngine
from models import DecisionDomain
from performance_optimizer import (
    performance_optimizer, 
    service_catalog_optimizer,
    performance_monitor,
    cached_response
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend integration

# Initialize components
input_validator = InputValidator()
decision_engine = DecisionEngine()

# Initialize performance optimizations
def initialize_optimizations():
    """Initialize performance optimizations on first request."""
    try:
        service_catalog_optimizer.initialize_cache(decision_engine.documentation_mapper)
        logger.info("Performance optimizations initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize performance optimizations: {str(e)}")

# Initialize optimizations when the module is loaded
initialize_optimizations()


def validate_json_request(f):
    """
    Decorator to validate that request contains valid JSON data.
    
    Args:
        f: Flask route function to wrap
        
    Returns:
        Wrapped function with JSON validation
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not request.is_json:
            return jsonify({
                'error': 'Bad request',
                'message': 'Content-Type must be application/json',
                'details': {
                    'received_content_type': request.content_type,
                    'expected_content_type': 'application/json'
                }
            }), 400
        
        try:
            request_data = request.get_json()
            if request_data is None:
                return jsonify({
                    'error': 'Bad request',
                    'message': 'Request body must contain valid JSON data',
                    'details': {
                        'issue': 'JSON parsing failed or empty body'
                    }
                }), 400
        except Exception as e:
            return jsonify({
                'error': 'Bad request',
                'message': 'Invalid JSON format',
                'details': {
                    'json_error': str(e)
                }
            }), 400
        
        return f(*args, **kwargs)
    return decorated_function


def handle_api_errors(f):
    """
    Decorator to provide consistent error handling for API endpoints.
    
    Args:
        f: Flask route function to wrap
        
    Returns:
        Wrapped function with error handling
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except ValueError as ve:
            logger.error(f"Validation error in {f.__name__}: {str(ve)}")
            return jsonify({
                'error': 'Validation error',
                'message': str(ve),
                'details': {
                    'error_type': 'ValueError',
                    'endpoint': request.endpoint
                }
            }), 400
        except Exception as e:
            logger.error(f"Unexpected error in {f.__name__}: {str(e)}")
            return jsonify({
                'error': 'Internal server error',
                'message': 'An unexpected error occurred while processing your request',
                'details': {
                    'error_type': type(e).__name__,
                    'endpoint': request.endpoint
                }
            }), 500
    return decorated_function

@app.route('/api/health', methods=['GET'])
@handle_api_errors
def health_check():
    """Health check endpoint for system status monitoring."""
    # Perform basic system checks
    validator_status = "healthy" if input_validator else "unhealthy"
    engine_status = "healthy" if decision_engine else "unhealthy"
    
    # Get performance metrics
    perf_metrics = performance_optimizer.get_performance_metrics()
    cache_stats = service_catalog_optimizer.get_cache_stats()
    
    overall_status = "healthy" if validator_status == "healthy" and engine_status == "healthy" else "unhealthy"
    
    return jsonify({
        'status': overall_status,
        'service': 'aws-decision-referee',
        'version': '1.0.0',
        'components': {
            'input_validator': validator_status,
            'decision_engine': engine_status,
            'performance_optimizer': 'healthy' if perf_metrics else 'unhealthy',
            'service_catalog_cache': 'healthy' if cache_stats['initialized'] else 'initializing'
        },
        'performance': {
            'cache_hit_rate': perf_metrics.get('cache_hit_rate', 0),
            'cached_responses': perf_metrics.get('cache_entries', 0),
            'requests_last_hour': perf_metrics.get('total_requests_last_hour', 0),
            'avg_response_time': perf_metrics.get('average_response_time', 0),
            'service_catalog_entries': cache_stats.get('service_count', 0)
        }
    })

@app.route('/api/metrics', methods=['GET'])
@handle_api_errors
def get_performance_metrics():
    """Get detailed performance metrics."""
    perf_metrics = performance_optimizer.get_performance_metrics()
    cache_stats = service_catalog_optimizer.get_cache_stats()
    
    return jsonify({
        'performance_metrics': perf_metrics,
        'cache_statistics': cache_stats,
        'timestamp': time.time()
    })

@app.route('/api/domains', methods=['GET'])
@handle_api_errors
def get_domains():
    """Get available decision domains."""
    domains = []
    for domain in DecisionDomain:
        domains.append({
            'value': domain.value,
            'name': domain.name,
            'display_name': domain.value.replace('_', ' ').title()
        })
    
    return jsonify({
        'domains': domains,
        'count': len(domains)
    })

@app.route('/api/analyze', methods=['POST'])
@validate_json_request
@handle_api_errors
@performance_monitor(performance_optimizer)
@cached_response(performance_optimizer, lambda: performance_optimizer.generate_cache_key(request.get_json()))
def analyze_decision():
    """Main endpoint for processing decision analysis requests."""
    # Get JSON data from request (already validated by middleware)
    user_inputs = request.get_json()
    
    # Generate unique request ID for tracking
    request_id = str(uuid.uuid4())
    logger.info(f"Processing decision analysis request {request_id}")
    
    # Validate inputs
    validation_result = input_validator.validate_inputs(user_inputs)
    
    if not validation_result.is_valid:
        error_response = input_validator.get_structured_error_response(validation_result)
        logger.warning(f"Request {request_id} failed validation: {error_response}")
        return jsonify(error_response), 400
    
    # Process the decision analysis using the decision engine
    decision_response = decision_engine.process_request(user_inputs)
    decision_response.request_id = request_id
    
    # Convert to dictionary for JSON serialization
    response_dict = _serialize_decision_response(decision_response)
    
    # Optimize response size
    optimized_response = performance_optimizer.optimize_response_size(response_dict)
    
    logger.info(f"Successfully processed request {request_id}")
    return jsonify(optimized_response)


def _serialize_decision_response(response) -> Dict[str, Any]:
    """
    Serialize DecisionResponse to dictionary for JSON response.
    
    Args:
        response: DecisionResponse object
        
    Returns:
        Dictionary representation suitable for JSON serialization
    """
    try:
        # Convert options to dictionaries
        options = []
        for option in response.options:
            option_dict = {
                'service': asdict(option.service),
                'suitability_score': option.suitability_score,
                'cost_breakdown': asdict(option.cost_breakdown),
                'common_mistakes': option.common_mistakes,
                'when_not_to_use': option.when_not_to_use,
                'beginner_explanation': option.beginner_explanation,
                'advanced_explanation': option.advanced_explanation
            }
            options.append(option_dict)
        
        # Convert comparison matrix to dictionary
        comparison_matrix = {
            'dimensions': [],
            'service_names': response.comparison_matrix.service_names
        }
        
        for dimension in response.comparison_matrix.dimensions:
            comparison_matrix['dimensions'].append({
                'name': dimension.name,
                'values': dimension.values
            })
        
        # Convert steering summary to dictionary
        steering_summary = asdict(response.steering_summary)
        
        return {
            'request_id': response.request_id,
            'options': options,
            'comparison_matrix': comparison_matrix,
            'steering_summary': steering_summary,
            'documentation_sources': response.documentation_sources,
            'metadata': {
                'option_count': len(options),
                'timestamp': None  # Could add timestamp if needed
            }
        }
    except Exception as e:
        logger.error(f"Error serializing decision response: {str(e)}")
        raise ValueError(f"Failed to serialize response: {str(e)}")


@app.route('/api/validate', methods=['POST'])
@validate_json_request
@handle_api_errors
def validate_inputs():
    """Endpoint for validating user inputs without processing."""
    # Get JSON data from request (already validated by middleware)
    user_inputs = request.get_json()
    
    # Validate inputs
    validation_result = input_validator.validate_inputs(user_inputs)
    error_response = input_validator.get_structured_error_response(validation_result)
    
    return jsonify(error_response), 200


@app.route('/api/fields/<field_name>/values', methods=['GET'])
@handle_api_errors
def get_field_values(field_name):
    """Get valid values for a specific input field."""
    valid_values = input_validator.get_valid_values_for_field(field_name)
    
    if valid_values is None:
        return jsonify({
            'error': 'Not found',
            'message': f'Field "{field_name}" not recognized',
            'details': {
                'field_name': field_name,
                'suggestion': 'Check API documentation for available field names'
            }
        }), 404
    
    return jsonify({
        'field': field_name,
        'valid_values': valid_values
    })

@app.errorhandler(400)
def bad_request(error):
    """Handle bad request errors."""
    return jsonify({
        'error': 'Bad request',
        'message': 'The request could not be understood by the server',
        'details': {
            'error_type': 'BadRequest',
            'description': str(error.description) if hasattr(error, 'description') else 'Invalid request format'
        }
    }), 400

@app.errorhandler(404)
def not_found(error):
    """Handle not found errors."""
    return jsonify({
        'error': 'Not found',
        'message': 'The requested resource was not found',
        'details': {
            'error_type': 'NotFound',
            'path': request.path,
            'method': request.method
        }
    }), 404

@app.errorhandler(405)
def method_not_allowed(error):
    """Handle method not allowed errors."""
    return jsonify({
        'error': 'Method not allowed',
        'message': f'Method {request.method} is not allowed for this endpoint',
        'details': {
            'error_type': 'MethodNotAllowed',
            'path': request.path,
            'method': request.method,
            'allowed_methods': list(error.valid_methods) if hasattr(error, 'valid_methods') else []
        }
    }), 405

@app.errorhandler(500)
def internal_error(error):
    """Handle internal server errors."""
    logger.error(f"Internal error: {error}")
    return jsonify({
        'error': 'Internal server error',
        'message': 'An unexpected error occurred on the server',
        'details': {
            'error_type': 'InternalServerError'
        }
    }), 500

# Add CORS configuration for enhanced security
@app.after_request
def after_request(response):
    """Add security headers and CORS configuration."""
    # Add security headers
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    
    # Ensure CORS headers are properly set
    if request.method == 'OPTIONS':
        response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
        response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
        response.headers['Access-Control-Max-Age'] = '86400'
    
    return response

if __name__ == '__main__':
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)