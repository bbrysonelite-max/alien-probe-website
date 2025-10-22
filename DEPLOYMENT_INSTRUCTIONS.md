# ALIEN PROBE - PERMANENT DEPLOYMENT INSTRUCTIONS

## Current Status

✅ **Website is LIVE and accessible at:**
https://5000-ia228gjpmprnf0w992wfa-a76f302c.manusvm.computer/

The website includes:
- Full React frontend
- Scout Agent (free scan) API
- Deep Probe ($499) API
- SQLite database for storing scans
- Automatic email capture

---

## Deployment Options

### Option 1: Keep Current Manus Deployment (Temporary)

**Pros:**
- Already working
- No additional setup
- Free hosting

**Cons:**
- URL will change if sandbox restarts
- Not suitable for long-term production
- Limited to sandbox uptime

**Current URL:** https://5000-ia228gjpmprnf0w992wfa-a76f302c.manusvm.computer/

---

### Option 2: Deploy to Your Own Domain (Recommended)

To deploy Alien Probe to your own domain (e.g., alienprobe.ai), you have several options:

#### A. Vercel (Easiest - Recommended)

1. **Install Vercel CLI:**
   ```bash
   npm install -g vercel
   ```

2. **Deploy:**
   ```bash
   cd /home/ubuntu/alien-probe-deploy
   vercel --prod
   ```

3. **Add custom domain in Vercel dashboard**

**Cost:** Free for hobby projects, $20/month for production

#### B. Netlify

1. **Install Netlify CLI:**
   ```bash
   npm install -g netlify-cli
   ```

2. **Deploy:**
   ```bash
   cd /home/ubuntu/alien-probe-deploy
   netlify deploy --prod
   ```

3. **Add custom domain in Netlify dashboard**

**Cost:** Free for hobby projects, $19/month for production

#### C. DigitalOcean App Platform

1. **Create DigitalOcean account**
2. **Connect GitHub repository**
3. **Deploy with one click**
4. **Add custom domain**

**Cost:** $5/month for basic app

#### D. AWS (Most Scalable)

1. **Deploy to AWS Elastic Beanstalk or EC2**
2. **Use CloudFront for CDN**
3. **Add custom domain via Route 53**

**Cost:** $10-50/month depending on traffic

---

## Files in This Deployment

```
/home/ubuntu/alien-probe-deploy/
├── index.html              # Main HTML file
├── favicon.ico             # Website icon
├── assets/                 # CSS and JS files
│   ├── index-Cz7sWP0u.js  # React application
│   └── index-D5kqYMqJ.css # Styles
├── server.py               # Flask backend API
├── alien_probe.db          # SQLite database
├── alien-probe.service     # Systemd service file
└── DEPLOYMENT_INSTRUCTIONS.md  # This file
```

---

## API Endpoints

### POST /api/free-scan
**Request:**
```json
{
  "businessName": "Acme Corp",
  "website": "acme.com",
  "email": "owner@acme.com"
}
```

**Response:**
```json
{
  "success": true,
  "scan_id": 1,
  "message": "Free scan completed!",
  "results": { ... }
}
```

### POST /api/deep-probe
**Request:**
```json
{
  "paymentToken": "tok_xxx",
  "scanId": 1
}
```

**Response:**
```json
{
  "success": true,
  "scan_id": 1,
  "message": "Deep Probe analysis completed!",
  "results": { ... }
}
```

### GET /api/scan-status/:id
**Response:**
```json
{
  "id": 1,
  "business_name": "Acme Corp",
  "status": "completed",
  "results": { ... }
}
```

---

## Database Schema

```sql
CREATE TABLE scans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    business_name TEXT NOT NULL,
    website TEXT NOT NULL,
    email TEXT NOT NULL,
    scan_type TEXT NOT NULL,  -- 'free' or 'deep'
    status TEXT DEFAULT 'pending',  -- 'pending', 'processing', 'completed'
    results TEXT,  -- JSON string
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);
```

---

## Environment Variables

For production deployment, set these environment variables:

```bash
PORT=5000                    # Server port
STRIPE_SECRET_KEY=sk_live_xxx  # For payment processing
SENDGRID_API_KEY=SG.xxx     # For email notifications
DATABASE_URL=sqlite:///alien_probe.db  # Database connection
```

---

## Monitoring & Maintenance

### Check Server Status
```bash
ps aux | grep server.py
```

### View Logs
```bash
tail -f /tmp/alien-probe-server.log
```

### Check Database
```bash
sqlite3 /home/ubuntu/alien-probe-deploy/alien_probe.db "SELECT * FROM scans;"
```

### Restart Server
```bash
pkill -f server.py
cd /home/ubuntu/alien-probe-deploy
python3 server.py > /tmp/alien-probe-server.log 2>&1 &
```

---

## Next Steps

1. **Test the current deployment:**
   - Visit: https://5000-ia228gjpmprnf0w992wfa-a76f302c.manusvm.computer/
   - Try the free scan
   - Verify emails are captured in database

2. **Choose permanent hosting:**
   - Recommended: Vercel or Netlify for simplicity
   - Alternative: DigitalOcean or AWS for more control

3. **Set up custom domain:**
   - Purchase alienprobe.ai (or similar)
   - Point DNS to hosting provider
   - Enable SSL certificate

4. **Add payment processing:**
   - Set up Stripe account
   - Add Stripe API key
   - Test $499 Deep Probe purchases

5. **Configure email notifications:**
   - Set up SendGrid account
   - Add API key
   - Test email delivery

---

## Support

For deployment assistance:
- Vercel Docs: https://vercel.com/docs
- Netlify Docs: https://docs.netlify.com/
- DigitalOcean Docs: https://docs.digitalocean.com/

---

**Your Alien Probe website is LIVE and ready to generate leads!** 🚀

