# ai-shades-backend

AI-powered backend for wall color analysis and simulation.

## Tech Stack
- **Framework**: FastAPI (Python)
- **AI Models**: Google Gemini 2.5 Flash, Replicate (SAM + SDXL ControlNet)
- **Computer Vision**: OpenCV
- **Server**: Uvicorn

## Environment Variables Required

Create a `.env` file in the root directory with the following:

```env
GEMINI_API_KEY=your_gemini_api_key
REPLICATE_API_TOKEN=your_replicate_token
```

## Setup Instructions

1. **Clone the repository**:
   ```bash
   git clone https://github.com/akshara120319/ai-shades-backend.git
   cd ai-shades-backend
   ```

2. **Create and activate Virtual Environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the server**:
   ```bash
   uvicorn main:app --reload
   ```

## API Overview
- `GET /`: Health check
- `POST /analyze`: Analyzes bright and low-light images for color suggestions.
- `POST /simulate-paint`: Generates a realistic painted wall image using SDXL and SAM.

## Security Note
No API keys are included in this repository. Ensure you set up your `.env` file locally.
