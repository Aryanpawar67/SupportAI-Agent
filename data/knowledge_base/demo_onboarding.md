# Getting Started with CloudSync Pro

Welcome to CloudSync Pro! This guide will help you get up and running in minutes.

## Quick Start Checklist

- [ ] Create your account
- [ ] Install desktop client
- [ ] Install mobile app
- [ ] Upload your first files
- [ ] Invite team members
- [ ] Set up sharing

---

## Step 1: Create Your Account

### Sign Up
1. Visit [app.cloudsync.com/signup](https://app.cloudsync.com/signup)
2. Enter your email and create a strong password
3. Verify your email address (check spam folder if needed)
4. Choose your plan:
   - **Free**: 5GB storage, perfect for trying out
   - **Starter**: 100GB storage ($9.99/month)
   - **Professional**: 1TB storage ($29.99/month)
   - **Enterprise**: Custom storage and features

### Initial Setup
After signing up, you'll be guided through a 3-minute setup:
1. **Profile**: Add your name and profile picture
2. **Security**: Enable two-factor authentication (highly recommended)
3. **Preferences**: Choose your time zone and notification settings

💡 **Tip**: Enable 2FA now for enhanced security. You can use Google Authenticator, Authy, or SMS.

---

## Step 2: Install Desktop Client

### Windows Installation
1. Download: [CloudSync-Setup.exe](https://downloads.cloudsync.com/windows/latest)
2. Run the installer
3. Choose installation directory (default: C:\Program Files\CloudSync)
4. Launch CloudSync after installation
5. Sign in with your account

**System Requirements:**
- Windows 10 or later (64-bit)
- 200MB free disk space
- .NET Framework 4.8 or later

### macOS Installation
1. Download: [CloudSync.dmg](https://downloads.cloudsync.com/mac/latest)
2. Open the DMG file
3. Drag CloudSync to Applications folder
4. Launch CloudSync from Applications
5. Sign in with your account
6. Grant necessary permissions when prompted (Files & Folders access)

**System Requirements:**
- macOS 11 Big Sur or later
- Apple Silicon (M1/M2) or Intel processor
- 200MB free disk space

### Linux Installation

**Ubuntu/Debian:**
```bash
wget https://downloads.cloudsync.com/linux/cloudsync_latest_amd64.deb
sudo dpkg -i cloudsync_latest_amd64.deb
sudo apt-get install -f
cloudsync login
```

**Fedora/RHEL/CentOS:**
```bash
sudo rpm -ivh https://downloads.cloudsync.com/linux/cloudsync-latest.x86_64.rpm
cloudsync login
```

**Arch Linux:**
```bash
yay -S cloudsync
cloudsync login
```

### First Time Setup (Desktop)
After installation:
1. **Choose Sync Folder**: Select where CloudSync will store files (default: ~/CloudSync)
2. **Selective Sync**: Choose which folders to sync locally (or sync everything)
3. **Bandwidth**: Set upload/download limits if on metered connection
4. **Notifications**: Configure desktop notifications

---

## Step 3: Install Mobile App

### iOS (iPhone/iPad)
1. Open App Store
2. Search "CloudSync Pro"
3. Tap "Get" to install
4. Open app and sign in
5. Enable notifications when prompted
6. **Important**: Go to Settings > CloudSync > Background App Refresh (Enable)

**Requirements:** iOS 15.0 or later

### Android
1. Open Google Play Store
2. Search "CloudSync Pro"
3. Tap "Install"
4. Open app and sign in
5. Grant storage permissions
6. **Important**: Settings > Apps > CloudSync > Battery > Select "Unrestricted"

**Requirements:** Android 8.0 (Oreo) or later

### Mobile App Tips
- **Offline Files**: Long-press any file/folder and select "Make Available Offline"
- **Auto Upload**: Enable Camera Upload in Settings to automatically backup photos
- **Data Saver**: Toggle "Use Wi-Fi Only" to avoid cellular data charges
- **Security**: Enable PIN or biometric lock in app settings

---

## Step 4: Upload Your First Files

### Via Web Interface
1. Go to [app.cloudsync.com](https://app.cloudsync.com)
2. Click the "Upload" button (top right)
3. Select files or drag-and-drop into browser
4. Choose destination folder
5. Wait for upload to complete

**Supported Formats**: All file types accepted
**Size Limits**: 
- Free: 100MB per file
- Starter: 500MB per file
- Professional: 2GB per file
- Enterprise: 5GB per file

### Via Desktop Client
1. Open your CloudSync folder (usually ~/CloudSync or C:\Users\[YourName]\CloudSync)
2. Copy or move files into this folder
3. Files sync automatically in the background
4. Watch the CloudSync icon in system tray for sync status

**Sync Status Indicators:**
- ✅ Green checkmark: Synced successfully
- 🔄 Blue arrows: Currently syncing
- ❌ Red X: Sync error (click for details)
- ⏸️ Orange pause: Sync paused

### Via Mobile App
1. Tap the "+" button
2. Choose "Upload File" or "Take Photo"
3. Select files from device
4. Choose destination folder
5. Tap "Upload"

**Camera Upload Feature:**
Enable automatic photo backup:
1. Settings > Camera Upload
2. Toggle "Enable Camera Upload"
3. Choose upload folder (default: /Photos)
4. Select "Wi-Fi Only" or "Wi-Fi + Cellular"

---

## Step 5: Organize Your Files

### Create Folders
**Web/Desktop:**
1. Right-click in empty space
2. Select "New Folder"
3. Name your folder
4. Press Enter

**Mobile:**
1. Tap "+" button
2. Select "New Folder"
3. Enter folder name
4. Tap "Create"

### Recommended Folder Structure
```
📁 CloudSync
├── 📁 Work
│   ├── 📁 Projects
│   ├── 📁 Reports
│   └── 📁 Presentations
├── 📁 Personal
│   ├── 📁 Photos
│   ├── 📁 Documents
│   └── 📁 Finance
└── 📁 Shared
    ├── 📁 Team Resources
    └── 📁 Client Deliverables
```

### File Management Best Practices
1. **Use Clear Names**: "Q4_Budget_2024.xlsx" instead of "budget.xlsx"
2. **Date Naming**: Use YYYY-MM-DD format (e.g., 2024-10-29_Report.pdf)
3. **Avoid Special Characters**: Don't use / \ : * ? " < > | in filenames
4. **Tag Important Files**: Add tags like #important, #urgent, #review
5. **Archive Old Files**: Move completed projects to "Archive" folder

---

## Step 6: Share Files & Collaborate

### Share a File or Folder
1. Right-click the file/folder
2. Select "Share"
3. Choose sharing method:
   - **Get Link**: Anyone with link can access
   - **Invite People**: Send email invitations
   - **Team Share**: Share with organization members

### Share Link Settings
- **Permission Levels**:
  - View Only: Can view and download
  - Comment: Can view, download, and comment
  - Edit: Can view, download, edit, and upload
  
- **Advanced Options**:
  - Set expiration date (e.g., 7 days, 30 days, custom)
  - Require password protection
  - Disable downloads (view only in browser)
  - Track views and downloads

### Example Share Scenarios

**Client Review:**
```
Permission: Comment
Expiration: 7 days
Password: clientproject123
Allow Download: Yes
```

**Public Portfolio:**
```
Permission: View Only
Expiration: Never
Password: None
Allow Download: Yes
```

**Team Collaboration:**
```
Permission: Edit
Expiration: Never
Password: None
Restrict to: team@company.com domain
```

### Manage Active Shares
View and revoke shares:
1. Settings > Sharing
2. See list of all active shares
3. Click share to edit or revoke
4. View share analytics (views, downloads)

---

## Step 7: Invite Team Members

### Add Team Members (Professional & Enterprise)
1. Go to Settings > Team
2. Click "Invite Member"
3. Enter email addresses (comma-separated for bulk)
4. Assign role:
   - **Admin**: Full access, can manage team
   - **Member**: Can upload, download, share
   - **Guest**: Limited access to specific folders
5. Send invitation

### Set Up Team Folders
Create shared workspaces:
1. Create a folder in the root directory
2. Right-click > "Convert to Team Folder"
3. Set default permissions for team members
4. Team folders show a 👥 icon

### Team Best Practices
- Use team folders for collaborative work
- Personal folders for individual files
- Shared folders for client/external sharing
- Archive folders for completed projects

---

## Step 8: Essential Settings

### Enable Two-Factor Authentication (2FA)
1. Settings > Security
2. Click "Enable Two-Factor Authentication"
3. Choose method: Authenticator App (recommended) or SMS
4. Scan QR code with your authenticator app
5. Enter 6-digit code to verify
6. **Important**: Save recovery codes in a safe place!

### Configure Notifications
Settings > Notifications:
- [ ] File uploads and changes
- [ ] Comments and mentions
- [ ] Share activity
- [ ] Storage warnings
- [ ] Sync errors

Choose delivery method: Email, Push, or Both

### Set Up Automatic Backups
Settings > Backups:
1. Enable "Auto Backup"
2. Choose folders to backup automatically
3. Set backup schedule (daily, weekly, real-time)
4. Configure retention policy

### Privacy & Data Control
Settings > Privacy:
- Download your data (GDPR export)
- Delete account and data
- Manage connected devices
- View access logs
- Review API connections

---

## Step 9: Learn Keyboard Shortcuts

### Desktop Client
- `Ctrl/Cmd + U`: Upload files
- `Ctrl/Cmd + N`: New folder
- `Ctrl/Cmd + S`: Share selected item
- `Ctrl/Cmd + D`: Download
- `Ctrl/Cmd + Delete`: Move to trash
- `Ctrl/Cmd + F`: Search files
- `Ctrl/Cmd + ,`: Open settings

### Web Interface
- `U`: Upload files
- `N`: New folder
- `S`: Share
- `/`: Focus search
- `?`: Show all shortcuts
- `G + H`: Go to home
- `G + R`: Go to recent
- `G + S`: Go to shared

---

## Step 10: Explore Advanced Features

### Version History
Every file automatically saves version history:
1. Right-click file > "Version History"
2. See all previous versions with timestamps
3. Click any version to preview
4. Restore previous version if needed

**Retention Periods:**
- Free/Starter: 30 days
- Professional: 90 days
- Enterprise: Unlimited

### Smart Search
Use advanced search operators:
- `type:pdf`: Find all PDFs
- `from:john@example.com`: Files shared by John
- `modified:today`: Files modified today
- `size:>10MB`: Large files
- `tag:important`: Tagged files

### Offline Mode
Access files without internet:
1. Right-click file/folder
2. Select "Make Available Offline"
3. Files download to device
4. Access anytime, sync when online

### API Access (Professional & Enterprise)
Automate workflows with API:
1. Settings > Developers
2. Create API key
3. View documentation at docs.cloudsync.com/api
4. Build custom integrations

---

## Common Questions

### How do I check my storage usage?
Click your profile icon > Storage. You'll see:
- Used storage vs. total limit
- Breakdown by file type
- Largest files and folders
- Trash storage (can be emptied to free space)

### What happens if I run out of storage?
- You can still download and delete files
- Uploads are blocked until you free space or upgrade
- Receive email notification at 80% and 100% usage

### How do I sync only specific folders?
Desktop client:
1. Click CloudSync icon in system tray
2. Preferences > Selective Sync
3. Uncheck folders you don't want synced locally
4. Click "Apply"

### Can I access files from multiple devices?
Yes! Install CloudSync on unlimited devices. All devices stay in sync automatically.

### Is my data encrypted?
Yes:
- In Transit: TLS 1.3 encryption
- At Rest: AES-256 encryption
- Optional: End-to-end encryption (Professional+)

### How do I recover deleted files?
Files stay in trash for 30 days:
1. Open Trash folder
2. Right-click deleted file
3. Select "Restore"
4. File returns to original location

---

## Getting Help

### In-App Help
Click the "?" icon (bottom right) for:
- Interactive tutorials
- Video guides
- Search knowledge base
- Contact support

### Support Channels
- **Email**: support@cloudsync.com
- **Live Chat**: Available in app (Mon-Fri, 9 AM - 6 PM EST)
- **Phone**: +1-800-CLOUDSYNC (Enterprise only)
- **Community**: community.cloudsync.com

### Useful Resources
- Knowledge Base: help.cloudsync.com
- Video Tutorials: youtube.com/cloudsync
- Blog: blog.cloudsync.com
- Status Updates: status.cloudsync.com

---

## Next Steps

Now that you're set up, explore these features:
1. **Integrations**: Connect Slack, Teams, or other tools (Settings > Integrations)
2. **Mobile Scanning**: Use mobile app to scan documents and save as PDFs
3. **Collaboration**: Try commenting on files with team members
4. **Automation**: Set up rules for auto-organizing files
5. **Productivity**: Use CloudSync with your favorite apps via API

### Pro Tips for Power Users
- Use tags extensively for better organization
- Set up webhooks for automated workflows
- Enable desktop notifications for real-time updates
- Create folder templates for recurring projects
- Use search operators to find files quickly
- Set up smart folders with auto-filters

---

**Welcome to CloudSync Pro!** 🎉

You're now ready to sync, share, and collaborate like a pro. If you need any help, our support team is here for you.

Start syncing today and experience seamless file management across all your devices.

---

*Version 1.0 | Last Updated: October 2024*