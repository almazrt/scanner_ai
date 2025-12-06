#!/usr/bin/env python3
"""
Verification script to check that all dependencies are installed correctly.
"""

import sys
import subprocess

def check_python_version():
    """Check that Python version is sufficient."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python version too old: {version.major}.{version.minor}")
        return False
    print(f"✅ Python version OK: {version.major}.{version.minor}")
    return True

def check_package_installed(package_name, import_name=None):
    """Check that a package is installed."""
    if import_name is None:
        import_name = package_name
    
    try:
        __import__(import_name)
        print(f"✅ {package_name} is installed")
        return True
    except ImportError:
        print(f"❌ {package_name} is not installed")
        return False

def check_required_packages():
    """Check that all required packages are installed."""
    required_packages = [
        ("langchain", None),
        ("langchain-core", "langchain_core"),
        ("langchain-ollama", "langchain_ollama"),
        ("python-dotenv", "dotenv"),
        ("httpx", None),
        ("requests", None)
    ]
    
    all_good = True
    for package_name, import_name in required_packages:
        if not check_package_installed(package_name, import_name):
            all_good = False
    
    return all_good

def main():
    """Run all verification checks."""
    print("Verifying Scanner AI Agent installation...\n")
    
    checks = [
        ("Python Version", check_python_version),
        ("Required Packages", check_required_packages)
    ]
    
    passed = 0
    failed = 0
    
    for name, check in checks:
        print(f"\nChecking {name}...")
        try:
            if check():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ {name} check failed with exception: {e}")
            failed += 1
    
    print(f"\n{'='*50}")
    print(f"Installation verification: {passed} passed, {failed} failed")
    
    if failed == 0:
        print("🎉 All checks passed! The Scanner AI Agent is ready to use.")
        return 0
    else:
        print("❌ Some checks failed. Please install missing dependencies.")
        return 1

if __name__ == "__main__":
    exit(main())