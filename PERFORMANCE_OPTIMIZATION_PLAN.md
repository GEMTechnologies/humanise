# AI Humanizer - Performance Optimization Plan

## Current Performance Analysis

### Bottlenecks Identified

#### 1. **Sequential API Calls (PRIMARY BOTTLENECK)** ⚠️
   - **Current:** Advanced mode makes **4 sequential DeepSeek API calls** per text
   - **Timing:** ~30-45 seconds for Advanced mode (4 calls × 7-11s per call)
   - **Impact:** Each pass waits for previous to complete
   - **Location:** `backend/core/humanizer.py` - `_zero_detection_humanize()` method, lines 70-115

#### 2. **Frontend Sequential Variant Generation** ⚠️
   - **Current:** 3 variants generated one-after-another (sequential)
   - **Timing:** ~90-135 seconds for 3 Advanced variants
   - **Location:** `frontend/app/page.tsx` - lines 22-79 (Variant 1, 2, 3 loops)

#### 3. **String Processing in Citation Protector**
   - **Current:** Multiple regex passes + UUID generation for each citation
   - **Impact:** Negligible for normal text, but regex complexity is O(n)

#### 4. **UK Converter Token-by-Token Processing**
   - **Current:** Splits entire text into words, processes each word
   - **Impact:** ~O(n) where n = word count, but fast in practice

#### 5. **Text Chunking for Long Texts**
   - **Current:** Recursive chunking, then processes each chunk sequentially
   - **Timing:** Multiple API calls for long text (>800 chars)

---

## Performance Goals
- **Basic Mode:** <200ms (currently: ~50-200ms) ✓ Already fast
- **Advanced Mode - Single Pass:** <2000ms (currently: 30-45s) - **80% reduction needed**
- **Advanced Mode - 3 Variants:** <5000ms (currently: 90-135s) - **94% reduction needed**

---

## Optimization Plan (Prioritized)

### **TIER 1: CRITICAL (Parallel API Calls)**
These changes will provide **60-70% speedup**

#### 1.1 Parallel API Calls Within Single Humanization
**Problem:** 4 passes run sequentially (Pass 1 → Pass 2 → Pass 3 → Pass 4)
**Solution:** Run independent passes in parallel using `asyncio`

**Implementation Details:**
- Convert `_api_call()` to async (`async def _api_call()`)
- Use `asyncio.gather()` in `_zero_detection_humanize()` to run passes in parallel
- **Dependencies:** Pass 1,2,3,4 are independent - they can all run together
- **Expected Speedup:** 3-4x (4 sequential calls → ~1 batch call time)
- **Risk:** Medium (API rate limits, threading issues)

**Changes needed:**
```
backend/main.py: Make endpoint async-aware
backend/core/humanizer.py:
  - Convert _api_call() to async (use aiohttp instead of requests)
  - Convert _zero_detection_humanize() to async
  - Use asyncio.gather() for parallel passes
```

#### 1.2 Parallel Chunk Processing
**Problem:** If text >800 chars, chunks are processed sequentially
**Solution:** Process all chunks in parallel when there are multiple

**Expected Speedup:** 2-4x depending on chunk count

---

### **TIER 2: HIGH (Frontend Parallel Variant Generation)**
These changes will provide **20-30% speedup** on top of TIER 1

#### 2.1 Parallel Fetch Requests for 3 Variants
**Problem:** Frontend makes 3 sequential fetch calls for variants
**Solution:** Use `Promise.all()` to fetch all 3 variants in parallel

**Changes needed:**
```
frontend/app/page.tsx:
  - Replace sequential fetch blocks with Promise.all()
  - Update loading state management for parallel requests
```

**Expected Speedup:** 2.5-3x (3 sequential → ~1 call time)

---

### **TIER 3: MEDIUM (Optimize Inference Parameters)**
These changes will provide **5-15% speedup**

#### 3.1 Reduce max_tokens Parameter
**Current:** `max_tokens=1024`
**Problem:** May be overkill for humanization task
**Solution:** Reduce to `max_tokens=512` with careful testing
**Risk:** Output truncation if text is long
**Expected Speedup:** 5-10%

#### 3.2 Optimize Temperature/Top-P Settings
**Current:** Mix of temp 1.0, 0.95, frequency/presence penalties
**Problem:** Higher temperature = slower inference
**Solution:** Test balanced settings that maintain quality with faster inference
**Expected Speedup:** 2-5%

#### 3.3 Implement Caching Layer
**Problem:** Same text processed multiple times = redundant API calls
**Solution:** Add Redis caching for API responses
**Expected Speedup:** 10-95% (on repeated queries)
**Risk:** Low (optional feature)

---

### **TIER 4: OPTIONAL (Lower Priority)**
These provide minor improvements

#### 4.1 Batch API Calls
**Note:** DeepSeek doesn't support batch processing in real-time, so low priority

#### 4.2 Pre-tokenize Input
**Problem:** API does tokenization internally
**Solution:** Count tokens client-side to reject oversized inputs early

#### 4.3 Streaming Responses
**Problem:** Wait for full response before returning
**Solution:** Stream back chunks as they arrive (partial results)
**Risk:** High complexity, requires UI redesign

---

## Implementation Roadmap

### **Phase 1: Async API Calls** (40-60 minutes)
1. Install `aiohttp` 
2. Convert `_api_call()` to async
3. Convert main humanizer methods to async
4. Update FastAPI endpoint to use async
5. Test Basic + Advanced modes
6. **Expected Result:** 3-4x faster Advanced mode (~8-12s per pass)

### **Phase 2: Parallel Variant Generation** (20-30 minutes)
1. Update frontend fetch logic to use Promise.all()
2. Fix loading/error state handling
3. Test parallel requests
4. **Expected Result:** 2.5-3x faster multi-variant generation

### **Phase 3: Caching Layer** (30-40 minutes)
1. Add Redis integration (optional docker setup)
2. Cache API responses with TTL
3. Add cache invalidation logic
4. **Expected Result:** 0-95% faster on repeated queries

### **Phase 4: Parameter Optimization** (15-20 minutes)
1. Test reduced `max_tokens` values
2. Benchmark quality vs speed
3. Adjust temperature/penalty settings
4. **Expected Result:** 5-15% additional speedup

---

## Expected Final Results

| Scenario | Current | Optimized | Speedup |
|----------|---------|-----------|---------|
| Basic Mode | 100ms | 100ms | 1x ✓ |
| Advanced Mode (1 text) | 35-45s | 8-12s | **3-4x** |
| Advanced Mode (3 variants) | 120-150s | 25-40s | **3-5x** |
| With Caching (repeat query) | 120-150s | 1-2s | **60-100x** |

---

## Risks & Mitigation

| Risk | Likelihood | Mitigation |
|------|-----------|-----------|
| DeepSeek API rate limits | Medium | Add request queuing, exponential backoff |
| Async threading issues | Low | Use proper async context, test thoroughly |
| Output quality degradation | Low | Maintain same prompts, same temperature |
| Redis dependency | Low | Make caching optional, fallback to direct API |

---

## Testing Strategy

1. **Benchmark current:** Run timing tests before any changes
2. **Phase-by-phase validation:** Test each phase in isolation
3. **Quality verification:** Ensure AI detection scores unchanged
4. **Load testing:** Test with concurrent requests
5. **Edge cases:** Test with very long/short text, special characters

---

## Dependencies to Add

```
aiohttp>=3.9.0        # Async HTTP client for parallel API calls
redis>=5.0.0          # Caching (optional)
```

---

## Decision Points for User Approval

1. **Should we implement Phase 1-2 together?** (Recommended for max impact)
2. **Should we implement caching?** (Adds complexity but huge benefit for repeated queries)
3. **Should we reduce max_tokens?** (Need careful testing to avoid truncation)
4. **What's the acceptable minimum response time?** (Affects whether streaming is needed)

