#!/usr/bin/env python3
"""
Test script to verify the Scanner AI Agent can be imported and initialized.
"""

def test_imports():
    """Test that all required modules can be imported."""
    try:
        from main import ScannerAPIClient, analyze_content, get_existing_categories
        from main import create_new_category, save_processed_data
        from main import create_category_hierarchy, process_file_content
        from callbacks import RequestLoggingHandler
        from http_logger import logged_send
        print("✅ All imports successful")
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_api_client():
    """Test that the API client can be instantiated."""
    try:
        from main import ScannerAPIClient
        client = ScannerAPIClient()
        print("✅ API Client instantiation successful")
        return True
    except Exception as e:
        print(f"❌ API Client instantiation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests."""
    print("Running Scanner AI Agent tests...\n")
    
    tests = [
        test_imports,
        test_api_client
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ Test {test.__name__} failed with exception: {e}")
            failed += 1
    
    print(f"\n{'='*50}")
    print(f"Tests completed: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("🎉 All tests passed!")
        return 0
    else:
        print("❌ Some tests failed.")
        return 1

if __name__ == "__main__":
    exit(main())