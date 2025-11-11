"""
Rate Limiting Algorithms Comparison and Integration

This module demonstrates the differences between Token Bucket and Leaky Bucket algorithms
and provides Flask middleware integration examples.
"""

import time
from token_bucket import TokenBucket
from leaky_bucket import LeakyBucket
from functools import wraps


def compare_algorithms():
    """Compare Token Bucket and Leaky Bucket behavior"""
    
    print("=" * 70)
    print("Token Bucket vs Leaky Bucket Comparison")
    print("=" * 70)
    
    # Both with same parameters: 5 capacity, 2 per second
    token_bucket = TokenBucket(capacity=5, refill_rate=2.0)
    leaky_bucket = LeakyBucket(capacity=5, leak_rate=2.0)
    
    print("\nConfiguration (both algorithms):")
    print("  Capacity: 5")
    print("  Rate: 2 per second")
    
    # Test 1: Burst handling
    print("\n" + "-" * 70)
    print("Test 1: Handling burst of 8 requests")
    print("-" * 70)
    
    print("\nToken Bucket (allows bursts):")
    token_allowed = 0
    for i in range(8):
        if token_bucket.allow_request():
            token_allowed += 1
            print(f"  Request {i+1}: ✓ Allowed")
        else:
            print(f"  Request {i+1}: ✗ Rejected")
    
    print(f"\nResult: {token_allowed}/8 requests allowed")
    
    print("\nLeaky Bucket (smooths traffic):")
    leaky_allowed = 0
    for i in range(8):
        if leaky_bucket.allow_request():
            leaky_allowed += 1
            print(f"  Request {i+1}: ✓ Queued")
        else:
            print(f"  Request {i+1}: ✗ Rejected (bucket full)")
    
    print(f"\nResult: {leaky_allowed}/8 requests queued")
    
    # Test 2: Recovery after burst
    print("\n" + "-" * 70)
    print("Test 2: Recovery after 2 seconds")
    print("-" * 70)
    
    print("Waiting 2 seconds...")
    time.sleep(2)
    
    print(f"\nToken Bucket:")
    print(f"  Available tokens: {token_bucket.get_available_tokens():.2f}")
    print(f"  Can handle new burst: {'Yes' if token_bucket.get_available_tokens() >= 5 else 'Partial'}")
    
    print(f"\nLeaky Bucket:")
    print(f"  Queue size: {leaky_bucket.get_queue_size()}")
    print(f"  Available space: {leaky_bucket.get_available_space()}")
    
    # Test 3: Steady rate handling
    print("\n" + "-" * 70)
    print("Test 3: Steady rate (1 request every 0.6 seconds for 3 seconds)")
    print("-" * 70)
    
    token_bucket.reset()
    leaky_bucket.reset()
    
    token_count = 0
    leaky_count = 0
    
    for i in range(5):
        if token_bucket.allow_request():
            token_count += 1
        if leaky_bucket.allow_request():
            leaky_count += 1
        time.sleep(0.6)
    
    print(f"\nToken Bucket: {token_count}/5 requests allowed")
    print(f"Leaky Bucket: {leaky_count}/5 requests allowed")
    
    print("\n" + "=" * 70)
    print("Key Differences:")
    print("=" * 70)
    print("""
1. Token Bucket:
   ✓ Allows bursts up to bucket capacity
   ✓ Better for bursty traffic patterns
   ✓ Tokens refill continuously
   ✗ Can allow sudden spikes in traffic
   
2. Leaky Bucket:
   ✓ Smooths out traffic to constant rate
   ✓ More predictable output rate
   ✓ Better for protecting downstream services
   ✗ Rejects requests during bursts
   ✗ May have higher latency (queuing)
    """)


def flask_integration_example():
    """Example of integrating rate limiters with Flask"""
    
    print("\n" + "=" * 70)
    print("Flask Integration Examples")
    print("=" * 70)
    
    print("""
# Token Bucket Flask Decorator
from flask import Flask, jsonify, request
from token_bucket import TokenBucket

app = Flask(__name__)

# Create rate limiters per endpoint or per IP
rate_limiters = {}

def get_rate_limiter(key):
    if key not in rate_limiters:
        rate_limiters[key] = TokenBucket(capacity=10, refill_rate=1.0)
    return rate_limiters[key]

def rate_limit_token_bucket(key_func):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            key = key_func()
            limiter = get_rate_limiter(key)
            
            if not limiter.allow_request():
                return jsonify({
                    'error': 'Rate limit exceeded',
                    'retry_after': 1.0 / limiter.refill_rate
                }), 429
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@app.route('/api/endpoint')
@rate_limit_token_bucket(lambda: request.remote_addr)
def my_endpoint():
    return jsonify({'status': 'success'})


# Leaky Bucket Flask Decorator
from leaky_bucket import LeakyBucket

leaky_limiters = {}

def get_leaky_limiter(key):
    if key not in leaky_limiters:
        leaky_limiters[key] = LeakyBucket(capacity=10, leak_rate=1.0)
    return leaky_limiters[key]

def rate_limit_leaky_bucket(key_func):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            key = key_func()
            limiter = get_leaky_limiter(key)
            
            if not limiter.allow_request():
                return jsonify({
                    'error': 'Rate limit exceeded',
                    'queue_full': True,
                    'retry_after': 1.0 / limiter.leak_rate
                }), 429
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@app.route('/api/endpoint2')
@rate_limit_leaky_bucket(lambda: request.remote_addr)
def my_endpoint2():
    return jsonify({'status': 'success'})
    """)


def performance_comparison():
    """Compare performance of both algorithms"""
    
    print("\n" + "=" * 70)
    print("Performance Comparison")
    print("=" * 70)
    
    iterations = 10000
    
    # Token Bucket performance
    tb = TokenBucket(capacity=100, refill_rate=50.0)
    start = time.time()
    for _ in range(iterations):
        tb.allow_request()
    tb_time = time.time() - start
    
    # Leaky Bucket performance
    lb = LeakyBucket(capacity=100, leak_rate=50.0)
    start = time.time()
    for _ in range(iterations):
        lb.allow_request()
    lb_time = time.time() - start
    
    print(f"\n{iterations} operations:")
    print(f"  Token Bucket: {tb_time:.4f} seconds ({iterations/tb_time:.0f} ops/sec)")
    print(f"  Leaky Bucket: {lb_time:.4f} seconds ({iterations/lb_time:.0f} ops/sec)")
    print(f"  Difference: {abs(tb_time - lb_time):.4f} seconds")


if __name__ == "__main__":
    compare_algorithms()
    flask_integration_example()
    performance_comparison()
    
    print("\n" + "=" * 70)
    print("Use Cases:")
    print("=" * 70)
    print("""
Choose Token Bucket when:
- You need to allow occasional bursts
- Traffic is naturally bursty (e.g., user uploads, batch operations)
- You want better user experience during short spikes
- Example: File upload API, batch processing endpoints

Choose Leaky Bucket when:
- You need constant, predictable output rate
- Protecting downstream services from overload
- You want to smooth out traffic spikes
- Example: Email sending, external API calls, database writes
    """)
    
    print("\n" + "=" * 70)
    print("All demonstrations complete!")
    print("=" * 70)
