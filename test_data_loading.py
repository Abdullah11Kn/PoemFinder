"""
Test DataManager and Architecture Fixes
"""
import sys
import time
import psutil
import os
from data_manager import data_manager
from csv_indexer import PoemsIndexer
from hybrid_search import HybridSearchEngine

def get_memory_usage():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / 1024 / 1024  # MB

def test_singleton_behavior():
    print("🧪 Testing DataManager Singleton...")
    
    initial_mem = get_memory_usage()
    print(f"Initial Memory: {initial_mem:.2f} MB")
    
    # Accessing data_manager.df should trigger load
    start_time = time.time()
    df1 = data_manager.df
    load_time = time.time() - start_time
    
    mem_after_load = get_memory_usage()
    print(f"Memory after 1st load: {mem_after_load:.2f} MB")
    print(f"Load time: {load_time:.2f}s")
    print(f"Rows: {len(df1)}")
    
    # Accessing again should be instant and no memory spike
    start_time = time.time()
    df2 = data_manager.df
    access_time = time.time() - start_time
    
    mem_after_access = get_memory_usage()
    print(f"Memory after 2nd access: {mem_after_access:.2f} MB")
    print(f"Access time: {access_time:.4f}s")
    
    assert df1 is df2, "DataManager is not returning the same DataFrame instance!"
    assert access_time < 0.1, "Subsequent access should be instant"
    
    print("✅ Singleton behavior verified")

def test_integration():
    print("\n🧪 Testing Component Integration...")
    
    # Test CSV Indexer
    print("Initializing PoemsIndexer...")
    indexer = PoemsIndexer()
    assert len(indexer.poets) > 0, "Indexer failed to extract poets"
    print(f"Indexer found {len(indexer.poets)} poets")
    
    # Test Hybrid Search Engine
    print("Initializing HybridSearchEngine...")
    # Disable BM25 for quick test, or enable to test that too
    engine = HybridSearchEngine(enable_bm25=False) 
    assert len(engine.df) > 0, "Hybrid engine failed to access data"
    print("✅ Component integration verified")

if __name__ == "__main__":
    try:
        test_singleton_behavior()
        test_integration()
        print("\n✨ All architecture tests passed!")
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)
