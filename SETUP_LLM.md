# LLM Setup Instructions

## Quick Setup (Before Your Draft!)

### 1. Get Gemini API Key
1. Go to: https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy your API key

### 2. Create .env file
```bash
cp env.example .env
```

### 3. Edit .env file
Open `.env` and add your API key:
```
GEMINI_API_KEY=your_actual_api_key_here
LLM_MODEL=gemini-1.5-flash
```

### 4. Test LLM Connection
```bash
python3 llm_service.py
```

You should see: ✅ LLM service working

### 5. Start Your Draft Assistant
```bash
python3 api_server.py
```

Then open `frontend/index.html` in your browser.

## Features

- **AI Insights**: Top 10 player recommendations now include AI-powered analysis
- **Injury Status**: All recommendations show injury badges when applicable
- **Team Setup Modal**: Fixed - now working properly!

## Model Options

You can change the model in `.env`:
- `gemini-1.5-flash` (default, fastest, cheapest)
- `gemini-1.5-pro` (more accurate, slower)
- `gemini-pro` (legacy model)

## Troubleshooting

**No AI insights showing?**
- Check that your API key is correct in `.env`
- Run `python3 llm_service.py` to test connection
- Check API server logs for errors

**API key not found?**
- Make sure `.env` file exists in project root
- No quotes around the API key
- Restart the API server after adding key

## Cost

Gemini 1.5 Flash is very cheap:
- Input: $0.075 per 1M tokens
- Output: $0.30 per 1M tokens
- Your draft will cost ~$0.01-0.05 total

Good luck with your draft! 🏀

