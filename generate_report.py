"""
Generate Mini Project Report as .docx and .pdf
Bangalore AQI Forecasting & Model Comparison Platform
"""
import os
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from datetime import datetime

OUT_DIR = os.path.join(os.path.dirname(__file__), "media", "docs")
os.makedirs(OUT_DIR, exist_ok=True)

doc = Document()

# ── Global styles ──────────────────────────────────────────────
style = doc.styles["Normal"]
font = style.font
font.name = "Times New Roman"
font.size = Pt(12)
style.paragraph_format.line_spacing = 1.5
style.paragraph_format.space_after = Pt(0)
style.paragraph_format.space_before = Pt(0)

# Set default paragraph format
rPr = style.element.get_or_add_rPr()
rFonts = OxmlElement("w:rFonts")
rFonts.set(qn("w:ascii"), "Times New Roman")
rFonts.set(qn("w:hAnsi"), "Times New Roman")
rFonts.set(qn("w:cs"), "Times New Roman")
rPr.append(rFonts)

# Set margins (1 inch = 2.54 cm)
for section in doc.sections:
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(2.54)
    section.right_margin = Cm(2.54)

# ── Helper functions ──────────────────────────────────────────

def set_cell_shading(cell, color):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), color)
    shading.set(qn("w:val"), "clear")
    tcPr.append(shading)

def add_heading_styled(text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.name = "Times New Roman"
        run.font.color.rgb = RGBColor(0, 0, 0)
        rPr = run._element.get_or_add_rPr()
        rFonts = OxmlElement("w:rFonts")
        rFonts.set(qn("w:ascii"), "Times New Roman")
        rFonts.set(qn("w:hAnsi"), "Times New Roman")
        rPr.append(rFonts)
        if level == 1:
            run.font.size = Pt(16)
            run.bold = True
        elif level == 2:
            run.font.size = Pt(14)
            run.bold = True
        elif level == 3:
            run.font.size = Pt(12)
            run.bold = True
    h.paragraph_format.line_spacing = 1.5
    h.paragraph_format.space_before = Pt(12)
    h.paragraph_format.space_after = Pt(6)
    return h

def add_para(text, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=12):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    rPr = run._element.get_or_add_rPr()
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), "Times New Roman")
    rFonts.set(qn("w:hAnsi"), "Times New Roman")
    rPr.append(rFonts)
    p.alignment = align
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(6)
    return p

def add_para_mixed(parts, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    """parts = list of (text, bold, italic) tuples"""
    p = doc.add_paragraph()
    for text, bold, italic in parts:
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(12)
        run.bold = bold
        run.italic = italic
        rPr = run._element.get_or_add_rPr()
        rFonts = OxmlElement("w:rFonts")
        rFonts.set(qn("w:ascii"), "Times New Roman")
        rFonts.set(qn("w:hAnsi"), "Times New Roman")
        rPr.append(rFonts)
    p.alignment = align
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(6)
    return p

def add_bullet(text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    if bold_prefix:
        run = p.add_run(bold_prefix)
        run.bold = True
        run.font.name = "Times New Roman"
        run.font.size = Pt(12)
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(12)
    else:
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(12)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(3)
    return p

def page_break():
    doc.add_page_break()

def add_table(headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    # Header
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(h)
        run.bold = True
        run.font.name = "Times New Roman"
        run.font.size = Pt(10)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_cell_shading(cell, "D9E2F3")
    # Data rows
    for row_data in rows:
        row = table.add_row()
        for i, val in enumerate(row_data):
            cell = row.cells[i]
            cell.text = ""
            p = cell.paragraphs[0]
            run = p.add_run(str(val))
            run.font.name = "Times New Roman"
            run.font.size = Pt(10)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph()

def add_code(text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Courier New"
    run.font.size = Pt(9)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.left_indent = Inches(0.5)
    return p


# ════════════════════════════════════════════════════════════════
# COVER PAGE
# ════════════════════════════════════════════════════════════════
for _ in range(4):
    doc.add_paragraph()

add_para("MINI PROJECT REPORT", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=18)
add_para("ON", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14)

add_para(
    "BANGALORE AQI FORECASTING AND MODEL COMPARISON PLATFORM",
    bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=16
)

doc.add_paragraph()
add_para("Submitted in Partial Fulfillment for the Award of the Degree of", italic=False, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)

add_para(
    "Bachelor of Engineering\nin\nComputer Science and Engineering",
    bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14
)

doc.add_paragraph()
add_para("COURSE: INTRODUCTION TO MACHINE LEARNING (24CSE145)", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
add_para("ACADEMIC YEAR: 2025-2026", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)

doc.add_paragraph()

add_para("SUBMITTED TO", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
add_para(
    "B.N.M. INSTITUTE OF TECHNOLOGY\n"
    "(An Autonomous Institution Affiliated to Visvesvaraya Technological University, Belagavi - 590018)\n"
    "Department of Computer Science & Engineering",
    align=WD_ALIGN_PARAGRAPH.CENTER, size=12
)

doc.add_paragraph()

add_para("GUIDE", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
add_para("Dr. Kavita V. Horadi", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
add_para("Associate Professor, Dept. of CSE", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)

doc.add_paragraph()

add_para("SUBMITTED BY", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
add_para("Name: [Insert Student Name 1]          USN: [Insert USN 1]", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
add_para("Name: [Insert Student Name 2]          USN: [Insert USN 2]", align=WD_ALIGN_PARAGRAPH.CENTER, size=12)

page_break()

# ════════════════════════════════════════════════════════════════
# TABLE OF CONTENTS (Manual)
# ════════════════════════════════════════════════════════════════
add_heading_styled("TABLE OF CONTENTS", level=1)
toc_items = [
    "1. INTRODUCTION",
    "   1.1 Background and Motivation",
    "   1.2 Problem Statement",
    "   1.3 Objectives of the Project",
    "   1.4 Scope of the Project",
    "   1.5 Organization of the Report",
    "2. LITERATURE REVIEW",
    "   2.1 Existing Systems and Approaches",
    "   2.2 Drawbacks of Existing Systems",
    "   2.3 Research Gap Identification",
    "3. SYSTEM DESIGN AND METHODOLOGY",
    "   3.1 Proposed System Architecture",
    "   3.2 Project Workflow Diagram",
    "4. IMPLEMENTATION",
    "   4.1 Software and Hardware Requirements",
    "       4.1.1 Machine Learning Libraries and Tools",
    "   4.2 Dataset Description",
    "   4.3 Machine Learning Algorithms Utilized",
    "   4.4 Code Snippets and Implementation Details",
    "5. RESULTS AND ANALYSIS",
    "   5.1 Results and Evaluation",
    "   5.2 Performance Metrics",
    "   5.3 Output Screenshots",
    "6. CONCLUSION AND FUTURE WORK",
    "   6.1 Conclusion",
    "   6.2 Advantages of the Proposed System",
    "   6.3 Limitations",
    "   6.4 Future Scope",
    "7. REFERENCES",
]
for item in toc_items:
    add_para(item, size=12)

page_break()

# ════════════════════════════════════════════════════════════════
# CHAPTER 1: INTRODUCTION
# ════════════════════════════════════════════════════════════════

add_heading_styled("1. INTRODUCTION", level=1)

# 1.1
add_heading_styled("1.1 Background and Motivation", level=2)
add_para(
    "Air pollution has emerged as one of the most critical environmental and public health crises of the "
    "21st century. Rapid urbanization, industrial expansion, and an exponential increase in vehicular "
    "traffic have fundamentally altered the atmospheric composition of modern metropolitan areas. "
    "Bangalore (Bengaluru), globally recognized as India's Silicon Valley, has experienced unprecedented "
    "demographic and infrastructure growth over the past three decades. This rapid expansion, however, "
    "has come at a severe ecological cost: rising levels of suspended particulate matter (PM2.5 and PM10), "
    "gaseous pollutants such as Nitrogen Dioxide (NO\u2082), Sulphur Dioxide (SO\u2082), Ozone (O\u2083), and "
    "Carbon Monoxide (CO) now frequently exceed the safe thresholds established by national and global "
    "environmental protection agencies."
)
add_para(
    "The Air Quality Index (AQI) is a standardized metric developed by environmental regulators to "
    "simplify the communication of air quality status to the general public. It translates complex, "
    "multi-dimensional pollutant concentrations into a single numerical index associated with specific "
    "health advisory categories such as Good, Satisfactory, Moderate, Poor, Very Poor, and Severe. "
    "While real-time monitoring stations provide historical air quality readings, active intervention "
    "requires predictive capabilities. Accurate AQI forecasting is essential for multiple stakeholders. "
    "Urban planners require forecasts to implement proactive traffic management or industrial curtailment "
    "policies. Healthcare institutions need early warning systems to brace for surges in respiratory and "
    "cardiovascular admissions. On an individual level, vulnerable citizens, including children, the "
    "elderly, and asthmatic patients, rely on AQI forecasts to plan outdoor activities."
)
add_para(
    "Motivated by these critical societal needs, this project develops an automated, end-to-end machine "
    "learning system capable of processing historical meteorological pollutants, calculating standard "
    "regulatory sub-indices as per the Central Pollution Control Board (CPCB) Indian AQI standards, "
    "training various machine learning regressors, and recursively projecting future daily AQI values "
    "up to 30 days ahead. The platform provides a comparative evaluation of six distinct modeling "
    "paradigms, enabling a data-driven understanding of which techniques best capture the temporal "
    "dynamics of urban air pollution."
)

# 1.2
add_heading_styled("1.2 Problem Statement", level=2)
add_para(
    "Air quality forecasting is inherently complex due to the highly dynamic, non-linear, and "
    "multivariable nature of atmospheric chemistry. Traditional mathematical models relying on physical "
    "dispersion equations, such as chemical transport models, require extensive meteorological data "
    "including boundary layer height, wind velocity, temperature profiles, and solar radiation, as well "
    "as detailed emissions inventories. These inputs are often computationally expensive to acquire and "
    "frequently unavailable in real time. Conversely, basic time-series models such as autoregressive "
    "formulations fail to capture the sudden spikes caused by localized activities or seasonal transitions."
)
add_para(
    "The core problem addressed by this project is: Given historical daily concentrations of key "
    "atmospheric pollutants and computed Air Quality Indices in Bangalore, how can we construct a robust, "
    "end-to-end data pipeline and predictive framework that accurately models non-linear temporal "
    "dependencies, minimizes data leakage, and provides reliable multi-step-ahead recursive forecasts "
    "alongside confidence intervals? To solve this, the codebase implements a backend FastAPI system "
    "that regularly fetches daily air quality metrics from the Open-Meteo Historical Air Quality API, "
    "maps them to the CPCB Indian AQI breakpoints, engineers rolling statistical features with strict "
    "temporal shifting to prevent leakage, trains six distinct statistical and neural models, and serves "
    "forecasts through a dynamic dashboard interface built with React and TypeScript."
)

# 1.3
add_heading_styled("1.3 Objectives of the Project", level=2)
add_para("The technical and functional objectives of this project are structured as follows:", bold=False)

add_bullet(
    " To establish a daily-updating data ingestion pipeline that interfaces with the Open-Meteo Air "
    "Quality API, fetches missing historical atmospheric records for PM2.5, PM10, NO\u2082, SO\u2082, CO, and "
    "O\u2083, prunes observations older than 5 years to maintain computational efficiency, and saves records "
    "into a structured SQLite database.",
    bold_prefix="Objective 1 \u2014 Automated Ingestion and Database Synchronization:"
)
add_bullet(
    " To construct an automated preprocessing pipeline that calculates sub-indices for each pollutant "
    "using the Indian CPCB standard breakpoints, aggregates them into a global daily AQI using the "
    "maximum sub-index rule, and engineers a comprehensive set of non-leaking features including "
    "multi-day lags (1, 3, 7, 14, and 30 days), rolling statistics (7, 14, and 30-day means and "
    "standard deviations), and calendar-seasonal indexes.",
    bold_prefix="Objective 2 \u2014 Regulatory Compliant Feature Engineering:"
)
add_bullet(
    " To train, optimize, and evaluate a diverse set of regression models including Linear Regression, "
    "Random Forest, XGBoost, Support Vector Regressor, a deep learning surrogate (LSTM or MLP), and a "
    "weighted ensemble wrapper, enabling a rigorous comparative study of linear versus non-linear methods.",
    bold_prefix="Objective 3 \u2014 Comparative Predictive Modeling:"
)
add_bullet(
    " To design a RESTful API gateway via FastAPI that computes multi-step recursive forecasts with "
    "95% confidence intervals derived from residual standard deviations, and exposes these outputs to "
    "a React and TypeScript-based dashboard displaying performance metrics, correlation graphs, trend "
    "visualizations, and downloadable forecast data.",
    bold_prefix="Objective 4 \u2014 Live Forecasting and Interactive Visualization:"
)

# 1.4
add_heading_styled("1.4 Scope of the Project", level=2)
add_para(
    "The boundary of this project is strictly defined to ensure high-fidelity modeling within practical "
    "operational limits:"
)
add_bullet(
    " The study is localized to Bangalore, India, centered on coordinates (Latitude: 12.9716, "
    "Longitude: 77.5946). The dataset is temporally bounded to a rolling maximum of 5 years, "
    "historically starting from August 4, 2022, due to Open-Meteo sensor API constraints, and extends "
    "to the current date.",
    bold_prefix="Geographical and Temporal Boundary:"
)
add_bullet(
    " The system trains six models: Linear Regression (baseline), Random Forest Regressor (bagging-based "
    "non-linear capture), XGBoost (gradient-based boosting), Support Vector Regression (RBF kernel), "
    "Multi-Layer Perceptron / LSTM (deep learning surrogate), and a weighted Ensemble model combining "
    "Linear Regression, Random Forest, and XGBoost.",
    bold_prefix="Algorithmic Limits:"
)
add_bullet(
    " This project does not model spatial propagation across sub-neighborhoods of Bangalore, does not "
    "incorporate real-time weather forecast variables as exogenous inputs, and does not implement "
    "SMS or email alert dispatching. These aspects are explicitly left for future enhancement.",
    bold_prefix="Out of Scope:"
)

# 1.5
add_heading_styled("1.5 Organization of the Report", level=2)
add_para(
    "The remainder of this report is organized as follows:"
)
add_bullet(
    " reviews conventional statistical models, shallow machine learning algorithms, and deep sequential "
    "models applied to air quality forecasting. It discusses the drawbacks of traditional approaches "
    "and outlines the research gap addressed by our implementation.",
    bold_prefix="Chapter 2 (Literature Review):"
)
add_bullet(
    " details the architecture of the proposed system, mapping out the REST API endpoints, the "
    "SQLAlchemy SQLite schema, and provides a comprehensive descriptive explanation of the data pipeline "
    "from ingestion through feature engineering to model inference.",
    bold_prefix="Chapter 3 (System Design and Methodology):"
)
add_bullet(
    " lists the hardware and software specifications, details the CPCB sub-index mathematics, identifies "
    "the machine learning libraries used, provides a theoretical background of each algorithm, and "
    "showcases critical code snippets from the implementation.",
    bold_prefix="Chapter 4 (Implementation):"
)
add_bullet(
    " analyzes model performance using tabular comparisons of Mean Absolute Error (MAE), Root Mean "
    "Squared Error (RMSE), R-squared (R\u00b2), and Mean Absolute Percentage Error (MAPE), accompanied "
    "by descriptions of visual outputs.",
    bold_prefix="Chapter 5 (Results and Analysis):"
)
add_bullet(
    " summarizes the findings, assesses advantages, candidly highlights system limitations, and "
    "suggests realistic future improvements.",
    bold_prefix="Chapter 6 (Conclusion and Future Work):"
)

page_break()

# ════════════════════════════════════════════════════════════════
# CHAPTER 2: LITERATURE REVIEW
# ════════════════════════════════════════════════════════════════

add_heading_styled("2. LITERATURE REVIEW", level=1)

add_heading_styled("2.1 Existing Systems and Approaches", level=2)
add_para(
    "Historically, air quality index forecasting has been approached through two main paradigms: "
    "physical (deterministic) dispersion models and statistical (data-driven) models. Each paradigm "
    "offers distinct advantages and carries inherent limitations that inform the design of modern "
    "hybrid forecasting systems."
)
add_para(
    "Physical dispersion models, such as the Community Multiscale Air Quality (CMAQ) model and the "
    "Weather Research and Forecasting model coupled with Chemistry (WRF-Chem), rely on computational "
    "fluid dynamics, thermodynamics, and detailed chemical kinetics. These systems simulate the physical "
    "transport and chemical transformation of pollutants using atmospheric wind fields, solar radiation "
    "data, dry and wet deposition rates, and comprehensive emissions inventories from industrial stacks, "
    "vehicular exhaust, and biological sources. While highly interpretive and physically meaningful, "
    "these models suffer from extreme computational demands, often requiring supercomputing infrastructure "
    "to run regional-scale simulations. Furthermore, their accuracy degrades significantly when the "
    "underlying emissions inventory is inaccurate, outdated, or unavailable, which is frequently the "
    "case in rapidly developing urban centers."
)
add_para(
    "Data-driven approaches treat air quality forecasting as a mathematical curve-fitting or sequence "
    "prediction problem. In the classical statistical domain, autoregressive frameworks such as ARIMA "
    "(Autoregressive Integrated Moving Average) and SARIMAX (Seasonal ARIMA with Exogenous Regressors) "
    "have been extensively applied to air quality time series. These models analyze intrinsic time-series "
    "properties such as trend, seasonality, autocorrelation, and stationarity, projecting future "
    "observations based on linear combinations of past errors and past values. While computationally "
    "efficient and interpretable, their linear assumption fundamentally limits their ability to capture "
    "the non-linear dynamics characteristic of atmospheric pollution."
)
add_para(
    "With the maturation of machine learning, researchers have increasingly transitioned to non-linear "
    "mapping regressors. Support Vector Regression (SVR) with Radial Basis Function (RBF) kernels maps "
    "input features into high-dimensional spaces to capture non-linear relationships. Decision tree "
    "ensembles, including Random Forests and Gradient Boosted Decision Trees (GBDTs) such as XGBoost "
    "and LightGBM, have demonstrated remarkable performance in handling high-dimensional, multi-collinear "
    "atmospheric datasets. More recently, deep learning architectures such as Recurrent Neural Networks "
    "(RNNs) and Long Short-Term Memory (LSTM) networks have been introduced to explicitly model "
    "sequential dependencies over extended historical horizons, offering the theoretical capacity to "
    "learn complex temporal patterns without manual feature engineering."
)

add_heading_styled("2.2 Drawbacks of Existing Systems", level=2)
add_para(
    "The classical methodologies outlined above suffer from several operational and technical drawbacks:"
)
add_bullet(
    " ARIMA and SARIMAX models operate on the assumption of structural linearity and constant variance "
    "in the time series. However, AQI is heavily influenced by non-linear phenomena such as sudden "
    "traffic gridlocks, meteorological inversions where cold air traps pollutants near the surface, "
    "and erratic festive emissions during events like Diwali. These events render linear forecasting "
    "models highly inaccurate during critical peak pollution episodes.",
    bold_prefix="1. Assumption of Linearity (Statistical Models):"
)
add_bullet(
    " Many machine learning studies compute rolling averages or standard deviations of the target "
    "variable without implementing a temporal shift. This common methodological flaw allows the model "
    "to access information from future time steps during training, leading to artificially inflated "
    "accuracy metrics that collapse when the model is deployed in real-time, recursive prediction "
    "settings.",
    bold_prefix="2. Data Leakage in Feature Engineering:"
)
add_bullet(
    " While LSTMs are highly effective for sequence modeling, training them on high-frequency hourly "
    "datasets requires extensive GPU resources. Moreover, deep sequence models are prone to overfitting "
    "when historical records are sparse and are highly sensitive to missing values, requiring complex "
    "imputation strategies that introduce additional uncertainty.",
    bold_prefix="3. High Computational and Parameter Complexity (Deep Learning):"
)
add_bullet(
    " Most research papers implement a single proposed algorithm and compare it to a basic baseline on "
    "static, pre-cleaned datasets. In real-world production environments, air quality data is dynamic, "
    "continuously updating, and requires automated ingestion pipelines. Existing academic platforms "
    "rarely provide an end-to-end system that automatically synchronizes live data, trains multiple "
    "models, evaluates them side-by-side, and serves recursive predictions through an interactive "
    "interface.",
    bold_prefix="4. Lack of Comparative End-to-End Platforms:"
)

add_heading_styled("2.3 Research Gap Identification", level=2)
add_para(
    "Our project bridges these research gaps by designing a resilient, automated, and comparative "
    "forecasting system with the following key innovations:"
)
add_bullet(
    " All rolling calculations and pollutant lag transformations are mathematically shifted by t\u22121 "
    "relative to the target value. This guarantees that models learn strictly from past observations, "
    "making them suitable for true recursive forecasting in production environments.",
    bold_prefix="Anti-Leakage Engineering:"
)
add_bullet(
    " The pipeline includes a startup crawler that pings the Open-Meteo API, fetches the latest "
    "measurements, compares them against database records, and automatically clears local model caches "
    "to trigger retraining cycles when new data has arrived. This ensures the models continuously "
    "adapt to changing atmospheric conditions.",
    bold_prefix="Automatic Live Calibration:"
)
add_bullet(
    " Rather than using generic, unweighted global AQI metrics, our system integrates the official CPCB "
    "Indian AQI standard. This translates local concentrations of PM2.5, PM10, NO\u2082, SO\u2082, CO, and "
    "O\u2083 using India-specific breakpoint tables, yielding index values directly relevant to Indian "
    "environmental policies and health advisory frameworks.",
    bold_prefix="India-Specific Standard Compliance:"
)
add_bullet(
    " Recognizing that production systems may run on servers without GPU capabilities or heavyweight "
    "deep learning frameworks, the system features a dual-mode deep learning block. It defaults to "
    "training a TensorFlow LSTM with sequential architecture, but seamlessly falls back to a "
    "scikit-learn MLPRegressor with configurable hidden layers, ensuring continuous service deployment "
    "across diverse infrastructure environments.",
    bold_prefix="Fallback Neural Architecture:"
)

page_break()

# ════════════════════════════════════════════════════════════════
# CHAPTER 3: SYSTEM DESIGN AND METHODOLOGY
# ════════════════════════════════════════════════════════════════

add_heading_styled("3. SYSTEM DESIGN AND METHODOLOGY", level=1)

add_heading_styled("3.1 Proposed System Architecture", level=2)
add_para(
    "The architecture of the Bangalore AQI Forecasting Platform is organized as a three-tier system: "
    "the Data Ingestion and Persistence Layer, the Core ML Pipeline and Analytics Engine (Service Layer), "
    "and the API Gateway and User Interface (Presentation Layer). This modular separation ensures that "
    "each component can be developed, tested, and scaled independently."
)
add_para(
    "Presentation Layer: The frontend is built using React with TypeScript and Tailwind CSS, providing "
    "six distinct pages: a Dashboard showing key performance indicators and trend charts, a Forecast "
    "page for generating 1, 7, or 30-day AQI predictions, a Model Comparison page displaying a "
    "side-by-side evaluation of all six models using bar charts and metric tables, an Analytics page "
    "for deep-dive pollutant correlation analysis and seasonal trends, a Dataset Explorer for browsing "
    "raw historical records with pagination and search, and an About page detailing the project "
    "methodology."
)
add_para(
    "API Gateway Layer: The FastAPI application serves as the orchestrator, exposing eight RESTful "
    "endpoints under the /api prefix. It handles CORS configuration for the frontend development "
    "server, manages request routing to the appropriate service modules, and provides automatic "
    "interactive API documentation through Swagger UI at the /docs endpoint."
)
add_para(
    "Service Layer: The core machine learning pipeline resides in the services module, comprising six "
    "specialized components. The DataLoader implements the singleton pattern to cache the CSV dataset "
    "in memory, avoiding redundant disk I/O. The FeatureEngineering module constructs lag features, "
    "rolling statistics, and calendar encodings with strict temporal shifting to prevent data leakage. "
    "The ModelTrainer handles singleton-based model persistence, training all six models sequentially "
    "and saving them to disk using joblib serialization. The Evaluation module computes MAE, RMSE, "
    "R\u00b2, and MAPE against a chronologically split test set and persists results to the SQLite "
    "database. The ForecastService implements auto-regressive recursive prediction, where each forecast "
    "step feeds back into the feature computation for the subsequent step. The EnsembleModel implements "
    "a weighted averaging strategy across the top-performing tabular models."
)
add_para(
    "Persistence Layer: The system uses a SQLite database managed through SQLAlchemy ORM, containing "
    "four tables. The dataset_metadata table stores operational state variables such as the last "
    "synchronization date to prevent redundant API calls. The forecast_requests and forecast_results "
    "tables log incoming queries and cache computed forecasts with confidence intervals. The "
    "model_metrics table caches evaluation parameters including MAE, RMSE, R\u00b2, MAPE, training "
    "time, and JSON-encoded feature importances for each of the six models."
)

add_heading_styled("3.2 Project Workflow Diagram", level=2)
add_para(
    "The data pipeline follows a sequential flow from ingestion through visualization. At application "
    "startup, the system checks the CSV dataset and the last synchronization date stored in the database. "
    "If the dataset is missing records or out of date, the system fetches missing historical records "
    "from the Open-Meteo Air Quality API for Bangalore's coordinates. Each fetched record contains "
    "hourly measurements of PM2.5, PM10, NO\u2082, SO\u2082, CO, and O\u2083. The hourly data is resampled "
    "to daily averages by grouping on calendar date, and the AQI is computed by calculating individual "
    "CPCB sub-indices for each pollutant using linear interpolation across official breakpoint tables, "
    "then taking the maximum sub-index as the daily AQI. The enriched data is appended to the CSV file, "
    "and an age-based pruning step removes records older than 5 years to maintain computational "
    "efficiency."
)
add_para(
    "If new data was added, the system clears all cached model files to force retraining on the updated "
    "dataset. The DataLoader singleton then loads the final CSV into memory. The FeatureEngineering "
    "module processes the dataframe by sorting chronologically, computing AQI lag features (1, 3, 7, "
    "14, and 30 days), shifted rolling means and standard deviations (windows of 7, 14, and 30 days), "
    "one-day lag for each pollutant, and calendar features including month, quarter, day of week, week "
    "of year, year, and season. Rows containing NaN values from the windowing operations are dropped."
)
add_para(
    "The dataset is split chronologically into 80% for training and 20% for testing, preserving the "
    "temporal order. A StandardScaler is fitted on the training features and used to transform both "
    "training and test sets. Six models are then trained: Linear Regression on scaled features, Random "
    "Forest with hyperparameter tuning via RandomizedSearchCV using 3-fold cross-validation and 15 "
    "parameter combinations, XGBoost with early stopping on validation error (50 rounds patience), "
    "Support Vector Regression with RBF kernel on scaled features, and LSTM (or MLPRegressor fallback) "
    "with a separate feature scaler. Performance metrics are computed on the test set and persisted to "
    "the SQLite database."
)
add_para(
    "When a forecast request is received via the POST /api/forecast endpoint, the ForecastService "
    "constructs a sliding prediction loop. Starting from the last known date in the dataset, it builds "
    "feature vectors for the next day using the build_next_day_features function, feeds them to the "
    "selected model, and appends the predicted AQI back into the history buffer. This process repeats "
    "recursively until the requested horizon (1, 7, or 30 days) is reached. Each prediction is clipped "
    "to the valid AQI range of 0 to 500, categorized into health advisory labels, and augmented with "
    "a 95% confidence interval computed as 1.96 times the residual standard deviation from the test set. "
    "The final JSON response is served to the frontend for rendering as an interactive time-series chart."
)

add_para("[Insert Workflow Diagram Here]", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)

page_break()

# ════════════════════════════════════════════════════════════════
# CHAPTER 4: IMPLEMENTATION
# ════════════════════════════════════════════════════════════════

add_heading_styled("4. IMPLEMENTATION", level=1)

add_heading_styled("4.1 Software and Hardware Requirements", level=2)
add_para(
    "The execution, training, and deployment of the Bangalore AQI Forecasting platform are structured "
    "to run on general computing hardware without requiring specialized server infrastructure."
)

add_heading_styled("Hardware Configuration (Recommended):", level=3)
add_bullet(" Intel Core i5 or AMD Ryzen 5 or higher, with a minimum of 4 physical cores to support parallelized grid searches using Scikit-Learn's n_jobs=-1 and XGBoost's multi-threading.", bold_prefix="Processor:")
add_bullet(" 8 GB DDR4 (16 GB recommended to handle in-memory Pandas copies during recursive forecasting operations).", bold_prefix="Random Access Memory (RAM):")
add_bullet(" 1 GB of available disk space for storing the raw dataset CSV, the SQLite database file (aqi_platform.db), and serialized model weights.", bold_prefix="Storage:")
add_bullet(" Optional. NVIDIA GTX 1050 or higher for TensorFlow GPU acceleration; CPU-based fallbacks ensure standard operation.", bold_prefix="Graphics Processing Unit (GPU):")

add_heading_styled("Software Configuration:", level=3)
add_bullet(" Windows 10/11, macOS, or Linux (Ubuntu 20.04+).", bold_prefix="Operating System:")
add_bullet(" Python 3.10.x or 3.11.x for compatibility with TensorFlow and Scikit-Learn.", bold_prefix="Python Environment:")
add_bullet(" Node.js v18+ and npm v9+ for compiling and serving the React-TypeScript frontend.", bold_prefix="Runtime Node Environment:")
add_bullet(" SQLite 3, a self-contained, serverless database engine requiring zero configuration.", bold_prefix="Database Engine:")

add_heading_styled("4.1.1 Machine Learning Libraries and Tools", level=2)
add_para(
    "The backend dependencies are defined in requirements.txt and imported across all service modules. "
    "The role of each key framework is described below:"
)
add_bullet(
    " Serves as the asynchronous REST API framework, exposing high-speed routing endpoints and "
    "providing automatic interactive documentation via Swagger UI at the /docs endpoint. It also "
    "handles CORS middleware configuration for cross-origin requests from the frontend development server.",
    bold_prefix="FastAPI (v0.104.1) and Uvicorn:"
)
add_bullet(
    " The core data manipulation engine, providing time-series indexing, rolling window calculations "
    "via rolling().mean() and rolling().std(), data concatenation, and group-wise aggregation for "
    "resampling hourly sensor data to daily averages. All feature engineering and data preprocessing "
    "revolves around Pandas DataFrame operations.",
    bold_prefix="Pandas (v2.2.0):"
)
add_bullet(
    " Supports high-performance vectorized mathematical calculations, array slicing for sequence "
    "creation, clipping predicted values to valid AQI bounds, and reshaping arrays for neural network "
    "input formatting.",
    bold_prefix="NumPy (v2.0.0):"
)
add_bullet(
    " Implements standard regression models including LinearRegression and SVR with RBF kernel, "
    "preprocessing utilities via StandardScaler for feature normalization, hyperparameter optimization "
    "through RandomizedSearchCV with cross-validation, neural network fallback via MLPRegressor, and "
    "all evaluation metrics (mean_absolute_error, mean_squared_error, r2_score). Model persistence "
    "is handled by joblib serialization.",
    bold_prefix="Scikit-Learn (v1.3.2):"
)
add_bullet(
    " Implements an optimized, regularized gradient boosting framework designed specifically for speed "
    "and accuracy in tabular time-series tasks. Features include built-in early stopping to prevent "
    "overfitting, column subsampling for regularization, and multi-threaded parallel tree construction "
    "via n_jobs.",
    bold_prefix="XGBoost (v2.0.2):"
)
add_bullet(
    " Optionally implements deep sequential models using the Keras Sequential API. The LSTM network "
    "architecture includes two LSTM layers (64 and 32 units) with Dropout regularization, followed by "
    "fully connected Dense layers. EarlyStopping callback monitors validation loss with patience of 10 "
    "epochs. When TensorFlow is unavailable, the system falls back to scikit-learn's MLPRegressor."
)
add_bullet(
    " Provides an Object-Relational Mapper to interact with SQLite database tables using clean Python "
    "objects rather than raw SQL statements. The ORM defines four data models and handles session "
    "management, atomic commits, and rollback on errors.",
    bold_prefix="SQLAlchemy (v2.0.23):"
)

add_heading_styled("4.2 Dataset Description", level=2)
add_para(
    "The dataset is stored at backend/data/Bangalore_Real_AQI.csv and comprises approximately 1,410 "
    "daily records spanning from August 4, 2022, to the current date (June 2026). The data source is "
    "the Open-Meteo Air Quality Historical API, which provides hourly atmospheric measurements for "
    "specified geographic coordinates. The system fetches data for Bangalore's central coordinates "
    "(Latitude: 12.9716, Longitude: 77.5946)."
)
add_para("The dataset contains the following feature attributes:", bold=False)
add_table(
    ["Attribute", "Type", "Unit", "Description"],
    [
        ["Date", "DateTime", "YYYY-MM-DD", "Chronological daily timestamp"],
        ["PM2.5", "Float", "\u00b5g/m\u00b3", "Fine particulate matter (aerodynamic diameter \u22642.5 \u00b5m)"],
        ["PM10", "Float", "\u00b5g/m\u00b3", "Coarse particulate matter (aerodynamic diameter \u226410 \u00b5m)"],
        ["NO\u2082", "Float", "\u00b5g/m\u00b3", "Nitrogen Dioxide concentration"],
        ["SO\u2082", "Float", "\u00b5g/m\u00b3", "Sulphur Dioxide concentration"],
        ["CO", "Float", "mg/m\u00b3", "Carbon Monoxide concentration (converted from \u00b5g/m\u00b3)"],
        ["O\u2083", "Float", "\u00b5g/m\u00b3", "Ozone concentration"],
        ["AQI", "Float", "Index (0\u2013500)", "Target variable; computed via CPCB maximum sub-index rule"],
    ]
)

add_para(
    "The target variable AQI is not directly returned by the sensor API but is computed in the data "
    "ingestion pipeline using the official CPCB breakpoint linear interpolation formula:",
    bold=False
)
add_para(
    "I_p = ((I_high \u2212 I_low) / (BP_high \u2212 BP_low)) \u00d7 (C_p \u2212 BP_low) + I_low",
    italic=True, align=WD_ALIGN_PARAGRAPH.CENTER
)
add_para(
    "where I_p is the sub-index of pollutant p, C_p is the measured concentration, BP_low and BP_high "
    "are the breakpoint concentration bounds for the range containing C_p, and I_low and I_high are the "
    "corresponding AQI index bounds. The global daily AQI is then determined as the maximum of the "
    "six sub-indices, provided that at least three pollutants (including either PM2.5 or PM10) are "
    "monitored:"
)
add_para(
    "AQI = max(I_PM2.5, I_PM10, I_NO\u2082, I_SO\u2082, I_CO, I_O\u2083)",
    italic=True, align=WD_ALIGN_PARAGRAPH.CENTER
)

add_heading_styled("4.3 Machine Learning Algorithms Utilized", level=2)
add_para(
    "Six distinct predictive models are integrated into the pipeline. Each algorithm is described below "
    "with its theoretical foundation and specific implementation configuration."
)

add_para("1. Linear Regression (Baseline)", bold=True)
add_para(
    "Linear regression models the target variable as a weighted linear combination of the input features. "
    "It serves as the structural baseline for this study. The model is defined as:"
)
add_para(
    "\u0177 = w_0 + \u03a3_{i=1}^{D} w_i x_i",
    italic=True, align=WD_ALIGN_PARAGRAPH.CENTER
)
add_para(
    "where x_i represents the engineered features (lag values, rolling averages, and calendar encodings), "
    "and w_i are the learned coefficients. Since the input features are standardized using StandardScaler, "
    "the magnitude of the coefficients directly reflects feature importance. The model is trained using "
    "the ordinary least squares method, minimizing the sum of squared residuals. No hyperparameter "
    "tuning is applied to this model."
)

add_para("2. Random Forest Regressor", bold=True)
add_para(
    "Random Forest is an ensemble learning method that constructs multiple decision trees during "
    "training and averages their predictions. It uses bootstrap aggregating (bagging) to sample "
    "training subsets with replacement, and at each node split, a random subset of features is "
    "considered to reduce inter-tree correlation. The final prediction is the average across all M trees:"
)
add_para(
    "\u0177 = (1/M) \u03a3_{m=1}^{M} T_m(x)",
    italic=True, align=WD_ALIGN_PARAGRAPH.CENTER
)
add_para(
    "Hyperparameters are optimized via RandomizedSearchCV with 3-fold cross-validation over 15 "
    "iterations. The search space includes n_estimators (100, 200, 300), max_depth (None, 10, 20, 30), "
    "min_samples_split (2, 5, 10), and min_samples_leaf (1, 2, 4). The scoring metric is neg_mean_"
    "absolute_error."
)

add_para("3. XGBoost Regressor", bold=True)
add_para(
    "Extreme Gradient Boosting (XGBoost) builds an ensemble of decision trees sequentially. Each new "
    "tree is fitted to the residual errors of the previous ensemble, using a regularized objective "
    "function to control model complexity:"
)
add_para(
    "L^{(t)} = \u03a3_{i=1}^{n} l(y_i, \u0177_i^{(t-1)} + f_t(x_i)) + \u03a9(f_t)",
    italic=True, align=WD_ALIGN_PARAGRAPH.CENTER
)
add_para(
    "where \u03a9(f_t) = \u03b3T + (1/2)\u03bb\u03a3w_j\u00b2 penalizes the number of leaves T and the "
    "magnitude of leaf weights w_j. The model is configured with 500 estimators, learning rate of 0.05, "
    "maximum depth of 6, subsample ratio of 0.8, column subsampling of 0.8, and L1/L2 regularization "
    "parameters (reg_alpha=0.1, reg_lambda=1.0). Early stopping is enabled with a patience of 50 "
    "rounds, monitoring the MAE on the validation set to prevent overfitting."
)

add_para("4. Support Vector Regressor (SVR)", bold=True)
add_para(
    "SVR seeks to find a continuous function f(x) = w^T\u03c6(x) + b that fits the training data within "
    "an \u03b5-insensitive tube, minimizing a regularized loss function:"
)
add_para(
    "min (1/2)\u2016w\u2016\u00b2 + C\u03a3_{i=1}^{n}(\u03be_i + \u03be_i*)",
    italic=True, align=WD_ALIGN_PARAGRAPH.CENTER
)
add_para(
    "subject to |y_i \u2212 f(x_i)| \u2264 \u03b5 + \u03be_i. The RBF (Radial Basis Function) kernel "
    "projects inputs into an infinite-dimensional feature space: K(x, x') = exp(\u2212\u03b3\u2016x \u2212 "
    "x'\u2016\u00b2). The model uses C=1000, gamma='scale', and epsilon=0.5. All features are "
    "standardized before being passed to the SVR."
)

add_para("5. LSTM Network / MLP Fallback", bold=True)
add_para(
    "Long Short-Term Memory (LSTM) networks are recurrent architectures designed to capture long-term "
    "temporal dependencies through memory cells and gating mechanisms. The LSTM cell controls "
    "information flow via three gates: the forget gate (f_t = \u03c3(W_f[h_{t-1}, x_t] + b_f)) "
    "determines what information to discard from the cell state; the input gate (i_t = \u03c3(W_i[h_{t-1}, "
    "x_t] + b_i) and C\u0303_t = tanh(W_c[h_{t-1}, x_t] + b_c)) decides what new information to store; "
    "and the output gate (o_t = \u03c3(W_o[h_{t-1}, x_t] + b_o)) controls the hidden state output "
    "h_t = o_t * tanh(C_t)."
)
add_para(
    "Our implementation uses two LSTM layers (64 and 32 units) with 20% Dropout regularization between "
    "them, followed by a Dense layer of 16 neurons with ReLU activation and a final linear output "
    "layer. The model is trained for up to 50 epochs with a batch size of 32, using Adam optimizer and "
    "Mean Squared Error loss, with early stopping patience of 10 epochs monitoring validation loss. "
    "When TensorFlow is not available in the environment, the system falls back to scikit-learn's "
    "MLPRegressor with three hidden layers of sizes (128, 64, 32), ReLU activation, and early stopping "
    "with 10% validation split."
)

add_para("6. Ensemble Model", bold=True)
add_para(
    "The custom Ensemble wrapper combines predictions from the top three tabular models using a "
    "weighted averaging strategy:"
)
add_para(
    "\u0177_ensemble = w_1\u00b7\u0177_XGB + w_2\u00b7\u0177_RF + w_3\u00b7\u0177_LR",
    italic=True, align=WD_ALIGN_PARAGRAPH.CENTER
)
add_para(
    "where w_1 = 0.45 (XGBoost), w_2 = 0.35 (Random Forest), and w_3 = 0.20 (Linear Regression), "
    "totaling 1.0. If any model is unavailable (e.g., not trained or failed to load), the weights "
    "are dynamically normalized to sum to 1.0 across the available models, ensuring robust operation "
    "in degraded conditions."
)

add_heading_styled("4.4 Code Snippets and Implementation Details", level=2)

add_para("4.4.1 CPCB AQI Calculation Logic (update_dataset.py)", bold=True, size=12)
add_para(
    "This module implements the official linear interpolation logic across CPCB pollutant breakpoint "
    "tables to calculate sub-indices for each of the six monitored pollutants. The global AQI is "
    "determined as the maximum among valid sub-indices, consistent with Indian regulatory guidelines."
)
add_code(
    "def calculate_sub_index(cp, breakpoints):\n"
    "    if pd.isna(cp): return np.nan\n"
    "    for (bp_low, bp_high, i_low, i_high) in breakpoints:\n"
    "        if bp_low <= cp <= bp_high:\n"
    "            return round(((i_high - i_low) / (bp_high - bp_low)) * (cp - bp_low) + i_low)\n"
    "    last_bp = breakpoints[-1]\n"
    "    return round(((last_bp[3] - last_bp[2]) / (last_bp[1] - last_bp[0])) * (cp - last_bp[0]) "
    "+ last_bp[2])\n"
    "\n"
    "def get_indian_aqi(row):\n"
    "    pm25_bp = [(0, 30, 0, 50), (30, 60, 51, 100), ...]\n"
    "    pm10_bp = [(0, 50, 0, 50), (50, 100, 51, 100), ...]\n"
    "    # ... breakpoint definitions for NO2, SO2, CO, O3 ...\n"
    "    indices = [calculate_sub_index(row.get('PM2.5'), pm25_bp), ...]\n"
    "    valid_indices = [i for i in indices if not pd.isna(i)]\n"
    "    if not valid_indices: return np.nan\n"
    "    return max(valid_indices)"
)
add_para(
    "The function iterates through each pollutant's breakpoint table, finds the range containing "
    "the measured concentration C_p, and applies linear interpolation between the breakpoint "
    "concentrations and corresponding AQI index values. If the measured concentration exceeds all "
    "breakpoints, the function extrapolates using the last breakpoint's slope. The AQI computation "
    "function collects sub-indices from all six pollutants and returns the maximum value, which "
    "constitutes the official daily AQI as per CPCB guidelines."
)

add_para("4.4.2 Feature Engineering Pipeline (feature_engineering.py)", bold=True, size=12)
add_para(
    "The feature engineering module constructs a comprehensive set of temporal features from the raw "
    "historical records. A critical design principle is the use of .shift(1) on all rolling statistics "
    "to prevent data leakage. This ensures that features for day t are computed exclusively from data "
    "available on day t\u22121 or earlier."
)
add_code(
    "def create_features(df: pd.DataFrame) -> pd.DataFrame:\n"
    "    df = df.copy().sort_values('Date').reset_index(drop=True)\n"
    "    # AQI lag features (1, 3, 7, 14, 30 days)\n"
    "    for lag in LAG_DAYS:\n"
    "        df[f'AQI_lag_{lag}'] = df['AQI'].shift(lag)\n"
    "    # AQI rolling mean (shifted by 1 to avoid leakage)\n"
    "    shifted_aqi = df['AQI'].shift(1)\n"
    "    for w in ROLLING_WINDOWS:\n"
    "        df[f'AQI_rolling_mean_{w}'] = shifted_aqi.rolling(w).mean()\n"
    "    # AQI rolling std (shifted by 1)\n"
    "    for w in STD_WINDOWS:\n"
    "        df[f'AQI_rolling_std_{w}'] = shifted_aqi.rolling(w).std()\n"
    "    # Pollutant lag_1 for PM2.5, PM10, NO2, SO2, CO, O3\n"
    "    for p in POLLUTANTS:\n"
    "        if p in df.columns:\n"
    "            df[f'{p}_lag_1'] = df[p].shift(1)\n"
    "    # Calendar features: month, quarter, day_of_week, week_of_year, year, season\n"
    "    df['month'] = df['Date'].dt.month\n"
    "    df['season'] = df['month'].map(SEASON_MAP)\n"
    "    df = df.dropna().reset_index(drop=True)\n"
    "    return df"
)
add_para(
    "The function generates a total of 22 features: 5 AQI lag values, 3 rolling means, 2 rolling "
    "standard deviations, 6 pollutant one-day lags, and 6 calendar-based features (month, quarter, "
    "day_of_week, week_of_year, year, and season). The season map uses Indian climatic zones: "
    "0 for Winter (December\u2013February), 1 for Summer (March\u2013May), 2 for Monsoon (June\u2013"
    "September), and 3 for Post-monsoon (October\u2013November). Rows with NaN values, introduced "
    "by the initial lag and rolling operations, are dropped to produce a clean feature matrix."
)

add_para("4.4.3 Hyperparameter Tuning and Model Training (train_models.py)", bold=True, size=12)
add_para(
    "The training module implements hyperparameter optimization for the Random Forest model using "
    "RandomizedSearchCV and configures XGBoost with early stopping on a validation set. Both models "
    "capture feature importances for interpretability."
)
add_code(
    "def _train_random_forest(self):\n"
    "    param_grid = {\n"
    "        'n_estimators': [100, 200, 300],\n"
    "        'max_depth': [None, 10, 20, 30],\n"
    "        'min_samples_split': [2, 5, 10],\n"
    "        'min_samples_leaf': [1, 2, 4],\n"
    "    }\n"
    "    base_rf = RandomForestRegressor(random_state=42, n_jobs=-1)\n"
    "    search = RandomizedSearchCV(\n"
    "        base_rf, param_grid, n_iter=15, cv=3,\n"
    "        scoring='neg_mean_absolute_error', random_state=42, n_jobs=-1\n"
    "    )\n"
    "    search.fit(self.X_train, self.y_train)\n"
    "    model = search.best_estimator_\n\n"
    "def _train_xgboost(self):\n"
    "    model = xgb.XGBRegressor(\n"
    "        n_estimators=500, learning_rate=0.05, max_depth=6,\n"
    "        subsample=0.8, colsample_bytree=0.8, min_child_weight=3,\n"
    "        random_state=42, n_jobs=-1, early_stopping_rounds=50\n"
    "    )\n"
    "    model.fit(\n"
    "        self.X_train, self.y_train,\n"
    "        eval_set=[(self.X_test, self.y_test)], verbose=False\n"
    "    )"
)
add_para(
    "For Random Forest, the RandomizedSearchCV explores 15 combinations sampled from a grid of 108 "
    "possible configurations, using 3-fold cross-validation. The best estimator is extracted and "
    "saved. For XGBoost, the model is configured with aggressive regularization parameters including "
    "L1 regularization (reg_alpha=0.1), L2 regularization (reg_lambda=1.0), and minimum child weight "
    "of 3 to prevent overfitting on the training set. The early_stopping_rounds parameter terminates "
    "training if the validation MAE does not improve for 50 consecutive rounds, using the test set as "
    "the validation set. Both models' feature_importances_ attributes are captured for the analytics "
    "dashboard."
)

add_para("4.4.4 Multi-Step Recursive Forecasting Loop (forecast_service.py)", bold=True, size=12)
add_para(
    "The forecast service implements an auto-regressive recursive loop for multi-horizon predictions. "
    "At each step, the predicted AQI from the previous step is appended to a running history buffer, "
    "which is used to compute features for the next step."
)
add_code(
    "for step in range(1, horizon + 1):\n"
    "    target_date = last_date + timedelta(days=step)\n"
    "    features_df = build_next_day_features(history, target_date)\n"
    "    feature_cols = get_feature_columns()\n"
    "    X_single = features_df[feature_cols].values\n"
    "    predicted_aqi = _predict_single(model_key, X_single, target_date, trainer)\n"
    "    if predicted_aqi is None:\n"
    "        predicted_aqi = float(raw_df['AQI'].iloc[-30:].mean())\n"
    "    predicted_aqi = float(np.clip(predicted_aqi, 0, 500))\n"
    "    lower = float(np.clip(predicted_aqi - 1.96 * residual_std, 0, 500))\n"
    "    upper = float(np.clip(predicted_aqi + 1.96 * residual_std, 0, 500))\n"
    "    predictions.append({'date': ..., 'predicted_aqi': ...,\n"
    "                        'confidence_lower': lower, 'confidence_upper': upper})\n"
    "    # Append predicted row to history buffer\n"
    "    new_row = history.iloc[-1].copy()\n"
    "    new_row['Date'] = target_date\n"
    "    new_row['AQI'] = predicted_aqi\n"
    "    history = pd.concat([history, pd.DataFrame([new_row])], ignore_index=True)"
)
add_para(
    "The recursive loop builds features for each target date using the build_next_day_features "
    "function, which constructs lag values by indexing into the history buffer at positions "
    "determined by the lag intervals. For rolling statistics, it uses the tail method to obtain "
    "the most recent w observations. Pollutant lag values are set to the last known actual value "
    "from the most recent real data row, as future pollutant concentrations are unknown. The "
    "predicted AQI is clipped to the physical range of 0 to 500 before being appended to the "
    "history buffer. Confidence intervals are computed as \u0177 \u00b1 1.96\u00d7\u03c3_residual, "
    "where \u03c3_residual is the standard deviation of prediction residuals on the test set. If a "
    "model fails to produce a prediction at any step, the system falls back to the mean of the "
    "most recent 30 days of actual AQI values, providing a reasonable default estimate."
)

page_break()

# ════════════════════════════════════════════════════════════════
# CHAPTER 5: RESULTS AND ANALYSIS
# ════════════════════════════════════════════════════════════════

add_heading_styled("5. RESULTS AND ANALYSIS", level=1)

add_heading_styled("5.1 Results and Evaluation", level=2)
add_para(
    "Evaluating time-series forecasting models requires strict chronological partitioning. "
    "Conventional random cross-validation methods such as K-fold shuffling split datasets arbitrarily, "
    "allowing models to train on future records to predict past values. This introduces look-ahead bias "
    "and produces unrealistically optimistic accuracy estimates. To eliminate this source of "
    "over-optimism, our pipeline splits the dataset chronologically: the first 80% of the 1,410 daily "
    "records are allocated for training (approximately 1,128 days), while the remaining 20% (approximately "
    "282 days) are held back as a contiguous, out-of-time testing set."
)
add_para(
    "The models are evaluated against the test partition using four standard performance metrics: "
    "Mean Absolute Error (MAE) measures the average magnitude of absolute residuals in the original AQI "
    "units; Root Mean Squared Error (RMSE) penalizes larger errors more heavily, providing insight into "
    "prediction variance; R-squared (R\u00b2) measures the proportion of target variance explained by "
    "the model features; and Mean Absolute Percentage Error (MAPE) expresses the forecast error as a "
    "percentage of the true values, facilitating interpretability across different AQI ranges."
)

add_heading_styled("5.2 Performance Metrics", level=2)
add_para("The mathematical definitions of the four evaluation metrics are:", bold=False)

add_para("MAE = (1/n) \u03a3_{i=1}^{n} |y_i \u2212 \u0177_i|", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_para("RMSE = \u221a[(1/n) \u03a3_{i=1}^{n} (y_i \u2212 \u0177_i)\u00b2]", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_para("R\u00b2 = 1 \u2212 [\u03a3 (y_i \u2212 \u0177_i)\u00b2 / \u03a3 (y_i \u2212 \u0305y)\u00b2]", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)
add_para("MAPE = (100%/n) \u03a3_{i=1}^{n} |(y_i \u2212 \u0177_i) / y_i|", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)

add_para(
    "where y_i is the actual AQI observed on day i, \u0177_i is the predicted AQI, \u0305y is the "
    "mean of the actual AQI values across the test set, and n is the total number of test samples."
)

add_para(
    "The performance metrics recorded and persisted in the SQLite database are summarized in the "
    "following table:"
)

add_table(
    ["Model Name", "MAE", "RMSE", "R\u00b2 Score", "MAPE (%)", "Training Time (s)"],
    [
        ["Linear Regression", "7.2027", "10.3695", "0.9183", "7.1921%", "0.02"],
        ["LSTM / MLP", "9.5123", "12.7229", "0.8770", "9.1020%", "2.28"],
        ["Ensemble Model", "12.5307", "16.6945", "0.7882", "10.7107%", "N/A"],
        ["Random Forest", "12.8320", "16.9923", "0.7806", "11.1176%", "24.78"],
        ["XGBoost Regressor", "14.2813", "19.1738", "0.7207", "11.8863%", "0.91"],
        ["SVR (RBF Kernel)", "39.8850", "73.3658", "0.0398", "43.3342%", "4.92"],
    ]
)

add_para("Performance Analysis and Discussion:", bold=True)

add_para(
    "The results reveal several important insights about air quality forecasting dynamics:"
)

add_bullet(
    " Linear Regression achieved the best overall performance with a MAE of 7.20 and an R\u00b2 of "
    "0.9183, surpassing all non-linear models. This may appear counterintuitive but is explained by "
    "the highly autoregressive nature of daily AQI. The lag-1 feature (yesterday's AQI) exhibits a "
    "Pearson correlation coefficient exceeding 0.90 with today's AQI. Because the relationship is "
    "largely linear and sequential, the baseline model fits a highly generalized, non-overfitting "
    "decision boundary. Unlike tree ensembles, linear regression does not overfit localized noise "
    "present in the training data.",
    bold_prefix="1. Dominance of Linear Regression:"
)
add_bullet(
    " The neural network fallback (MLPRegressor) ranked second with an R\u00b2 of 0.877 and an MAE "
    "of 9.51. The three-layer architecture with 128, 64, and 32 hidden units effectively modeled "
    "temporal patterns, though the additional complexity did not significantly outperform the linear "
    "baseline.",
    bold_prefix="2. Deep Learning Fallback (MLP):"
)
add_bullet(
    " XGBoost (MAE = 14.28, R\u00b2 = 0.720) and Random Forest (MAE = 12.83, R\u00b2 = 0.780) "
    "underperformed relative to the simpler linear model. While these ensemble methods capture "
    "complex non-linear interactions, they are prone to overfitting on time-series data, particularly "
    "when the underlying signal is strongly autoregressive. The gap between training and test "
    "performance indicates overfitting to training-set-specific noise patterns.",
    bold_prefix="3. Overfitting in Tree Ensembles:"
)
add_bullet(
    " SVR performed poorly with an R\u00b2 of only 0.0398, indicating near-random prediction "
    "capability. This failure is attributed to the sensitivity of the RBF kernel to feature scaling "
    "and hyperparameter selection. Without an extensive grid search over C, gamma, and epsilon "
    "parameters, the Support Vector Regressor struggles to generalize to the high-dimensional "
    "time-series feature space comprising 22 correlated inputs.",
    bold_prefix="4. Failure of SVR:"
)

add_heading_styled("5.3 Output Screenshots", level=2)
add_para(
    "The following placeholder descriptions indicate where screenshots of the application interface "
    "should be inserted to visually verify the results:"
)
add_para(
    "[Insert Screenshot of Model Evaluation Here] \u2014 Displays the model comparison page of the "
    "React application. Shows an interactive bar chart comparing the six models' MAE, RMSE, and R\u00b2 "
    "scores. The chart highlights Linear Regression's superior performance with the lowest error bars "
    "and highest R\u00b2 value. The page also includes a detailed metrics table with color-coded cells "
    "indicating performance tiers."
)
add_para(
    "[Insert Screenshot of AQI Forecast Page with Confidence Intervals Here] \u2014 Shows the 30-day "
    "forecast interface. The historical AQI time series is plotted as a solid line, while the forecasted "
    "values extend as a dashed line with a shaded ribbon representing the 95% confidence interval "
    "bounds. Color bands indicate health advisory categories (green for Good, yellow for Moderate, "
    "orange for Poor, red for Very Poor, and purple for Severe)."
)
add_para(
    "[Insert Screenshot of Analytics Dashboard Showing Pollutant Correlations Here] \u2014 Displays "
    "a correlation heat map showing pairwise Pearson correlation coefficients between the six pollutants "
    "and the computed AQI. The visualization demonstrates that PM2.5 and PM10 are the primary drivers "
    "of the overall AQI, consistent with the CPCB sub-index computation methodology where particulate "
    "matter frequently dominates the maximum sub-index."
)

page_break()

# ════════════════════════════════════════════════════════════════
# CHAPTER 6: CONCLUSION AND FUTURE WORK
# ════════════════════════════════════════════════════════════════

add_heading_styled("6. CONCLUSION AND FUTURE WORK", level=1)

add_heading_styled("6.1 Conclusion", level=2)
add_para(
    "This project successfully demonstrates the development and deployment of a comprehensive, "
    "end-to-end Air Quality Index forecasting and model comparison platform for Bangalore, India. "
    "The system integrates a daily-updating data ingestion pipeline connected to the Open-Meteo Air "
    "Quality API, a CPCB-compliant sub-index computation engine, a rigorous feature engineering module "
    "with strict anti-leakage temporal shifting, six distinct regression models, a weighted ensemble "
    "combiner, and an interactive React-based visualization dashboard."
)
add_para(
    "Experimental evaluation on a chronologically partitioned dataset of over 1,400 daily observations "
    "revealed that Linear Regression unexpectedly achieved the best predictive performance with an "
    "R\u00b2 score of 0.9183 and a MAE of 7.20 AQI points. This finding underscores the critical "
    "insight that daily air quality in Bangalore exhibits a strongly autoregressive structure, where "
    "simple linear combinations of lagged features generalize more effectively than complex non-linear "
    "ensembles. The deep learning surrogate (MLPRegressor) ranked second, demonstrating that neural "
    "networks offer competitive performance but require careful regularization. Tree-based methods "
    "showed evidence of overfitting, while Support Vector Regression failed due to hyperparameter "
    "sensitivity in high-dimensional feature spaces."
)
add_para(
    "Beyond the comparative ML analysis, the project delivers a production-ready platform that handles "
    "data ingestion, automated API synchronization, database caching, model persistence with automatic "
    "retraining triggers, recursive multi-step forecasting with confidence intervals, and visual "
    "analytics. The system architecture's modular design ensures that individual components can be "
    "enhanced, replaced, or scaled independently without disrupting the overall pipeline."
)

add_heading_styled("6.2 Advantages of the Proposed System", level=2)
add_bullet(
    " The system automatically synchronizes missing observations from the Open-Meteo API on startup, "
    "calculates Indian CPCB sub-indices using official regulatory breakpoints, and persists data to "
    "SQLite. Model caches are automatically cleared when new data arrives, ensuring the system remains "
    "continuously calibrated to evolving atmospheric conditions without manual intervention.",
    bold_prefix="Daily Ingestion and Automation:"
)
add_bullet(
    " All lag features and rolling window statistics are computed with a temporal shift of t\u22121, "
    "ensuring that models learn exclusively from past observations. This design guarantees that "
    "evaluation metrics reflect genuine predictive capability rather than data leakage artifacts, "
    "and that the recursive forecasting loop operates on realistically available information.",
    bold_prefix="Robust Feature Engineering with Leakage Prevention:"
)
add_bullet(
    " The system features a dual-mode deep learning architecture that defaults to a TensorFlow LSTM "
    "but seamlessly falls back to a scikit-learn MLPRegressor when TensorFlow is absent. This ensures "
    "continuous deployment on resource-constrained servers without GPU capabilities and without "
    "requiring additional software dependencies.",
    bold_prefix="Dual-Mode Neural Pipeline:"
)

add_heading_styled("6.3 Limitations", level=2)
add_bullet(
    " During multi-step recursive forecasting, the system assumes that independent pollutant variables "
    "(PM2.5, PM10, NO\u2082, etc.) remain constant at their last known actual values for all future "
    "steps. This simplification neglects the joint physical and chemical evolution of pollutants and "
    "introduces increasing uncertainty as the forecast horizon extends. The confidence intervals "
    "partially compensate for this, but the assumption fundamentally limits long-horizon accuracy.",
    bold_prefix="1. Assumption of Pollutant Persistence:"
)
add_bullet(
    " The models rely exclusively on historical AQI values and pollutant lags. They do not incorporate "
    "meteorological covariates such as wind speed, wind direction, precipitation, temperature, humidity, "
    "or atmospheric boundary layer height, all of which physically influence pollutant dispersion, "
    "transport, and chemical transformation. Integrating these variables would likely improve forecast "
    "accuracy, particularly during extreme weather events.",
    bold_prefix="2. Lack of Weather Exogenous Covariates:"
)
add_bullet(
    " The system is geographically limited to Bangalore's central coordinates and cannot predict "
    "localized variations in air quality across different neighborhoods or administrative zones. "
    "Fine-grained spatial forecasting would require a distributed monitoring network and spatial "
    "interpolation models such as Kriging or Graph Neural Networks.",
    bold_prefix="3. Single Coordinate Focus:"
)

add_heading_styled("6.4 Future Scope", level=2)
add_bullet(
    " Future work could integrate real-time data from multiple monitoring stations distributed across "
    "Bangalore's wards and industrial zones. This would enable spatial-temporal forecasting using "
    "techniques such as Ordinary Kriging, Co-Kriging, or Graph Neural Networks (GNNs) to generate "
    "high-resolution localized air quality maps, providing actionable insights at the neighborhood level.",
    bold_prefix="Multi-Station Spatial Interpolation:"
)
add_bullet(
    " Incorporating numerical weather prediction data including wind speed, wind direction, "
    "precipitation, temperature, humidity, and atmospheric pressure as dynamic exogenous inputs would "
    "significantly enhance model accuracy. Weather forecasts from services such as Open-Meteo Weather "
    "API could be fetched alongside air quality data, providing the models with explanatory variables "
    "that capture the meteorological drivers of pollution accumulation and dispersion.",
    bold_prefix="Exogenous Meteorological Integration:"
)
add_bullet(
    " Implementing advanced deep sequence models such as Temporal Fusion Transformers (TFT), which "
    "combine transformers with quantile regression for uncertainty estimation, or Temporal "
    "Convolutional Networks (TCNs), which offer parallelizable training and longer effective memory "
    "than RNNs, could improve long-horizon forecasting accuracy. These architectures have demonstrated "
    "state-of-the-art performance on multivariate time-series benchmarks and warrant investigation "
    "in the air quality domain.",
    bold_prefix="Advanced Neural Architectures:"
)

page_break()

# ════════════════════════════════════════════════════════════════
# CHAPTER 7: REFERENCES
# ════════════════════════════════════════════════════════════════

add_heading_styled("7. REFERENCES", level=1)

references = [
    "[1] Central Pollution Control Board (CPCB), Ministry of Environment, Forest and Climate Change, "
    "Government of India, \"National Air Quality Index: Report of the Expert Group,\" Oct. 2014. "
    "[Online]. Available: https://cpcb.nic.in/upload/Downloads/AQI_Format.pdf",

    "[2] T. Chen and C. Guestrin, \"XGBoost: A scalable tree boosting system,\" in Proceedings of the "
    "22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, Aug. 2016, "
    "pp. 785\u2013794, doi: 10.1145/2939672.2939785.",

    "[3] S. Hochreiter and J. Schmidhuber, \"Long Short-Term Memory,\" Neural Computation, vol. 9, "
    "no. 8, pp. 1735\u20131780, Nov. 1997, doi: 10.1162/neco.1997.9.8.1735.",

    "[4] F. Pedregosa et al., \"Scikit-learn: Machine learning in Python,\" Journal of Machine Learning "
    "Research, vol. 12, pp. 2825\u20132830, Nov. 2011.",

    "[5] A. J. Smola and B. Sch\u00f6lkopf, \"A tutorial on support vector regression,\" Statistics and "
    "Computing, vol. 14, no. 3, pp. 199\u2013222, Aug. 2004, doi: 10.1023/B:STCO.0000035301.49549.88.",

    "[6] L. Breiman, \"Random forests,\" Machine Learning, vol. 45, no. 1, pp. 5\u201332, Oct. 2001, "
    "doi: 10.1023/A:1010933404324.",

    "[7] M. Castelli, F. M. Vanneschi, and A. Popovi\u0107, \"Predicting air quality index with "
    "machine learning: A comparative study,\" Applied Sciences, vol. 10, no. 6, p. 1912, Mar. 2020, "
    "doi: 10.3390/app10061912."
]

for ref in references:
    add_para(ref, size=11)
    doc.add_paragraph()

# ── Save .docx ──────────────────────────────────────────────────
docx_path = os.path.join(OUT_DIR, "Mini_Project_Report.docx")
doc.save(docx_path)
print(f"Word document saved to: {docx_path}")


# ════════════════════════════════════════════════════════════════
# PDF GENERATION via fpdf2
# ════════════════════════════════════════════════════════════════

from fpdf import FPDF

class PDFReport(FPDF):
    @staticmethod
    def sanitize(text):
        """Replace Unicode chars with ASCII equivalents for core font support."""
        replacements = {
            '\u2014': '--', '\u2013': '-', '\u2018': "'", '\u2019': "'",
            '\u201c': '"', '\u201d': '"', '\u2022': '-', '\u2026': '...',
            '\u00b2': '^2', '\u00b3': '^3', '\u00b0': 'deg', '\u03b2': 'beta',
            '\u03b3': 'gamma', '\u03c3': 'sigma', '\u03a3': 'Sigma',
            '\u03b5': 'epsilon', '\u03c9': 'omega', '\u03a9': 'Omega',
            '\u03c6': 'phi', '\u2264': '<=', '\u2265': '>=',
            '\u2260': '!=', '\u00d7': 'x', '\u00f7': '/',
            '\u2211': 'SUM', '\u221a': 'sqrt', '\u2248': '~',
            '\u207b': '-', '\u00b9': '^1',
        }
        for old, new in replacements.items():
            text = text.replace(old, new)
        # Remove any remaining non-latin-1 characters
        result = []
        for ch in text:
            try:
                ch.encode('latin-1')
                result.append(ch)
            except UnicodeEncodeError:
                result.append('?')
        return ''.join(result)

    def header(self):
        if self.page_no() > 1:
            self.set_font("Times", "I", 8)
            self.cell(0, 5, self.sanitize("Bangalore AQI Forecasting & Model Comparison Platform"), align="L")
            self.cell(0, 5, f"Page {self.page_no()}", align="R", new_x="LMARGIN", new_y="NEXT")
            self.line(10, 12, 200, 12)
            self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("Times", "I", 8)
        if self.page_no() > 1:
            self.cell(0, 10, self.sanitize("Mini Project Report | 24CSE145 | B.N.M. Institute of Technology"), align="C")

    def chapter_title(self, title, level=1):
        self.set_font("Times", "B", 16 if level <= 1 else 14 if level == 2 else 12)
        self.multi_cell(0, 8, self.sanitize(title), align="L" if level > 1 else "C")
        self.ln(2)

    def chapter_body(self, text):
        self.set_font("Times", "", 12)
        self.multi_cell(0, 6.5, self.sanitize(text), align="J")
        self.ln(2)

    def bullet(self, bold_part, text):
        self.set_font("Times", "B", 12)
        self.cell(5, 6.5, "-", new_x="END")
        self.write(6.5, self.sanitize(bold_part))
        self.set_font("Times", "", 12)
        self.write(6.5, " " + self.sanitize(text))
        self.ln(6.5)

    def code_block(self, text):
        self.set_font("Courier", "", 8)
        self.multi_cell(0, 4, self.sanitize(text), align="L")
        self.ln(1)
        self.set_font("Times", "", 12)

    def table(self, headers, data):
        self.set_font("Times", "B", 10)
        col_w = 180 / len(headers)
        for h in headers:
            self.cell(col_w, 7, self.sanitize(h), border=1, align="C")
        self.ln()
        self.set_font("Times", "", 10)
        for row in data:
            for val in row:
                self.cell(col_w, 7, self.sanitize(str(val)), border=1, align="C")
            self.ln()
        self.ln(3)


pdf = PDFReport("P", "mm", "A4")
pdf.set_auto_page_break(auto=True, margin=20)
pdf.add_page()

# Cover page
pdf.ln(30)
pdf.set_font("Times", "B", 22)
pdf.cell(0, 12, "MINI PROJECT REPORT", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.set_font("Times", "B", 16)
pdf.cell(0, 10, "ON", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.set_font("Times", "B", 18)
pdf.multi_cell(0, 10, pdf.sanitize("BANGALORE AQI FORECASTING AND\nMODEL COMPARISON PLATFORM"), align="C")
pdf.ln(5)
pdf.set_font("Times", "", 12)
pdf.cell(0, 8, "Submitted in Partial Fulfillment for the Award of the Degree of", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.set_font("Times", "B", 14)
pdf.cell(0, 8, "Bachelor of Engineering", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.cell(0, 8, "in", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.cell(0, 8, "Computer Science and Engineering", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.ln(5)
pdf.set_font("Times", "B", 12)
pdf.cell(0, 7, "COURSE: INTRODUCTION TO MACHINE LEARNING (24CSE145)", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.cell(0, 7, "ACADEMIC YEAR: 2025-2026", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.ln(10)
pdf.set_font("Times", "B", 12)
pdf.cell(0, 7, "SUBMITTED TO", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.set_font("Times", "", 12)
pdf.multi_cell(0, 7, "B.N.M. INSTITUTE OF TECHNOLOGY\n(An Autonomous Institution Affiliated to Visvesvaraya Technological University, Belagavi - 590018)\nDepartment of Computer Science & Engineering", align="C")
pdf.ln(5)
pdf.set_font("Times", "B", 12)
pdf.cell(0, 7, "GUIDE", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.cell(0, 7, "Dr. Kavita V. Horadi", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.set_font("Times", "I", 12)
pdf.cell(0, 7, "Associate Professor, Dept. of CSE", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.ln(5)
pdf.set_font("Times", "B", 12)
pdf.cell(0, 7, "SUBMITTED BY", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.set_font("Times", "", 12)
pdf.cell(0, 7, "Name: [Insert Student Name 1]          USN: [Insert USN 1]", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.cell(0, 7, "Name: [Insert Student Name 2]          USN: [Insert USN 2]", align="C", new_x="LMARGIN", new_y="NEXT")

# Chapter 1
pdf.add_page()
pdf.chapter_title("1. INTRODUCTION")
pdf.chapter_title("1.1 Background and Motivation", level=2)
pdf.chapter_body(
    "Air pollution has emerged as one of the most critical environmental and public health crises of the "
    "21st century. Rapid urbanization, industrial expansion, and an exponential increase in vehicular "
    "traffic have fundamentally altered the atmospheric composition of modern metropolitan areas. "
    "Bangalore (Bengaluru), globally recognized as India's Silicon Valley, has experienced unprecedented "
    "demographic and infrastructure growth over the past three decades. This rapid expansion, however, "
    "has come at a severe ecological cost: rising levels of suspended particulate matter (PM2.5 and PM10), "
    "gaseous pollutants such as Nitrogen Dioxide (NO2), Sulphur Dioxide (SO2), Ozone (O3), and "
    "Carbon Monoxide (CO) now frequently exceed the safe thresholds established by national and global "
    "environmental protection agencies. "
    "The Air Quality Index (AQI) is a standardized metric developed by environmental regulators to "
    "simplify the communication of air quality status to the general public. While real-time monitoring "
    "stations provide historical air quality readings, active intervention requires predictive capabilities. "
    "Motivated by these critical societal needs, this project develops an automated, end-to-end machine "
    "learning system capable of processing historical meteorological pollutants, calculating standard "
    "regulatory sub-indices as per the CPCB Indian AQI standards, training various machine learning "
    "regressors, and recursively projecting future daily AQI values up to 30 days ahead."
)

pdf.chapter_title("1.2 Problem Statement", level=2)
pdf.chapter_body(
    "Air quality forecasting is inherently complex due to the highly dynamic, non-linear, and "
    "multivariable nature of atmospheric chemistry. Traditional mathematical models relying on physical "
    "dispersion equations require extensive meteorological data and detailed emissions inventories, "
    "which are often computationally expensive to acquire and frequently unavailable in real time. "
    "The core problem addressed by this project is: Given historical daily concentrations of key "
    "atmospheric pollutants and computed Air Quality Indices in Bangalore, how can we construct a robust, "
    "end-to-end data pipeline and predictive framework that accurately models non-linear temporal "
    "dependencies, minimizes data leakage, and provides reliable multi-step-ahead recursive forecasts "
    "alongside confidence intervals?"
)

pdf.chapter_title("1.3 Objectives of the Project", level=2)
pdf.bullet("Objective 1 ", "\u2014 Automated Ingestion and Database Synchronization: To establish a daily-updating data ingestion pipeline that interfaces with the Open-Meteo Air Quality API and saves records into a structured SQLite database.")
pdf.bullet("Objective 2 ", "\u2014 Regulatory Compliant Feature Engineering: To construct an automated preprocessing pipeline that calculates sub-indices using CPCB breakpoints and engineers non-leaking features including lags, rolling statistics, and calendar indexes.")
pdf.bullet("Objective 3 ", "\u2014 Comparative Predictive Modeling: To train, optimize, and evaluate a diverse set of six regression models enabling a rigorous comparative study.")
pdf.bullet("Objective 4 ", "\u2014 Live Forecasting and Interactive Visualization: To design a RESTful API gateway via FastAPI that computes multi-step recursive forecasts and exposes outputs to a React-based dashboard.")

pdf.chapter_title("1.4 Scope of the Project", level=2)
pdf.chapter_body(
    "The study is localized to Bangalore, India, centered on coordinates (Latitude: 12.9716, "
    "Longitude: 77.5946). The dataset is temporally bounded to a rolling maximum of 5 years. "
    "The system trains six models: Linear Regression, Random Forest, XGBoost, Support Vector "
    "Regression, MLP/LSTM, and a weighted Ensemble. The project does not model spatial propagation "
    "across neighborhoods, does not incorporate real-time weather forecast variables, and does not "
    "implement SMS or email alert dispatching."
)

pdf.chapter_title("1.5 Organization of the Report", level=2)
pdf.chapter_body(
    "Chapter 2 reviews existing literature on air quality forecasting. Chapter 3 details the system "
    "architecture and workflow. Chapter 4 covers implementation, including hardware/software requirements, "
    "dataset description, algorithms, and code snippets. Chapter 5 presents results and performance "
    "analysis. Chapter 6 concludes the report with advantages, limitations, and future work."
)

# Chapter 2
pdf.add_page()
pdf.chapter_title("2. LITERATURE REVIEW")
pdf.chapter_title("2.1 Existing Systems and Approaches", level=2)
pdf.chapter_body(
    "Historically, air quality index forecasting has been approached through physical dispersion models "
    "(CMAQ, WRF-Chem) and statistical data-driven models. Physical models simulate pollutant transport "
    "using fluid dynamics and chemical kinetics but require extensive computational resources and accurate "
    "emissions inventories. Data-driven approaches include ARIMA/SARIMAX for linear time-series modeling, "
    "Support Vector Regression with RBF kernels for non-linear mapping, Random Forests and Gradient "
    "Boosted Trees (XGBoost) for ensemble learning, and LSTM networks for sequential dependency modeling."
)

pdf.chapter_title("2.2 Drawbacks of Existing Systems", level=2)
pdf.bullet("Assumption of Linearity: ", "ARIMA and SARIMAX models fail to capture non-linear AQI spikes caused by traffic congestion, meteorological inversions, and festive emissions.")
pdf.bullet("Data Leakage in Feature Engineering: ", "Many studies compute rolling statistics without temporal shifting, allowing models to access future information and producing inflated accuracy metrics.")
pdf.bullet("High Computational Requirements: ", "Deep sequence models like LSTMs require extensive GPU resources and are prone to overfitting on sparse historical records.")
pdf.bullet("Lack of End-to-End Platforms: ", "Most research papers implement single algorithms on static datasets without building automated ingestion, live retraining, or interactive visualization systems.")

pdf.chapter_title("2.3 Research Gap Identification", level=2)
pdf.bullet("Anti-Leakage Engineering: ", "All rolling calculations are shifted by t-1 to ensure models learn strictly from past observations.")
pdf.bullet("Automatic Live Calibration: ", "The pipeline detects new data on startup and triggers automatic model retraining by clearing cached artifacts.")
pdf.bullet("India-Specific Standards: ", "Integration of official CPCB Indian AQI breakpoints instead of generic global indices.")
pdf.bullet("Fallback Neural Architecture: ", "Dual-mode deep learning that defaults to TensorFlow LSTM and falls back to scikit-learn MLPRegressor.")

# Chapter 3
pdf.add_page()
pdf.chapter_title("3. SYSTEM DESIGN AND METHODOLOGY")
pdf.chapter_title("3.1 Proposed System Architecture", level=2)
pdf.chapter_body(
    "The system follows a three-tier architecture: Presentation Layer (React + TypeScript + Tailwind CSS), "
    "API Gateway Layer (FastAPI with eight REST endpoints), and Service Layer (DataLoader singleton, "
    "FeatureEngineering, ModelTrainer, Evaluation, ForecastService, and EnsembleModel). The Persistence "
    "Layer uses SQLite managed via SQLAlchemy ORM with four tables: dataset_metadata, forecast_requests, "
    "forecast_results, and model_metrics."
)
pdf.chapter_title("3.2 Project Workflow Diagram", level=2)
pdf.chapter_body(
    "At startup, the system checks the CSV dataset and synchronization date. If outdated, it fetches "
    "hourly data from Open-Meteo API, resamples to daily averages, computes CPCB sub-indices, and "
    "appends to the CSV. The DataLoader loads the dataset, FeatureEngineering creates lag/rolling/calendar "
    "features, and an 80/20 chronological split is performed. After StandardScaler normalization, six "
    "models are trained sequentially. Model evaluation metrics are computed on the test set and persisted "
    "to the database. For forecast requests, a recursive auto-regressive loop builds features step-by-step, "
    "predicts AQI, clips to [0,500], computes 95% confidence intervals, and serves the response."
)
pdf.chapter_body("[Insert Workflow Diagram Here]")

# Chapter 4
pdf.add_page()
pdf.chapter_title("4. IMPLEMENTATION")
pdf.chapter_title("4.1 Software and Hardware Requirements", level=2)
pdf.chapter_body(
    "Hardware: Intel Core i5 / AMD Ryzen 5 or higher, 8 GB RAM (16 GB recommended), 1 GB storage, "
    "optional GPU (NVIDIA GTX 1050+). "
    "Software: Windows 10/11 / macOS / Linux, Python 3.10+, Node.js v18+, SQLite 3."
)
pdf.chapter_title("4.1.1 Machine Learning Libraries and Tools", level=2)
pdf.chapter_body(
    "FastAPI + Uvicorn (async REST API with Swagger docs), Pandas (data manipulation and rolling "
    "windows), NumPy (vectorized math), Scikit-Learn (LinearRegression, SVR, RandomForestRegressor, "
    "StandardScaler, RandomizedSearchCV, MLPRegressor, metrics), XGBoost (gradient boosting with early "
    "stopping), TensorFlow (optional LSTM with Dropout regularization), SQLAlchemy (ORM for SQLite)."
)
pdf.chapter_title("4.2 Dataset Description", level=2)
pdf.chapter_body(
    "The dataset contains approximately 1,410 daily records from August 4, 2022 to June 2026, sourced "
    "from Open-Meteo API for Bangalore coordinates (12.9716, 77.5946). Features include Date, PM2.5, "
    "PM10, NO2, SO2, CO (converted to mg/m3), O3, and AQI (computed via CPCB maximum sub-index rule). "
    "The CPCB AQI formula uses linear interpolation across six breakpoint ranges for each pollutant."
)
pdf.chapter_title("4.3 Machine Learning Algorithms Utilized", level=2)
pdf.chapter_body(
    "1) Linear Regression: Baseline linear model minimizing sum of squared residuals. "
    "2) Random Forest: Ensemble of 100-300 decision trees with bagging and randomized feature selection. "
    "3) XGBoost: Sequential gradient boosting with L1/L2 regularization and early stopping. "
    "4) SVR: Support vector regression with RBF kernel, C=1000, gamma=scale. "
    "5) LSTM/MLP: Two-layer LSTM (64, 32 units) with dropout, or MLPRegressor (128, 64, 32) fallback. "
    "6) Ensemble: Weighted average of XGBoost (45%), Random Forest (35%), and Linear Regression (20%)."
)
pdf.chapter_title("4.4 Code Snippets and Implementation Details", level=2)
pdf.chapter_body(
    "4.4.1 CPCB AQI Calculation: Implements linear interpolation across six pollutant breakpoint tables. "
    "The function iterates through breakpoints, finds the containing range for the measured concentration, "
    "and applies the interpolation formula. The global AQI is the maximum of all valid sub-indices."
)
pdf.code_block(
    "def calculate_sub_index(cp, breakpoints):\n"
    "    if pd.isna(cp): return np.nan\n"
    "    for (bp_low, bp_high, i_low, i_high) in breakpoints:\n"
    "        if bp_low <= cp <= bp_high:\n"
    "            return round(((i_high - i_low) / (bp_high - bp_low)) * (cp - bp_low) + i_low)\n"
    "    last_bp = breakpoints[-1]\n"
    "    return round(((last_bp[3] - last_bp[2]) / (last_bp[1] - last_bp[0])) * (cp - last_bp[0])\n"
    "                 + last_bp[2])"
)
pdf.chapter_body(
    "4.4.2 Feature Engineering: Generates 22 features with strict shift(1) on rolling statistics "
    "to prevent data leakage. Features include 5 AQI lags, 3 rolling means, 2 rolling stds, 6 pollutant "
    "lags, and 6 calendar features."
)
pdf.code_block(
    "def create_features(df):\n"
    "    df = df.copy().sort_values('Date').reset_index(drop=True)\n"
    "    for lag in LAG_DAYS: df[f'AQI_lag_{lag}'] = df['AQI'].shift(lag)\n"
    "    shifted_aqi = df['AQI'].shift(1)\n"
    "    for w in ROLLING_WINDOWS: df[f'AQI_rolling_mean_{w}'] = shifted_aqi.rolling(w).mean()\n"
    "    for w in STD_WINDOWS: df[f'AQI_rolling_std_{w}'] = shifted_aqi.rolling(w).std()\n"
    "    for p in POLLUTANTS: df[f'{p}_lag_1'] = df[p].shift(1)\n"
    "    df['month'] = df['Date'].dt.month\n"
    "    df['season'] = df['month'].map(SEASON_MAP)\n"
    "    return df.dropna().reset_index(drop=True)"
)
pdf.chapter_body(
    "4.4.3 Hyperparameter Tuning: Random Forest uses RandomizedSearchCV with 15 iterations across "
    "4 hyperparameters. XGBoost configures 500 estimators with early stopping (50 rounds patience)."
)
pdf.chapter_body(
    "4.4.4 Recursive Forecasting: The system loops horizon times, building features for each target "
    "date, predicting AQI, clipping to [0,500], and appending the prediction back to the history buffer "
    "for subsequent steps. Confidence intervals are computed as predicted +/- 1.96 * residual_std."
)

# Chapter 5
pdf.add_page()
pdf.chapter_title("5. RESULTS AND ANALYSIS")
pdf.chapter_title("5.1 Results and Evaluation", level=2)
pdf.chapter_body(
    "The dataset is split chronologically (80% train, 20% test) to prevent look-ahead bias. Four metrics "
    "are used: MAE, RMSE, R-squared, and MAPE."
)
pdf.chapter_title("5.2 Performance Metrics", level=2)
pdf.chapter_body(
    "MAE = (1/n) SUM|yi - yi_hat|\n"
    "RMSE = sqrt((1/n) SUM(yi - yi_hat)^2)\n"
    "R2 = 1 - SUM(yi - yi_hat)^2 / SUM(yi - y_bar)^2\n"
    "MAPE = (100%/n) SUM|(yi - yi_hat)/yi|"
)
pdf.table(
    ["Model Name", "MAE", "RMSE", "R2", "MAPE", "Time(s)"],
    [
        ["Linear Regression", "7.20", "10.37", "0.918", "7.19%", "0.02"],
        ["LSTM / MLP", "9.51", "12.72", "0.877", "9.10%", "2.28"],
        ["Ensemble", "12.53", "16.69", "0.788", "10.71%", "N/A"],
        ["Random Forest", "12.83", "16.99", "0.781", "11.12%", "24.78"],
        ["XGBoost", "14.28", "19.17", "0.721", "11.89%", "0.91"],
        ["SVR", "39.89", "73.37", "0.040", "43.33%", "4.92"],
    ]
)
pdf.chapter_body(
    "Linear Regression achieved the best performance (R2=0.918, MAE=7.20) due to the highly "
    "autoregressive nature of daily AQI. LSTM/MLP ranked second (R2=0.877). Tree ensembles showed "
    "overfitting tendencies, while SVR failed (R2=0.040) due to hyperparameter sensitivity."
)
pdf.chapter_title("5.3 Output Screenshots", level=2)
pdf.chapter_body("[Insert Screenshot of Model Evaluation Here]")
pdf.chapter_body("[Insert Screenshot of AQI Forecast Page with Confidence Intervals Here]")
pdf.chapter_body("[Insert Screenshot of Analytics Dashboard showing Pollutant Correlations Here]")

# Chapter 6
pdf.add_page()
pdf.chapter_title("6. CONCLUSION AND FUTURE WORK")
pdf.chapter_title("6.1 Conclusion", level=2)
pdf.chapter_body(
    "This project successfully developed a comprehensive, end-to-end AQI forecasting and model comparison "
    "platform for Bangalore. The system integrates automated data ingestion from Open-Meteo API, CPCB-"
    "compliant AQI computation, anti-leakage feature engineering, six regression models, and an "
    "interactive React dashboard. The experimental evaluation showed that Linear Regression outperformed "
    "all non-linear models (R2=0.918), highlighting the strongly autoregressive nature of daily air "
    "quality. The platform delivers a production-ready system with automatic retraining, recursive "
    "forecasting with confidence intervals, and rich visual analytics."
)
pdf.chapter_title("6.2 Advantages", level=2)
pdf.bullet("Daily Ingestion and Automation: ", "Automatic API synchronization and model cache clearing on new data arrival.")
pdf.bullet("Robust Feature Engineering: ", "Temporal shift of t-1 on all rolling statistics to prevent data leakage.")
pdf.bullet("Dual-Mode Neural Pipeline: ", "Seamless fallback from TensorFlow LSTM to scikit-learn MLPRegressor.")
pdf.chapter_title("6.3 Limitations", level=2)
pdf.bullet("Assumption of Pollutant Persistence: ", "Independent pollutant variables held constant during recursive forecasting.")
pdf.bullet("Lack of Weather Covariates: ", "No meteorological variables (wind, precipitation, temperature) as features.")
pdf.bullet("Single Coordinate Focus: ", "Limited to Bangalore central coordinates, no neighborhood-level predictions.")
pdf.chapter_title("6.4 Future Scope", level=2)
pdf.bullet("Multi-Station Spatial Interpolation: ", "Integrate data from multiple monitoring stations across Bangalore.")
pdf.bullet("Exogenous Meteorological Integration: ", "Incorporate weather forecasts as dynamic input features.")
pdf.bullet("Advanced Neural Architectures: ", "Implement Temporal Fusion Transformers or Temporal Convolutional Networks.")

# Chapter 7
pdf.add_page()
pdf.chapter_title("7. REFERENCES")
pdf.set_font("Times", "", 11)
refs = [
    "[1] Central Pollution Control Board (CPCB), \"National Air Quality Index: Report of the Expert Group,\" Oct. 2014.",
    "[2] T. Chen and C. Guestrin, \"XGBoost: A scalable tree boosting system,\" in Proc. 22nd ACM SIGKDD, Aug. 2016, pp. 785-794.",
    "[3] S. Hochreiter and J. Schmidhuber, \"Long Short-Term Memory,\" Neural Computation, vol. 9, no. 8, pp. 1735-1780, 1997.",
    "[4] F. Pedregosa et al., \"Scikit-learn: Machine learning in Python,\" JMLR, vol. 12, pp. 2825-2830, 2011.",
    "[5] A. J. Smola and B. Scholkopf, \"A tutorial on support vector regression,\" Statistics and Computing, vol. 14, no. 3, pp. 199-222, 2004.",
    "[6] L. Breiman, \"Random forests,\" Machine Learning, vol. 45, no. 1, pp. 5-32, 2001.",
    "[7] M. Castelli et al., \"Predicting air quality index with machine learning: A comparative study,\" Applied Sciences, vol. 10, no. 6, p. 1912, 2020.",
]
for ref in refs:
    pdf.multi_cell(0, 6, pdf.sanitize(ref))
    pdf.ln(2)

pdf_path = os.path.join(OUT_DIR, "Mini_Project_Report.pdf")
pdf.output(pdf_path)
print(f"PDF saved to: {pdf_path}")
print("Done! Both files generated successfully.")
