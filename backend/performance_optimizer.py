"""
Performance Optimizer for AWS Decision Referee
Implements caching, response optimization, and performance monitoring.
"""

import time
import logging
from typing import Dict, Any, Optional, List
from functools import wraps, lru_cache
from dataclasses import asdict
import json
import hashlib
from threading import Lock

logger = logging.getLogger(__name__)


class PerformanceOptimizer:
    """
    Performance optimization utilities for the AWS Decision Referee.
    Provides caching, response compression, and performance monitoring.
    """
    
    def __init__(self, cache_size: int = 1000, cache_ttl: int = 3600):
        """
        Initialize performance optimizer.
        
        Args:
            cache_size: Maximum number of cached responses
            cache_ttl: Cache time-to-live in seconds
        """
        self.cache_size = cache_size
        self.cache_ttl = cache_ttl
        self._response_cache: Dict[str, Dict[str, Any]] = {}
        self._cache_timestamps: Dict[str, float] = {}
        self._cache_lock = Lock()
        self._performance_metrics: Dict[str, List[float]] = {
            'response_times': [],
            'cache_hits': [],
            'cache_misses': []
        }
        self._request_count = 0
        self._error_count = 0
        self._start_time = time.time()
    
    def cache_response(self, cache_key: str, response_data: Any) -> None:
        """
        Cache a response with TTL management.
        
        Args:
            cache_key: Unique key for the cached response
            response_data: Response data to cache
        """
        with self._cache_lock:
            # Clean expired entries if cache is getting full
            if len(self._response_cache) >= self.cache_size:
                self._cleanup_expired_cache()
            
            # Store response with timestamp
            self._response_cache[cache_key] = response_data
            self._cache_timestamps[cache_key] = time.time()
            
            logger.debug(f"Cached response for key: {cache_key[:50]}...")
    
    def get_cached_response(self, cache_key: str) -> Optional[Any]:
        """
        Retrieve cached response if valid.
        
        Args:
            cache_key: Cache key to lookup
            
        Returns:
            Cached response data or None if not found/expired
        """
        with self._cache_lock:
            if cache_key not in self._response_cache:
                self._performance_metrics['cache_misses'].append(time.time())
                return None
            
            # Check if cache entry is expired
            cache_time = self._cache_timestamps.get(cache_key, 0)
            if time.time() - cache_time > self.cache_ttl:
                # Remove expired entry
                del self._response_cache[cache_key]
                del self._cache_timestamps[cache_key]
                self._performance_metrics['cache_misses'].append(time.time())
                return None
            
            self._performance_metrics['cache_hits'].append(time.time())
            logger.debug(f"Cache hit for key: {cache_key[:50]}...")
            return self._response_cache[cache_key]
    
    def _cleanup_expired_cache(self) -> None:
        """Clean up expired cache entries."""
        current_time = time.time()
        expired_keys = []
        
        for key, timestamp in self._cache_timestamps.items():
            if current_time - timestamp > self.cache_ttl:
                expired_keys.append(key)
        
        for key in expired_keys:
            del self._response_cache[key]
            del self._cache_timestamps[key]
        
        logger.info(f"Cleaned up {len(expired_keys)} expired cache entries")
    
    def generate_cache_key(self, user_inputs: Dict[str, Any]) -> str:
        """
        Generate a deterministic cache key from user inputs.
        
        Args:
            user_inputs: User input dictionary
            
        Returns:
            SHA256 hash of normalized inputs
        """
        # Sort inputs for consistent hashing
        normalized_inputs = json.dumps(user_inputs, sort_keys=True)
        return hashlib.sha256(normalized_inputs.encode()).hexdigest()
    
    def optimize_response_size(self, response_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Optimize response size by removing unnecessary data and compressing strings.
        
        Args:
            response_data: Original response data
            
        Returns:
            Optimized response data
        """
        optimized = response_data.copy()
        
        # Remove empty lists and None values
        optimized = self._remove_empty_values(optimized)
        
        # Truncate long descriptions if needed
        optimized = self._truncate_long_strings(optimized)
        
        # Compress repeated information
        optimized = self._compress_repeated_data(optimized)
        
        return optimized
    
    def _remove_empty_values(self, data: Any) -> Any:
        """Recursively remove empty values from data structure."""
        if isinstance(data, dict):
            return {k: self._remove_empty_values(v) for k, v in data.items() 
                   if v is not None and v != [] and v != {}}
        elif isinstance(data, list):
            return [self._remove_empty_values(item) for item in data if item is not None]
        else:
            return data
    
    def _truncate_long_strings(self, data: Any, max_length: int = 1000) -> Any:
        """Truncate strings that exceed maximum length."""
        if isinstance(data, dict):
            return {k: self._truncate_long_strings(v, max_length) for k, v in data.items()}
        elif isinstance(data, list):
            return [self._truncate_long_strings(item, max_length) for item in data]
        elif isinstance(data, str) and len(data) > max_length:
            return data[:max_length] + "... [truncated]"
        else:
            return data
    
    def _compress_repeated_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Compress repeated data patterns in response."""
        # This could be enhanced to detect and compress repeated patterns
        # For now, just return the data as-is
        return data
    
    def get_performance_metrics(self) -> Dict[str, Any]:
        """
        Get current performance metrics.
        
        Returns:
            Dictionary with performance statistics
        """
        current_time = time.time()
        
        # Calculate metrics for the last hour
        hour_ago = current_time - 3600
        
        recent_response_times = [t for t in self._performance_metrics['response_times'] if t > hour_ago]
        recent_cache_hits = [t for t in self._performance_metrics['cache_hits'] if t > hour_ago]
        recent_cache_misses = [t for t in self._performance_metrics['cache_misses'] if t > hour_ago]
        
        total_requests = len(recent_cache_hits) + len(recent_cache_misses)
        cache_hit_rate = len(recent_cache_hits) / total_requests if total_requests > 0 else 0
        
        # Calculate uptime
        uptime_seconds = current_time - self._start_time
        
        # Calculate error rate
        error_rate = self._error_count / max(self._request_count, 1)
        
        return {
            'cache_size': len(self._response_cache),
            'cache_hit_rate': cache_hit_rate,
            'total_requests_last_hour': total_requests,
            'average_response_time': sum(recent_response_times) / len(recent_response_times) if recent_response_times else 0,
            'cache_entries': len(self._response_cache),
            'uptime_seconds': uptime_seconds,
            'total_requests': self._request_count,
            'error_count': self._error_count,
            'error_rate': error_rate,
            'memory_usage_mb': self._estimate_memory_usage(),
            'cache_efficiency': self._calculate_cache_efficiency()
        }
    
    def _estimate_memory_usage(self) -> float:
        """Estimate memory usage of cached responses in MB."""
        import sys
        total_size = 0
        
        for response in self._response_cache.values():
            total_size += sys.getsizeof(str(response))
        
        return total_size / (1024 * 1024)  # Convert to MB
    
    def _calculate_cache_efficiency(self) -> float:
        """Calculate cache efficiency score."""
        total_hits = len(self._performance_metrics['cache_hits'])
        total_misses = len(self._performance_metrics['cache_misses'])
        total_requests = total_hits + total_misses
        
        if total_requests == 0:
            return 0.0
        
        hit_rate = total_hits / total_requests
        cache_utilization = len(self._response_cache) / self.cache_size
        
        # Efficiency combines hit rate and cache utilization
        return (hit_rate * 0.7) + (cache_utilization * 0.3)
    
    def record_request(self) -> None:
        """Record a new request for metrics."""
        self._request_count += 1
    
    def record_error(self) -> None:
        """Record an error for metrics."""
        self._error_count += 1
    
    def record_response_time(self, response_time: float) -> None:
        """Record a response time for metrics."""
        self._performance_metrics['response_times'].append(response_time)
        
        # Keep only last 1000 entries to prevent memory growth
        if len(self._performance_metrics['response_times']) > 1000:
            self._performance_metrics['response_times'] = self._performance_metrics['response_times'][-1000:]


def performance_monitor(optimizer: PerformanceOptimizer):
    """
    Decorator to monitor and optimize API endpoint performance.
    
    Args:
        optimizer: PerformanceOptimizer instance
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            optimizer.record_request()
            
            try:
                # Execute the function
                result = func(*args, **kwargs)
                
                # Record successful response time
                response_time = time.time() - start_time
                optimizer.record_response_time(response_time)
                
                logger.info(f"{func.__name__} completed in {response_time:.3f}s")
                return result
                
            except Exception as e:
                # Record failed response time and error
                response_time = time.time() - start_time
                optimizer.record_response_time(response_time)
                optimizer.record_error()
                
                logger.error(f"{func.__name__} failed after {response_time:.3f}s: {str(e)}")
                raise
        
        return wrapper
    return decorator


def cached_response(optimizer: PerformanceOptimizer, cache_key_func=None):
    """
    Decorator to cache API responses.
    
    Args:
        optimizer: PerformanceOptimizer instance
        cache_key_func: Function to generate cache key from arguments
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Generate cache key
            if cache_key_func:
                cache_key = cache_key_func(*args, **kwargs)
            else:
                # Default cache key generation
                cache_key = f"{func.__name__}_{hash(str(args) + str(kwargs))}"
            
            # Try to get cached response
            cached_result = optimizer.get_cached_response(cache_key)
            if cached_result is not None:
                return cached_result
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            optimizer.cache_response(cache_key, result)
            
            return result
        
        return wrapper
    return decorator


class ServiceCatalogOptimizer:
    """
    Optimizer for AWS service catalog operations.
    Pre-loads and caches service metadata for faster lookups.
    """
    
    def __init__(self):
        """Initialize service catalog optimizer."""
        self._service_metadata_cache: Dict[str, Any] = {}
        self._domain_service_cache: Dict[str, List[str]] = {}
        self._initialized = False
        self._init_lock = Lock()
    
    def initialize_cache(self, documentation_mapper) -> None:
        """
        Initialize service metadata cache.
        
        Args:
            documentation_mapper: DocumentationMapper instance
        """
        with self._init_lock:
            if self._initialized:
                return
            
            logger.info("Initializing service catalog cache...")
            start_time = time.time()
            
            # Pre-load all service metadata
            current_services = documentation_mapper.get_current_services()
            
            for service_name in current_services:
                try:
                    service_docs = documentation_mapper.get_service_docs(service_name)
                    pricing_info = documentation_mapper.get_pricing_info(service_name)
                    limitations = documentation_mapper.get_limitations(service_name)
                    
                    self._service_metadata_cache[service_name] = {
                        'docs': service_docs,
                        'pricing': pricing_info,
                        'limitations': limitations
                    }
                    
                except Exception as e:
                    logger.warning(f"Failed to cache metadata for {service_name}: {str(e)}")
            
            # Pre-load domain mappings
            from models import DecisionDomain
            for domain in DecisionDomain:
                try:
                    domain_services = documentation_mapper.get_current_services_by_domain(domain)
                    self._domain_service_cache[domain.value] = domain_services
                except Exception as e:
                    logger.warning(f"Failed to cache domain services for {domain.value}: {str(e)}")
            
            self._initialized = True
            init_time = time.time() - start_time
            logger.info(f"Service catalog cache initialized in {init_time:.3f}s with {len(self._service_metadata_cache)} services")
    
    def get_cached_service_metadata(self, service_name: str) -> Optional[Dict[str, Any]]:
        """
        Get cached service metadata.
        
        Args:
            service_name: Name of the AWS service
            
        Returns:
            Cached metadata or None if not found
        """
        return self._service_metadata_cache.get(service_name)
    
    def get_cached_domain_services(self, domain: str) -> Optional[List[str]]:
        """
        Get cached services for a domain.
        
        Args:
            domain: Decision domain name
            
        Returns:
            List of service names or None if not found
        """
        return self._domain_service_cache.get(domain)
    
    def is_initialized(self) -> bool:
        """Check if cache is initialized."""
        return self._initialized
    
    def get_cache_stats(self) -> Dict[str, int]:
        """Get cache statistics."""
        return {
            'service_count': len(self._service_metadata_cache),
            'domain_count': len(self._domain_service_cache),
            'initialized': self._initialized
        }


# Global optimizer instances
performance_optimizer = PerformanceOptimizer()
service_catalog_optimizer = ServiceCatalogOptimizer()