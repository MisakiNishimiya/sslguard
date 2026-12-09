# Fix Fake Demo Domains on Railway

## Problem
Your seeded demo domains (expired-demo.example.com, critical-demo.example.com, etc.) don't exist and can't be scanned, so they all show "Error" status.

## Solution
Run the `railway_fix_domains.py` script on Railway to:
1. Remove all fake demo domains
2. Add real domains that can be scanned
3. Automatically scan them to get real certificate data

---

## Option 1: Using Railway CLI (Recommended)

### Step 1: Install Railway CLI (if not already installed)

**Windows (using npm):**
```bash
npm i -g @railway/cli
```

**Windows (using Scoop):**
```bash
scoop install railway
```

**Mac/Linux:**
```bash
npm i -g @railway/cli
```

### Step 2: Login to Railway
```bash
railway login
```

### Step 3: Link to Your Project
```bash
cd c:\Users\kates\Documents\sslguard
railway link
```
Select your **sslguard** project from the list.

### Step 4: Run the Fix Script
```bash
railway run python railway_fix_domains.py
```

This will:
- Remove fake domains
- Add real domains (google.com, github.com, etc.)
- Scan them automatically
- Show you the results

### Step 5: Refresh Your Dashboard
Open your Railway app URL and refresh the page. You should now see:
- ✅ Valid domains (green) - like google.com, github.com
- ❌ Expired domains (red) - like expired.badssl.com
- ⚠️ Other issues - like wrong.host.badssl.com, self-signed.badssl.com

---

## Option 2: Using Railway Dashboard

If you can't use the CLI, you can run it via the Railway dashboard:

### Step 1: Go to Railway Dashboard
1. Open https://railway.app
2. Select your **sslguard** project
3. Click on your service

### Step 2: Open Settings
1. Click on **Settings** tab
2. Scroll to **Deploy**

### Step 3: Create a One-Time Command Service

Actually, this is complex. Let me give you a simpler option:

### Alternative: Use the Web Interface

1. Go to your Railway app URL
2. Login as admin
3. Manually delete the fake domains:
   - Go to "Approved Domains" page
   - Delete: `expired-demo.example.com`
   - Delete: `critical-demo.example.com`
   - Delete: `warning-demo.example.com`
   - Delete: `valid-demo.example.com`
   - Delete: `selfsigned-demo.example.com`
   - Delete: `mismatch-demo.example.com`
   - Delete: `youtube.com/aygf`

4. Add real domains:
   - Click "Add Domain"
   - Add: `google.com` port 443, owner "Demo Team"
   - Add: `github.com` port 443, owner "Demo Team"
   - Add: `microsoft.com` port 443, owner "Demo Team"
   - Add: `expired.badssl.com` port 443, owner "Security Team"
   - Add: `wrong.host.badssl.com` port 443, owner "Security Team"
   - Add: `self-signed.badssl.com` port 443, owner "Security Team"

5. Scan each domain:
   - Go back to Dashboard
   - Click "Scan" button for each domain
   - Wait for scans to complete

---

## Option 3: Quick Python Shell on Railway

If Railway CLI is installed and linked:

```bash
railway run python
```

Then paste this:

```python
from railway_fix_domains import fix_domains
fix_domains()
exit()
```

---

## Real Domains That Will Be Added

| Domain | Purpose | Expected Status |
|--------|---------|----------------|
| google.com | Valid cert example | ✅ Valid (Green) |
| github.com | Valid cert example | ✅ Valid (Green) |
| microsoft.com | Valid cert example | ✅ Valid (Green) |
| amazon.com | Valid cert example | ✅ Valid (Green) |
| expired.badssl.com | Testing expired certs | ❌ Expired (Red) |
| wrong.host.badssl.com | Testing hostname mismatch | ⚠️ Error |
| self-signed.badssl.com | Testing self-signed certs | ⚠️ Error |

**Note:** badssl.com domains are specifically created for testing SSL/TLS certificate issues.

---

## After Running the Fix

1. **Refresh your dashboard** (Ctrl+Shift+R or Cmd+Shift+R)
2. You should see:
   - Green badges for valid certificates
   - Red badges for expired certificates
   - Error badges for self-signed or hostname mismatch
3. All domains should have actual scan data
4. Summary cards should show real counts

---

## Troubleshooting

### "Command not found: railway"
- Railway CLI is not installed
- Use Option 2 (manual deletion via web UI) instead

### "Unauthorized. Please login with `railway login`"
- Run `railway login` first
- Complete the browser authentication

### "No project linked"
- Run `railway link` and select your project

### Script runs but domains still show errors
- Wait 1-2 minutes for scans to complete
- Hard refresh your browser (Ctrl+Shift+R)
- Check Railway logs for any errors

### Need to add your own domains?
Just add them normally through the web UI:
1. Go to "Approved Domains"
2. Click "Add Domain"
3. Enter your real domain (e.g., yourcompany.com)
4. It will automatically scan on creation!

---

## Summary

**Quickest Option:** Use Railway CLI
```bash
railway login
railway link
railway run python railway_fix_domains.py
```

**Manual Option:** Delete fake domains via web UI, add real domains manually

Both work - CLI is faster but manual gives you more control.
