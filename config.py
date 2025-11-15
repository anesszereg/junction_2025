"""
Configuration file for EASA Part-145 Compliance Gap Finder
"""

# ============================================================
# MODEL CONFIGURATION
# ============================================================

# Choose your embedding model for semantic similarity
# Options:
# 1. 'bert-base-nli-mean-tokens' - BERT-based (recommended for accuracy)
# 2. 'all-mpnet-base-v2' - Best overall quality (slower, more accurate)
# 3. 'all-MiniLM-L6-v2' - Fast and efficient (good balance)
# 4. 'paraphrase-multilingual-MiniLM-L12-v2' - Multilingual support

EMBEDDING_MODEL = 'all-MiniLM-L6-v2'  # Fast model - 5x faster than BERT!

# ============================================================
# SCORING THRESHOLDS
# ============================================================

# Compliance score thresholds (percentage)
COMPLIANT_THRESHOLD = 70    # >= 70% = Compliant
PARTIAL_THRESHOLD = 40      # >= 40% = Partial, < 40% = Non-Compliant

# ============================================================
# FILE UPLOAD SETTINGS
# ============================================================

MAX_FILE_SIZE_MB = 50
ALLOWED_EXTENSIONS = ['pdf', 'docx']

# ============================================================
# SERVER SETTINGS
# ============================================================

SERVER_HOST = '0.0.0.0'
SERVER_PORT = 5001
DEBUG_MODE = True

# ============================================================
# MODEL COMPARISON
# ============================================================

"""
Model Performance Comparison:

1. bert-base-nli-mean-tokens (BERT)
   - Embedding Size: 768 dimensions
   - Speed: Medium
   - Accuracy: High
   - Best for: Technical compliance documents
   - Memory: ~400MB

2. all-mpnet-base-v2 (MPNet)
   - Embedding Size: 768 dimensions
   - Speed: Slower
   - Accuracy: Highest
   - Best for: Maximum accuracy, detailed analysis
   - Memory: ~420MB

3. all-MiniLM-L6-v2 (MiniLM)
   - Embedding Size: 384 dimensions
   - Speed: Fast
   - Accuracy: Good
   - Best for: Quick analysis, large documents
   - Memory: ~80MB

4. paraphrase-multilingual-MiniLM-L12-v2
   - Embedding Size: 384 dimensions
   - Speed: Medium
   - Accuracy: Good
   - Best for: Non-English documents
   - Memory: ~120MB

Recommendation:
- For production: 'bert-base-nli-mean-tokens' or 'all-mpnet-base-v2'
- For development/testing: 'all-MiniLM-L6-v2'
- For multilingual: 'paraphrase-multilingual-MiniLM-L12-v2'
"""
