# Battery-Electric-Truck-Energy-Demand-Forecasting
PhD thesis to research an alternative data representation approach to battery-electric truck energy demand forecasting using driving state identification prior to vehicle departure in a strictly pre-horizon data approach.

## Project Description

**Context:**<br>
The electrification of heavy-duty road freight transport requires reliable energy demand forecasts to support vehicle scheduling, charging strategies and operational planning of battery-electric trucks (BETs).

**Objective:**<br> 
Develop an accurate and operationally applicable energy demand forecasting framework by combining physics-informed machine learning with data-driven route segmentation.

**Physics-informed feature engineering:**<br> 
Derivation of physically meaningful predictors based on vehicle dynamics, integrating vehicle telemetry, geo-spatial road characteristics and weather data.

**Route segmentation:**<br>
Application of unsupervised learning and sequence smoothing techniques to identify energetically homogeneous route segments, enabling more granular energy demand predictions.

**Methodological approach:**<br> 
Development and systematic evaluation of machine learning and deep learning models using nested temporal cross-validation, hyperparameter optimization and feature selection (XGBoost, LGBM, Optuna, GRU, CNN, LSTM).

**Explainable AI:**<br>
Investigation of the magnitude and direction of influential energy consumption factors using SHAP and permutation importance.

**Operational applicability:**<br> 
Development of a pre-horizon forecasting pipeline that exclusively relies on information available prior to vehicle departure.

**Key outcome:**<br>
Demonstration of the potential of physics-informed route segmentation to improve energy demand forecasting, achieving a relative reduction in mean absolute percentage error (MAPE) of approximately **20%**.

**Scientific dissemination:**<br> 
Research conducted as part of a doctoral thesis at Hamburg University of Technology (TUHH) in collaboration with an industrial logistics partner. Pre-print of the study presented at 2026 IEEE ENERGYCON https://doi.org/10.15480/882.20305.
