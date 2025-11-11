"""
Leaky Bucket Rate Limiting Algorithm Implementation

The Leaky Bucket algorithm processes requests at a constant rate, like water leaking from a bucket.
- Requests are added to a queue (bucket)
- Requests are processed at a fixed rate
- If the bucket is full, new requests are rejected
- Ensures smooth, constant output rate regardless of input rate
"""

import time
import threading
from collections import deque


class LeakyBucket:
    """
    Leaky Bucket Rate Limiter
    
    Args:
        capacity: Maximum number of requests the bucket can hold
        leak_rate: Number of requests processed per second
    """
    
    def __init__(self, capacity: int, leak_rate: float):
        self.capacity = capacity
        self.leak_rate = leak_rate
        self.queue = deque()
        self.last_leak_time = time.time()
        self.lock = threading.Lock()
    
    def _leak(self):
        """Process (leak) requests based on time elapsed"""
        now = time.time()
        time_passed = now - self.last_leak_time
        requests_to_leak = int(time_passed * self.leak_rate)
        
        if requests_to_leak > 0:
            # Remove leaked requests from queue
            leaked = min(requests_to_leak, len(self.queue))
            for _ in range(leaked):
                if self.queue:
                    self.queue.popleft()
            
            self.last_leak_time = now
    
    def allow_request(self) -> bool:
        """
        Check if request can be added to the bucket
        
        Returns:
            True if request is allowed, False if bucket is full
        """
        with self.lock:
            self._leak()
            
            if len(self.queue) < self.capacity:
                self.queue.append(time.time())
                return True
            return False
    
    def get_queue_size(self) -> int:
        """Get current number of requests in the bucket"""
        with self.lock:
            self._leak()
            return len(self.queue)
    
    def get_available_space(self) -> int:
        """Get available space in the bucket"""
        return self.capacity - self.get_queue_size()
    
    def reset(self):
        """Clear all requests from the bucket"""
        with self.lock:
            self.queue.clear()
            self.last_leak_time = time.time()
    
    def wait_for_space(self, timeout: float = None) -> bool:
        """
        Wait until space is available in the bucket
        
        Args:
            timeout: Maximum time to wait (None = wait indefinitely)
            
        Returns:
            True if space available, False if timeout
        """
        start_time = time.time()
        
        while True:
            if self.allow_request():
                return True
            
            if timeout and (time.time() - start_time) >= timeout:
                return False
            
            # Calculate wait time until next leak
            with self.lock:
                if len(self.queue) >= self.capacity:
                    wait_time = 1.0 / self.leak_rate
                    time.sleep(min(wait_time, 0.1))


class LeakyBucketWithProcessing(LeakyBucket):
    """
    Extended Leaky Bucket that actually processes requests at a constant rate
    Useful for scenarios where you want to control processing rate
    """
    
    def __init__(self, capacity: int, leak_rate: float, process_func=None):
        super().__init__(capacity, leak_rate)
        self.process_func = process_func or (lambda x: None)
        self.processing = False
        self.processor_thread = None
    
    def start_processing(self):
        """Start processing requests at the leak rate"""
        if not self.processing:
            self.processing = True
            self.processor_thread = threading.Thread(target=self._process_loop, daemon=True)
            self.processor_thread.start()
    
    def stop_processing(self):
        """Stop processing requests"""
        self.processing = False
        if self.processor_thread:
            self.processor_thread.join()
    
    def _process_loop(self):
        """Continuously process requests at the leak rate"""
        interval = 1.0 / self.leak_rate
        
        while self.processing:
            with self.lock:
                if self.queue:
                    request = self.queue.popleft()
                    # Process outside the lock to avoid blocking
                    try:
                        self.process_func(request)
                    except Exception as e:
                        print(f"Error processing request: {e}")
            
            time.sleep(interval)


# Example usage and demonstration
if __name__ == "__main__":
    print("=" * 60)
    print("Leaky Bucket Rate Limiter Demonstration")
    print("=" * 60)
    
    # Create a leaky bucket with 5 request capacity, leaking at 2 requests/second
    limiter = LeakyBucket(capacity=5, leak_rate=2.0)
    
    print(f"\nConfiguration:")
    print(f"  Capacity: 5 requests")
    print(f"  Leak Rate: 2 requests/second")
    print(f"  Initial queue size: {limiter.get_queue_size()}")
    
    print("\n" + "-" * 60)
    print("Test 1: Add 5 requests (fill the bucket)")
    print("-" * 60)
    
    for i in range(5):
        if limiter.allow_request():
            print(f"Request {i+1}: ✓ Added (Queue size: {limiter.get_queue_size()}, Available: {limiter.get_available_space()})")
        else:
            print(f"Request {i+1}: ✗ Rejected (Bucket full)")
    
    print("\n" + "-" * 60)
    print("Test 2: Try to add another request (should be rejected)")
    print("-" * 60)
    
    if limiter.allow_request():
        print(f"Request 6: ✓ Added")
    else:
        print(f"Request 6: ✗ Rejected (Bucket is full, queue size: {limiter.get_queue_size()})")
    
    print("\n" + "-" * 60)
    print("Test 3: Wait 1 second for leak, then add request")
    print("-" * 60)
    
    print("Waiting 1 second for leak...")
    time.sleep(1)
    print(f"Queue size after 1 second: {limiter.get_queue_size()} (2 requests leaked)")
    
    if limiter.allow_request():
        print(f"Request 7: ✓ Added (Queue size: {limiter.get_queue_size()})")
    else:
        print(f"Request 7: ✗ Rejected")
    
    print("\n" + "-" * 60)
    print("Test 4: Wait for space with timeout")
    print("-" * 60)
    
    limiter.reset()
    
    # Fill the bucket
    for _ in range(5):
        limiter.allow_request()
    
    print(f"Bucket full: {limiter.get_queue_size()} requests")
    print("Waiting for space (3 second timeout)...")
    
    start = time.time()
    if limiter.wait_for_space(timeout=3):
        elapsed = time.time() - start
        print(f"✓ Space available after {elapsed:.2f} seconds")
        print(f"  Queue size: {limiter.get_queue_size()}")
    else:
        print(f"✗ Timeout reached")
    
    print("\n" + "-" * 60)
    print("Test 5: Leaky Bucket with Processing")
    print("-" * 60)
    
    def process_request(request):
        print(f"  Processing request from {time.ctime(request)}")
    
    processor = LeakyBucketWithProcessing(capacity=5, leak_rate=2.0, process_func=process_request)
    processor.start_processing()
    
    print("Adding 8 requests...")
    for i in range(8):
        if processor.allow_request():
            print(f"Request {i+1}: ✓ Added to queue")
        else:
            print(f"Request {i+1}: ✗ Rejected")
        time.sleep(0.2)
    
    print("\nProcessing requests at 2 req/sec...")
    time.sleep(3)
    
    processor.stop_processing()
    print(f"Final queue size: {processor.get_queue_size()}")
    
    print("\n" + "=" * 60)
    print("Demonstration Complete!")
    print("=" * 60)
