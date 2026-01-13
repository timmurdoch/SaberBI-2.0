# Saber BI 2.0

**Full-Stack Geospatial Analytics Platform for Sports Facility Management**

A comprehensive platform for auditing, managing, visualizing, and analyzing the provision and accessibility of sports facilities in Australia.

## 🎯 Overview

Saber BI 2.0 is designed for sports organizations, national sporting bodies, state organizations, and local governments to:

- **Manage** sports facility data with geospatial intelligence
- **Analyze** facility accessibility using isochrone analysis
- **Visualize** provision patterns with interactive choropleth maps
- **Make data-driven decisions** about sports infrastructure planning

## ✨ Key Features

### 🏟️ Facility Management
- CRUD operations for sports facilities
- Geospatial filtering by distance, bounds, and client
- Bulk upload via CSV, Shapefile, or GeoJSON
- Flexible metadata storage with JSONB

### 📊 Catchment Analysis
- Generate drive/walk/bike time isochrones using Valhalla routing
- Calculate population within catchment areas
- Integration with ABS mesh block data
- Persistent storage of analysis results

### 📈 Data Management
- Secure CSV/Shapefile/GeoJSON upload with validation
- Dynamic table creation with type inference
- SQL query interface with security validation
- Choropleth mapping on ABS boundaries

### 🗺️ Interactive Mapping
- Leaflet-based map interface
- ABS statistical boundaries (SA1, SA2, SA3, SA4, LGA, etc.)
- Custom region support
- Layer management and styling

### 🔐 Enterprise Security
- JWT authentication with refresh tokens
- Role-Based Access Control (RBAC)
- Row-level security for multi-tenancy
- Comprehensive input validation
- Rate limiting and audit logging

## 🏗️ Architecture

### Backend
- **FastAPI** - Modern async Python web framework
- **PostgreSQL + PostGIS** - Spatial database
- **SQLAlchemy** - ORM with geospatial support
- **Redis** - Rate limiting and token management

### Frontend
- **Vanilla JavaScript** - No framework dependencies
- **Leaflet.js** - Interactive mapping
- **Responsive design** - Mobile-friendly UI

### External Services
- **Valhalla** - Self-hosted routing engine for isochrones
- **ABS ArcGIS API** - Australian statistical boundaries

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- PostgreSQL 16+ with PostGIS extension
- Redis 5.0+
- Valhalla routing engine (optional, for catchment analysis)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/timmurdoch/SaberBI-2.0.git
   cd SaberBI-2.0
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   nano .env  # Edit with your configuration
   ```

   **Important**: Generate a secure `SECRET_KEY`:
   ```bash
   openssl rand -base64 32
   ```

3. **Create a virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Initialize the database**
   ```bash
   # Create database and enable PostGIS
   createdb saberbi
   psql saberbi -c "CREATE EXTENSION postgis;"

   # Run initialization script
   python init_db.py --create-admin
   ```

6. **Start the application**
   ```bash
   ./start.sh
   # Or manually:
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

7. **Access the application**
   - Web Interface: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - Default admin login: `admin` / `ChangeMe123!` ⚠️ **Change immediately!**

## 📁 Project Structure

```
SaberBI-2.0/
├── app/
│   ├── routers/          # API endpoint handlers
│   ├── services/         # Business logic layer
│   ├── models/           # SQLAlchemy ORM models
│   ├── schemas/          # Pydantic validation schemas
│   ├── middleware/       # Security and logging middleware
│   ├── validators/       # Input validation modules
│   ├── utils/            # Utility functions (auth, logging, etc.)
│   ├── database.py       # Database connection
│   └── main.py           # FastAPI application
├── frontend/
│   ├── js/               # JavaScript modules
│   ├── css/              # Stylesheets
│   └── index.html        # Main application page
├── config/
│   └── settings.py       # Application configuration
├── scripts/              # Utility scripts
├── docs/                 # Additional documentation
├── requirements.txt      # Python dependencies
├── .env.example          # Environment template
├── init_db.py            # Database initialization
├── start.sh              # Startup script
└── CLAUDE.md             # Development guidelines
```

## 🔒 Security Features

### Authentication & Authorization
- JWT tokens with access/refresh token rotation
- Password strength requirements (12+ chars, complexity)
- Account lockout after failed attempts
- Token revocation on logout

### Input Validation
- SQL injection prevention (query whitelist, parameterization)
- CSV injection detection and mitigation
- File type validation using magic numbers
- Geospatial coordinate range validation
- Request size limits

### API Security
- Rate limiting (Redis-backed, sliding window)
- CORS configuration (whitelist only)
- Security headers (CSP, HSTS, X-Frame-Options)
- Audit logging for compliance

### Data Protection
- Row-Level Security (RLS) for multi-tenancy
- Client data isolation at database level
- Encrypted database connections (SSL/TLS)
- Sanitized error responses (no information leakage)

## 🔧 Configuration

### Environment Variables

Key configuration options in `.env`:

```bash
# Database
DATABASE_URL=postgresql://user:pass@host:5432/saberbi?sslmode=require

# Security
SECRET_KEY=<generate-secure-random-key>
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Rate Limiting
REDIS_URL=redis://localhost:6379/0

# CORS
ALLOWED_ORIGINS=https://your-domain.com

# Application
DEBUG=False
LOG_LEVEL=WARNING
```

See `.env.example` for full configuration options.

## 📖 API Documentation

Interactive API documentation is available at `/docs` when the application is running.

### Core Endpoints

- **Authentication**: `/auth/login`, `/auth/refresh`, `/auth/me`
- **Facilities**: `/facilities/` (CRUD operations)
- **Catchment**: `/catchment/generate`, `/catchment/population/analyze`
- **Data**: `/data/upload-dataset/`, `/data/query/`
- **Dashboards**: `/dashboards/` (CRUD operations)

## 🧪 Development

### Code Quality Standards

This project follows the guidelines in `CLAUDE.md`:

- **Documentation**: Explain WHY, not just WHAT
- **Consistency**: Follow established patterns
- **Simplicity**: Avoid over-engineering
- **Testing**: Test business logic, not implementation

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black app/
flake8 app/
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is proprietary software. All rights reserved.

## 🆘 Support

For issues, questions, or support:

- Create an issue on GitHub
- Contact: support@saberbi.com.au

## 🙏 Acknowledgments

- Australian Bureau of Statistics for statistical boundary data
- Valhalla routing engine by Mapbox
- FastAPI and Starlette communities

---

**Version**: 2.0.0
**Last Updated**: January 2026
**Status**: Active Development
