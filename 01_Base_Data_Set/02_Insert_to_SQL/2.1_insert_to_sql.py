import pandas as pd
from sqlalchemy import create_engine
import os

# Add parent directory to sys.path
import sys
from pathlib import Path

# path to the current .py file
here = Path(__file__).resolve()
# parent folder of the script
parent = here.parent
# if you want the parent of the parent
grandparent = here.parent.parent.parent
# add to sys.path
sys.path.insert(0, str(grandparent))
import postgres

SQLConnector = postgres.Connector()

# Create a SQLAlchemy engine with your PostgreSQL connection details.
engine = create_engine("postgresql+psycopg2://hannes:HanneS11@sun.vsl.tuhh.de/hannes")

path = "/home/ml/Desktop/volvo_energy_prediction/01_Base_Data_Set/02_Insert_to_SQL/VC combined"

os.chdir(path)


def list_dirs(path):
    return [name for name in os.listdir(path)]


csv_files = list_dirs(path)
print(csv_files)
print(len(csv_files))

month_map = {
    "Jan.": "01.",
    "Feb.": "02.",
    "März": "03.",  # German March
    "Mar.": "03.",  # English March (if present)
    "Apr.": "04.",
    "Mai": "05.",
    "Jun.": "06.",
    "Juli": "07.",
    "Aug.": "08.",
    "Sept.": "09.",
    "Sep.": "09.",  # English variant
    "Okt.": "10.",
    "Oct.": "10.",  # English variant
    "Nov.": "11.",
    "Dez.": "12.",
    "Dec.": "12.",  # English variant
}

for file in csv_files:
    # Load the CSV file into a DataFrame.
    df = pd.read_csv(file, sep=";")

    # df["timestamp"] = pd.to_datetime(df["Date [dd:mm:yyyy]"] + " " + df["Time [hh:mm]"])
    # df["timestamp_formatted"] = df["timestamp"].dt.strftime("%Y_%m_%d_%H_%M_%S")
    # df["timestamp_formatted"] = pd.to_datetime(df["timestamp_formatted"], format='%Y_%m_%d_%H_%M_%S')

    for k, v in month_map.items():
        df["Date [dd:mm:yyyy]"] = df["Date [dd:mm:yyyy]"].str.replace(k, v, regex=False)

    try:
        df["timestamp"] = pd.to_datetime(
            df["Date [dd:mm:yyyy]"] + " " + df["Time [hh:mm]"], format="%d.%m.%Y %H:%M"
        )
    except:
        df["timestamp"] = pd.to_datetime(
            df["Date [dd:mm:yyyy]"] + " " + df["Time [hh:mm]"],
            format="%d. %m. %Y %H:%M",
        )

    df = df.drop(["Date [dd:mm:yyyy]", "Time [hh:mm]"], axis=1)

    # Rename the columns to match the target table, if necessary.
    df.rename(
        columns={
            "Model": "model",
            "Date [dd:mm:yyyy]": "timestamp",
            "Action": "action1",
            "Speed [km/h]": "speed_kmh",
            "SoC [%]": "soc_percent",
            "Charge Limit [%]": "charge_limit_percent",
            "Odometer [km]": "odometer_km",
            "Total Engine Time [h]": "total_engine_time_h",
            "Ambient Temp [°C]": "ambient_temp_c",
            "Driver": "driver",
            "Action2": "action2",
            "Latitude": "latitude",
            "Longitude": "longitude",
            "Address": "address",
            "Truck Total Weight [t]": "truck_total_weight_t",
            "Truck Front Axle Weight [t]": "truck_front_axle_weight_t",
            "Truck Rear Axle Weight [t]": "truck_rear_axle_weight_t",
            "Trailer Total Weight [t]": "trailer_total_weight_t",
            "Trailer Rear Axle Weight [t]": "trailer_rear_axle_weight_t",
            "timestamp": "timestamp_yyyy_mm_dd_hh_mm",
        },
        inplace=True,
    )

    # Append the DataFrame to the existing table.
    df.to_sql("volvo_connect", engine, if_exists="append", index=False)

    print("Data has been appended to volvo_connect!")

SQLConnector.set_new_id(table_name="volvo_connect")
