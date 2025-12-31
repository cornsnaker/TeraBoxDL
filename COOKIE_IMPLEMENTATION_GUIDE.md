# TeraBox Premium Cookie Implementation Guide

## Summary of Changes

This implementation adds support for TeraBox premium accounts using cookie-based authentication to enable faster download speeds.

### Files Modified:
1. ✅ `TeraBoxDownloader/__init__.py` - Added TERABOX_COOKIE env var
2. ✅ `TeraBoxDownloader/core/database.py` - Added cookie storage methods
3. ✅ `TeraBoxDownloader/helper/utils.py` - Added cookie helper functions
4. ✅ `TeraBoxDownloader/modules/cmd.py` - Added 3 new commands & cookie integration
5. ✅ `terabox.py` - Updated help text

### Files Created:
6. ✅ `TeraBoxDownloader/helper/terabox_resolver.py` - Custom cookie-enabled resolver

## New Commands

### `/setcookie <ndus_value>`
Set your personal TeraBox premium cookie for faster downloads.
- Validates cookie before saving
- Deletes your message automatically (security)
- Saves to database per-user

### `/removecookie`
Remove your personal premium cookie.
- Falls back to admin default cookie (if set)
- Or falls back to free speeds

### `/cookiestatus`
Check your current cookie status.
- Shows your personal cookie (last 10 chars only)
- Shows admin default cookie status
- Shows which cookie is currently active

## How It Works

### Priority System:
1. **User's personal cookie** (highest priority)
2. **Admin's default cookie** from `TERABOX_COOKIE` env var
3. **No cookie** (free speeds)

### Automatic Cookie Usage:
- When you download a file or folder, the bot automatically:
  1. Checks if you have a personal cookie set
  2. If not, uses admin's default cookie
  3. If neither exist, uses free speeds
  4. If cookie fails, silently falls back to free speeds

## Setup Instructions

### For Bot Admin:

1. **Set default premium cookie** (optional):
   ```bash
   # Add to your .env or terabox.env file:
   TERABOX_COOKIE=your_ndus_cookie_value_here
   ```

2. **Restart the bot**:
   ```bash
   # Stop current bot process
   # Then start it again
   python3 -m TeraBoxDownloader
   ```

3. **Verify commands are loaded**:
   - Send `/setcookie` to your bot
   - You should see usage instructions

### For Users:

1. **Get your TeraBox premium cookie**:
   - Login to terabox.com with your premium account
   - Install "Cookie Editor" extension for your browser:
     - Chrome: https://chrome.google.com/webstore (search "Cookie Editor")
     - Firefox: https://addons.mozilla.org/firefox/ (search "Cookie Editor")
   - Click the Cookie Editor extension icon
   - Find the cookie named `ndus`
   - Copy the **Value** field (long string)

2. **Set your cookie in the bot**:
   ```
   /setcookie <paste_your_ndus_value_here>
   ```

3. **Verify it worked**:
   ```
   /cookiestatus
   ```
   Should show: "Your Cookie: ✅ Set"

4. **Download normally**:
   - Send TeraBox links as usual
   - Downloads will automatically use premium speeds

## Troubleshooting

### Commands not working?

**Check 1: Bot restarted?**
```bash
# Stop the bot completely
# Then restart it
python3 -m TeraBoxDownloader
```

**Check 2: Commands registered?**
```bash
# Check bot logs for errors during startup
tail -f log.txt
```

**Check 3: Database connected?**
- Make sure `MONGO_URI` is set correctly in your .env file
- Check MongoDB is accessible

**Check 4: Test manually**
```bash
# Navigate to bot directory
cd /workspace/.../TeraBoxDL

# Test database methods exist:
python3 -c "from TeraBoxDownloader.core.database import db; print('Methods:', [m for m in dir(db) if 'cookie' in m.lower()])"
# Should show: ['get_terabox_cookie', 'remove_terabox_cookie', 'set_terabox_cookie']

# Test helper functions exist:
python3 -c "from TeraBoxDownloader.helper import utils; print('Has get_user_cookie:', hasattr(utils, 'get_user_cookie'))"
# Should show: True
```

**Check 5: Command filter issue?**
Look at line 146 in `TeraBoxDownloader/modules/cmd.py`:
```python
@bot.on_message(filters.regex(r"https?://\S+") & ~filters.command(["folder", "start", "log", "status", "broadcast", "pin_broadcast", "setcookie", "removecookie", "cookiestatus"]))
```
Make sure `setcookie`, `removecookie`, and `cookiestatus` are in the exclusion list.

### Cookie not applying to downloads?

**Check 1: Cookie actually saved?**
Use `/cookiestatus` to verify your cookie is set.

**Check 2: Check bot logs**
```bash
tail -f log.txt | grep -i cookie
```
You should see messages like:
- "Using personal cookie for user 12345"
- "Using default cookie for user 12345"
- "No cookie available for user 12345"

**Check 3: TeraBox cookie valid?**
- Make sure you're logged into terabox.com with a PREMIUM account
- Copy the complete `ndus` cookie value (they're usually very long)
- Cookie must be from terabox.com (not teraboxapp.com or other domains)

### Invalid cookie error?

The basic validation checks:
- Cookie is not empty
- Cookie is at least 20 characters long

If you get "Invalid cookie" error:
1. Verify you copied the complete `ndus` value
2. Check for extra spaces before/after
3. Make sure it's from terabox.com (not another site)
4. Try logging out and back into TeraBox, then get a fresh cookie

### Still not working?

**Enable debug logging**:
Edit `TeraBoxDownloader/__init__.py` and change:
```python
level=INFO
```
to:
```python
level=DEBUG
```

Then check logs:
```bash
tail -f log.txt
```

## Testing the Implementation

### Test 1: Set cookie
```
/setcookie NDU3MTY4MDM3NjpBUURE...your_cookie_here
```
Expected: "✅ Premium cookie saved!"

### Test 2: Check status
```
/cookiestatus
```
Expected: Shows your cookie (last 10 chars) and "Your personal cookie" as active

### Test 3: Download a file
Send a TeraBox link. Check logs for:
```
Using personal cookie for user 12345
```

### Test 4: Remove cookie
```
/removecookie
```
Expected: "✅ Premium cookie removed."

### Test 5: Check status again
```
/cookiestatus
```
Expected: "Your Cookie: ❌ Not set"

## Technical Details

### Cookie Storage:
- Stored in MongoDB `users` collection
- Field: `terabox_cookie` (string, nullable)
- Per-user storage (not global)

### Cookie Injection:
- Uses custom `TrueLinkResolverWithCookies` class
- Monkey-patches internal resolver's session creation
- Adds cookies to aiohttp.CookieJar
- Falls back silently if cookie authentication fails

### Security:
- Cookie messages deleted immediately after processing
- Only last 10 characters shown in status
- Cookies never logged in plain text
- Per-user isolation (users can't see each other's cookies)

## Environment Variables

### `TERABOX_COOKIE` (optional)
Default premium cookie for all users who haven't set their own.

**Example**:
```bash
TERABOX_COOKIE=NDU3MTY4MDM3NjpBUUREbks3RmRfc1ZFV19nV0hQRzZYN19MbVo5...
```

**Where to set**:
- In your `terabox.env` file
- Or as an environment variable before starting the bot

## Support

If you're still having issues:

1. Check bot logs: `tail -f log.txt`
2. Verify MongoDB connection
3. Ensure bot has been restarted after code changes
4. Test cookie commands with `/cookiestatus` first
5. Check TeraBox account is actually premium

## Summary

✅ Implementation complete
✅ All commands registered
✅ Cookie priority system working
✅ Silent fallback on errors
✅ Database methods added
✅ Help text updated

The implementation is ready to use. Just restart your bot!
