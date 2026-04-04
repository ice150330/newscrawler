# News Collection & Sentiment Analysis System

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/Node.js-18+-green.svg" alt="Node.js">
  <img src="https://img.shields.io/badge/MySQL-8.0+-orange.svg" alt="MySQL">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License">
</p>

A news collection and sentiment analysis system based on **Scrapy + FastAPI + Vue3**, supporting news data crawling, sentiment analysis, keyword extraction, and report generation.

## ✨ Features

### Data Collection
- 🕷️ Scrapy-based news crawler supporting major news sources (China News, etc.)
- ⚡ Configurable crawling parameters (quantity, delay)
- 📊 Real-time crawler status and logs
- 📝 Persistent storage of crawling records

### Data Analysis
- 😊 Sentiment Analysis: Automatic identification of article sentiment (positive/negative/neutral)
- 🔑 Keyword Extraction: TF-IDF based keyword extraction
- 📈 Report Generation: Multi-dimensional sentiment analysis reports

### Data Visualization
- 📊 Dashboard: Real-time statistics, sentiment distribution, trending keywords
- 📈 Trend Charts: Time trends, category statistics
- 🗺️ Word Cloud: Visual representation of high-frequency keywords

## 🛠️ Tech Stack

### Backend
| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.9+ | Programming Language |
| FastAPI | 0.135+ | Web Framework |
| Scrapy | 2.12+ | Crawler Framework |
| SQLAlchemy | 2.0+ | ORM Framework |
| MySQL | 8.0+ | Database |
| SnowNLP | 0.12+ | Chinese Sentiment Analysis |
| jieba | 0.42+ | Chinese Word Segmentation |

### Frontend
| Technology | Version | Purpose |
|------------|---------|---------|
| Vue 3 | 3.4+ | Frontend Framework |
| TypeScript | 5.0+ | Type Support |
| Vite | 5.4+ | Build Tool |
| Naive UI | 2.40+ | UI Component Library |
| ECharts | 5.4+ | Charting Library |
| Pinia | 2.2+ | State Management |

## 🚀 Quick Start

### Requirements
- Python 3.9+
- Node.js 18+
- MySQL 8.0+

### 1. Clone Repository

```bash
git clone <your-repo-url>
cd crawler
```

### 2. Configure MySQL

Create database:

```sql
CREATE DATABASE news_crawler 
  DEFAULT CHARACTER SET utf8mb4 
  COLLATE utf8mb4_unicode_ci;
```

Edit `backend/.env` for database connection:

```ini
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=123456
MYSQL_DB=news_crawler
```

### 3. Start Backend

```bash
cd backend

# Create virtual environment (recommended)
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python init_mysql.py

# Start server
python run.py
```

Backend runs at http://localhost:8000

API docs: http://localhost:8000/docs

### 4. Start Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

Frontend runs at http://localhost:5173

### 5. Access System

Open browser and visit http://localhost:5173

## 📖 Usage Guide

### Spider Management
1. Navigate to "Spider Management" page
2. Configure crawling parameters:
   - Article count: 1-100
   - Request delay: 0-10 seconds
   - News source: Currently supports China News
3. Click "Start Collection" button
4. View real-time logs on the left, history on the right

### Sentiment Analysis
1. Navigate to "Sentiment Analysis" page
2. Select time range and news source
3. View sentiment analysis, keyword cloud, and reports

## 📁 Project Structure

```
crawler/
├── backend/                 # Backend service
│   ├── api/                 # API routes
│   │   ├── routes/          # Business routes
│   │   ├── schemas/         # Data models
│   │   └── main.py          # App entry
│   ├── crawler/             # Scrapy core
│   │   ├── spiders/         # Spider implementations
│   │   ├── middlewares.py   # Middleware
│   │   └── pipelines.py     # Data pipelines
│   ├── spiders/             # Spider configs
│   ├── database/            # Database
│   ├── analysis/            # Analysis modules
│   ├── config/              # Configuration
│   ├── init_mysql.py        # DB initialization
│   ├── clear_data.py        # Data cleanup
│   └── run.py               # Startup script
│
├── frontend/                # Frontend service
│   ├── src/
│   │   ├── api/             # API interfaces
│   │   ├── assets/          # Static resources
│   │   ├── components/      # Common components
│   │   ├── router/          # Route config
│   │   ├── stores/          # State management
│   │   ├── views/           # Page views
│   │   └── ...
│   └── package.json
│
├── data/                    # Data directory
├── logs/                    # Logs directory
└── docs/                    # Documentation
```

## 🔧 Configuration

### Crawler Config
Edit `backend/config/settings.py`:

```python
class CrawlerConfig:
    REQUEST_TIMEOUT = 30
    REQUEST_DELAY = 1
    MAX_RETRIES = 3
    LOG_LEVEL = "INFO"
```

### Analysis Config
```python
class AnalysisConfig:
    SENTIMENT_POSITIVE_THRESHOLD = 0.6
    SENTIMENT_NEGATIVE_THRESHOLD = -0.6
    KEYWORD_TOP_N = 10
```

## 🛡️ Data Management

### Clear Data
```bash
cd backend
python clear_data.py
```

### Backup Data
```bash
mysqldump -u root -p news_crawler > backup.sql
```

### Restore Data
```bash
mysql -u root -p news_crawler < backup.sql
```

## 🤝 Contributing

Contributions are welcome!

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Create Pull Request

## 📄 License

This project is licensed under the [MIT](LICENSE) License.

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/)
- [Scrapy](https://scrapy.org/)
- [Vue.js](https://vuejs.org/)
- [Naive UI](https://www.naiveui.com/)

---

<p align="center">
  If you find this project helpful, please ⭐ Star it!
</p>
