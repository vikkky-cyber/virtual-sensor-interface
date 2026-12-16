# Virtual Sensor Interface Spec

The supplied `practice-data.csv` file contains 24 hourly readings from three sensors (`voltage`, `current`, `temperature`), but it doesn't include units or validation rules. This document defines the expected format, units, and limits for the data.

## Workflow
`CSV Input (practice-data.csv / synthetic-edge-cases.csv)` -> `Validation Rules (this spec)` -> `validate.py` -> `Pass/Fail Report & Threshold Alerts`

## Column Schema
Every CSV file needs these 6 columns (UTF-8 encoded, no blank values):

| Column | Type | Format / Allowed Values | Notes |
| :--- | :--- | :--- | :--- |
| `sample_id` | string | `SAMPLE-XXXX` (4 digits, unique) | Unique ID for each row |
| `timestamp` | string | `YYYY-MM-DDTHH:MM:SSZ` | UTC time, 1-hour intervals |
| `sensor` | string | `voltage`, `current`, `temperature` | Only these 3 are accepted |
| `value` | number | Float or int within sensor range | Actual sensor reading |
| `threshold` | number | Float or int within sensor range | Alert limit (same unit as `value`) |
| `status` | string | `open`, `pending`, `closed` | Current state of the reading |

## Sensor Units & Valid Ranges
Since the raw CSV values have no units attached, I assigned standard SI units and reasonable operating limits based on the data:

| Sensor | Unit | Valid Range | Range in `practice-data.csv` |
| :--- | :--- | :--- | :--- |
| `voltage` | Volts (`V`) | `0` to `100 V` | `19` to `87 V` |
| `current` | Amperes (`A`) | `0` to `100 A` | `9` to `72 A` |
| `temperature` | Celsius (`°C`) | `-40` to `125 °C` | `6` to `92 °C` |

## Thresholds & Error Codes
* **Threshold breach:** If `value > threshold`, it is counted as a normal alert, not a data error.
* **Rejected rows:** Any row that breaks the rules gets flagged with one of these codes:
  * `ERR_ID_FORMAT` – Wrong ID pattern or duplicate ID
  * `ERR_TIMESTAMP` – Invalid UTC timestamp format
  * `ERR_SENSOR_ENUM` – Unknown sensor name
  * `ERR_VALUE_TYPE` – Missing value or non-numeric text
  * `ERR_OUT_OF_RANGE` – Value or threshold outside the allowed sensor limits
  * `ERR_STATUS_ENUM` – Status is not `open`, `pending`, or `closed`

## Assumptions & Limitations
* Units (`V`, `A`, `°C`) are assumed because the input CSV only has raw numbers.
* The script accepts floats even though `practice-data.csv` only uses integers, so decimal readings won't break it later.
* This only covers offline CSV validation—live sensor protocols (like MQTT or serial) aren't included here.