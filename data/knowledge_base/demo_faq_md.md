# Product FAQ - CloudSync Pro

## Account & Billing

### How do I upgrade my plan?
To upgrade your CloudSync Pro plan:
1. Log into your dashboard at app.cloudsync.com
2. Navigate to Settings > Billing
3. Click "Upgrade Plan"
4. Select your desired tier (Starter, Professional, or Enterprise)
5. Enter payment information and confirm

Plan changes take effect immediately, and you'll be prorated for the remaining billing period.

### What payment methods do you accept?
We accept all major credit cards (Visa, Mastercard, American Express, Discover), PayPal, and wire transfers for Enterprise customers. Cryptocurrency payments are not currently supported.

### Can I get a refund?
Yes! We offer a 30-day money-back guarantee for all new subscriptions. If you're not satisfied within the first 30 days, contact support@cloudsync.com and we'll process a full refund within 5-7 business days.

For cancellations after 30 days, we don't offer refunds, but you can downgrade to our free tier at any time.

### How do I cancel my subscription?
To cancel:
1. Go to Settings > Billing
2. Click "Manage Subscription"
3. Select "Cancel Subscription"
4. Provide optional feedback
5. Confirm cancellation

Your account will remain active until the end of your current billing period.

## Technical Issues

### My sync is failing with error SYNC_001
Error SYNC_001 indicates a connection timeout with our servers. This usually happens due to:

**Common Causes:**
- Firewall blocking ports 443 and 8080
- VPN interference
- Antivirus software blocking connections
- Network connectivity issues

**Solution:**
1. Check your firewall settings and whitelist cloudsync.com
2. Temporarily disable VPN and test
3. Add CloudSync to your antivirus exceptions
4. Restart the CloudSync desktop client
5. If issue persists, run network diagnostics: `cloudsync --diagnose`

Contact support if the issue continues after these steps.

### Database connection errors (CONN_TIMEOUT)
If you're experiencing database connection timeouts:

**Quick Fix:**
1. Check your database credentials in Settings > Integrations
2. Verify your database server is running
3. Ensure your IP is whitelisted in database firewall rules
4. Test connection using: `cloudsync test-db-connection`

**Advanced Troubleshooting:**
- Increase connection timeout in config.yml: `db_timeout: 30` (default is 10)
- Check for too many open connections: `SHOW PROCESSLIST` in MySQL
- Verify SSL certificates are valid
- Review database server logs for connection rejections

**Common Error Messages:**
- "Connection refused" - Database server not running or firewall blocking
- "Access denied" - Incorrect credentials
- "Too many connections" - Database connection pool exhausted

### Files not syncing on mobile app
Mobile sync issues are often related to background app restrictions:

**iOS:**
1. Settings > CloudSync > Background App Refresh (Enable)
2. Settings > Battery > Low Power Mode (Disable for active sync)
3. Ensure you have adequate storage space
4. Check Settings > CloudSync > Cellular Data is enabled

**Android:**
1. Settings > Apps > CloudSync > Battery > Unrestricted
2. Disable battery optimization for CloudSync
3. Allow background data usage
4. Clear app cache if sync is stuck

### How do I export my data?
To export all your data:
1. Go to Settings > Data & Privacy
2. Click "Export My Data"
3. Select format: CSV, JSON, or ZIP (includes files)
4. Choose date range (optional)
5. Click "Request Export"

You'll receive an email with a download link within 24 hours. Export links expire after 7 days.

**Bulk Export via API:**
```bash
curl -X GET https://api.cloudsync.com/v1/export \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json"
```

## Features & Usage

### What's the file size limit?
File size limits vary by plan:
- **Free:** 100MB per file
- **Starter:** 500MB per file
- **Professional:** 2GB per file
- **Enterprise:** 5GB per file

For larger files, consider using our chunked upload API or contact enterprise@cloudsync.com for custom limits.

### How do I share files with external users?
To share files with people outside your organization:
1. Right-click the file or folder
2. Select "Share"
3. Click "Get shareable link"
4. Set permissions: View Only, Comment, or Edit
5. Optional: Set expiration date and password
6. Copy link and share

**Security Tips:**
- Always set expiration dates for sensitive files
- Use password protection for confidential data
- Review active shares regularly in Settings > Sharing

### Can I integrate with Slack/Teams?
Yes! CloudSync integrates with both:

**Slack Integration:**
1. Visit app.cloudsync.com/integrations
2. Click "Add to Slack"
3. Authorize CloudSync app
4. Configure notification preferences

You'll receive notifications for:
- File uploads
- Mentions in comments
- Sync errors
- Storage warnings

**Microsoft Teams:**
1. Open Teams > Apps
2. Search "CloudSync"
3. Add to your workspace
4. Link your CloudSync account

### What is version history and how long are versions kept?
Version history automatically saves previous versions of files when they're modified.

**Retention Periods:**
- **Free/Starter:** 30 days
- **Professional:** 90 days
- **Enterprise:** Unlimited

**Access Version History:**
1. Right-click file
2. Select "Version History"
3. View all versions with timestamps
4. Click "Restore" to revert to previous version

## Security & Privacy

### Is my data encrypted?
Yes! Security is our top priority:
- **In Transit:** TLS 1.3 encryption
- **At Rest:** AES-256 encryption
- **Zero-Knowledge:** Optional end-to-end encryption (Professional and above)

With zero-knowledge encryption enabled, only you can decrypt your files. We cannot access your data even if compelled by law enforcement.

### Where are your servers located?
We use cloud infrastructure across multiple regions:
- **US:** AWS us-east-1, us-west-2
- **EU:** AWS eu-west-1 (Ireland), eu-central-1 (Frankfurt)
- **Asia:** AWS ap-southeast-1 (Singapore)

Enterprise customers can choose specific regions for data residency compliance (GDPR, etc.).

### Do you comply with GDPR/CCPA?
Yes, we're fully compliant with:
- GDPR (General Data Protection Regulation)
- CCPA (California Consumer Privacy Act)
- SOC 2 Type II certified
- HIPAA compliant (Enterprise plans with BAA)

You can exercise your privacy rights (access, deletion, portability) at any time through Settings > Data & Privacy or by emailing privacy@cloudsync.com.

### How do I enable two-factor authentication?
Secure your account with 2FA:
1. Settings > Security
2. Click "Enable Two-Factor Authentication"
3. Choose method: Authenticator App (recommended) or SMS
4. Scan QR code with your authenticator (Google Authenticator, Authy, etc.)
5. Enter 6-digit verification code
6. Save recovery codes in a secure location

**Important:** Recovery codes are the only way to access your account if you lose your 2FA device.

## API & Development

### How do I get an API key?
To generate an API key:
1. Go to Settings > Developers
2. Click "Create New API Key"
3. Name your key (e.g., "Production App")
4. Set permissions: Read, Write, or Admin
5. Copy the key immediately (it won't be shown again)

**Security Best Practices:**
- Never commit API keys to version control
- Rotate keys every 90 days
- Use separate keys for dev/staging/production
- Revoke unused keys

### What are the API rate limits?
Rate limits depend on your plan:
- **Free:** 100 requests/hour
- **Starter:** 1,000 requests/hour
- **Professional:** 10,000 requests/hour
- **Enterprise:** Custom limits

Rate limit headers:
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 987
X-RateLimit-Reset: 1640995200
```

If you exceed limits, you'll receive a `429 Too Many Requests` response.

### Where can I find API documentation?
Complete API documentation is available at:
- **Docs:** https://docs.cloudsync.com/api
- **OpenAPI Spec:** https://api.cloudsync.com/openapi.json
- **Postman Collection:** https://cloudsync.com/postman

**Quick Start:**
```bash
# List all files
curl https://api.cloudsync.com/v1/files \
  -H "Authorization: Bearer YOUR_API_KEY"

# Upload a file
curl -X POST https://api.cloudsync.com/v1/files \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -F "file=@document.pdf"
```

## Mobile App

### Why isn't my app syncing in the background?
Background sync requires specific permissions:

**iOS 15+:**
- Ensure "Background App Refresh" is enabled
- Disable "Low Power Mode" during active use
- Grant "Allow Full Access" in Settings

**Android 11+:**
- Disable battery optimization for CloudSync
- Allow "Background data usage"
- Set app to "Unrestricted" battery mode

If issues persist, try:
1. Log out and log back in
2. Clear app cache (Settings > Storage)
3. Reinstall the app (data won't be lost)

### How do I enable offline mode?
Offline mode keeps files accessible without internet:
1. Open mobile app
2. Navigate to file or folder
3. Tap the three dots (⋮)
4. Select "Make Available Offline"

**Storage Considerations:**
- Offline files count toward device storage
- Free plan: 500MB offline storage
- Paid plans: Up to 5GB offline storage

Files sync automatically when you reconnect to the internet.

## Contact & Support

### How do I contact support?
We're here to help!

**Email:** support@cloudsync.com (Response within 24 hours)
**Live Chat:** Available in-app (Mon-Fri, 9 AM - 6 PM EST)
**Phone:** +1-800-CLOUDSYNC (Enterprise only)
**Twitter:** @CloudSyncSupport

**For faster support:**
- Include your account email
- Describe the issue with error codes
- Attach screenshots if applicable
- Mention steps you've already tried

### What's your SLA for support response times?
- **Free/Starter:** 24-48 hours (email only)
- **Professional:** 12 hours (email + chat)
- **Enterprise:** 4 hours (phone + priority queue)

Critical issues (service outages, data loss) are prioritized for all users.

---

*Last updated: October 2024*
*CloudSync Pro v4.2*