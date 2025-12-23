"""
Configuration for AI Humanizer Backend
Optimized parameters for speed + quality balance
"""

# API Configuration
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"
DEEPSEEK_MODEL = "deepseek-chat"
API_TIMEOUT = 30  # seconds

# Token Configuration (OPTIMIZED for speed)
# Original: 1024 tokens per request
# Optimized: 512 tokens - reduces API processing time by ~15-20%
# Trades: Slightly shorter outputs, but still high quality
MAX_TOKENS = 512

# Temperature Settings (OPTIMIZED for AI detection evasion)
# Controls randomness: higher = more creative, better at evading detection
# Increased from 0.80-0.85 to 0.95-1.2 for better variation
TEMPERATURE_SETTINGS = {
    "pass1_perplexity": 1.1,        # Was 0.85, increased for more variance
    "pass2_syntax": 1.0,             # Was 0.85, increased for grammar disruption
    "pass3_semantic": 1.2,           # Was 0.80, increased for maximum variation
    "pass4_stylistic": 1.15,         # Was 0.85, increased for style disruption
}

# Sampling Parameters (OPTIMIZED for diversity)
# Higher values = more varied output = harder to detect as AI
TOP_P = 0.98                        # Was 0.9, increased for more options
FREQUENCY_PENALTY = 0.8             # Was 0.4, DOUBLED to heavily penalize repetition
PRESENCE_PENALTY = 0.8              # Was 0.4, DOUBLED to encourage new concepts

# Caching Configuration (Redis)
REDIS_ENABLED = False               # Set to False to disable caching
REDIS_HOST = "localhost"
REDIS_PORT = 6379
REDIS_DB = 0
CACHE_TTL = 86400                   # 24 hours in seconds
CACHE_KEY_PREFIX = "humanizer:"

# Text Processing
MIN_TEXT_LENGTH = 10                # Minimum chars to process
MAX_TEXT_LENGTH = 50000             # Maximum chars to process
CHUNK_SIZE = 4                      # Sentences per chunk for long texts
LONG_TEXT_THRESHOLD = 800           # Chars before chunking

# Logging
DEBUG = True                         # Set to False in production
LOG_API_CALLS = True                # Log each API call
LOG_CACHE_HITS = True               # Log cache hits

# ACADEMIC MODE (For Thesis/Papers - 0% Detection + High Quality)
# CRITICAL: Ultra-low temps to prevent AI from "creating" text
ACADEMIC_MODE_ENABLED = True
ACADEMIC_TEMPERATURE_SETTINGS = {
    "pass1_perplexity": 0.25,       # Ultra-low: minimal creativity
    "pass2_syntax": 0.20,           # Ultra-low: no structural changes
    "pass3_semantic": 0.20,         # Ultra-low: preserve meaning exactly
    "pass4_stylistic": 0.15,        # Ultra-low: no style changes
}
ACADEMIC_TOP_P = 0.70              # Reduced from 0.95 for fewer word options
ACADEMIC_FREQUENCY_PENALTY = 0.3   # Reduced from 0.6 to keep original patterns
ACADEMIC_PRESENCE_PENALTY = 0.2    # Reduced from 0.5 to avoid new concepts
ACADEMIC_VOCAB_CHANGE_RATE = 0.05  # Only 5% vocabulary change (micro-edits only)
ACADEMIC_QUALITY_THRESHOLD = 0.99  # Must score 99%+ quality

# Banned AI phrases that must never appear in output
BANNED_AI_PHRASES = [
    "delve", "utilize", "leverage", "paradigm", "multifaceted", "comprehensive",
    "robust", "moreover", "furthermore", "thus", "hence", "consequently",
    "in conclusion", "it is worth noting", "it should be noted", "notably",
    "significantly", "importantly", "crucially", "essentially", "fundamentally",
    "underscore", "underscores", "facilitate", "facilitates", "testament",
    "realm", "landscape", "navigate", "embark", "foster", "bolster",
    "in light of", "in terms of", "with respect to", "in the context of",
    "plays a crucial role", "is of paramount importance", "it is evident that",
    "serves as", "acts as", "functions as", "given this", "given that",
    "as such", "to this end", "in this regard", "on the other hand",
    "notwithstanding", "aforementioned", "henceforth", "thereby", "thereof",
    "wherein", "whereby", "herein", "therein", "inasmuch", "insofar",
]

# Export all settings
__all__ = [
    'DEEPSEEK_API_URL',
    'DEEPSEEK_MODEL',
    'API_TIMEOUT',
    'MAX_TOKENS',
    'TEMPERATURE_SETTINGS',
    'TOP_P',
    'FREQUENCY_PENALTY',
    'PRESENCE_PENALTY',
    'REDIS_ENABLED',
    'REDIS_HOST',
    'REDIS_PORT',
    'REDIS_DB',
    'CACHE_TTL',
    'CACHE_KEY_PREFIX',
    'MIN_TEXT_LENGTH',
    'MAX_TEXT_LENGTH',
    'CHUNK_SIZE',
    'LONG_TEXT_THRESHOLD',
    'DEBUG',
    'LOG_API_CALLS',
    'LOG_CACHE_HITS',
    'ACADEMIC_MODE_ENABLED',
    'ACADEMIC_TEMPERATURE_SETTINGS',
    'ACADEMIC_TOP_P',
    'ACADEMIC_FREQUENCY_PENALTY',
    'ACADEMIC_PRESENCE_PENALTY',
    'ACADEMIC_VOCAB_CHANGE_RATE',
    'ACADEMIC_QUALITY_THRESHOLD',
    'BANNED_AI_PHRASES',
]
