# 📊 Professional YAML to Excel Converter

A high-performance, secure, and modular API service built with **FastAPI** to convert YAML data files into professional Excel reports. This service features automatic chart generation, financial and HR analytics, RTL support, and a robust security layer.

## 🚀 Key Features

- **Professional Excel Reports**: Auto-formatting, styling, and multi-level headers.
- **Smart Analytics**: Built-in support for Financial and HR data analysis.
- **Dynamic Charts**: Automatically geneates charts based on data types (e.g., Income vs Expense, Department Performance).
- **High Performance**: Asynchronous file processing and thread-pool management for non-blocking I/O.
- **Security First**: SQLite-based duplicate file detection, secure parsing, and validation.
- **RTL Support**: Full support for Right-to-Left languages (Persian/Arabic).

## 🛠️ Tech Stack

- **Framework**: FastAPI (Python 3.9+)
- **Data Processing**: Pandas, OpenPyXL
- **Parsing**: PyYAML
- **Security**: SQLite, Hashlib
- **Logging**: Structlog

## 📋 Prerequisites

- Python 3.8 or higher
- pip (Python Package Manager)

## 🏃‍♂️ Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Server

**Option A: Simple Run (Production-like)**
```bash
python main.py
```

**Option B: Development Mode (Auto-reload)**
```bash
uvicorn main:app --reload
```

*The server will start at `http://127.0.0.1:8000`*

### 3. API Documentation

Once running, access the interactive API documentation at:
- **Swagger UI**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc**: [http://localhost:8000/redoc](http://localhost:8000/redoc)

## 🧪 How to Test

1. Open `http://localhost:8000/docs`.
2. Locate the `POST /yaml-to-excel` endpoint.
3. Upload one of the sample YAML files provided in the `example_yamls` directory.
4. Download the generated Professional Excel report.

---
*Built for high-scale document processing workflows.*