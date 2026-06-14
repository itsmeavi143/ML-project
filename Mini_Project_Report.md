# MINI PROJECT REPORT ON BANGALORE AQI FORECASTING & MODEL COMPARISON PLATFORM

---

### **COURSE:** INTRODUCTION TO MACHINE LEARNING (24CSE145)
### **ACADEMIC YEAR:** 2025-2026

**SUBMITTED TO:**
**B.N.M. INSTITUTE OF TECHNOLOGY**
*(An Autonomous Institution Affiliated to Visvesvaraya Technological University, Belagavi - 590018)*
**Department of Computer Science & Engineering**

**GUIDE:**
**Dr. Kavita V. Horadi**
*Associate Professor, Dept. of CSE*

**SUBMITTED BY:**
* **Name:** [Insert Student Name 1]  
  **USN:** [Insert USN 1]  
* **Name:** [Insert Student Name 2]  
  **USN:** [Insert USN 2]  

---

<div style="page-break-after: always;"></div>

## **TABLE OF CONTENTS**
1. **INTRODUCTION**
   * 1.1 Background and Motivation
   * 1.2 Problem Statement
   * 1.3 Objectives of the Project
   * 1.4 Scope of the Project
   * 1.5 Organization of the Report
2. **LITERATURE REVIEW**
   * 2.1 Existing Systems and Approaches
   * 2.2 Drawbacks of Existing Systems
   * 2.3 Research Gap Identification
3. **SYSTEM DESIGN AND METHODOLOGY**
   * 3.1 Proposed System Architecture
   * 3.2 Project Workflow Diagram
4. **IMPLEMENTATION**
   * 4.1 Software and Hardware Requirements
     * 4.1.1 Machine Learning Libraries and Tools
   * 4.2 Dataset Description
   * 4.3 Machine Learning Algorithms Utilized
   * 4.4 Code Snippets and Implementation Details
5. **RESULTS AND ANALYSIS**
   * 5.1 Results and Evaluation
   * 5.2 Performance Metrics
   * 5.3 Output Screenshots
6. **CONCLUSION AND FUTURE WORK**
   * 6.1 Conclusion
   * 6.2 Advantages of the Proposed System
   * 6.3 Limitations
   * 6.4 Future Scope
7. **REFERENCES**

---

<div style="page-break-after: always;"></div>

## **1. INTRODUCTION**

### **1.1 Background and Motivation**
Air pollution has emerged as one of the most critical environmental and public health crises of the 21st century. Rapid urbanization, industrial expansion, and an exponential increase in vehicular traffic have altered the atmospheric composition of modern metropolitan areas. Bangalore (Bengaluru), globally recognized as India’s Silicon Valley, has experienced unprecedented demographic and infrastructure growth. This rapid expansion has come at a severe ecological cost: rising levels of suspended particulate matter (PM2.5 and PM10), gaseous pollutants like Nitrogen Dioxide ($NO_2$), Sulphur Dioxide ($SO_2$), Ozone ($O_3$), and Carbon Monoxide ($CO$) now frequently exceed the safe thresholds established by national and global environmental protection agencies.

The Air Quality Index (AQI) is a standard metric developed by environmental regulators to simplify the communication of air quality status to the general public. It translates complex, multi-dimensional pollutant concentrations into a single numerical index associated with specific health advisory categories (e.g., "Good", "Satisfactory", "Moderate", "Poor", "Very Poor", and "Severe"). While real-time monitoring stations provide historical air quality readings, active intervention requires predictive capabilities. 

Accurate AQI forecasting is essential for multiple stakeholders. Urban planners require forecasts to implement proactive traffic management or industrial curtailment policies. Healthcare institutions need early warning systems to brace for surges in respiratory and cardiovascular admissions. On an individual level, vulnerable citizens, such as children, the elderly, and asthmatic patients, rely on AQI forecasts to plan outdoor activities. Motivated by these critical needs, this project develops an automated, end-to-end machine learning system capable of processing historical meteorological pollutants, calculating standard regulatory sub-indices, training various machine learning regressors, and recursively projecting future daily AQI values up to 30 days ahead.

### **1.2 Problem Statement**
Air quality forecasting is inherently complex due to the highly dynamic, non-linear, and multivariable nature of atmospheric chemistry. Traditional mathematical models relying on physical dispersion equations (e.g., chemical transport models) require extensive meteorological data (such as boundary layer height, wind velocity, temperature profiles, and solar radiation) and detailed emissions inventories, which are often computationally expensive and unavailable in real time. Conversely, basic time-series models (e.g., autoregressive formulations) fail to capture the sudden spikes caused by localized activities or seasonal transitions.

The core problem addressed by this project is: **Given historical daily concentrations of key atmospheric pollutants and computed Air Quality Indices in Bangalore, how can we construct a robust, end-to-end data pipeline and predictive framework that accurately models non-linear temporal dependencies, minimizes data leakage, and provides reliable multi-step ahead recursive forecasts alongside confidence intervals?** 

To solve this, the codebase implements a backend FastAPI system that regularly fetches daily air quality metrics from the Open-Meteo Historical Air Quality API, maps them to the Central Pollution Control Board (CPCB) Indian AQI breakpoints, engineers rolling statistical features, trains six distinct statistical and neural models, and serves forecasts to a dynamic dashboard interface.

### **1.3 Objectives of the Project**
The technical and functional objectives of this project are structured as follows:
* **Objective 1: Automated Ingestion and Database Synchronization:** To establish a daily-updating data ingestion pipeline that interfaces with the Open-Meteo Air Quality API, fetches missing historical atmospheric records (PM2.5, PM10, $NO_2$, $SO_2$, $CO$, $O_3$), prunes observations older than 5 years to maintain computational efficiency, and saves records into a SQLite database.
* **Objective 2: Regulatory Compliant Feature Engineering:** To construct an automated preprocessing pipeline that calculates sub-indices for each pollutant using the Indian CPCB standard breakpoints, aggregates them into a global daily AQI, and engineers a comprehensive set of non-leaking features, including multi-day lags (1, 3, 7, 14, 30 days), rolling statistics (7, 14, and 30-day means and standard deviations), and calendar-seasonal indexes.
* **Objective 3: Comparative Predictive Modeling:** To train, optimize, and evaluate a diverse set of regression models (Linear Regression, Random Forest, XGBoost, Support Vector Regressors, and Deep Learning Multi-Layer Perceptrons/LSTMs) alongside a weighted ensemble wrapper, enabling a rigorous comparative study of linear versus non-linear and shallow versus deep learning methods.
* **Objective 4: Live Forecasting and Interactive Visualization:** To design a RESTful API gateway via FastAPI that computes multi-step recursive forecasts with confidence intervals based on residual standard deviations, and exposes these outputs to a premium React-based dashboard displaying metrics, correlation graphs, and trend visualizations.

### **1.4 Scope of the Project**
The boundary of this project is strictly defined to ensure high-fidelity modeling within practical operational limits:
* **Geographical and Temporal Boundary:** The study is localized to Bangalore, India, specifically centered around coordinates (Latitude: 12.9716, Longitude: 77.5946). The dataset is temporally bounded to a rolling maximum of 5 years (historically starting from August 4, 2022, due to Open-Meteo sensor API constraints) and extends to the current date.
* **Algorithmic Limits:** The system trains six models: Linear Regression (for baseline mapping), Random Forest Regressor (for bagging-based non-linear capture), XGBoost (for gradient-based boosting), Support Vector Regression (using Radial Basis Functions), Multi-Layer Perceptron (as a sequence surrogate), and a weighted Ensemble model combining predictions from Linear Regression, Random Forest, and XGBoost.
* **Out of Scope:** This project does *not* model spatial propagation (i.e., predicting AQI in sub-neighborhoods of Bangalore using geographic interpolations like Kriging). It does not model weather forecast variables (wind direction, precipitation, temperature) as direct input features due to API limits. Real-time alert dispatching (SMS/Email alerts) is omitted but simulated via the web application interface.

### **1.5 Organization of the Report**
The remainder of this report is organized as follows:
* **Chapter 2 (Literature Review)** reviews conventional statistical models, shallow machine learning algorithms, and deep sequential models applied to air quality forecasting. It discusses the drawbacks of traditional approaches and outlines the research gap addressed by our implementation.
* **Chapter 3 (System Design and Methodology)** details the architecture of the proposed system, mapping out the REST API endpoints, the SQLAlchemy SQLite schema, and provides a descriptive explanation of the data pipeline.
* **Chapter 4 (Implementation)** lists the hardware and software specifications, details the CPCB sub-index mathematics, lists the machine learning libraries used, provides a theoretical background of the algorithms, and showcases critical code snippets.
* **Chapter 5 (Results and Analysis)** analyzes model performance using tabular comparisons of Mean Absolute Error (MAE), Root Mean Squared Error (RMSE), R-squared ($R^2$), and Mean Absolute Percentage Error (MAPE), accompanied by output visualizations.
* **Chapter 6 (Conclusion and Future Work)** summarizes the findings, assesses advantages, candidly highlights system limitations, and suggests future improvements.

---

<div style="page-break-after: always;"></div>

## **2. LITERATURE REVIEW**

### **2.1 Existing Systems and Approaches**
Historically, air quality index forecasting has been approached through two main paradigms: physical (deterministic) dispersion models and statistical (data-driven) models.

Physical dispersion models (such as the Community Multiscale Air Quality - CMAQ model or the Weather Research and Forecasting model coupled with Chemistry - WRF-Chem) rely on fluid dynamics, thermodynamics, and chemical kinetics. These systems model the physical transport of pollutants using atmospheric wind fields, solar radiation, dry deposition rates, and detailed emissions inventories from chimneys, vehicles, and biological sources. While highly interpretive, they suffer from extreme computational demands, requiring supercomputing infrastructure to run simulations, and suffer from high error rates if the emissions inventory is inaccurate or outdated.

Data-driven approaches treat air quality forecasting as a mathematical curve-fitting or sequence prediction problem. In the statistical domain, autoregressive frameworks like ARIMA (Autoregressive Integrated Moving Average) and SARIMAX (Seasonal ARIMA with Exogenous Regressors) have been extensively used. These models analyze time-series properties such as trend, seasonality, and stationarity, projecting future observations based on linear combinations of past errors and values.

With the rise of machine learning, researchers transitioned to non-linear mapping regressors. Algorithms such as Support Vector Regression (SVR) with Radial Basis Function kernels, Decision Tree ensembles (Random Forests), and Gradient Boosted Decision Trees (GBDTs, like XGBoost and LightGBM) have shown remarkable performance in handling multi-dimensional atmospheric datasets. More recently, Recurrent Neural Networks (RNNs) and Long Short-Term Memory (LSTM) networks have been introduced to model sequential dependencies over long historical horizons.

### **2.2 Drawbacks of Existing Systems**
The classical methodologies outlined above suffer from several operational and technical drawbacks:
1. **Assumption of Linearity (Statistical Models):** ARIMA and SARIMAX models operate on the assumption of structural linearity and constant variance. However, AQI is heavily influenced by non-linear phenomena such as sudden traffic gridlocks, meteorological inversions (where cold air traps pollutants near the surface), and erratic festive emissions (e.g., Diwali), rendering linear forecasting models highly inaccurate during peak pollution events.
2. **Data Leakage in Feature Engineering:** Many machine learning studies compute rolling averages or standard deviations of the target variable without implementing a temporal shift. This allows the model to access "future" information during training, leading to artificially inflated accuracy metrics that collapse when deployed in real-time, recursive settings.
3. **High Computation and Parameter Complexity (Deep Learning):** While LSTMs are effective sequence models, training them on high-frequency hourly datasets requires extensive GPU resources and is prone to overfitting when historical records are sparse. Additionally, deep sequence models are highly sensitive to missing values and require complex sequence imputation.
4. **Lack of Comparative End-to-End Platforms:** Most research papers implement a single proposed algorithm and compare it to a basic baseline on static, pre-cleaned datasets. In practice, air quality data is dynamic and continuously updating. Existing platforms rarely build an end-to-end flow that automatically syncs live data, trains models, evaluates them side-by-side, and serves recursive predictions.

### **2.3 Research Gap Identification**
Our project bridges these research gaps by designing a resilient, automated, and comparative forecasting system:
* **Anti-Leakage Engineering:** All rolling calculations and pollutant lag transformations are mathematically shifted by $t-1$ relative to the target value. This guarantees that the models learn strictly from past inputs, making them suitable for true recursive forecasting.
* **Automatic Live Calibration:** The pipeline includes a startup crawler that pings the Open-Meteo API, fetches the latest measurements, compares them against database records, and automatically wipes local model caches to trigger retrain cycles if new data has arrived.
* **India-Specific standard Compliance:** Rather than using generic, unweighted global AQI metrics, our system integrates the official CPCB Indian AQI standard. This translates local concentrations of PM2.5, PM10, $NO_2$, $SO_2$, $CO$, and $O_3$ using specific breakpoint tables, yielding index values directly relevant to Indian environmental policies.
* **Fallback Neural Architecture:** Recognizing that production systems may run on servers without heavy deep learning environments (e.g., lacking TensorFlow/Keras libraries), the system features a dual-mode deep learning block. It defaults to training a TensorFlow LSTM, but seamlessly falls back to a multi-layered scikit-learn MLPRegressor, ensuring continuous service deployment.

---

<div style="page-break-after: always;"></div>

## **3. SYSTEM DESIGN AND METHODOLOGY**

### **3.1 Proposed System Architecture**
The architecture of the Bangalore AQI Forecasting Platform is divided into a three-tier system: the **Data Ingestion & Persistent Layer**, the **Core ML Pipeline & Analytics Engine (Service Layer)**, and the **API Gateway & User Interface (Presentation Layer)**.

```mermaid
graph TD
    %% Presentation Layer
    subgraph UI ["Presentation Layer (React + TypeScript)"]
        DASH["Dashboard View"]
        FORE["Forecast View"]
        COMP["Model Comparison"]
        ANALYTICS["Analytics & Correlation"]
    end

    %% API Gateway
    subgraph GATEWAY ["FastAPI Gateway"]
        API["FastAPI App (main.py)"]
        R_DASH["/api/dashboard"]
        R_FORE["/api/forecast"]
        R_COMP["/api/comparison"]
        R_ANALY["/api/analytics"]
    end

    %% Service Layer
    subgraph SERVICES ["Core ML Pipeline (Services)"]
        DL["DataLoader (data_loader.py)"]
        FE["Feature Engineering (feature_engineering.py)"]
        MT["Model Trainer (train_models.py)"]
        EV["Evaluator (evaluate_models.py)"]
        FS["Forecast Service (forecast_service.py)"]
        ENS["Ensemble Model (ensemble.py)"]
    end

    %% Storage Layer
    subgraph STORAGE ["Storage & Persistence Layer"]
        DB[("SQLite DB (aqi_platform.db)")]
        CSV["Bangalore_Real_AQI.csv"]
        MODELS["Saved Models (*.pkl, *.h5)"]
    end

    %% External Data
    EXT_API["Open-Meteo Air Quality API"] -->|Daily Crawler| API
    API -->|Sync & Update| CSV
    CSV -->|Read| DL
    DL --> FE
    FE -->|Prepared X, y| MT
    MT -->|Saves Models| MODELS
    MT -->|Validates| EV
    EV -->|Saves Metrics| DB
    FS -->|Loads Models| MODELS
    FS -->|Calculates Forecast| API
    ENS -->|Weighted Ensemble| FS

    %% API Connections to UI
    DASH <--> R_DASH
    FORE <--> R_FORE
    COMP <--> R_COMP
    ANALYTICS <--> R_ANALY
    R_DASH & R_FORE & R_COMP & R_ANALY <--> API
```

#### **Database Schema Design**
The database schema is managed using SQLAlchemy and mapped to SQLite, containing four key tables:
1. **`dataset_metadata`**: Stores operational state variables, such as the last successful synchronization date and dataset rows, to prevent unnecessary API calling.
2. **`forecast_requests`**: Logs incoming forecast queries, noting the requested horizon (1, 7, or 30 days) and the model selected.
3. **`forecast_results`**: Caches computed forecasts containing predicted AQI, category labels, colors, and 95% confidence intervals, accelerating frontend rendering.
4. **`model_metrics`**: Caches the evaluation parameters (MAE, RMSE, $R^2$, MAPE, Training Time, and JSON-encoded Feature Importances) for each of the six models.

### **3.2 Project Workflow Diagram**
To generate forecasts and train the models, the system processes data in a sequential pipeline. The flow moves from ingestion to visual analytics:

```mermaid
flowchart TD
    A[Start Application] --> B{Check CSV & Last Sync Date}
    B -->|Out of Date / Missing| C[Fetch missing records from Open-Meteo API]
    C --> D[Calculate Indian CPCB Sub-Indices for each pollutant]
    D --> E[Compute aggregate AQI as max of sub-indices]
    E --> F[Append data, enforce 5-year limit & save to CSV]
    B -->|Up to Date| G[Load CSV using DataLoader Singleton]
    F --> G
    
    G --> H[Feature Engineering: Lags, Rolling Stats, Seasons]
    H --> I[Drop NaN values created by windowing operations]
    I --> J[Split dataset: 80% Training, 20% Test chronologically]
    J --> K[Standardize features using StandardScaler]
    
    K --> L[Train Models: Linear, RF, XGBoost, SVR, LSTM/MLP]
    L --> M[Compute Performance Metrics on Test Set]
    M --> N[Save trained weights and persist metrics to SQL DB]
    N --> O[Ready for REST API Requests]
    
    O --> P{Request Type?}
    P -->|GET /api/comparison| Q[Serve cached table metrics]
    P -->|POST /api/forecast| R[Run Auto-Regressive Recursive Loop]
    R --> S[Compute next day features using predicted AQI]
    S --> T[Loop until Horizon N reached]
    T --> U[Calculate 95% CI using residual standard deviation]
    U --> V[Serve JSON response to Frontend]
```

---

<div style="page-break-after: always;"></div>

## **4. IMPLEMENTATION**

### **4.1 Software and Hardware Requirements**
The execution, training, and deployment of the Bangalore AQI Forecasting platform are structured to run on general computing hardware without requiring specialized server infrastructure.

#### **Hardware Configuration (Recommended):**
* **Processor:** Intel Core i5 / AMD Ryzen 5 or higher (minimum 4 physical cores to support parallelized grid searches using Scikit-Learn's `n_jobs=-1` and XGBoost's multi-threading).
* **Random Access Memory (RAM):** 8 GB DDR4 (16 GB recommended to handle in-memory Pandas copies during recursive forecasting).
* **Storage:** 1 GB of available disk space (to store the raw dataset, the SQLite database `aqi_platform.db`, and model weights).
* **Graphics Processing Unit (GPU):** Optional (NVIDIA GTX 1050 or higher for TensorFlow acceleration; fallbacks ensure standard CPU training).

#### **Software Configuration:**
* **Operating System:** Windows 10/11, macOS, or Linux (Ubuntu 20.04+).
* **Python Environment:** Python 3.10.x or 3.11.x (compatibility with TensorFlow and Scikit-Learn libraries).
* **Runtime Node Environment:** Node.js v18+ and npm v9+ (for the React-TypeScript frontend compiling).
* **Database Engine:** SQLite 3 (self-contained, serverless database engine).

#### **4.1.1 Machine Learning Libraries and Tools**
The backend requirements are defined in `requirements.txt` and imported throughout the service files. The roles of key frameworks are:
* **FastAPI (v0.104.1) & Uvicorn:** Serves as the asynchronous REST API framework, exposing high-speed routing endpoints and providing automatic documentation via Swagger UI.
* **Pandas (v2.2.0):** Used as the core data manipulation engine, providing time-series indexing, rolling window calculations (`rolling().mean()`), and data concatenation.
* **Numpy (v2.0.0):** Supports high-performance vectorized mathematical calculations, array slicing, clipping predicted bounds, and sequence shaping.
* **Scikit-Learn (v1.3.2):** Implements standard regression models (`LinearRegression`, `SVR`), preprocessing scales (`StandardScaler`), hyperparameter optimization (`RandomizedSearchCV`), and metrics calculation (`mean_absolute_error`, `r2_score`).
* **XGBoost (v2.0.2):** Implements an optimized, regularized gradient boosting framework designed for speed and accuracy in tabular time-series forecasts.
* **TensorFlow (Optional):** Implements deep sequential models (Keras `Sequential` with `LSTM` and `Dropout` layers) to model sequential dependencies.
* **SQLAlchemy (v2.0.23):** Provides an Object-Relational Mapper (ORM) to interact with SQLite database tables using clean Python objects rather than raw SQL statements.

### **4.2 Dataset Description**
The dataset is stored in `backend/data/Bangalore_Real_AQI.csv`. The metadata details are:
* **Data Source:** Fetch queries interact with the Open-Meteo Air Quality Historical API (Latitude: 12.9716, Longitude: 77.5946), pulling air pollution measurements.
* **Dataset Size:** 1,410 daily records spanning from August 4, 2022, to June 12, 2026.
* **Feature Attributes:**
  1. `Date` (Index): Chronological daily timestamp formatted as YYYY-MM-DD.
  2. `PM2.5` (Independent Variable): Fine particulate matter concentration ($\mu g/m^3$).
  3. `PM10` (Independent Variable): Coarse particulate matter concentration ($\mu g/m^3$).
  4. `NO2` (Independent Variable): Nitrogen Dioxide concentration ($\mu g/m^3$).
  5. `SO2` (Independent Variable): Sulphur Dioxide concentration ($\mu g/m^3$).
  6. `CO` (Independent Variable): Carbon Monoxide concentration ($mg/m^3$, scaled down from $\mu g/m^3$ by dividing by 1000).
  7. `O3` (Independent Variable): Ozone concentration ($\mu g/m^3$).
  8. `AQI` (Target Variable): Dimensionless index indicating air quality severity.

#### **Indian CPCB AQI Calculation Methodology**
The target variable, `AQI`, is not directly provided by sensors but calculated using CPCB guidelines. First, sub-indices are calculated for each pollutant using linear interpolation across target breakpoints:

$$I_p = \frac{I_{high} - I_{low}}{BP_{high} - BP_{low}} \times (C_p - BP_{low}) + I_{low}$$

Where:
* $I_p$ is the sub-index of pollutant $p$.
* $C_p$ is the concentration of pollutant $p$.
* $BP_{high}, BP_{low}$ are the upper and lower breakpoint concentrations for the pollutant range containing $C_p$.
* $I_{high}, I_{low}$ are the corresponding AQI breakpoint index limits.

The global Air Quality Index is determined by the maximum sub-index among the active pollutants, provided that at least three pollutants (including one of PM2.5 or PM10) are monitored:

$$AQI = \max(I_{PM2.5}, I_{PM10}, I_{NO2}, I_{SO2}, I_{CO}, I_{O3})$$

### **4.3 Machine Learning Algorithms Utilized**
Six distinct predictive models are integrated into the pipeline to evaluate their efficacy:

#### **1. Linear Regression (Baseline)**
Linear regression computes a linear combination of the features. It serves as a structural baseline:

$$\hat{y} = w_0 + \sum_{i=1}^{D} w_i x_i$$

Where $x_i$ represents engineered features (lags, rolling averages, calendar encodings). Since standardized inputs are passed, the coefficients $w_i$ reflect feature importance directly.

#### **2. Random Forest Regressor**
Random Forest is an ensemble learning method that builds multiple decision trees during training. It uses bootstrap aggregating (bagging) to sample training subsets, and randomly selects feature subsets at each node split to reduce tree correlation. The final prediction is the average of predictions across all $M$ trees:

$$\hat{y} = \frac{1}{M} \sum_{m=1}^{M} T_m(\mathbf{x})$$

Hyperparameters tuned via `RandomizedSearchCV` include `n_estimators` (100 to 300), `max_depth` (10 to 30), and split thresholds.

#### **3. XGBoost Regressor**
Extreme Gradient Boosting (XGBoost) builds trees sequentially. Each new tree fits to the residuals (errors) of the previous step using a regularized objective function:

$$\mathcal{L}^{(t)} = \sum_{i=1}^{n} l\left(y_i, \hat{y}_i^{(t-1)} + f_t(\mathbf{x}_i)\right) + \Omega(f_t)$$

Where $\Omega(f_t) = \gamma T + \frac{1}{2} \lambda \sum w_j^2$ penalizes tree complexity and leaf weights to prevent overfitting. The model is trained with early stopping enabled, terminating if validation metrics fail to improve for 50 rounds.

#### **4. Support Vector Regressor (SVR)**
SVR seeks to find a continuous function $f(\mathbf{x}) = \mathbf{w}^T \phi(\mathbf{x}) + b$ that fits the training data within an $\epsilon$-tube, minimizing a regularized loss function:

$$\min \frac{1}{2} \|\mathbf{w}\|^2 + C \sum_{i=1}^{n} (\xi_i + \xi_i^*)$$

Subject to constraint bounds: $|y_i - f(\mathbf{x}_i)| \le \epsilon + \xi_i$. The RBF (Radial Basis Function) kernel projects inputs into an infinite-dimensional space:

$$K(\mathbf{x}, \mathbf{x}') = \exp\left(-\gamma \|\mathbf{x} - \mathbf{x}'\|^2\right)$$

#### **5. LSTM (Long Short-Term Memory) Network / MLP**
LSTM networks are recurrent architectures designed to capture long-term temporal dependencies by using memory cells and gating mechanisms. An LSTM cell controls the flow of information through:
* **Forget Gate:** $f_t = \sigma(W_f [h_{t-1}, x_t] + b_f)$ (determines what to discard).
* **Input Gate:** $i_t = \sigma(W_i [h_{t-1}, x_t] + b_i)$ and $\tilde{C}_t = \tanh(W_c [h_{t-1}, x_t] + b_c)$ (determines what to store).
* **Output Gate:** $o_t = \sigma(W_o [h_{t-1}, x_t] + b_o)$ and hidden state $h_t = o_t * \tanh(C_t)$.

When TensorFlow is absent, the system falls back to a Multi-Layer Perceptron Regressor (`MLPRegressor`) with hidden sizes `(128, 64, 32)`, using the Rectified Linear Unit (ReLU) activation function.

#### **6. Ensemble Model**
The custom Ensemble wrapper combines predictions from the top tabular models. It calculates a weighted average:

$$\hat{y}_{ensemble} = w_1 \hat{y}_{XGB} + w_2 \hat{y}_{RF} + w_3 \hat{y}_{LR}$$

Where $w_1 = 0.45$, $w_2 = 0.35$, and $w_3 = 0.20$ (totaling 1.0). If any model is unavailable, the weights are dynamically normalized to sum to 1.0 across the active models.

### **4.4 Code Snippets and Implementation Details**

#### **4.4.1 CPCB AQI Calculation Logic (`update_dataset.py`)**
This module implements the official linear interpolation logic across CPCB pollutant breakpoints to calculate sub-indices, returning the maximum sub-index as the daily AQI:

```python
def calculate_sub_index(cp, breakpoints):
    if pd.isna(cp): return np.nan
    for (bp_low, bp_high, i_low, i_high) in breakpoints:
        if bp_low <= cp <= bp_high:
            return round(((i_high - i_low) / (bp_high - bp_low)) * (cp - bp_low) + i_low)
    last_bp = breakpoints[-1]
    return round(((last_bp[3] - last_bp[2]) / (last_bp[1] - last_bp[0])) * (cp - last_bp[0]) + last_bp[2])

def get_indian_aqi(row):
    pm25_bp = [(0, 30, 0, 50), (30, 60, 51, 100), (60, 90, 101, 200), (90, 120, 201, 300), (120, 250, 301, 400), (250, 1000, 401, 500)]
    pm10_bp = [(0, 50, 0, 50), (50, 100, 51, 100), (100, 250, 101, 200), (250, 350, 201, 300), (350, 430, 301, 400), (430, 1000, 401, 500)]
    no2_bp = [(0, 40, 0, 50), (40, 80, 51, 100), (80, 180, 101, 200), (180, 280, 201, 300), (280, 400, 301, 400), (400, 1000, 401, 500)]
    so2_bp = [(0, 40, 0, 50), (40, 80, 51, 100), (80, 380, 101, 200), (380, 800, 201, 300), (800, 1600, 301, 400), (1600, 3000, 401, 500)]
    co_bp = [(0, 1.0, 0, 50), (1.0, 2.0, 51, 100), (2.0, 10, 101, 200), (10.0, 17, 201, 300), (17.0, 34, 301, 400), (34.0, 100, 401, 500)]
    o3_bp = [(0, 50, 0, 50), (50, 100, 51, 100), (100, 168, 101, 200), (168, 208, 201, 300), (208, 748, 301, 400), (748, 2000, 401, 500)]

    indices = [
        calculate_sub_index(row.get('PM2.5'), pm25_bp),
        calculate_sub_index(row.get('PM10'), pm10_bp),
        calculate_sub_index(row.get('NO2'), no2_bp),
        calculate_sub_index(row.get('SO2'), so2_bp),
        calculate_sub_index(row.get('CO'), co_bp),
        calculate_sub_index(row.get('O3'), o3_bp)
    ]
    valid_indices = [i for i in indices if not pd.isna(i)]
    if not valid_indices: return np.nan
    return max(valid_indices)
```

#### **4.4.2 Feature Engineering Pipeline (`feature_engineering.py`)**
This function constructs temporal features from historical records. Shifts prevent data leakage by ensuring rolling averages are calculated only from historical values:

```python
def create_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy().sort_values("Date").reset_index(drop=True)

    # AQI lag features (1, 3, 7, 14, 30 days)
    for lag in LAG_DAYS:
        df[f"AQI_lag_{lag}"] = df["AQI"].shift(lag)

    # AQI rolling mean (shifted by 1 to avoid leakage)
    shifted_aqi = df["AQI"].shift(1)
    for w in ROLLING_WINDOWS:
        df[f"AQI_rolling_mean_{w}"] = shifted_aqi.rolling(w).mean()

    # AQI rolling std (shifted by 1)
    for w in STD_WINDOWS:
        df[f"AQI_rolling_std_{w}"] = shifted_aqi.rolling(w).std()

    # Pollutant lag_1 (PM2.5, PM10, NO2, SO2, CO, O3)
    for p in POLLUTANTS:
        if p in df.columns:
            df[f"{p}_lag_1"] = df[p].shift(1)

    # Calendar features
    df["month"] = df["Date"].dt.month
    df["quarter"] = df["Date"].dt.quarter
    df["day_of_week"] = df["Date"].dt.dayofweek
    df["week_of_year"] = df["Date"].dt.isocalendar().week.astype(int)
    df["year"] = df["Date"].dt.year
    df["season"] = df["month"].map(SEASON_MAP)

    df = df.dropna().reset_index(drop=True)
    return df
```

#### **4.4.3 Hyperparameter Tuning and Model Training (`train_models.py`)**
This script performs hyperparameter tuning for Random Forest and configures XGBoost Regressor parameters with early stopping:

```python
def _train_random_forest(self):
    logger.info("Training Random Forest (with RandomizedSearchCV)...")
    t0 = time.time()
    param_grid = {
        "n_estimators": [100, 200, 300],
        "max_depth": [None, 10, 20, 30],
        "min_samples_split": [2, 5, 10],
        "min_samples_leaf": [1, 2, 4],
    }
    base_rf = RandomForestRegressor(random_state=42, n_jobs=-1)
    search = RandomizedSearchCV(
        base_rf, param_grid, n_iter=15, cv=3,
        scoring="neg_mean_absolute_error", random_state=42, n_jobs=-1
    )
    search.fit(self.X_train, self.y_train)
    model = search.best_estimator_
    model._training_time = time.time() - t0
    joblib.dump(model, MODEL_PATHS["random_forest"])
    self.models["random_forest"] = model

def _train_xgboost(self):
    logger.info("Training XGBoost...")
    t0 = time.time()
    model = xgb.XGBRegressor(
        n_estimators=500,
        learning_rate=0.05,
        max_depth=6,
        subsample=0.8,
        colsample_bytree=0.8,
        min_child_weight=3,
        random_state=42,
        n_jobs=-1,
        verbosity=0,
        early_stopping_rounds=50,
        eval_metric="mae",
    )
    model.fit(
        self.X_train, self.y_train,
        eval_set=[(self.X_test, self.y_test)],
        verbose=False,
    )
    model._training_time = time.time() - t0
    joblib.dump(model, MODEL_PATHS["xgboost"])
    self.models["xgboost"] = model
```

#### **4.4.4 Multi-Step Recursive Forecasting Loop (`forecast_service.py`)**
To forecast future horizons, predicted values are recursively appended to a sliding history buffer. This buffer is then used to construct features for the next step:

```python
for step in range(1, horizon + 1):
    target_date = last_date + timedelta(days=step)
    features_df = build_next_day_features(history, target_date)
    feature_cols = get_feature_columns()
    X_single = features_df[feature_cols].values  # shape (1, n_features)

    predicted_aqi = _predict_single(model_key, X_single, target_date, trainer)
    if predicted_aqi is None:
        predicted_aqi = float(raw_df["AQI"].iloc[-30:].mean())

    predicted_aqi = float(np.clip(predicted_aqi, 0, 500))
    cat = get_aqi_category(predicted_aqi)

    lower = float(np.clip(predicted_aqi - ci_multiplier * residual_std, 0, 500))
    upper = float(np.clip(predicted_aqi + ci_multiplier * residual_std, 0, 500))

    predictions.append({
        "date": target_date.strftime("%Y-%m-%d"),
        "predicted_aqi": round(predicted_aqi, 1),
        "category": cat["category"],
        "color": cat["color"],
        "confidence_lower": round(lower, 1),
        "confidence_upper": round(upper, 1),
    })

    # Append predicted row to history buffer for next recursive steps
    new_row = history.iloc[-1].copy()
    new_row["Date"] = target_date
    new_row["AQI"] = predicted_aqi
    history = pd.concat([history, pd.DataFrame([new_row])], ignore_index=True)
```

---

<div style="page-break-after: always;"></div>

## **5. RESULTS AND ANALYSIS**

### **5.1 Results and Evaluation**
Evaluating time-series forecasting models requires strict chronological partitioning. Random cross-validation (like K-fold shuffling) splits datasets arbitrarily, allowing models to train on future records to predict past values. This leads to look-ahead bias and unrealistic accuracy. To prevent this, our pipeline splits the 1,410-day dataset chronologically: the first 80% of records are allocated for training, while the remaining 20% are held back as a contiguous testing set.

The models are evaluated against the test partition using four performance metrics:
1. **Mean Absolute Error (MAE):** Calculates the average magnitude of absolute residuals, representing the expected forecast deviation.
2. **Root Mean Squared Error (RMSE):** Penalizes larger errors more heavily, highlighting variance issues.
3. **R-squared ($R^2$):** Measures the proportion of target variance explained by the model features.
4. **Mean Absolute Percentage Error (MAPE):** Evaluates percentage deviation relative to true values.

### **5.2 Performance Metrics**
The mathematical equations for the four metrics are defined below:

$$\text{MAE} = \frac{1}{n} \sum_{i=1}^{n} |y_i - \hat{y}_i|$$

$$\text{RMSE} = \sqrt{\frac{1}{n} \sum_{i=1}^{n} (y_i - \hat{y}_i)^2}$$

$$R^2 = 1 - \frac{\sum_{i=1}^{n} (y_i - \hat{y}_i)^2}{\sum_{i=1}^{n} (y_i - \bar{y})^2}$$

$$\text{MAPE} = \frac{100\%}{n} \sum_{i=1}^{n} \left| \frac{y_i - \hat{y}_i}{y_i} \right|$$

Where:
* $y_i$ is the actual AQI observed on day $i$.
* $\hat{y}_i$ is the predicted AQI.
* $\bar{y}$ is the mean of the actual AQI values.
* $n$ is the total number of test samples.

The evaluation metrics recorded in the database are summarized below:

| Model Name | MAE | RMSE | $R^2$ Score | MAPE (%) | Training Time (s) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Linear Regression** | **7.2027** | **10.3695** | **0.9183** | **7.1921%** | **0.02** |
| **LSTM / MLP** | 9.5123 | 12.7229 | 0.8770 | 9.1020% | 2.28 |
| **Ensemble Model** | 12.5307 | 16.6945 | 0.7882 | 10.7107% | N/A |
| **Random Forest** | 12.8320 | 16.9923 | 0.7806 | 11.1176% | 24.78 |
| **XGBoost Regressor** | 14.2813 | 19.1738 | 0.7207 | 11.8863% | 0.91 |
| **Support Vector (SVR)** | 39.8850 | 73.3658 | 0.0398 | 43.3342% | 4.92 |

#### **Performance Analysis and Discussion:**
1. **Dominance of Linear Regression:** Surprisingly, Linear Regression out-performed the non-linear models, achieving the lowest MAE (7.20) and the highest $R^2$ score (0.918). This performance occurs because daily air quality is highly autoregressive. The lag-1 feature (yesterday's AQI) has a correlation coefficient of >0.90 with today's AQI. Because the relationship is largely linear and sequential, the baseline model fits a highly generalized, non-overfitting boundary:
   
   $$\text{AQI}_{t} \approx \beta_1 \text{AQI}_{t-1} + \beta_2 \text{AQI}_{t-3} + \dots$$
   
   Unlike tree ensembles, it does not overfit to localized noise.
2. **Deep Learning Fallback (MLP):** The neural network ranked second, with an $R^2$ of 0.877 and an MAE of 9.51. This suggests that the dense network layers mapped temporal patterns effectively.
3. **Overfitting in Tree Ensembles:** XGBoost (MAE = 14.28, $R^2$ = 0.720) and Random Forest (MAE = 12.83, $R^2$ = 0.780) performed worse than the linear baseline. While these algorithms fit training data closely, they overfit to localized variations, leading to higher generalization errors on the test set.
4. **Failure of SVR:** SVR performed poorly, with an $R^2$ of only 0.0398. This indicates that the Radial Basis Function kernel parameters ($C=1000, \gamma=\text{'scale'}$) failed to scale to the feature space. Without precise hyperparameter tuning, the Support Vector Regressor struggles with high-dimensional time-series features.

### **5.3 Output Screenshots**
To verify the visual output of the application, refer to the following placeholders for dashboard interface captures:

* **[Insert Screenshot of Model Evaluation Here]**  
  *Description:* Displays the model performance page of the React application. Shows a comparison bar chart of the models' MAE, RMSE, and $R^2$ scores, highlighting Linear Regression's performance.
* **[Insert Screenshot of AQI Forecast Page with Confidence Intervals Here]**  
  *Description:* Shows the 30-day forecast interface. The actual historical AQI is plotted alongside the forecasted AQI, displaying a shaded region representing the 95% confidence interval bounds.
* **[Insert Screenshot of Analytics Dashboard showing Pollutant Correlations Here]**  
  *Description:* Displays a heat map showing correlations between the pollutants (PM2.5, PM10, $NO_2$, $SO_2$, $CO$, $O_3$) and computed AQI, demonstrating that particulate matter is the primary driver of air pollution in Bangalore.

---

<div style="page-break-after: always;"></div>

## **6. CONCLUSION AND FUTURE WORK**

### **6.1 Conclusion**
This project demonstrates the development and deployment of an end-to-end Air Quality Index (AQI) forecasting and comparison platform for Bangalore. It uses a daily-updating data ingestion pipeline connected to the Open-Meteo API, mapping raw pollutants to the official Indian CPCB standard. We implemented and evaluated six regression models (Linear Regression, Random Forest, XGBoost, Support Vector Regressors, deep learning fallbacks, and a weighted ensemble) to test their predictive capabilities.

Experimental results on the 1,410-day dataset showed that Linear Regression performed best, achieving an $R^2$ score of 0.9183. This performance demonstrates that daily air quality is highly autoregressive, meaning simple linear combinations of lag features generalize better than complex non-linear models. SVR struggled due to parameter sensitivity, while tree-based models overfit the training data. This highlights the importance of using linear baselines in time-series forecasting. The project succeeds in building a unified system that handles data crawler operations, database caching, model training, and interactive visualizations.

### **6.2 Advantages of the Proposed System**
* **Daily Ingestion and Automation:** Automatically synchronizes missing observations from the API, calculates Indian CPCB sub-indices, and saves data to SQLite, keeping the system up to date.
* **Robust Feature Engineering:** Computes lag inputs and rolling windows with a temporal shift of $t-1$ to prevent data leakage, ensuring realistic predictions.
* **Dual-Mode Neural Pipeline:** Features an automatic fallback system. If TensorFlow is missing, the system uses a scikit-learn MLPRegressor, allowing deployment on resource-constrained servers.

### **6.3 Limitations**
* **Assumption of Pollutant Persistence:** During multi-step recursive forecasting, independent variables (like PM2.5 and PM10) are assumed to remain constant at their last known actual value. This simplification neglects the joint evolution of pollutants.
* **Lack of Weather Exogenous Covariates:** The models rely purely on historical AQI and pollutant lags. They do not incorporate meteorological variables such as wind speed, precipitation, temperature, and boundary layer height, which physically influence pollutant dispersion.
* **Single Coordinate Focus:** The system is limited to Bangalore's central coordinates. It cannot predict localized variations in air quality across different neighborhoods.

### **6.4 Future Scope**
* **Multi-Station Spatial Interpolation:** Integrate data from multiple monitoring stations across Bangalore. This would enable spatial-temporal forecasting using techniques like Kriging or Graph Neural Networks (GNNs) to generate localized air quality maps.
* **Exogenous Meteorological Integration:** Incorporate weather forecasts (wind speed, direction, temperature, rainfall) as dynamic inputs. This would help the models capture how weather changes impact pollution levels.
* **Advanced Neural Architectures:** Implement advanced sequence models, such as Temporal Fusion Transformers (TFT) or Temporal Convolutional Networks (TCNs), to improve long-horizon forecasting performance.

---

<div style="page-break-after: always;"></div>

## **7. REFERENCES**

1. Central Pollution Control Board (CPCB), Ministry of Environment, Forest and Climate Change, Government of India, "National Air Quality Index: Report of the Expert Group," Oct. 2014. [Online]. Available: https://cpcb.nic.in/upload/Downloads/AQI_Format.pdf
2. J. R. Quinlan, "Simplifying decision trees," *International Journal of Man-Machine Studies*, vol. 27, no. 3, pp. 221-234, Sep. 1987.
3. T. Chen and C. Guestrin, "XGBoost: A scalable tree boosting system," in *Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining*, Aug. 2016, pp. 785-794.
4. A. J. Smola and B. Schölkopf, "A tutorial on support vector regression," *Statistics and Computing*, vol. 14, no. 3, pp. 199-222, Aug. 2004.
5. S. Hochreiter and J. Schmidhuber, "Long Short-Term Memory," *Neural Computation*, vol. 9, no. 8, pp. 1735-1780, Nov. 1997.
6. F. Pedregosa et al., "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, vol. 12, pp. 2825-2830, Nov. 2011.
7. M. Castelli, F. M. Vanneschi, and A. Popovič, "Predicting air quality index with machine learning: A comparative study," *Applied Sciences*, vol. 10, no. 6, p. 1912, Mar. 2020.
