# Deployment Guide for Smart Research Assistant

This guide covers multiple ways to deploy your Smart Research Assistant on GitHub and other platforms.

## 🚀 Quick Deployment Options

### 1. GitHub Pages (Frontend Only)
Perfect for showcasing the UI, but requires external backend hosting.

```bash
# Build the frontend
cd frontend
npm run build

# Deploy to GitHub Pages
# The GitHub Action will automatically deploy on push to main branch
```

### 2. GitHub Codespaces
Run the entire application in the cloud with GitHub Codespaces.

1. Click "Code" → "Codespaces" → "Create codespace on main"
2. Wait for the environment to load
3. Run the setup commands:
   ```bash
   # Install backend dependencies
   cd backend
   pip install -r requirements.txt
   
   # Install frontend dependencies
   cd ../frontend
   npm install
   
   # Start both servers
   cd ../backend && python start.py &
   cd ../frontend && npm run dev
   ```

### 3. Docker Deployment
Use Docker for consistent deployment across platforms.

```bash
# Build and run with Docker Compose
docker-compose up --build

# Or build manually
docker build -t smart-research-assistant .
docker run -p 8000:8000 smart-research-assistant
```

### 4. Heroku Deployment
Deploy to Heroku for a production-ready environment.

```bash
# Install Heroku CLI and login
heroku login

# Create a new Heroku app
heroku create your-app-name

# Set environment variables
heroku config:set OPENAI_API_KEY=your-key
heroku config:set PATHWAY_API_KEY=your-key
heroku config:set FLEXPRICE_API_KEY=your-key

# Deploy
git push heroku main
```

### 5. Railway Deployment
One-click deployment with Railway.

1. Connect your GitHub repository to Railway
2. Set environment variables in Railway dashboard
3. Deploy automatically on git push

### 6. Vercel (Frontend) + Railway (Backend)
Split deployment for optimal performance.

**Frontend on Vercel:**
```bash
cd frontend
vercel --prod
```

**Backend on Railway:**
- Connect backend folder to Railway
- Set environment variables
- Deploy

## 🔧 Environment Variables

Create these environment variables in your deployment platform:

```env
# Required
OPENAI_API_KEY=your-openai-api-key
DATABASE_URL=sqlite:///./smart_research.db

# Optional but recommended
PATHWAY_API_KEY=your-pathway-key
FLEXPRICE_API_KEY=your-flexprice-key
REDIS_URL=redis://localhost:6379
ENVIRONMENT=production
```

## 📋 Pre-Deployment Checklist

- [ ] Set up OpenAI API key
- [ ] Configure environment variables
- [ ] Test locally with `docker-compose up`
- [ ] Update README with deployment URL
- [ ] Set up monitoring (optional)
- [ ] Configure custom domain (optional)

## 🔗 Platform-Specific Instructions

### GitHub Actions Setup
The included `.github/workflows/deploy.yml` automatically:
- Tests the application on every push
- Builds the frontend
- Deploys to GitHub Pages (frontend)
- Can be extended for other platforms

### Heroku Setup
1. Create `Procfile` in root:
   ```
   web: cd backend && python start.py
   ```
2. Add `heroku/python` buildpack
3. Set environment variables in Heroku dashboard

### Railway Setup
1. Connect GitHub repository
2. Set root directory to `backend`
3. Configure environment variables
4. Deploy automatically

### Vercel Setup (Frontend)
1. Connect GitHub repository
2. Set build command: `cd frontend && npm run build`
3. Set output directory: `frontend/dist`
4. Configure environment variables for API URL

## 🌐 Custom Domain Setup

### GitHub Pages
1. Go to repository Settings → Pages
2. Add custom domain in "Custom domain" field
3. Create CNAME file in `frontend/public/`

### Heroku
```bash
heroku domains:add yourdomain.com
# Follow DNS configuration instructions
```

### Vercel
1. Go to project dashboard
2. Add domain in "Domains" section
3. Configure DNS records

## 🔍 Monitoring & Logs

### View Logs
```bash
# Heroku
heroku logs --tail

# Railway
railway logs

# Docker
docker-compose logs -f
```

### Health Checks
The application includes health check endpoints:
- `GET /health` - Basic health check
- `GET /api/usage` - API functionality check

## 🚨 Troubleshooting

### Common Issues

1. **OpenAI API Key Error**
   - Ensure API key is set correctly
   - Check API key has sufficient credits

2. **Database Connection Issues**
   - Verify DATABASE_URL format
   - Check file permissions for SQLite

3. **Build Failures**
   - Check Node.js version (requires 18+)
   - Verify Python version (requires 3.9+)

4. **CORS Issues**
   - Update CORS settings in `main.py`
   - Add your domain to allowed origins

### Getting Help
- Check GitHub Issues
- Review deployment platform documentation
- Test locally first with Docker

## 📈 Scaling Considerations

For production use, consider:
- Using PostgreSQL instead of SQLite
- Adding Redis for caching
- Implementing rate limiting
- Setting up CDN for static assets
- Adding monitoring and alerting

---

Choose the deployment method that best fits your needs. GitHub Codespaces is great for development, while Heroku/Railway are excellent for production deployments.