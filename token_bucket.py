"""
Token Bucket Rate Limiting Algorithm Implementation

The Token Bucket algorithm allows for bursty traffic while maintaining an average rate.
- Tokens are added to a bucket at a fixed rate
- Each request consumes one token
- If no tokens are available, the request is rejected or delayed
- The bucket has a maximum capacity to prevent unlimited accumulation
"""

import time
import threading


class TokenBucket:
    """
    Token Bucket Rate Limiter
    
    Args:
        capacity: Maximum number of tokens in the bucket
        refill_rate: Number of tokens added per second
    """
    
    def __init__(self, capacity: int, refill_rate: float):
        self.capacity = capacity
        self.refill_rate = refill_rate
        self.tokens = capacity
        self.last_refill_time = time.time()
        self.lock = threading.Lock()
    
    def _refill(self):
        """Refill tokens based on time elapsed since last refill"""
        now = time.time()
        time_passed = now - self.last_refill_time
        tokens_to_add = time_passed * self.refill_rate
        
        self.tokens = min(self.capacity, self.tokens + tokens_to_add)
        self.last_refill_time = now
    
    def allow_request(self, tokens_needed: int = 1) -> bool:
        """
        Check if request can be allowed
        
        Args:
            tokens_needed: Number of tokens required for this request
            
        Returns:
            True if request is allowed, False otherwise
        """
        with self.lock:
            self._refill()
            
            if self.tokens >= tokens_needed:
                self.tokens -= tokens_needed
                return True
            return False
    
    def wait_for_token(self, tokens_needed: int = 1, timeout: float = None):
        """
        Wait until tokens are available
        
        Args:
            tokens_needed: Number of tokens required
            timeout: Maximum time to wait (None = wait indefinitely)
            
        Returns:
            True if tokens acquired, False if timeout
        """
        start_time = time.time()
        
        while True:
            if self.allow_request(tokens_needed):
                return True
            
            if timeout and (time.time() - start_time) >= timeout:
                return False
            
            # Calculate wait time until next token
            with self.lock:
                tokens_needed_for_request = tokens_needed - self.tokens
                if tokens_needed_for_request > 0:
                    wait_time = tokens_needed_for_request / self.refill_rate
                    time.sleep(min(wait_time, 0.1))  # Sleep in small intervals
    
    def get_available_tokens(self) -> float:
        """Get current number of available tokens"""
        with self.lock:
            self._refill()
            return self.tokens
    
    def reset(self):
        """Reset the bucket to full capacity"""
        with self.lock:
            self.tokens = self.capacity
            self.last_refill_time = time.time()


# Example usage and demonstration
if __name__ == "__main__":
    print("=" * 60)
    print("Token Bucket Rate Limiter Demonstration")
    print("=" * 60)
    
    # Create a token bucket with 10 token capacity, refilling at 2 tokens/second
    limiter = TokenBucket(capacity=10, refill_rate=2.0)
    
    print(f"\nConfiguration:")
    print(f"  Capacity: 10 tokens")
    print(f"  Refill Rate: 2 tokens/second")
    print(f"  Initial tokens: {limiter.get_available_tokens():.2f}")
    
    print("\n" + "-" * 60)
    print("Test 1: Burst of 10 requests (should all succeed)")
    print("-" * 60)
    
    for i in range(10):
        if limiter.allow_request():
            print(f"Request {i+1}: ✓ Allowed (Tokens remaining: {limiter.get_available_tokens():.2f})")
        else:
            print(f"Request {i+1}: ✗ Rejected (Tokens remaining: {limiter.get_available_tokens():.2f})")
    
    print("\n" + "-" * 60)
    print("Test 2: Additional request (should be rejected - bucket empty)")
    print("-" * 60)
    
    if limiter.allow_request():
        print(f"Request 11: ✓ Allowed")
    else:
        print(f"Request 11: ✗ Rejected (No tokens available)")
    
    print("\n" + "-" * 60)
    print("Test 3: Wait 2 seconds for refill, then make request")
    print("-" * 60)
    
    print("Waiting 2 seconds...")
    time.sleep(2)
    print(f"Tokens after 2 seconds: {limiter.get_available_tokens():.2f}")
    
    if limiter.allow_request():
        print(f"Request 12: ✓ Allowed (Tokens remaining: {limiter.get_available_tokens():.2f})")
    else:
        print(f"Request 12: ✗ Rejected")
    
    print("\n" + "-" * 60)
    print("Test 4: Wait for token with timeout")
    print("-" * 60)
    
    limiter.reset()
    
    # Consume all tokens
    for _ in range(10):
        limiter.allow_request()
    
    print(f"All tokens consumed: {limiter.get_available_tokens():.2f}")
    print("Waiting for token (5 second timeout)...")
    
    start = time.time()
    if limiter.wait_for_token(timeout=5):
        elapsed = time.time() - start
        print(f"✓ Token acquired after {elapsed:.2f} seconds")
    else:
        print(f"✗ Timeout reached")
    
    print("\n" + "=" * 60)
    print("Demonstration Complete!")
    print("=" * 60)
