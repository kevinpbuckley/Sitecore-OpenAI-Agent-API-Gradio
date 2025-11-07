# Setup Guide - Sitecore AI Agent

## Quick Setup

1. **Copy the example environment file:**
   ```bash
   copy .env.example .env
   ```

2. **Get your OpenAI API Key:**
   - Go to https://platform.openai.com/api-keys
   - Create a new API key
   - Copy it to your `.env` file

3. **Get your Sitecore credentials:**
   - Login to your Sitecore Cloud Portal
   - Navigate to Settings → API Keys (or Automation section)
   - Create new OAuth credentials
   - Copy Client ID and Client Secret to your `.env` file

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the agent:**
   ```bash
   python main.py
   ```

6. **Open the interface:**
   - Browser will open automatically at http://localhost:7860
   - Agent will auto-initialize with your credentials
   - Look for the 🟢 green light indicating ready status

## Your .env file should look like this:

```env
OPENAI_API_KEY=sk-proj-your-actual-openai-key-here
SITECORE_CLIENT_ID=your-actual-client-id
SITECORE_CLIENT_SECRET=your-actual-client-secret
```

## Example Commands to Try:

- "List all sites available"
- "Show me pages on the main website"
- "Create a new page called 'About Us'"
- "Search for images in the media library"
- "What can you help me with?"

## Troubleshooting:

- **🔴 Red status light:** Check your credentials in .env file
- **Environment variables not loading:** Ensure .env file exists in project root
- **OpenAI errors:** Verify your API key is valid and has credits
- **Sitecore connection issues:** Confirm your OAuth credentials are active

## Security:

- ✅ Never commit .env file to git
- ✅ Keep API keys private and secure
- ✅ Use separate credentials for different environments