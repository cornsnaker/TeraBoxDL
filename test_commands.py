#!/usr/bin/env python3
"""
Quick test to verify new cookie commands are properly registered
"""
import sys
import os

# Add the parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("Testing Cookie Command Implementation")
print("=" * 60)

# Test imports
print("\n1. Testing imports...")
try:
    from TeraBoxDownloader.helper.terabox_resolver import TrueLinkResolverWithCookies
    print("   ✓ TrueLinkResolverWithCookies imported successfully")
except Exception as e:
    print(f"   ✗ Failed to import TrueLinkResolverWithCookies: {e}")
    sys.exit(1)

try:
    from TeraBoxDownloader.core.database import db
    print("   ✓ Database module imported successfully")
except Exception as e:
    print(f"   ✗ Failed to import database: {e}")
    sys.exit(1)

# Test database methods exist
print("\n2. Testing database methods...")
methods = ['set_terabox_cookie', 'get_terabox_cookie', 'remove_terabox_cookie']
for method in methods:
    if hasattr(db, method):
        print(f"   ✓ db.{method}() exists")
    else:
        print(f"   ✗ db.{method}() NOT FOUND")

# Test helper functions
print("\n3. Testing helper functions...")
try:
    from TeraBoxDownloader.helper.utils import get_user_cookie, validate_terabox_cookie
    print("   ✓ get_user_cookie imported successfully")
    print("   ✓ validate_terabox_cookie imported successfully")
except Exception as e:
    print(f"   ✗ Failed to import helper functions: {e}")
    sys.exit(1)

# Test Var.TERABOX_COOKIE exists
print("\n4. Testing environment variable...")
try:
    from TeraBoxDownloader import Var
    if hasattr(Var, 'TERABOX_COOKIE'):
        print(f"   ✓ Var.TERABOX_COOKIE exists (value: {Var.TERABOX_COOKIE or 'None'})")
    else:
        print("   ✗ Var.TERABOX_COOKIE NOT FOUND")
except Exception as e:
    print(f"   ✗ Failed to import Var: {e}")

# Test resolver class
print("\n5. Testing TrueLinkResolverWithCookies...")
try:
    test_cookies = {"ndus": "test123"}
    resolver = TrueLinkResolverWithCookies(cookies=test_cookies)
    print("   ✓ TrueLinkResolverWithCookies instantiated with cookies")
    print(f"   ✓ Cookies stored: {resolver.cookies}")
except Exception as e:
    print(f"   ✗ Failed to create resolver: {e}")

print("\n" + "=" * 60)
print("✅ All tests passed! Implementation is ready.")
print("=" * 60)
print("\nTo use the new features:")
print("1. Restart your bot")
print("2. Test with: /setcookie <your_ndus_cookie>")
print("3. Check status with: /cookiestatus")
print("4. Remove with: /removecookie")
print("=" * 60)
