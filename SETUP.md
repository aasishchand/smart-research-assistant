# 🚀 Smart Research Assistant - GitHub Setup Guide

This guide will help you set up and deploy your Smart Research Assistant on GitHub.

## 📋 Prerequisites

- Git installed on your computer
- GitHub account
- OpenAI API key (get from https://platform.openai.com)

## 🔧 Step 1: Create GitHub Repository

1. **Go to GitHub** and create a new repository:
   - Repository name: `smart-research-assistant`
   - Description: `AI-powered research assistant with document analysis and live data integration`
   - Set to Public (or Private if you prefer)
   - Don't initialize with README (we already have one)

2. **Copy the repository URL** (it will look like: `https://github.com/yourusername/smart-research-assistant.git`)

## 🔗 Step 2: Connect Local Repository to GitHub

Open terminal in your project directory and run:

```bash
# Add GitHub as remote origin
git remote add origin https://github.com/yourusername/smart-research-assistant.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## 🌐 Step 3: Choose Your Deployment Method

### Option A: GitHub Codespaces (Recommended for Testing)

1. Go to your GitHub repository
2. Click "Code" → "Codespaces" → "Create codespace on main"
3. Wait for the environment to load
4. In the terminal, run:
   ```bash
   # Set up environment
   cd backend
   cp .env.example .env
   # Edit .env with your OpenAI API key
   
   # Install dependencies
   pip install -r requirements.txt
   cd ../frontend
   npm install
   
   # Start the application
   cd ../backend && python start.py &
   cd ../frontend && npm run dev
   ```

### Option B: GitHub Pages (Frontend Only)

1. Go to repository Settings → Pages
2. Source: Deploy from a branch
3. Branch: main
4. Folder: / (root)
5. The GitHub Action will automatically build and deploy

### Option C: Heroku (Full Stack Production)

1. **Install Heroku CLI** and login:
   ```bash
   heroku login
   ```

2. **Create Heroku app**:
   ```bash
   heroku create your-app-name
   ```

3. **Set environment variables**:
   ```bash
   heroku config:set OPENAI_API_KEY=your-actual-api-key
   heroku config:set SECRET_KEY=your-strong-secret-key
   heroku config:set DATABASE_URL=your-database-url
   ```

4. **Deploy**:
   ```bash
   git push heroku main
   ```

### Option D: Railway (Easy Full Stack)

1. Go to [Railway.app](https://railway.app)
2. Connect your GitHub repository
3. Set environment variables in Railway dashboard
4. Deploy automatically

## 🔑 Step 4: Configure Environment Variables

### Required Variables:
- `OPENAI_API_KEY`: Your OpenAI API key (required for AI features)
- `SECRET_KEY`: Strong random string for security
- `DATABASE_URL`: Database connection string

### Optional Variables:
- `PATHWAY_API_KEY`: For live data integration
- `FLEXPRICE_API_KEY`: For usage billing
- `REDIS_URL`: For caching (recommended for production)

## 🔒 Step 5: Security Setup

1. **Never commit .env files** (already in .gitignore)
2. **Use strong secret keys** in production
3. **Set up HTTPS** for production deployments
4. **Configure CORS** for your domain

## 🧪 Step 6: Test Your Deployment

1. **Check the application loads**
2. **Test file upload** functionality
3. **Try asking a question** (requires OpenAI API key)
4. **Verify dashboard** shows data correctly

## 🔧 Troubleshooting

### Common Issues:

1. **OpenAI API Key Error**
   - Ensure you have a valid API key
   - Check you have sufficient credits
   - Verify the key is set correctly

2. **Build Failures**
   - Check Node.js version (requires 18+)
   - Verify Python version (requires 3.9+)
   - Review build logs for specific errors

3. **Database Issues**
   - For production, use PostgreSQL instead of SQLite
   - Check database connection string format
   - Verify database permissions

4. **CORS Errors**
   - Update CORS_ORIGINS in environment variables
   - Add your domain to allowed origins

## 📈 Next Steps

1. **Custom Domain**: Set up a custom domain for your deployment
2. **Monitoring**: Add application monitoring and logging
3. **Scaling**: Consider using PostgreSQL and Redis for production
4. **Features**: Add more AI models or data sources

## 🆘 Getting Help

- Check the [DEPLOYMENT.md](DEPLOYMENT.md) for detailed deployment options
- Review GitHub Issues for common problems
- Test locally first before deploying

---

**🎉 Congratulations!** Your Smart Research Assistant is now ready for GitHub and deployment!

Choose the deployment method that best fits your needs and follow the corresponding steps above.