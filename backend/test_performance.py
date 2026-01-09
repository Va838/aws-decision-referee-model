"""
Performance validation tests for AWS Decision Referee.
Tests API response times, caching effectiveness, and system load handling.
"""

import pytest
import requests
import time
import json
import concurrent.futures
import statistics
from typing import List, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Test configuration
BASE_URL = "http://localhost:5000"
TEST_TIMEOUT = 30  # seconds
MAX_ACCEPTABLE_RESPONSE_TIME = 2.0  # seconds
MIN_CACHE_HIT_RATE = 0.7  # 70%


class PerformanceTestSuite:
    """Performance test suite for AWS Decision Referee."""
    
    def __init__(self, base_url: str = BASE_URL):
        """Initialize performance test suite."""
        self.base_url = base_url
        self.test_inputs = self._generate_test_inputs()
    
    def _generate_test_inputs(self) -> List[Dict[str, Any]]:
        """Generate diverse test input combinations."""
        return [
            {
                "decision_domain": "compute",
                "project_type": "startup_mvp",
                "budget_constraint": "low",
                "traffic_pattern": "medium",
                "team_skill_level": "intermediate",
                "latency_sensitivity": "medium",
                "operational_preference": "fully_managed",
                "growth_expectation": "rapid_growth"
            },
            {
                "decision_domain": "storage",
                "project_type": "enterprise_system",
                "budget_constraint": "high",
                "traffic_pattern": "high",
                "team_skill_level": "advanced",
                "latency_sensitivity": "high",
                "operational_preference": "some_operations_ok",
                "growth_expectation": "stable"
            },
            {
                "decision_domain": "database",
                "project_type": "student_project",
                "budget_constraint": "free_tier_only",
                "traffic_pattern": "low",
                "team_skill_level": "beginner",
                "latency_sensitivity": "low",
                "operational_preference": "fully_managed",
                "growth_expectation": "stable"
            },
            {
                "decision_domain": "networking",
                "project_type": "saas_application",
                "budget_constraint": "medium",
                "traffic_pattern": "spiky",
                "team_skill_level": "intermediate",
                "latency_sensitivity": "high",
                "operational_preference": "some_operations_ok",
                "growth_expectation": "rapid_growth"
            },
            {
                "decision_domain": "security_iam",
                "project_type": "internal_tool",
                "budget_constraint": "medium",
                "traffic_pattern": "low",
                "team_skill_level": "advanced",
                "latency_sensitivity": "medium",
                "operational_preference": "full_control_required",
                "growth_expectation": "stable"
            }
        ]
    
    def test_single_request_performance(self) -> Dict[str, Any]:
        """Test performance of single API requests."""
        logger.info("Testing single request performance...")
        
        results = []
        
        for i, test_input in enumerate(self.test_inputs):
            start_time = time.time()
            
            try:
                response = requests.post(
                    f"{self.base_url}/api/analyze",
                    json=test_input,
                    headers={"Content-Type": "application/json"},
                    timeout=TEST_TIMEOUT
                )
                
                response_time = time.time() - start_time
                
                results.append({
                    'test_case': i + 1,
                    'response_time': response_time,
                    'status_code': response.status_code,
                    'success': response.status_code == 200,
                    'response_size': len(response.content)
                })
                
                logger.info(f"Test case {i + 1}: {response_time:.3f}s, Status: {response.status_code}")
                
            except Exception as e:
                logger.error(f"Test case {i + 1} failed: {str(e)}")
                results.append({
                    'test_case': i + 1,
                    'response_time': TEST_TIMEOUT,
                    'status_code': 0,
                    'success': False,
                    'error': str(e)
                })
        
        # Calculate statistics
        successful_results = [r for r in results if r['success']]
        response_times = [r['response_time'] for r in successful_results]
        
        if response_times:
            stats = {
                'total_requests': len(results),
                'successful_requests': len(successful_results),
                'success_rate': len(successful_results) / len(results),
                'avg_response_time': statistics.mean(response_times),
                'median_response_time': statistics.median(response_times),
                'max_response_time': max(response_times),
                'min_response_time': min(response_times),
                'std_dev_response_time': statistics.stdev(response_times) if len(response_times) > 1 else 0,
                'results': results
            }
        else:
            stats = {
                'total_requests': len(results),
                'successful_requests': 0,
                'success_rate': 0,
                'error': 'No successful requests',
                'results': results
            }
        
        return stats
    
    def test_concurrent_load(self, concurrent_users: int = 10, requests_per_user: int = 5) -> Dict[str, Any]:
        """Test system performance under concurrent load."""
        logger.info(f"Testing concurrent load: {concurrent_users} users, {requests_per_user} requests each...")
        
        def make_request(user_id: int, request_id: int) -> Dict[str, Any]:
            """Make a single request and return timing information."""
            test_input = self.test_inputs[request_id % len(self.test_inputs)]
            start_time = time.time()
            
            try:
                response = requests.post(
                    f"{self.base_url}/api/analyze",
                    json=test_input,
                    headers={"Content-Type": "application/json"},
                    timeout=TEST_TIMEOUT
                )
                
                response_time = time.time() - start_time
                
                return {
                    'user_id': user_id,
                    'request_id': request_id,
                    'response_time': response_time,
                    'status_code': response.status_code,
                    'success': response.status_code == 200,
                    'response_size': len(response.content)
                }
                
            except Exception as e:
                return {
                    'user_id': user_id,
                    'request_id': request_id,
                    'response_time': TEST_TIMEOUT,
                    'status_code': 0,
                    'success': False,
                    'error': str(e)
                }
        
        # Execute concurrent requests
        start_time = time.time()
        results = []
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=concurrent_users) as executor:
            # Submit all requests
            futures = []
            for user_id in range(concurrent_users):
                for request_id in range(requests_per_user):
                    future = executor.submit(make_request, user_id, request_id)
                    futures.append(future)
            
            # Collect results
            for future in concurrent.futures.as_completed(futures):
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    logger.error(f"Concurrent request failed: {str(e)}")
        
        total_time = time.time() - start_time
        
        # Calculate statistics
        successful_results = [r for r in results if r['success']]
        response_times = [r['response_time'] for r in successful_results]
        
        if response_times:
            stats = {
                'concurrent_users': concurrent_users,
                'requests_per_user': requests_per_user,
                'total_requests': len(results),
                'successful_requests': len(successful_results),
                'success_rate': len(successful_results) / len(results),
                'total_test_time': total_time,
                'requests_per_second': len(results) / total_time,
                'avg_response_time': statistics.mean(response_times),
                'median_response_time': statistics.median(response_times),
                'max_response_time': max(response_times),
                'min_response_time': min(response_times),
                'p95_response_time': self._calculate_percentile(response_times, 95),
                'p99_response_time': self._calculate_percentile(response_times, 99),
                'results': results
            }
        else:
            stats = {
                'concurrent_users': concurrent_users,
                'requests_per_user': requests_per_user,
                'total_requests': len(results),
                'successful_requests': 0,
                'success_rate': 0,
                'total_test_time': total_time,
                'error': 'No successful requests',
                'results': results
            }
        
        return stats
    
    def test_cache_effectiveness(self, cache_test_iterations: int = 20) -> Dict[str, Any]:
        """Test caching effectiveness by making repeated requests."""
        logger.info(f"Testing cache effectiveness with {cache_test_iterations} iterations...")
        
        # Use the same input for all requests to test caching
        test_input = self.test_inputs[0]
        results = []
        
        for i in range(cache_test_iterations):
            start_time = time.time()
            
            try:
                response = requests.post(
                    f"{self.base_url}/api/analyze",
                    json=test_input,
                    headers={"Content-Type": "application/json"},
                    timeout=TEST_TIMEOUT
                )
                
                response_time = time.time() - start_time
                
                results.append({
                    'iteration': i + 1,
                    'response_time': response_time,
                    'status_code': response.status_code,
                    'success': response.status_code == 200
                })
                
            except Exception as e:
                logger.error(f"Cache test iteration {i + 1} failed: {str(e)}")
                results.append({
                    'iteration': i + 1,
                    'response_time': TEST_TIMEOUT,
                    'status_code': 0,
                    'success': False,
                    'error': str(e)
                })
        
        # Analyze cache effectiveness
        successful_results = [r for r in results if r['success']]
        response_times = [r['response_time'] for r in successful_results]
        
        if len(response_times) >= 2:
            # First request should be slower (cache miss), subsequent should be faster (cache hits)
            first_request_time = response_times[0]
            cached_request_times = response_times[1:]
            avg_cached_time = statistics.mean(cached_request_times)
            
            cache_improvement = (first_request_time - avg_cached_time) / first_request_time * 100
            
            stats = {
                'total_iterations': cache_test_iterations,
                'successful_iterations': len(successful_results),
                'first_request_time': first_request_time,
                'avg_cached_request_time': avg_cached_time,
                'cache_improvement_percent': cache_improvement,
                'cache_effective': cache_improvement > 10,  # At least 10% improvement
                'results': results
            }
        else:
            stats = {
                'total_iterations': cache_test_iterations,
                'successful_iterations': len(successful_results),
                'error': 'Insufficient successful requests to analyze caching',
                'results': results
            }
        
        return stats
    
    def test_system_metrics(self) -> Dict[str, Any]:
        """Test system metrics endpoint."""
        logger.info("Testing system metrics...")
        
        try:
            # Get health check
            health_response = requests.get(f"{self.base_url}/api/health", timeout=TEST_TIMEOUT)
            
            # Get detailed metrics
            metrics_response = requests.get(f"{self.base_url}/api/metrics", timeout=TEST_TIMEOUT)
            
            return {
                'health_check': {
                    'status_code': health_response.status_code,
                    'success': health_response.status_code == 200,
                    'data': health_response.json() if health_response.status_code == 200 else None
                },
                'metrics': {
                    'status_code': metrics_response.status_code,
                    'success': metrics_response.status_code == 200,
                    'data': metrics_response.json() if metrics_response.status_code == 200 else None
                }
            }
            
        except Exception as e:
            return {
                'error': str(e),
                'health_check': {'success': False},
                'metrics': {'success': False}
            }
    
    def _calculate_percentile(self, data: List[float], percentile: int) -> float:
        """Calculate percentile value from data."""
        if not data:
            return 0.0
        
        sorted_data = sorted(data)
        index = (percentile / 100) * (len(sorted_data) - 1)
        
        if index.is_integer():
            return sorted_data[int(index)]
        else:
            lower_index = int(index)
            upper_index = lower_index + 1
            weight = index - lower_index
            return sorted_data[lower_index] * (1 - weight) + sorted_data[upper_index] * weight
    
    def run_comprehensive_performance_test(self) -> Dict[str, Any]:
        """Run comprehensive performance test suite."""
        logger.info("Starting comprehensive performance test suite...")
        
        results = {}
        
        # Test 1: Single request performance
        results['single_request'] = self.test_single_request_performance()
        
        # Test 2: Concurrent load
        results['concurrent_load'] = self.test_concurrent_load(concurrent_users=5, requests_per_user=3)
        
        # Test 3: Cache effectiveness
        results['cache_effectiveness'] = self.test_cache_effectiveness(cache_test_iterations=10)
        
        # Test 4: System metrics
        results['system_metrics'] = self.test_system_metrics()
        
        # Overall assessment
        results['assessment'] = self._assess_performance(results)
        
        return results
    
    def _assess_performance(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Assess overall system performance based on test results."""
        assessment = {
            'overall_status': 'pass',
            'issues': [],
            'recommendations': []
        }
        
        # Check single request performance
        single_req = results.get('single_request', {})
        if single_req.get('avg_response_time', 0) > MAX_ACCEPTABLE_RESPONSE_TIME:
            assessment['overall_status'] = 'fail'
            assessment['issues'].append(f"Average response time ({single_req.get('avg_response_time', 0):.3f}s) exceeds acceptable limit ({MAX_ACCEPTABLE_RESPONSE_TIME}s)")
            assessment['recommendations'].append("Optimize API response processing and consider caching improvements")
        
        # Check success rate
        if single_req.get('success_rate', 0) < 0.95:
            assessment['overall_status'] = 'fail'
            assessment['issues'].append(f"Success rate ({single_req.get('success_rate', 0):.2%}) is below 95%")
            assessment['recommendations'].append("Investigate and fix API reliability issues")
        
        # Check concurrent load performance
        concurrent = results.get('concurrent_load', {})
        if concurrent.get('success_rate', 0) < 0.90:
            assessment['overall_status'] = 'fail'
            assessment['issues'].append(f"Concurrent load success rate ({concurrent.get('success_rate', 0):.2%}) is below 90%")
            assessment['recommendations'].append("Improve system scalability and error handling under load")
        
        # Check cache effectiveness
        cache = results.get('cache_effectiveness', {})
        if not cache.get('cache_effective', False):
            assessment['issues'].append("Caching is not providing significant performance improvement")
            assessment['recommendations'].append("Review and optimize caching strategy")
        
        return assessment


def run_performance_tests():
    """Run performance tests and print results."""
    test_suite = PerformanceTestSuite()
    
    print("=" * 80)
    print("AWS Decision Referee - Performance Test Suite")
    print("=" * 80)
    
    try:
        results = test_suite.run_comprehensive_performance_test()
        
        # Print summary
        print("\nPERFORMANCE TEST RESULTS")
        print("-" * 40)
        
        # Single request results
        single_req = results.get('single_request', {})
        print(f"Single Request Performance:")
        print(f"  Success Rate: {single_req.get('success_rate', 0):.2%}")
        print(f"  Average Response Time: {single_req.get('avg_response_time', 0):.3f}s")
        print(f"  Max Response Time: {single_req.get('max_response_time', 0):.3f}s")
        
        # Concurrent load results
        concurrent = results.get('concurrent_load', {})
        print(f"\nConcurrent Load Performance:")
        print(f"  Success Rate: {concurrent.get('success_rate', 0):.2%}")
        print(f"  Requests per Second: {concurrent.get('requests_per_second', 0):.2f}")
        print(f"  P95 Response Time: {concurrent.get('p95_response_time', 0):.3f}s")
        
        # Cache effectiveness
        cache = results.get('cache_effectiveness', {})
        print(f"\nCache Effectiveness:")
        print(f"  Cache Improvement: {cache.get('cache_improvement_percent', 0):.1f}%")
        print(f"  Cache Effective: {cache.get('cache_effective', False)}")
        
        # Overall assessment
        assessment = results.get('assessment', {})
        print(f"\nOVERALL ASSESSMENT: {assessment.get('overall_status', 'unknown').upper()}")
        
        if assessment.get('issues'):
            print("\nIssues Found:")
            for issue in assessment['issues']:
                print(f"  - {issue}")
        
        if assessment.get('recommendations'):
            print("\nRecommendations:")
            for rec in assessment['recommendations']:
                print(f"  - {rec}")
        
        return results
        
    except Exception as e:
        print(f"Performance test failed: {str(e)}")
        return None


if __name__ == "__main__":
    run_performance_tests()