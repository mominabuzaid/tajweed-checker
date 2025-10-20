# 🛡️ Admin Panel Guide

## Overview

The admin panel allows you to monitor and manage all aspects of the Tajweed Checker system:
- View dashboard statistics
- Manage users
- Monitor pronunciation attempts
- Analyze character performance
- Track recent activity

## 🔐 Setup Admin Access

### 1. Add Your Email as Admin

Edit the admin middleware file to add your email:

**File:** `app/middleware/admin_middleware.py`

```python
# Admin emails (you can move this to env or database)
ADMIN_EMAILS = [
    "your-email@gmail.com",  # Replace with your Google email
    # Add more admin emails as needed
]
```

**Example:**
```python
ADMIN_EMAILS = [
    "admin@understandquranacademy.com",
    "momin@gmail.com",
    "teacher@example.com"
]
```

### 2. Restart the Backend

After adding your email:

```bash
# Stop the server (Ctrl+C)
# Start it again
python main.py
```

## 🚀 Access the Admin Panel

### Step 1: Navigate to Admin URL

Open your browser and go to:
```
http://localhost:8000/admin
```

### Step 2: Sign In with Google

1. Click "Sign in with Google" (if not already signed in)
2. Use the Google account that matches the admin email you added
3. You'll be redirected to the admin dashboard

### Step 3: Explore the Dashboard

You should now see the admin panel with:
- 📊 Dashboard with statistics
- 👥 Users list
- 🎤 Pronunciation attempts
- 📝 Character statistics
- 🔔 Recent activity

## 📊 Dashboard Features

### Main Dashboard
- **Total Users** - Number of registered users
- **Total Attempts** - All pronunciation checks
- **Correct/Incorrect** - Success rate
- **Today's Stats** - New users and attempts today
- **Recent Activity** - Last 10 user activities

### Users Management (`/admin/users`)
View all users with:
- User ID, Name, Email
- Total attempts per user
- Registration date
- Last login time
- Pagination (50 users per page)

### Pronunciation Attempts (`/admin/attempts`)
Monitor all pronunciation checks:
- User details
- Character attempted
- Result (Correct/Incorrect)
- Confidence score
- Timestamp
- Pagination (50 attempts per page)

### Character Statistics (`/admin/character-stats`)
See performance for each Arabic letter:
- Character display
- Total attempts
- Correct attempts
- Accuracy rate
- Sorted by most attempted

### Recent Activity (`/admin/activity`)
Track user engagement:
- User name and email
- Total attempts
- Correct attempts
- Accuracy rate
- Last activity time

## 🔒 Security Features

### Admin Authorization
- Only emails in `ADMIN_EMAILS` list can access admin panel
- Regular users get "403 Forbidden" error
- Uses same JWT token system as regular app

### Access Control
All admin routes require:
1. Valid JWT access token
2. Email must be in admin list
3. Token not expired (30 minutes)

### Protected Routes
```
GET  /admin/stats              - Dashboard statistics
GET  /admin/users              - All users (paginated)
GET  /admin/attempts           - All attempts (paginated)
GET  /admin/character-stats    - Character performance
GET  /admin/user/{id}          - Specific user details
GET  /admin/activity           - Recent activity
```

## 💡 Use Cases

### Monitor System Health
- Check total users and attempts
- See today's activity
- Track accuracy rates

### User Support
- View specific user's attempts
- Check their pronunciation history
- Identify struggling users

### Content Analysis
- Find which characters are hardest
- Track overall accuracy trends
- Identify popular characters

### Quality Assurance
- Review pronunciation attempts
- Check confidence scores
- Validate model performance

## 🎨 UI Features

### Responsive Design
- Works on desktop, tablet, mobile
- Collapsible sidebar
- Adaptive layouts

### Real-time Updates
- Click refresh button to update data
- Last updated timestamp
- Auto-refresh on navigation

### Data Tables
- Sortable columns
- Pagination controls
- Search functionality (coming soon)

### Visual Statistics
- Color-coded success/failure
- Progress indicators
- Interactive stat cards

## 🔧 Troubleshooting

### "Admin access denied" error
**Solution:**
1. Check your email is in `ADMIN_EMAILS` list
2. Restart backend server
3. Sign out and sign in again

### Can't access `/admin` route
**Solution:**
1. Make sure backend is running
2. Check you're going to correct URL: `http://localhost:8000/admin`
3. Clear browser cache

### Data not loading
**Solution:**
1. Click refresh button (🔄)
2. Check browser console for errors (F12)
3. Verify access token is valid
4. Check backend logs for errors

### "403 Forbidden" on API calls
**Solution:**
- You're not an admin user
- Add your email to `ADMIN_EMAILS`
- Restart server

## 📈 Future Enhancements

Planned features:
- [ ] Export data to CSV/Excel
- [ ] Advanced filtering and search
- [ ] Real-time charts and graphs
- [ ] User management (delete, suspend)
- [ ] Audio playback in admin panel
- [ ] Bulk operations
- [ ] Email notifications
- [ ] Admin activity logs

## 🛠️ Customization

### Add More Admin Emails

Edit `app/middleware/admin_middleware.py`:
```python
ADMIN_EMAILS = [
    "admin1@example.com",
    "admin2@example.com",
    "teacher@example.com",
]
```

### Move to Database (Advanced)

Instead of hardcoding emails, create an `admins` collection:
```python
# Check if user is admin
admin = await db.admins.find_one({"email": email})
if not admin:
    raise HTTPException(status_code=403, detail="Admin access required")
```

### Add Role-Based Access

Create different admin levels:
```python
ADMIN_ROLES = {
    "super_admin": ["all permissions"],
    "moderator": ["view only"],
    "teacher": ["view students"]
}
```

## 📱 Mobile Access

The admin panel is fully responsive:
- ✅ Works on phones
- ✅ Touch-friendly interface
- ✅ Collapsible sidebar
- ✅ Optimized tables

## 🎯 Best Practices

1. **Regular Monitoring**
   - Check dashboard daily
   - Review accuracy trends
   - Monitor new users

2. **Data Analysis**
   - Export important metrics
   - Track character difficulty
   - Identify improvement areas

3. **User Support**
   - Review struggling users
   - Provide targeted help
   - Celebrate top performers

4. **Security**
   - Don't share admin credentials
   - Use strong Google account password
   - Log out when done

## 📞 Support

Need help with the admin panel?
1. Check this guide
2. Review `README.md`
3. Check backend logs
4. Contact development team

---

**Enjoy managing your Tajweed Checker system!** 🎉
