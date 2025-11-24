#!/usr/bin/env python3
"""
Download BGE-M3 Model Script
Pre-downloads the embedding model using the official FlagEmbedding implementation.
"""
from FlagEmbedding import BGEM3FlagModel
import config

print("=" * 70)
print("📥 DOWNLOADING BGE-M3 MODEL")
print("=" * 70)
print(f"\nModel: {config.EMBEDDING_MODEL}")
print(f"Size: ~2.27 GB (this will take a while...)")
print("\n⚠️  This is a ONE-TIME download. The model will be cached for future use.\n")

try:
    print("Starting download using official BGEM3FlagModel...")
    model = BGEM3FlagModel(
        config.EMBEDDING_MODEL,
        use_fp16=True  # Speeds up computation
    )
    print("\n✅ Model downloaded successfully!")
    print(f"💾 Model is now cached and ready for indexing.")
    
    # Test encoding
    print("\n🧪 Testing encoding...")
    test_result = model.encode(["مرحبا"], batch_size=1, max_length=8192)
    print(f"✅ Encoding test passed. Embedding dimension: {len(test_result['dense_vecs'][0])}")
except Exception as e:
    print(f"\n❌ Download failed: {e}")
    print("\n💡 Troubleshooting:")
    print("   1. Check your internet connection")
    print("   2. Try again later (HuggingFace servers may be slow)")
    print("   3. Consider using a VPN if download speeds are very slow")
    exit(1)
