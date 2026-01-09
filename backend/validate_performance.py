"""
Performance validation script for AWS Decision Referee.
Validates system performance without requiring a running server.
"""

import time
import logging
from typing import Dict, Any, List
import statistics
import json

from decision_engine import DecisionEngine
from input_validator import InputValidator
from performance_optimizer import PerformanceOptimizer, ServiceCatalogOptimizer
from aws_service_dataset import aws_service_dataset

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PerformanceValidator:
    """Validates system performance through direct component testing."""
    
    def __init__(self):
        """Initialize performance validator."""
        self.decision_engine = DecisionEngine()
        self.input_validator = InputValidator()
        self.performance_optimizer = PerformanceOptimizer()
        self.service_catalog_optimizer = ServiceCatalogOptimizer()
        
        # Test inputs for validation
        self.test_inputs = [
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
            }
        ]
    
    def validate_decision_engine_performance(self) -> Dict[str, Any]:
        """Validate decision engine performance."""
        logger.info("Validating decision engine performance...")
        
        results = []
        
        for i, test_input in enumerate(self.test_inputs):
            start_time = time.time()
            
            try:
                # Process the request
                response = self.decision_engine.process_request(test_input)
                
                processing_time = time.time() - start_time
                
                results.append({
                    'test_case': i + 1,
                    'processing_time': processing_time,
                    'success': True,
                    'option_count': len(response.options),
                    'has_comparison_matrix': response.comparison_matrix is not None,
                    'has_steering_summary': response.steering_summary is not None,
                    'response_size_kb': len(str(response)) / 1024
                })
                
                logger.info(f"Test case {i + 1}: {processing_time:.3f}s, {len(response.options)} options")
                
            except Exception as e:
                logger.error(f"Test case {i + 1} failed: {str(e)}")
                results.append({
                    'test_case': i + 1,
                    'processing_time': 0,
                    'success': False,
                    'error': str(e)
                })
        
        # Test concurrent processing
        concurrent_results = self._test_concurrent_processing()
        
        # Calculate statistics
        successful_results = [r for r in results if r['success']]
        processing_times = [r['processing_time'] for r in successful_results]
        
        if processing_times:
            stats = {
                'total_tests': len(results),
                'successful_tests': len(successful_results),
                'success_rate': len(successful_results) / len(results),
                'avg_processing_time': statistics.mean(processing_times),
                'median_processing_time': statistics.median(processing_times),
                'max_processing_time': max(processing_times),
                'min_processing_time': min(processing_times),
                'p95_processing_time': statistics.quantiles(processing_times, n=20)[18] if len(processing_times) >= 20 else max(processing_times),
                'performance_acceptable': max(processing_times) < 2.0,  # Under 2 seconds
                'concurrent_performance': concurrent_results,
                'avg_response_size_kb': statistics.mean([r['response_size_kb'] for r in successful_results]),
                'results': results
            }
        else:
            stats = {
                'total_tests': len(results),
                'successful_tests': 0,
                'success_rate': 0,
                'performance_acceptable': False,
                'error': 'No successful tests',
                'results': results
            }
        
        return stats
    
    def _test_concurrent_processing(self) -> Dict[str, Any]:
        """Test concurrent request processing performance."""
        import threading
        import queue
        
        logger.info("Testing concurrent processing...")
        
        num_threads = 5
        requests_per_thread = 3
        results_queue = queue.Queue()
        
        def worker():
            for _ in range(requests_per_thread):
                start_time = time.time()
                try:
                    response = self.decision_engine.process_request(self.test_inputs[0])
                    processing_time = time.time() - start_time
                    results_queue.put({
                        'success': True,
                        'processing_time': processing_time,
                        'thread_id': threading.current_thread().ident
                    })
                except Exception as e:
                    results_queue.put({
                        'success': False,
                        'error': str(e),
                        'thread_id': threading.current_thread().ident
                    })
        
        # Start concurrent threads
        threads = []
        start_time = time.time()
        
        for _ in range(num_threads):
            thread = threading.Thread(target=worker)
            threads.append(thread)
            thread.start()
        
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
        
        total_time = time.time() - start_time
        
        # Collect results
        concurrent_results = []
        while not results_queue.empty():
            concurrent_results.append(results_queue.get())
        
        successful_concurrent = [r for r in concurrent_results if r['success']]
        concurrent_times = [r['processing_time'] for r in successful_concurrent]
        
        return {
            'total_concurrent_requests': len(concurrent_results),
            'successful_concurrent_requests': len(successful_concurrent),
            'concurrent_success_rate': len(successful_concurrent) / len(concurrent_results) if concurrent_results else 0,
            'total_concurrent_time': total_time,
            'avg_concurrent_processing_time': statistics.mean(concurrent_times) if concurrent_times else 0,
            'max_concurrent_processing_time': max(concurrent_times) if concurrent_times else 0,
            'concurrent_throughput': len(successful_concurrent) / total_time if total_time > 0 else 0,
            'concurrent_performance_acceptable': total_time < 10.0 and len(successful_concurrent) == num_threads * requests_per_thread
        }
    
    def validate_caching_performance(self) -> Dict[str, Any]:
        """Validate caching system performance."""
        logger.info("Validating caching performance...")
        
        test_input = self.test_inputs[0]
        cache_key = self.performance_optimizer.generate_cache_key(test_input)
        
        # Test cache miss (first request)
        start_time = time.time()
        cached_response = self.performance_optimizer.get_cached_response(cache_key)
        cache_miss_time = time.time() - start_time
        
        # Cache a response
        test_response = {"test": "data", "timestamp": time.time()}
        start_time = time.time()
        self.performance_optimizer.cache_response(cache_key, test_response)
        cache_write_time = time.time() - start_time
        
        # Test cache hit
        start_time = time.time()
        cached_response = self.performance_optimizer.get_cached_response(cache_key)
        cache_hit_time = time.time() - start_time
        
        # Validate cache key generation performance
        key_generation_times = []
        for _ in range(100):
            start_time = time.time()
            key = self.performance_optimizer.generate_cache_key(test_input)
            key_generation_times.append(time.time() - start_time)
        
        return {
            'cache_miss_time': cache_miss_time,
            'cache_write_time': cache_write_time,
            'cache_hit_time': cache_hit_time,
            'cache_hit_successful': cached_response is not None,
            'avg_key_generation_time': statistics.mean(key_generation_times),
            'max_key_generation_time': max(key_generation_times),
            'caching_effective': cache_hit_time < cache_miss_time,
            'performance_acceptable': cache_hit_time < 0.001  # Under 1ms
        }
    
    def validate_service_catalog_performance(self) -> Dict[str, Any]:
        """Validate service catalog performance."""
        logger.info("Validating service catalog performance...")
        
        # Test service catalog initialization
        start_time = time.time()
        self.service_catalog_optimizer.initialize_cache(self.decision_engine.documentation_mapper)
        init_time = time.time() - start_time
        
        # Test service lookup performance
        lookup_times = []
        services = aws_service_dataset.get_all_services()[:10]  # Test first 10 services
        
        for service_name in services:
            start_time = time.time()
            metadata = self.service_catalog_optimizer.get_cached_service_metadata(service_name)
            lookup_times.append(time.time() - start_time)
        
        # Test domain service lookup
        domain_lookup_times = []
        domains = ["compute", "storage", "database"]
        
        for domain in domains:
            start_time = time.time()
            domain_services = self.service_catalog_optimizer.get_cached_domain_services(domain)
            domain_lookup_times.append(time.time() - start_time)
        
        cache_stats = self.service_catalog_optimizer.get_cache_stats()
        
        return {
            'initialization_time': init_time,
            'avg_service_lookup_time': statistics.mean(lookup_times) if lookup_times else 0,
            'max_service_lookup_time': max(lookup_times) if lookup_times else 0,
            'avg_domain_lookup_time': statistics.mean(domain_lookup_times) if domain_lookup_times else 0,
            'cache_initialized': cache_stats['initialized'],
            'cached_service_count': cache_stats['service_count'],
            'cached_domain_count': cache_stats['domain_count'],
            'performance_acceptable': init_time < 5.0 and (max(lookup_times) if lookup_times else 0) < 0.001
        }
    
    def validate_aws_service_dataset(self) -> Dict[str, Any]:
        """Validate AWS service dataset completeness and currency."""
        logger.info("Validating AWS service dataset...")
        
        # Get dataset statistics
        stats = aws_service_dataset.get_service_statistics()
        
        # Validate service currency
        currency_validation = aws_service_dataset.validate_service_currency()
        
        # Test dataset access performance
        access_times = []
        
        # Test service data access
        for _ in range(50):
            start_time = time.time()
            service_data = aws_service_dataset.get_service_data("EC2")
            access_times.append(time.time() - start_time)
        
        # Test domain service access
        for _ in range(50):
            start_time = time.time()
            domain_services = aws_service_dataset.get_services_by_domain("compute")
            access_times.append(time.time() - start_time)
        
        return {
            'total_services': stats['total_services'],
            'services_by_domain': stats['services_by_domain'],
            'free_tier_services': stats['free_tier_services'],
            'currency_score': currency_validation['currency_score'],
            'active_services': currency_validation['active_services'],
            'deprecated_services': currency_validation['deprecated_services'],
            'avg_access_time': statistics.mean(access_times),
            'max_access_time': max(access_times),
            'dataset_comprehensive': stats['total_services'] >= 30,  # At least 30 services
            'currency_acceptable': currency_validation['currency_score'] >= 95,  # 95% current
            'performance_acceptable': max(access_times) < 0.001  # Under 1ms
        }
    
    def validate_load_performance(self) -> Dict[str, Any]:
        """Validate system performance under load."""
        logger.info("Validating load performance...")
        
        # Simulate sustained load
        load_results = []
        load_duration = 30  # 30 seconds of load testing
        requests_per_second = 2
        
        start_time = time.time()
        request_count = 0
        
        while time.time() - start_time < load_duration:
            request_start = time.time()
            
            try:
                # Rotate through test inputs
                test_input = self.test_inputs[request_count % len(self.test_inputs)]
                response = self.decision_engine.process_request(test_input)
                
                processing_time = time.time() - request_start
                load_results.append({
                    'request_id': request_count,
                    'processing_time': processing_time,
                    'success': True,
                    'timestamp': time.time()
                })
                
                request_count += 1
                
                # Control request rate
                elapsed = time.time() - request_start
                sleep_time = (1.0 / requests_per_second) - elapsed
                if sleep_time > 0:
                    time.sleep(sleep_time)
                    
            except Exception as e:
                load_results.append({
                    'request_id': request_count,
                    'processing_time': 0,
                    'success': False,
                    'error': str(e),
                    'timestamp': time.time()
                })
                request_count += 1
        
        total_load_time = time.time() - start_time
        
        # Analyze load test results
        successful_load_results = [r for r in load_results if r['success']]
        load_processing_times = [r['processing_time'] for r in successful_load_results]
        
        # Calculate performance degradation
        baseline_time = statistics.mean([r['processing_time'] for r in load_results[:5] if r['success']])
        final_time = statistics.mean([r['processing_time'] for r in load_results[-5:] if r['success']])
        
        performance_degradation = (final_time - baseline_time) / baseline_time if baseline_time > 0 else 0
        
        return {
            'load_duration': total_load_time,
            'total_load_requests': len(load_results),
            'successful_load_requests': len(successful_load_results),
            'load_success_rate': len(successful_load_results) / len(load_results) if load_results else 0,
            'load_throughput': len(successful_load_results) / total_load_time,
            'avg_load_processing_time': statistics.mean(load_processing_times) if load_processing_times else 0,
            'max_load_processing_time': max(load_processing_times) if load_processing_times else 0,
            'p95_load_processing_time': statistics.quantiles(load_processing_times, n=20)[18] if len(load_processing_times) >= 20 else (max(load_processing_times) if load_processing_times else 0),
            'performance_degradation': performance_degradation,
            'load_performance_acceptable': (
                len(successful_load_results) / len(load_results) >= 0.95 and  # 95% success rate
                performance_degradation < 0.5 and  # Less than 50% degradation
                (max(load_processing_times) if load_processing_times else 0) < 3.0  # Max 3 seconds
            )
        }
    
    def validate_memory_performance(self) -> Dict[str, Any]:
        """Validate memory usage and performance."""
        logger.info("Validating memory performance...")
        
        try:
            import psutil
            import os
            
            # Get initial memory usage
            process = psutil.Process(os.getpid())
            initial_memory = process.memory_info().rss / 1024 / 1024  # MB
            
            # Run multiple requests to test memory usage
            memory_samples = []
            
            for i in range(20):
                # Process request
                response = self.decision_engine.process_request(self.test_inputs[i % len(self.test_inputs)])
                
                # Sample memory usage
                current_memory = process.memory_info().rss / 1024 / 1024  # MB
                memory_samples.append(current_memory)
            
            final_memory = process.memory_info().rss / 1024 / 1024  # MB
            
            # Calculate memory statistics
            memory_growth = final_memory - initial_memory
            max_memory = max(memory_samples)
            avg_memory = statistics.mean(memory_samples)
            
            # Test cache memory usage
            cache_memory = self.performance_optimizer._estimate_memory_usage()
            
            return {
                'initial_memory_mb': initial_memory,
                'final_memory_mb': final_memory,
                'memory_growth_mb': memory_growth,
                'max_memory_mb': max_memory,
                'avg_memory_mb': avg_memory,
                'cache_memory_mb': cache_memory,
                'memory_efficiency': cache_memory / max_memory if max_memory > 0 else 0,
                'memory_performance_acceptable': (
                    memory_growth < 50 and  # Less than 50MB growth
                    max_memory < 500 and    # Less than 500MB peak
                    cache_memory < 100      # Cache under 100MB
                ),
                'psutil_available': True
            }
            
        except ImportError:
            logger.warning("psutil not available - skipping detailed memory validation")
            
            # Basic memory validation without psutil
            cache_memory = self.performance_optimizer._estimate_memory_usage()
            
            return {
                'cache_memory_mb': cache_memory,
                'memory_performance_acceptable': cache_memory < 100,  # Cache under 100MB
                'psutil_available': False,
                'note': 'Install psutil for detailed memory monitoring'
            }
    
    def validate_input_processing_performance(self) -> Dict[str, Any]:
        """Validate input processing performance."""
        logger.info("Validating input processing performance...")
        
        validation_times = []
        
        for test_input in self.test_inputs:
            start_time = time.time()
            validation_result = self.input_validator.validate_inputs(test_input)
            validation_times.append(time.time() - start_time)
        
        # Test invalid input handling
        invalid_input = {"invalid": "data"}
        start_time = time.time()
        invalid_validation = self.input_validator.validate_inputs(invalid_input)
        invalid_validation_time = time.time() - start_time
        
        return {
            'avg_validation_time': statistics.mean(validation_times),
            'max_validation_time': max(validation_times),
            'invalid_input_validation_time': invalid_validation_time,
            'all_valid_inputs_passed': all(
                self.input_validator.validate_inputs(inp).is_valid 
                for inp in self.test_inputs
            ),
            'invalid_input_rejected': not invalid_validation.is_valid,
            'performance_acceptable': max(validation_times) < 0.1  # Under 100ms
        }
    
    def run_comprehensive_validation(self) -> Dict[str, Any]:
        """Run comprehensive performance validation."""
        logger.info("Starting comprehensive performance validation...")
        
        results = {}
        
        # Validate decision engine performance
        results['decision_engine'] = self.validate_decision_engine_performance()
        
        # Validate caching performance
        results['caching'] = self.validate_caching_performance()
        
        # Validate service catalog performance
        results['service_catalog'] = self.validate_service_catalog_performance()
        
        # Validate AWS service dataset
        results['aws_dataset'] = self.validate_aws_service_dataset()
        
        # Validate input processing performance
        results['input_processing'] = self.validate_input_processing_performance()
        
        # Validate load performance
        results['load_performance'] = self.validate_load_performance()
        
        # Validate memory performance
        results['memory_performance'] = self.validate_memory_performance()
        
        # Overall assessment
        results['assessment'] = self._assess_overall_performance(results)
        
        return results
    
    def _assess_overall_performance(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Assess overall system performance."""
        assessment = {
            'overall_status': 'pass',
            'component_status': {},
            'issues': [],
            'recommendations': []
        }
        
        # Assess each component
        for component, result in results.items():
            if component == 'assessment':
                continue
            
            performance_acceptable = result.get('performance_acceptable', False)
            
            # Special handling for memory performance without psutil
            if component == 'memory_performance' and not result.get('psutil_available', True):
                performance_acceptable = result.get('cache_memory_mb', 0) < 100
            
            # Special handling for load performance - check the actual field name
            if component == 'load_performance':
                performance_acceptable = result.get('load_performance_acceptable', False)
            
            assessment['component_status'][component] = 'pass' if performance_acceptable else 'fail'
            
            if not performance_acceptable:
                assessment['overall_status'] = 'fail'
                if component == 'memory_performance' and not result.get('psutil_available', True):
                    assessment['issues'].append(f"{component} validation limited (install psutil for full validation)")
                else:
                    assessment['issues'].append(f"{component} performance is below acceptable thresholds")
        
        # Check specific metrics and provide recommendations
        decision_engine = results.get('decision_engine', {})
        if decision_engine.get('success_rate', 0) < 1.0:
            assessment['issues'].append("Decision engine has reliability issues")
            assessment['recommendations'].append("Investigate and fix decision engine failures")
        
        if decision_engine.get('avg_processing_time', 0) > 1.0:
            assessment['recommendations'].append("Optimize decision engine processing time")
        
        caching = results.get('caching', {})
        if not caching.get('caching_effective', False):
            assessment['recommendations'].append("Improve caching effectiveness - cache hit rate is low")
        
        aws_dataset = results.get('aws_dataset', {})
        if not aws_dataset.get('dataset_comprehensive', False):
            assessment['issues'].append("AWS service dataset is not comprehensive enough")
            assessment['recommendations'].append("Expand AWS service dataset coverage")
        
        if not aws_dataset.get('currency_acceptable', False):
            assessment['issues'].append("AWS service dataset contains outdated services")
            assessment['recommendations'].append("Update AWS service dataset to remove deprecated services")
        
        load_performance = results.get('load_performance', {})
        if load_performance.get('performance_degradation', 0) > 0.5:
            assessment['recommendations'].append("Investigate performance degradation under load")
        
        memory_performance = results.get('memory_performance', {})
        if not memory_performance.get('psutil_available', True):
            assessment['recommendations'].append("Install psutil for comprehensive memory monitoring")
        
        # If no critical issues found, mark as pass
        if not assessment['issues'] or all('psutil' in issue for issue in assessment['issues']):
            assessment['overall_status'] = 'pass'
        
        return assessment


def main():
    """Run performance validation and print results."""
    print("=" * 80)
    print("AWS Decision Referee - Performance Validation")
    print("=" * 80)
    
    validator = PerformanceValidator()
    
    try:
        results = validator.run_comprehensive_validation()
        
        # Print summary
        print("\nPERFORMANCE VALIDATION RESULTS")
        print("-" * 40)
        
        # Decision engine results
        decision_engine = results.get('decision_engine', {})
        print(f"Decision Engine:")
        print(f"  Success Rate: {decision_engine.get('success_rate', 0):.2%}")
        print(f"  Average Processing Time: {decision_engine.get('avg_processing_time', 0):.3f}s")
        print(f"  Performance Acceptable: {decision_engine.get('performance_acceptable', False)}")
        
        # Caching results
        caching = results.get('caching', {})
        print(f"\nCaching System:")
        print(f"  Cache Hit Time: {caching.get('cache_hit_time', 0):.6f}s")
        print(f"  Caching Effective: {caching.get('caching_effective', False)}")
        print(f"  Performance Acceptable: {caching.get('performance_acceptable', False)}")
        
        # Service catalog results
        service_catalog = results.get('service_catalog', {})
        print(f"\nService Catalog:")
        print(f"  Initialization Time: {service_catalog.get('initialization_time', 0):.3f}s")
        print(f"  Cached Services: {service_catalog.get('cached_service_count', 0)}")
        print(f"  Performance Acceptable: {service_catalog.get('performance_acceptable', False)}")
        
        # AWS dataset results
        aws_dataset = results.get('aws_dataset', {})
        print(f"\nAWS Service Dataset:")
        print(f"  Total Services: {aws_dataset.get('total_services', 0)}")
        print(f"  Currency Score: {aws_dataset.get('currency_score', 0):.1f}%")
        print(f"  Dataset Comprehensive: {aws_dataset.get('dataset_comprehensive', False)}")
        print(f"  Performance Acceptable: {aws_dataset.get('performance_acceptable', False)}")
        
        # Input processing results
        input_processing = results.get('input_processing', {})
        print(f"\nInput Processing:")
        print(f"  Average Validation Time: {input_processing.get('avg_validation_time', 0):.6f}s")
        print(f"  Performance Acceptable: {input_processing.get('performance_acceptable', False)}")
        
        # Load performance results
        load_performance = results.get('load_performance', {})
        print(f"\nLoad Performance:")
        print(f"  Load Success Rate: {load_performance.get('load_success_rate', 0):.2%}")
        print(f"  Load Throughput: {load_performance.get('load_throughput', 0):.2f} req/s")
        print(f"  P95 Processing Time: {load_performance.get('p95_load_processing_time', 0):.3f}s")
        print(f"  Performance Degradation: {load_performance.get('performance_degradation', 0):.2%}")
        print(f"  Load Performance Acceptable: {load_performance.get('load_performance_acceptable', False)}")
        
        # Memory performance results
        memory_performance = results.get('memory_performance', {})
        print(f"\nMemory Performance:")
        print(f"  Memory Growth: {memory_performance.get('memory_growth_mb', 0):.1f} MB")
        print(f"  Peak Memory: {memory_performance.get('max_memory_mb', 0):.1f} MB")
        print(f"  Cache Memory: {memory_performance.get('cache_memory_mb', 0):.1f} MB")
        print(f"  Memory Performance Acceptable: {memory_performance.get('memory_performance_acceptable', False)}")
        
        # Overall assessment
        assessment = results.get('assessment', {})
        print(f"\nOVERALL ASSESSMENT: {assessment.get('overall_status', 'unknown').upper()}")
        
        # Component status
        component_status = assessment.get('component_status', {})
        print("\nComponent Status:")
        for component, status in component_status.items():
            print(f"  {component}: {status.upper()}")
        
        if assessment.get('issues'):
            print("\nIssues Found:")
            for issue in assessment['issues']:
                print(f"  - {issue}")
        
        if assessment.get('recommendations'):
            print("\nRecommendations:")
            for rec in assessment['recommendations']:
                print(f"  - {rec}")
        
        # Save detailed results
        with open('performance_validation_results.json', 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        print(f"\nDetailed results saved to: performance_validation_results.json")
        
        return results
        
    except Exception as e:
        print(f"Performance validation failed: {str(e)}")
        logger.exception("Performance validation error")
        return None


if __name__ == "__main__":
    main()