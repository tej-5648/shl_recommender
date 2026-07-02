# SHL Conversational Assessment Recommender

A highly efficient, stateless conversational API built with **FastAPI** and **Google Gemini** to recommend technical and behavioral assessments from the SHL product catalog based on user conversations. 

This project was built to accurately guide hiring managers through clarifying questions, refine recommendations dynamically, and present strictly grounded SHL assessment URLs without hallucinations.

## 🚀 Key Features

- **100% Grounded Recommendations:** The entire SHL catalog is minified and injected directly into the LLM context, entirely eliminating URL hallucinations and guaranteeing perfect retrieval grounding.
- **Stateless Architecture:** The API operates completely statelessly. The entire conversation history is passed on every turn, removing the need for complex database state or caching layers.
- **Strict JSON Enforcement:** Utilizes Gemini's `response_schema` mapped directly to FastAPI Pydantic models. This guarantees the LLM's output always conforms to the exact required JSON structure.
- **Smart Model Fallback:** Built-in fallback loop that iteratively attempts the newest Gemini flash models to ensure API stability across different SDK and key configurations.
- **Automated Evaluation Rigor:** Includes a custom `evaluate.py` testing script that calculates **Recall@10** against real-world test conversations.

## 🛠️ Tech Stack

- **Python 3.9+**
- **FastAPI** & **Uvicorn** (Web Framework & Server)
- **Pydantic** (Strict Data Validation)
- **Google GenAI SDK** (LLM Provider)
- **Docker** (Containerization for Deployment)

## 📦 Getting Started

### Prerequisites
- Python 3.9 or higher
- A valid Google Gemini API Key (`GEMINI_API_KEY`)

### Local Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/tej-5648/shl_recommender.git
   cd shl_recommender
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set your Environment Variable**
   ```bash
   # Windows (PowerShell)
   $env:GEMINI_API_KEY="your_api_key_here"
   
   # Mac/Linux
   export GEMINI_API_KEY="your_api_key_here"
   ```

4. **Run the Server**
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```

The API will now be running locally at `http://localhost:8000`.

## 🌐 API Documentation

### 1. Health Check
`GET /health`
Returns a simple 200 OK status to indicate the API is awake and running.
```json
{
  "status": "ok"
}
```

### 2. Chat Endpoint
`POST /chat`
Accepts a stateless conversation array and returns the next agent reply along with an array of relevant recommendations (if enough context has been gathered).

**Request Body:**
```json
{
  "messages": [
    {
      "role": "user",
      "content": "I am hiring a Java developer. Do you have any assessments?"
    }
  ]
}
```

**Response:**
```json
{
  "reply": "Yes, we have several assessments for Java developers. To help me recommend the most suitable ones, could you please tell me more about the role? For example, what is the seniority level of the developer you are hiring?",
  "recommendations": [],
  "end_of_conversation": false
}
```

## 📊 Automated Evaluation
To mathematically prove the effectiveness of the retrieval setup, you can run the included automated evaluation script. This script tests the API against a set of complex Markdown conversation traces and calculates the **Recall@10** metric.

```bash
python evaluate.py
```
*Note: Ensure your `API_URL` environment variable is set if you wish to test a remote deployment instead of localhost.*

## ☁️ Deployment
This project includes a production-ready `Dockerfile`. It is currently configured for 1-click deployment on platforms like Render or Fly.io. Simply link this GitHub repository to Render, and it will automatically build and deploy the Docker image.
