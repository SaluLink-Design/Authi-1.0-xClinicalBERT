# Authi 1.0 - Clinical Note Analysis Application

This is a React-based Next.js application that provides a web interface for the Authi 1.0 clinical note analysis system, powered by ClinicalBERT.

## Features

- **Clinical Note Analysis**: Enter clinical notes and identify relevant medical terminology using ClinicalBERT
- **Condition Reports**: Get comprehensive reports for five target conditions:
  - Cardiac Failure
  - Hypertension
  - Diabetes insipidus
  - Diabetes mellitus type 1
  - Diabetes mellitus type 2
- **Keyword Identification**: Automatically identifies explicit keywords and ClinicalBERT-suggested terms
- **Comprehensive Data**: Displays ICD codes, treatment protocols, and medicine details for each condition

## Setup Instructions

### Prerequisites

- Node.js 18+ and npm
- Python 3.8+
- pip

### Backend Setup (Python)

1. Install Python dependencies:

```bash
pip install -r requirements.txt
```

2. Start the Flask backend server:

```bash
python app.py
```

The backend will run on `http://localhost:5000`

### Frontend Setup (Next.js)

1. Install Node.js dependencies:

```bash
npm install
```

2. Start the development server:

```bash
npm run dev
```

The frontend will run on `http://localhost:3000`

### Usage

1. Make sure both the backend and frontend servers are running
2. Open your browser to `http://localhost:3000`
3. Enter a clinical note in the text area and click "Analyze Note" to identify keywords
4. Select a condition and click "Get Condition Report" to view comprehensive information

## Project Structure

```
WOWAH/
├── app/                    # Next.js app directory
│   ├── page.tsx           # Main page component
│   ├── layout.tsx         # Root layout
│   └── globals.css        # Global styles
├── components/            # React components
│   ├── ClinicalNoteInput.tsx
│   ├── ConditionSelector.tsx
│   └── ConditionResults.tsx
├── app.py                 # Flask backend API
├── requirements.txt       # Python dependencies
├── package.json          # Node.js dependencies
└── *.csv                 # Data files
```

## API Endpoints

- `POST /api/analyze` - Analyze a clinical note and return keywords
- `POST /api/report` - Get a comprehensive report for a condition
- `GET /api/conditions` - Get list of available conditions
- `GET /api/health` - Health check endpoint

## Notes

- The first time you run the backend, it will download the ClinicalBERT model (~400MB), which may take a few minutes
- The CSV files must be in the same directory as `app.py` for the backend to load them correctly
