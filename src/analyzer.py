from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "processed" / "clean_cpcb_city_day.csv"

air_data = pd.read_csv(DATA_PATH)
air_data["Date"] = pd.to_datetime(air_data["Date"])
air_data['Month'] = air_data['Date'].dt.month
def get_season(month):

    if month in [12,1,2]:
        return "Winter"

    elif month in [3,4,5]:
        return "Summer"

    elif month in [6,7,8,9]:
        return "Monsoon"

    else:
        return "Post-Monsoon"
air_data['Season']=air_data['Month'].apply(get_season)
print(air_data[['Date','Month','Season']].head(10))


def add_season_column(air_data):
    air_data["Month"] = air_data["Date"].dt.month
    air_data["Season"] = air_data["Month"].apply(get_season)

    return air_data
def seasonal_imputation(air_data):
    pollutant_names = ["PM2.5", "PM10"]
    air_data = air_data.copy()

    c_m_s_groups = air_data.groupby(["City", "Month", "Season"])

    for group_details, monthly_records in c_m_s_groups:

        values = monthly_records[pollutant_names].to_numpy(dtype=float).copy()

        pollutant_medians = np.nanmedian(values, axis=0)

        nan_row_positions, nan_col_positions = np.where(np.isnan(values))

        for missing_number in range(len(nan_row_positions)):

            row_position = nan_row_positions[missing_number]
            col_position = nan_col_positions[missing_number]

            if not np.isnan(pollutant_medians[col_position]):
                values[row_position, col_position] = pollutant_medians[col_position]

        air_data.loc[monthly_records.index, pollutant_names] = values

    return air_data
def verify_imputation(raw_data, cleaned_data):

    for pollutant_name in ["PM2.5", "PM10"]:

        missing_indices = raw_data[
            raw_data[pollutant_name].isna()
        ].index

        imputed_values = cleaned_data.loc[
            missing_indices, pollutant_name
        ].to_numpy(dtype=float)

        original_medians = []

        for index in missing_indices:

            city = raw_data.loc[index, "City"]
            month = raw_data.loc[index, "Month"]
            season = raw_data.loc[index, "Season"]

            group = raw_data[
                (raw_data["City"] == city) &
                (raw_data["Month"] == month) &
                (raw_data["Season"] == season)
            ]

            original_medians.append(
                np.nanmedian(group[pollutant_name])
            )

        assert np.allclose(
            imputed_values,
            original_medians,
            equal_nan=True
        )

    print("Imputation verified successfully!")
cleaned_data = seasonal_imputation(air_data)
verify_imputation(air_data, cleaned_data)
print("\nMissing values before imputation:")
print(air_data[["PM2.5", "PM10"]].isna().sum())

print("\nMissing values after imputation:")
print(cleaned_data[["PM2.5", "PM10"]].isna().sum())

q5_data = air_data.copy()


aqi_values = q5_data["AQI"].to_numpy(dtype=float)

severe_smog_mask = aqi_values > 300

good_air_mask = (
    (aqi_values < 50) &
    (q5_data["Season"].to_numpy() == "Monsoon")
)

flagged_days_mask = severe_smog_mask | good_air_mask

q5_data["Severe_Smog"] = severe_smog_mask
q5_data["Monsoon_Good_Air"] = good_air_mask
q5_data["Flagged_Days"] = flagged_days_mask

valid_aqi = aqi_values[~np.isnan(aqi_values)]

mean_aqi = np.mean(valid_aqi)
std_aqi = np.std(valid_aqi)

print("Mean AQI:", mean_aqi)
print("Standard Deviation:", std_aqi)


coastal_cities = ["Kochi", "Thiruvananthapuram"]
inland_cities = ["Delhi", "Lucknow"]

coastal_records = q5_data[
    q5_data["City"].isin(coastal_cities)
]

inland_records = q5_data[
    q5_data["City"].isin(inland_cities)
]

# 
coastal_smog = set(
    coastal_records.loc[
        coastal_records["Severe_Smog"], "Date"
    ].dt.date
)

inland_smog = set(
    inland_records.loc[
        inland_records["Severe_Smog"], "Date"
    ].dt.date
)

common_smog_dates = coastal_smog & inland_smog

print("\nCommon Severe Smog Dates:")
print(common_smog_dates)


coastal_clean = set(
    coastal_records.loc[
        coastal_records["Monsoon_Good_Air"], "Date"
    ].dt.date
)

inland_clean = set(
    inland_records.loc[
        inland_records["Monsoon_Good_Air"], "Date"
    ].dt.date
)

common_clean_dates = coastal_clean & inland_clean

print("\nCommon Monsoon Clean-Air Dates:")
print(common_clean_dates)


def aqi_ols_analysis(air_data):

    required_columns = ["AQI", "PM2.5", "PM10", "NO2"]

    data = air_data[required_columns].dropna()

    X = data[["PM2.5", "PM10", "NO2"]].to_numpy()
    y = data["AQI"].to_numpy()

    X = np.column_stack((np.ones(len(X)), X))

    coefficients, residuals, rank, singular_values = np.linalg.lstsq(
        X, y, rcond=None
    )

    y_pred = X @ coefficients

    ss_total = np.sum((y - np.mean(y)) ** 2)
    ss_residual = np.sum((y - y_pred) ** 2)

    r_squared = 1 - (ss_residual / ss_total)

    return {
        "Intercept": coefficients[0],
        "PM2.5 Coefficient": coefficients[1],
        "PM10 Coefficient": coefficients[2],
        "NO2 Coefficient": coefficients[3],
        "R-squared": r_squared
    }
result = aqi_ols_analysis(air_data)
print("\nQ6 - OLS Regression Results:")
print(result)


def missing_value_analysis(air_data):
    pollutants = ["PM2.5", "PM10", "NO2", "NH3", "SO2", "CO"]

    missing_percentages = air_data.groupby("City")[pollutants].apply(
        lambda group: group.isnull().mean() * 100
    )

    interpolated = air_data.groupby("City")[pollutants].transform(
        lambda group: group.interpolate(method="linear")
    )

    forward_filled = air_data.groupby("City")[pollutants].transform(
        lambda group: group.ffill()
    )

    interpolation_missing = interpolated.isnull().sum()
    forward_fill_missing = forward_filled.isnull().sum()

    interpolation_average = interpolated.groupby(
        air_data["City"]
    ).mean()

    forward_fill_average = forward_filled.groupby(
        air_data["City"]
    ).mean()

    return {
        "Missing Percentages by City": missing_percentages,
        "Interpolation Remaining Missing": interpolation_missing,
        "Forward Fill Remaining Missing": forward_fill_missing,
        "Interpolation City-wise Average": interpolation_average,
        "Forward Fill City-wise Average": forward_fill_average
    }

air_data = air_data.sort_values(["City", "Date"])
q7_result = missing_value_analysis(air_data)
print("\nCity-wise Averages After Interpolation:")
print(q7_result["Interpolation City-wise Average"])

print("\nCity-wise Averages After Forward Fill:")
print(q7_result["Forward Fill City-wise Average"])

print("\nQ7 - Missing Value Percentages:")
print(q7_result["Missing Percentages by City"])

print("\nRemaining Missing Values After Interpolation:")
print(q7_result["Interpolation Remaining Missing"])

print("\nRemaining Missing Values After Forward Fill:")
print(q7_result["Forward Fill Remaining Missing"])



air_data["Season_Month"] = (air_data["Month"] % 12) + 1

air_data["Q8_Season"] = pd.cut(
    air_data["Season_Month"],
    bins=[0, 3, 6, 10, 12],
    labels=["Winter", "Summer", "Monsoon", "Post-Monsoon"]
)

seasonal_average = air_data.groupby(
    ["City", "Q8_Season"],
    observed=False
).agg({
    "PM2.5": "mean",
    "AQI": "mean"
})

print("\nCity-wise Seasonal Average:")
print(seasonal_average)

seasonal_pivot = air_data.pivot_table(
    index="City",
    columns="Q8_Season",
    values=["PM2.5", "AQI"],
    aggfunc="mean",
    margins=True,
    observed=False
)

print("\nCity-by-Season Pivot Table:")
print(seasonal_pivot)

def pollutant_ranking(df):

    pollutants = ['PM2.5', 'PM10', 'NO2', 'SO2']

    long_df = pd.melt(
        df,
        id_vars=['City', 'Date'],
        value_vars=pollutants,
        var_name='Pollutant',
        value_name='Concentration'
    )
    long_df = long_df.dropna(subset=['Concentration'])

    pollutant_summary = long_df.groupby(
        ['City', 'Pollutant']
    )['Concentration'].mean()

    print("\nCity-wise Pollutant Summary:")
    print(pollutant_summary)
    kochi_data = long_df[long_df['City'] == 'Kochi']

    kochi_top5 = kochi_data.nlargest(
        5, 'Concentration'
    )

    print("\nTop 5 Polluted Observations in Kochi:")
    print(kochi_top5)

    
    delhi_data = long_df[long_df['City'] == 'Delhi']

    delhi_top5 = delhi_data.nlargest(
        5, 'Concentration'
    )

    print("\nTop 5 Polluted Observations in Delhi:")
    print(delhi_top5)

    return long_df, pollutant_summary, kochi_top5, delhi_top5
long_air_data, pollutant_summary, kochi_top5, delhi_top5 = pollutant_ranking(air_data)
air_data["Q8_Season"] = pd.cut(
    air_data["Month"],
    bins=[0, 2, 5, 9, 12],
    labels=["Winter", "Summer", "Monsoon", "Post-Monsoon"]
)

seasonal_average = air_data.groupby(
    ["City", "Q8_Season"],
    observed=False
).agg({
    "PM2.5": "mean",
    "AQI": "mean"
})

print("City-wise Seasonal Average:")
print(seasonal_average)
seasonal_pivot = air_data.pivot_table(
    index="City",
    columns="Q8_Season",
    values=["PM2.5", "AQI"],
    aggfunc="mean",
    margins=True,
    observed=False
)
print("\nCity-by-Season Pivot Table:")
print(seasonal_pivot)

pollutant_names = ["PM2.5", "PM10", "NO2", "SO2"]
long_data = pd.melt(
    air_data,
    id_vars=["City", "Date"],
    value_vars=pollutant_names,
    var_name="Pollutant",
    value_name="Concentration"
)
print("Long Format Data:")
print(long_data.head(10))
long_data = long_data.dropna(subset=["Concentration"])
city_data = long_data[
    long_data["City"].isin(["Kochi", "Delhi"])
]
city_pollutant_groups = city_data.groupby(
    ["City", "Pollutant"]
)["Concentration"]
top_five_readings = city_pollutant_groups.nlargest(5)
print("\nTop 5 Pollutant Readings for Kochi and Delhi:")
print(top_five_readings)
