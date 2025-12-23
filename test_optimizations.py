#!/usr/bin/env python
"""
Quick Test Script for Performance Optimizations
Tests all 4 phases: Async, Parallel, Caching, Params
"""

import asyncio
import aiohttp
import json
import time
from typing import Dict, List

API_BASE = "http://localhost:8000"
TEST_TEXT = "Furthermore, this demonstrates the importance of comprehensive analysis. Additionally, the methodology employed shows significant results."

class TestRunner:
    def __init__(self):
        self.results = []
    
    async def test_basic_mode(self):
        """Test 1: Basic mode (should be ~100ms)"""
        print("\n" + "="*60)
        print("TEST 1: Basic Mode")
        print("="*60)
        
        start = time.time()
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{API_BASE}/api/humanize",
                json={"text": TEST_TEXT, "mode": "Basic"}
            ) as resp:
                data = await resp.json()
                elapsed = time.time() - start
        
        print(f"✅ Completed in {elapsed:.2f}s")
        print(f"Output: {data['humanized_text'][:100]}...")
        self.results.append({
            "test": "Basic Mode",
            "time": elapsed,
            "status": "PASS" if elapsed < 1.0 else "SLOW"
        })
        return elapsed
    
    async def test_advanced_single(self):
        """Test 2: Advanced mode single text (should be ~8-12s)"""
        print("\n" + "="*60)
        print("TEST 2: Advanced Mode (Single)")
        print("="*60)
        
        start = time.time()
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{API_BASE}/api/humanize",
                json={"text": TEST_TEXT, "mode": "Advanced"}
            ) as resp:
                data = await resp.json()
                elapsed = time.time() - start
        
        print(f"✅ Completed in {elapsed:.2f}s")
        print(f"Output: {data['humanized_text'][:100]}...")
        self.results.append({
            "test": "Advanced (Single)",
            "time": elapsed,
            "status": "PASS" if 8 <= elapsed <= 15 else f"SLOW ({elapsed:.1f}s)"
        })
        return elapsed
    
    async def test_advanced_3_variants(self):
        """Test 3: Advanced mode 3 variants parallel (should be ~8-15s)"""
        print("\n" + "="*60)
        print("TEST 3: Advanced Mode (3 Parallel Variants)")
        print("="*60)
        
        start = time.time()
        
        # Create 3 requests
        async with aiohttp.ClientSession() as session:
            tasks = [
                session.post(
                    f"{API_BASE}/api/humanize",
                    json={"text": TEST_TEXT, "mode": "Advanced"}
                )
                for _ in range(3)
            ]
            
            responses = await asyncio.gather(*tasks)
            data_list = [await resp.json() for resp in responses]
            elapsed = time.time() - start
        
        for i, data in enumerate(data_list):
            print(f"✅ Variant {i+1}: {data['humanized_text'][:50]}...")
        
        print(f"Total time: {elapsed:.2f}s")
        expected_time = 10  # With optimization should be ~8-15s
        status = "PASS" if elapsed <= 20 else f"SLOW ({elapsed:.1f}s)"
        self.results.append({
            "test": "Advanced (3 Parallel)",
            "time": elapsed,
            "status": status
        })
        return elapsed
    
    async def test_cache_hit(self):
        """Test 4: Cache hit on repeated query (should be <2s)"""
        print("\n" + "="*60)
        print("TEST 4: Cache Hit (Repeated Query)")
        print("="*60)
        
        # First request (cache miss)
        print("First request (cache miss)...")
        start1 = time.time()
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{API_BASE}/api/humanize",
                json={"text": TEST_TEXT, "mode": "Advanced"}
            ) as resp:
                data1 = await resp.json()
                elapsed1 = time.time() - start1
        
        print(f"   Completed in {elapsed1:.2f}s (cache miss expected)")
        
        # Second request (cache hit)
        print("Second request (cache hit expected)...")
        start2 = time.time()
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{API_BASE}/api/humanize",
                json={"text": TEST_TEXT, "mode": "Advanced"}
            ) as resp:
                data2 = await resp.json()
                elapsed2 = time.time() - start2
        
        print(f"   Completed in {elapsed2:.2f}s")
        print(f"✅ Cache speedup: {elapsed1/elapsed2:.1f}x faster on repeat")
        
        # Verify both return same result
        same = data1["humanized_text"] == data2["humanized_text"]
        print(f"✅ Both requests returned identical result: {same}")
        
        self.results.append({
            "test": "Cache Hit",
            "time": elapsed2,
            "status": "PASS" if elapsed2 < 2.0 else f"SLOW ({elapsed2:.1f}s)"
        })
        return elapsed2
    
    async def test_cache_stats(self):
        """Test 5: Check cache statistics endpoint"""
        print("\n" + "="*60)
        print("TEST 5: Cache Statistics")
        print("="*60)
        
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{API_BASE}/cache/stats") as resp:
                data = await resp.json()
        
        print(f"Cache enabled: {data['enabled']}")
        stats = data['statistics']
        print(f"Hits: {stats['hits']}")
        print(f"Misses: {stats['misses']}")
        print(f"Hit rate: {stats['hit_rate']}")
        
        self.results.append({
            "test": "Cache Stats",
            "time": 0,
            "status": "PASS"
        })
    
    async def test_health_check(self):
        """Test 6: Health check with cache status"""
        print("\n" + "="*60)
        print("TEST 6: Health Check")
        print("="*60)
        
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{API_BASE}/health") as resp:
                data = await resp.json()
        
        print(f"Status: {data['status']}")
        print(f"Cache enabled: {data['cache_enabled']}")
        print(f"Cache healthy: {data['cache_healthy']}")
        
        self.results.append({
            "test": "Health Check",
            "time": 0,
            "status": "PASS"
        })
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*60)
        print("TEST SUMMARY")
        print("="*60)
        
        for result in self.results:
            test_name = result['test']
            time_str = f"{result['time']:.2f}s" if result['time'] > 0 else "N/A"
            status = result['status']
            
            icon = "✅" if status == "PASS" else "⚠️" if "SLOW" in status else "❌"
            print(f"{icon} {test_name:<25} {time_str:>10} {status}")
    
    async def run_all(self):
        """Run all tests"""
        print("\n" + "🚀"*30)
        print("AI HUMANIZER PERFORMANCE TEST SUITE")
        print("Testing Phases 1-4: Async, Parallel, Caching, Optimization")
        print("🚀"*30)
        
        try:
            await self.test_basic_mode()
            await self.test_advanced_single()
            await self.test_advanced_3_variants()
            await self.test_cache_hit()
            await self.test_cache_stats()
            await self.test_health_check()
            
            self.print_summary()
            
        except Exception as e:
            print(f"❌ ERROR: {e}")
            print("\nMake sure backend is running: python main.py")
            return False
        
        return True

async def main():
    runner = TestRunner()
    success = await runner.run_all()
    return success

if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)
