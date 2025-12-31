#!/bin/bash
# Quick check script to verify cookie implementation

echo "=========================================="
echo "TeraBox Cookie Implementation Checker"
echo "=========================================="
echo ""

echo "1. Checking if command handlers exist..."
if grep -q "def setcookie_command" TeraBoxDownloader/modules/cmd.py; then
    echo "   ✓ setcookie_command found"
else
    echo "   ✗ setcookie_command NOT FOUND"
fi

if grep -q "def removecookie_command" TeraBoxDownloader/modules/cmd.py; then
    echo "   ✓ removecookie_command found"
else
    echo "   ✗ removecookie_command NOT FOUND"
fi

if grep -q "def cookiestatus_command" TeraBoxDownloader/modules/cmd.py; then
    echo "   ✓ cookiestatus_command found"
else
    echo "   ✗ cookiestatus_command NOT FOUND"
fi

echo ""
echo "2. Checking command decorators..."
if grep -q "@bot.on_message(command('setcookie')" TeraBoxDownloader/modules/cmd.py; then
    echo "   ✓ setcookie decorator registered"
else
    echo "   ✗ setcookie decorator NOT FOUND"
fi

if grep -q "@bot.on_message(command('removecookie')" TeraBoxDownloader/modules/cmd.py; then
    echo "   ✓ removecookie decorator registered"
else
    echo "   ✗ removecookie decorator NOT FOUND"
fi

if grep -q "@bot.on_message(command('cookiestatus')" TeraBoxDownloader/modules/cmd.py; then
    echo "   ✓ cookiestatus decorator registered"
else
    echo "   ✗ cookiestatus decorator NOT FOUND"
fi

echo ""
echo "3. Checking command exclusions in URL handler..."
if grep -q 'setcookie.*removecookie.*cookiestatus' TeraBoxDownloader/modules/cmd.py; then
    echo "   ✓ Commands excluded from URL handler"
else
    echo "   ⚠ Commands might not be excluded from URL handler"
fi

echo ""
echo "4. Checking database methods..."
if grep -q "async def set_terabox_cookie" TeraBoxDownloader/core/database.py; then
    echo "   ✓ set_terabox_cookie method found"
else
    echo "   ✗ set_terabox_cookie method NOT FOUND"
fi

if grep -q "async def get_terabox_cookie" TeraBoxDownloader/core/database.py; then
    echo "   ✓ get_terabox_cookie method found"
else
    echo "   ✗ get_terabox_cookie method NOT FOUND"
fi

if grep -q "async def remove_terabox_cookie" TeraBoxDownloader/core/database.py; then
    echo "   ✓ remove_terabox_cookie method found"
else
    echo "   ✗ remove_terabox_cookie method NOT FOUND"
fi

echo ""
echo "5. Checking helper functions..."
if grep -q "async def get_user_cookie" TeraBoxDownloader/helper/utils.py; then
    echo "   ✓ get_user_cookie function found"
else
    echo "   ✗ get_user_cookie function NOT FOUND"
fi

if grep -q "async def validate_terabox_cookie" TeraBoxDownloader/helper/utils.py; then
    echo "   ✓ validate_terabox_cookie function found"
else
    echo "   ✗ validate_terabox_cookie function NOT FOUND"
fi

echo ""
echo "6. Checking custom resolver..."
if [ -f "TeraBoxDownloader/helper/terabox_resolver.py" ]; then
    echo "   ✓ terabox_resolver.py exists"
    if grep -q "class TrueLinkResolverWithCookies" TeraBoxDownloader/helper/terabox_resolver.py; then
        echo "   ✓ TrueLinkResolverWithCookies class found"
    else
        echo "   ✗ TrueLinkResolverWithCookies class NOT FOUND"
    fi
else
    echo "   ✗ terabox_resolver.py NOT FOUND"
fi

echo ""
echo "7. Checking environment variable..."
if grep -q "TERABOX_COOKIE = getenv" TeraBoxDownloader/__init__.py; then
    echo "   ✓ TERABOX_COOKIE env var added"
else
    echo "   ✗ TERABOX_COOKIE env var NOT FOUND"
fi

echo ""
echo "8. Checking database schema..."
if grep -q "terabox_cookie=None" TeraBoxDownloader/core/database.py; then
    echo "   ✓ terabox_cookie field added to schema"
else
    echo "   ✗ terabox_cookie field NOT FOUND in schema"
fi

echo ""
echo "9. Checking help text..."
if grep -q "Premium Account Commands" terabox.py; then
    echo "   ✓ Help text updated with premium commands"
else
    echo "   ✗ Premium commands NOT in help text"
fi

echo ""
echo "10. Checking download handler integration..."
if grep -q "user_cookie = await get_user_cookie" TeraBoxDownloader/modules/cmd.py; then
    echo "   ✓ Cookie integration in download handlers"
else
    echo "   ✗ Cookie integration NOT FOUND"
fi

echo ""
echo "11. Checking syntax errors..."
python3 -m py_compile TeraBoxDownloader/modules/cmd.py 2>/dev/null
if [ $? -eq 0 ]; then
    echo "   ✓ cmd.py has no syntax errors"
else
    echo "   ✗ cmd.py has SYNTAX ERRORS"
fi

python3 -m py_compile TeraBoxDownloader/core/database.py 2>/dev/null
if [ $? -eq 0 ]; then
    echo "   ✓ database.py has no syntax errors"
else
    echo "   ✗ database.py has SYNTAX ERRORS"
fi

python3 -m py_compile TeraBoxDownloader/helper/utils.py 2>/dev/null
if [ $? -eq 0 ]; then
    echo "   ✓ utils.py has no syntax errors"
else
    echo "   ✗ utils.py has SYNTAX ERRORS"
fi

python3 -m py_compile TeraBoxDownloader/helper/terabox_resolver.py 2>/dev/null
if [ $? -eq 0 ]; then
    echo "   ✓ terabox_resolver.py has no syntax errors"
else
    echo "   ✗ terabox_resolver.py has SYNTAX ERRORS"
fi

echo ""
echo "=========================================="
echo "✅ Implementation check complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Restart your bot completely"
echo "2. Test with: /cookiestatus"
echo "3. If commands work, test: /setcookie <your_cookie>"
echo ""
echo "If commands still don't work after restart:"
echo "- Check bot logs: tail -f log.txt"
echo "- Verify MongoDB is connected"
echo "- See COOKIE_IMPLEMENTATION_GUIDE.md for troubleshooting"
echo ""
