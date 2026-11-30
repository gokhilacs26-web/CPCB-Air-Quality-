# CPCB-Air-Quality-

About the Project

 project  focuses on analyzing air quality data collected from different cities in India.

 purpose of this project is to understand air pollution levels, study different pollutants and identify how air quality changes over time.

We use Python libraries to clean the dataset, perform analysis and create visualizations. We have also developed an interactive dashboard to  explore and compare air quality across cities.

Project Objectives

-  clean and prepare the raw air quality dataset.
-  identify missing and invalid values.
-  analyze different air pollutants such as PM2.5, PM10, NO2, NH3 and SO2.
- study AQI variations across different cities.
- understand seasonal changes in air pollution.
- visualize pollution trends using graphs and charts.
-  create an interactive dashboard for exploring air quality data.

 Dataset Setup

project uses the CPCB Air Quality dataset.

 Place the raw dataset inside `data/raw/city_day.csv`.
 The raw CSV file is ignored by Git to keep the repository lightweight.
 The ingestion module processes the raw data and generates a cleaned dataset.
 The cleaned dataset and audit log are saved inside `data/processed/`.

Project Structure

CPCB-Air-Quality-/
│
├── data/
│   ├── processed/
│   │   ├── clean_cpcb_city_day.csv
│   │   └── cpcb_ingestion_audit.log
│   │
│   └── raw/
│       └── city_day.csv
│
├── notebooks/
│
├── reports/
│   ├── figures/
│   │   ├── correlation_heatmap.png
│   │   ├── distribution_regimes.png
│   │   └── primary_envelope.png
│   │
│   └── interactive_dashboard.html
│
├── src/
│   ├── __init__.py
│   ├── analyzer.py
│   ├── ingestion.py
│   ├── test_visualizer.py
│   └── visualizer.py
│
├── .gitignore
├── README.md
├── requirements.txt
└── run_pipeline.py



Project Modules

**1. Data Ingestion (`ingestion.py`)**

Reads the raw dataset, checks the records, handles invalid values and generates a cleaned CSV file along with an audit report.

**2. Data Analysis (`analyzer.py`)**

Performs data analysis using Pandas and NumPy. It helps study pollutant concentrations, AQI patterns, seasonal variations and relationships between pollutants.

**3. Data Visualization (`visualizer.py`)**

Creates different graphs and charts using Matplotlib and Seaborn. It also uses Plotly to generate an interactive dashboard for comparing air quality across cities.

### Visualizations

The project generates the following outputs:

- Correlation Heatmap
- Distribution Regimes
- Primary Envelope Plot
- Interactive Air Quality Dashboard

All generated graphs are saved in the `reports/figures/` folder.

The interactive dashboard is saved as:

`reports/interactive_dashboard.html`

Open this HTML file in a browser to explore the dashboard.

### Requirements

Install the required Python libraries using:

```bash
pip install -r requirements.txt
```

### How to Run the Project

**Run the complete project:**

Open the terminal in the project folder and execute:

```bash
python run_pipeline.py
```

This runs the three modules in order:

1. Ingestion
2. Analysis
3. Visualization

**Run individual modules:**

```bash
python src/ingestion.py
python src/analyzer.py
python src/visualizer.py
```

### Expected Output

After successfully running the project, the following outputs will be generated:

- Cleaned air quality dataset.
- Data ingestion audit report.
- Air quality analysis results.
- Different statistical graphs and visualizations.
- Interactive CPCB Air Quality Dashboard.

### Conclusion

Through this project, we aim to understand air pollution patterns in different Indian cities using Python.

The combination of data cleaning, analysis and visualization helps us explore air quality information in a simpler way. The interactive dashboard also makes it easier to compare cities and understand pollution trends.

### Team Contributions

- Data Ingestion – [Team Member Name]
- Data Analysis – [Team Member Name]
- Data Visualization – [Team Member Name]
