import email
import os

import pandas as pd
from bs4 import BeautifulSoup

# path = "D:\\Documents_(D)\\22_PhD_Thesis\\02_Volvo_Connect\\03_Data\\Datensicherung\\Set_2\\"
path = "/home/ml/Desktop/volvo_energy_prediction/Test"


def list_dirs(path):
    return [
        name for name in os.listdir(path) if os.path.isdir(os.path.join(path, name))
    ]


folders = list_dirs(path)
print(folders)

n = 1

for folder in folders:
    files_path = os.path.join(path, folder)
    os.chdir(files_path)

    print(f"Converting data in folder: {folder}")
    print(f"Count = {n}")

    columns = [
        "Model",
        "Date [dd:mm:yyyy]",
        "Time [hh:mm]",
        "Action",
        "Speed [km/h]",
        "SoC [%]",
        "Charge Limit [%]",
        "Odometer [km]",
        "Total Engine Time [h]",
        "Ambient Temp [°C]",
        "Driver",
        "Action2",
        "Latitude",
        "Longitude",
        "Address",
        "Truck Total Weight [t]",
        "Truck Front Axle Weight [t]",
        "Truck Rear Axle Weight [t]",
        "Trailer Total Weight [t]",
        "Trailer Rear Axle Weight [t]",
    ]
    df = pd.DataFrame(columns=columns)

    files = [entry.path for entry in os.scandir(os.getcwd()) if entry.is_file()]
    files.sort()

    counter = 0

    for file_name in files:
        print(file_name)
        data = []
        with open(file_name, "r", encoding="utf-8") as file:
            html_content = None
            msg = email.message_from_file(file)

            for part in msg.walk():
                if "html" in str(part.get_content_type()):
                    charset = (part.get_content_charset() or "utf-8").strip('"')
                    html_content = part.get_payload(decode=True).decode(charset)
                    break

            soup = BeautifulSoup(html_content, "html.parser")
            vehicle_name_html = soup.find(
                "p", attrs={"data-testid": "selected-vehicle-name"}
            )
            vehicle_name = vehicle_name_html.get_text(strip=True)
            data.append(vehicle_name)

            try:
                date_element_html = soup.select_one(
                    'span[data-test-trigger-time="true"] span:nth-of-type(2)'
                )
                date_element = date_element_html.get_text(strip=True)
            except:
                date_element = soup.select_one('span[data-test-trigger-time="true"]')
                date_text = date_element.get_text(" ", strip=True)
                date_element = date_text.split("\xa0")[1]
            data.append(date_element)

            try:
                time_element_html = soup.select_one(
                    'span[data-test-trigger-time="true"] span:first-of-type'
                )
                time_element = time_element_html.get_text(strip=True)
            except:
                time_element = soup.select_one('span[data-test-trigger-time="true"]')
                time_text = time_element.get_text(" ", strip=True)
                time_element = time_text.split("\xa0")[0]
            data.append(time_element)

            action_element_html = soup.select_one("div[data-test-event-name] > p")
            try:
                action_element = action_element_html.get_text(strip=True)
            except:
                action_element = None
            data.append(action_element)

            speed_span = soup.select_one(
                'li[data-testid="vehicle-speed"] span[data-list-item-value="true"]'
            )
            try:
                speed_element = speed_span.get_text(strip=True).strip(" km/h")
            except:
                speed_element = None
            data.append(speed_element)

            soc_span = soup.select_one(
                'li[data-testid="power-level"] span[data-list-item-value="true"]'
            )
            try:
                soc_element = soc_span.get_text(strip=True).strip(" %")
            except:
                soc_element = None
            data.append(soc_element)

            power_li = soup.find("li", {"data-testid": "power-level"})
            try:
                secondary_p = power_li.find("p", {"data-testid": "mui-secondary-text"})
                charge_limit = (
                    secondary_p.get_text(strip=True)
                    .strip("Ladeziel festgelegt auf ")
                    .strip(" %")
                )
            except:
                charge_limit = None
            data.append(charge_limit)

            total_engine_km_span = soup.select_one(
                'li[data-testid="lov-vehicle-distance"] span[data-testid="mui-primary-text"]'
            )
            try:
                total_engine_km_element = (
                    total_engine_km_span.get_text(strip=True)
                    .strip(" km")
                    .replace(".", "")
                )
            except:
                total_engine_km_element = None
            data.append(total_engine_km_element)

            motor_time_span = soup.select_one(
                'li[data-testid="electric-motor-time"] span[data-list-item-value="true"]'
            )
            try:
                motor_time = (
                    motor_time_span.get_text(strip=True).strip(" h").replace(".", "")
                )
            except:
                motor_time = None
            data.append(motor_time)

            wrapper = soup.find(
                "div", attrs={"data-testid": "ambient-air-temperature-text"}
            )
            try:
                temp_value = wrapper.get_text(strip=True).strip(" °C")
            except:
                temp_value = None
            data.append(temp_value)

            driver_data = soup.select_one('[data-testid="driver-name"]')
            try:
                driver_element = driver_data.get_text(strip=True)
            except:
                driver_element = None
            data.append(driver_element)

            driver_activity = soup.select_one('[data-testid="driver-activity-text"]')
            try:
                driver_activity_element = driver_activity.get_text(strip=True)
            except:
                driver_activity_element = None
            data.append(driver_activity_element)

            coordinate_element = soup.select_one(
                'a[data-testid="clickable-text-copy-latlng"]'
            )
            try:
                coordinates = coordinate_element.get_text(strip=True)
                lat, lng = coordinates.split(", ")
            except:
                lat = lng = None
            data.append(lat)
            data.append(lng)

            address_div = soup.find("div", attrs={"data-testid": "address-details"})
            try:
                address = address_div.get_text(strip=True).replace(coordinates, "")
            except:
                address = None
            data.append(address)

            truck_weight_element = soup.select_one(
                '[data-testid="truck-total-weight"] [data-list-item-value="true"]'
            )
            try:
                total_weight_value = (
                    truck_weight_element.get_text(strip=True)
                    .strip(" t")
                    .replace(",", ".")
                )
            except:
                try:
                    container = soup.find("div", {"data-testid": "vehicle-load-weight"})
                    value_span = container.find(
                        "span", {"data-list-item-value": "true"}
                    )
                    total_weight_value = (
                        value_span.get_text(strip=True).strip(" t").replace(",", ".")
                    )
                except:
                    total_weight_value = None
            data.append(total_weight_value)

            front_axle_weight_element = soup.select_one(
                '[data-testid="truck-front-axle-weight"] [data-list-item-value="true"]'
            )
            try:
                front_axle_weight = (
                    front_axle_weight_element.get_text(strip=True)
                    .strip(" t")
                    .replace(",", ".")
                )
            except:
                front_axle_weight = None
            data.append(front_axle_weight)

            rear_axle_weight_element = soup.select_one(
                '[data-testid="truck-rear-axle-weight"] [data-list-item-value="true"]'
            )
            try:
                rear_axle_weight = (
                    rear_axle_weight_element.get_text(strip=True)
                    .strip(" t")
                    .replace(",", ".")
                )
            except:
                rear_axle_weight = None
            data.append(rear_axle_weight)

            trailer_total_weight_element = soup.select_one(
                '[data-testid="trailer-total-weight"] [data-list-item-value="true"]'
            )
            try:
                trailer_total_weight = (
                    trailer_total_weight_element.get_text(strip=True)
                    .strip(" t")
                    .replace(",", ".")
                )
            except:
                try:
                    container = soup.find(
                        "div", {"data-testid": "trailer-load-weight-1"}
                    )
                    value_span = container.find(
                        "span", {"data-list-item-value": "true"}
                    )
                    trailer_total_weight = (
                        value_span.get_text(strip=True).strip(" t").replace(",", ".")
                    )
                except:
                    trailer_total_weight = None
            data.append(trailer_total_weight)

            trailer_rear_axle_element = soup.select_one(
                '[data-testid="trailer-rear-axle-weight"] [data-list-item-value="true"]'
            )
            try:
                trailer_rear_axle = (
                    trailer_rear_axle_element.get_text(strip=True)
                    .strip(" t")
                    .replace(",", ".")
                )
            except:
                trailer_rear_axle = None
            data.append(trailer_rear_axle)

            vehicle_name = None
            date_element = None
            time_element = None
            action_element = None
            speed_element = None
            soc_element = None
            total_engine_km_element = None
            motor_time = None
            driver_element = None
            driver_activity_element = None
            coordinate = None
            address = None
            temp_value = None
            total_weight_value = None
            front_axle_weight = None
            rear_axle_weight = None
            trailer_total_weight = None
            trailer_rear_axle = None

            df.loc[len(df)] = data

            # counter +=1

            # if counter == 100:
            #    break
    os.chdir(path)

    csv_name = folder + ".csv"
    df.to_csv(csv_name, sep=";", encoding="utf-8", index=False, na_rep="N/A")
    n += 1

    print("Saved Data to CSV.")
