# AI Text Humanizer

A tool to rewrite AI-generated text to bypass detection systems.

## 🚀 **UPDATED: Now using DeepSeek API**

**Why DeepSeek?**
- ✅ **99% cheaper** than OpenAI ($0.0001 vs $0.002 per 1K tokens)
- ✅ **More stable** than Hugging Face (no connection errors)
- ✅ **High quality** output (comparable to GPT-4)
- ✅ **Fast** response times

## 📋 **Setup Instructions**

### 1. Get DeepSeek API Key (FREE)
1. Go to https://platform.deepseek.com/
2. Sign up for a free account
3. Navigate to https://platform.deepseek.com/api_keys
4. Create a new API key
5. Copy the key (starts with `sk-...`)

### 2. Configure Backend
1. Open `backend/.env`
2. Replace `your_deepseek_api_key_here` with your actual API key:
   ```
   DEEPSEEK_API_KEY=sk-your-actual-key-here
   ```

### 3. Install & Run

#### Backend
```bash
cd backend
pip install -r requirements.txt
python main.py
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

### 4. Access Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 💰 **Pricing**

**DeepSeek Pricing:**
- Input: $0.14 per million tokens
- Output: $0.28 per million tokens
- **Average cost per humanization**: ~$0.0002 (3 passes × 500 tokens)

**Example costs:**
- 1,000 humanizations: ~$0.20
- 10,000 humanizations: ~$2.00
- 100,000 humanizations: ~$20.00

## 🎯 **Features**

### Two Modes:
1. **Basic Mode** (FREE)
   - Rule-based text replacement
   - No API calls
   - Instant results

2. **Advanced Mode** (DeepSeek AI)
   - 3-pass AI humanization
   - Removes AI fingerprints
   - Adds human-like imperfections
   - ~20-30 seconds per request

### Additional Features:
- ✅ Citation protection (preserves academic citations)
- ✅ UK English conversion
- ✅ Multi-variant output (3 different versions)
- ✅ QuillBot-style interface

## 🔧 **Project Structure**
- `backend/`: FastAPI application (Python)
  - `core/humanizer.py`: Main AI humanization engine
  - `core/citation_protector.py`: Protects citations during rewriting
  - `core/uk_converter.py`: US to UK English converter
- `frontend/`: Next.js application (React/TypeScript)
- `training/`: Scripts for model training and data processing

## 📊 **How It Works**

### Advanced Mode (3-Pass Strategy):
```
AI Text Input
    ↓
[Pass 1] Add complexity & variation (temp=0.8)
    ↓
[Pass 2] Remove AI-typical patterns (temp=0.95)
    ↓
[Pass 3] Add human imperfections (temp=0.95)
    ↓
Humanized Output (3 variants)
```

### What Gets Changed:
- ❌ Removes: "Furthermore", "Moreover", "Additionally", "demonstrates", "indicates"
- ✅ Adds: Hedging words ("seems", "appears"), varied sentence lengths, vague references
- ✅ Preserves: Academic citations, technical terms, proper nouns

## 🔒 **Security**

⚠️ **IMPORTANT**: Never commit your `.env` file to version control!

Add to `.gitignore`:
```
backend/.env
```

## 🆘 **Troubleshooting**

### "WARNING: DEEPSEEK_API_KEY not found"
- Make sure you've created `backend/.env` file
- Check that the API key is correctly formatted
- Ensure no extra spaces around the key

### Connection Errors
- DeepSeek is much more stable than Hugging Face
- If errors persist, check your internet connection
- Verify API key is valid at https://platform.deepseek.com/api_keys

### Frontend Can't Connect to Backend
- Ensure backend is running on port 8000
- Check CORS settings in `backend/main.py`
- Verify frontend is calling `http://localhost:8000/api/humanize`

## 📝 **License**

MIT License - Feel free to use for personal or commercial projects.
