# ⭐ Star AI V2

An AI-powered automated newsroom that discovers news, analyzes articles using Google Gemini, intelligently selects editorial media, and automatically publishes to multiple social media platforms.

---

# Overview

Star AI V2 is a complete redesign of the media pipeline used in Star AI.

Instead of downloading the first available image, Version 2 behaves more like a human newsroom by:

- Understanding the article
- Identifying the true editorial subject
- Planning intelligent media searches
- Searching multiple providers
- Ranking media candidates
- Selecting the best editorial asset
- Publishing to social media

---

# Features

## AI News Analysis

- Google Gemini article analysis
- Entity extraction
- Story classification
- Importance scoring
- Multi-platform social post generation

---

## Media Intelligence V2

- Editorial Brief generation
- Editorial Focus extraction
- Intelligent Query Planner
- Multi-provider routing
- Wikimedia integration
- YouTube integration
- Editorial scoring engine
- Candidate ranking
- Editorial filtering

---

## Publishing

- Instagram
- Facebook
- X (Twitter)

---

## Current Architecture

```
Article
    │
    ▼
RSS Reader
    │
    ▼
Gemini Analysis
    │
    ▼
Editorial Brief
    │
    ▼
Editorial Focus
    │
    ▼
Media Provider Router
    │
    ▼
Candidate Collection
    │
    ▼
Editorial Judge
    │
    ▼
Best Media Selected
    │
    ▼
Draft Creation
    │
    ▼
Publishing
```

---

# Project Structure

```
Star-AI/

├── ai/
├── collector/
├── config/
├── core/
├── data/
├── database/
├── media/
│   ├── intelligence/
│   ├── providers/
│   ├── ranking/
│
├── publisher/
├── reader/
├── tests/
│
├── main.py
├── requirements.txt
├── .env.example
├── README.md
```

---

# Technologies

- Python 3.12
- Google Gemini API
- YouTube Data API v3
- Wikimedia Commons API
- Instagram Graph API
- Facebook Graph API
- X API

---

# Installation

Clone the repository.

```bash
git clone https://github.com/YOUR_USERNAME/star-ai-v2.git
```

Enter the project.

```bash
cd star-ai-v2
```

Create a virtual environment.

```bash
python -m venv venv
```

Activate it.

Linux / macOS

```bash
source venv/bin/activate
```

Windows

```bash
venv\Scripts\activate
```

Install dependencies.

```bash
pip install -r requirements.txt
```

Create your environment file.

```bash
cp .env.example .env
```

Fill in your API keys inside `.env`.

Run Star AI.

```bash
python main.py
```

---

# Environment Variables

The following API keys are required.

```
GEMINI_API_KEY=

YOUTUBE_API_KEY=

INSTAGRAM_ACCESS_TOKEN=
INSTAGRAM_BUSINESS_ACCOUNT_ID=

FACEBOOK_ACCESS_TOKEN=
FACEBOOK_PAGE_ID=

X_API_KEY=
X_API_SECRET=
X_ACCESS_TOKEN=
X_ACCESS_SECRET=
```

---

# Current Capabilities

✅ RSS news collection

✅ AI article understanding

✅ Intelligent editorial media selection

✅ Wikimedia media search

✅ YouTube media search

✅ Editorial ranking

✅ Instagram publishing

✅ Facebook publishing

✅ X publishing

---

# Roadmap

## Version 2.1

- Better editorial subject detection
- Topic-aware media intelligence
- Improved media ranking
- Better official media selection

## Version 2.2

- Configurable newsrooms

Examples:

- AI
- Space
- Sports
- Gaming
- Anime
- Movies
- Business

Each newsroom will have its own media strategy and publishing workflow.

---

# License

This project is licensed under the MIT License.

---

# Author

Developed by **Buhari Moyi**

Star AI is an autonomous AI newsroom designed to discover, understand, illustrate, and publish high-quality news content with minimal human intervention.