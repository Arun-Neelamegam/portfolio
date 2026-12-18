
# ============================================================
# PROJECT: Nordic Industrial Systems
# MODULE : 01 - Generate Dimension Tables
# PURPOSE: Create synthetic manufacturing master data
# ============================================================

import pandas as pd
import numpy as np
from pathlib import Path

# ------------------------------------------------------------
# 1. REPRODUCIBILITY
# ------------------------------------------------------------

RANDOM_SEED = 42

np.random.seed(RANDOM_SEED)

# ------------------------------------------------------------
# 2. PROJECT DIRECTORIES
# ------------------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATASET_DIR = PROJECT_DIR / "datasets"
DIMENSION_DIR = DATASET_DIR / "dimensions"
FACT_DIR = DATASET_DIR / "facts"

# Create directories if they don't exist
DIMENSION_DIR.mkdir(parents=True, exist_ok=True)
FACT_DIR.mkdir(parents=True, exist_ok=True)

print("Project directory:", PROJECT_DIR)
print("Dimension directory:", DIMENSION_DIR)
print("Fact directory:", FACT_DIR)

# ------------------------------------------------------------
# 3. DATASET CONFIGURATION
# ------------------------------------------------------------

START_DATE = "2025-01-01"
END_DATE = "2026-12-31"

COMPANY_NAME = "Nordic Industrial Systems"

print("\nProject:", COMPANY_NAME)
print("Period:", START_DATE, "to", END_DATE)
print("Libraries imported successfully!")
# print(DATASET_DIR)
print(PROJECT_DIR)


#---------------------------------

# ============================================================
# 4. DIMENSION TABLE: DIMPLANT
# ============================================================

plant_data = {

    "PlantKey": [
        "PL001",
        "PL002",
        "PL003",
        "PL004",
        "PL005"
    ],

    "PlantName": [
        "Chennai Manufacturing",
        "Hamburg Manufacturing",
        "Nordborg Manufacturing",
        "Milwaukee Manufacturing",
        "Shanghai Manufacturing"
    ],

    "City": [
        "Chennai",
        "Hamburg",
        "Nordborg",
        "Milwaukee",
        "Shanghai"
    ],

    "Country": [
        "India",
        "Germany",
        "Denmark",
        "USA",
        "China"
    ],

    "Region": [
        "Asia",
        "Europe",
        "Europe",
        "North America",
        "Asia"
    ],

    "PlantType": [
        "Assembly",
        "Manufacturing",
        "Manufacturing",
        "Assembly",
        "Manufacturing"
    ],

    "ProductionCapacity": [
        12000,
        15000,
        10000,
        18000,
        20000
    ],

    "PlantManager": [
        "Rajesh Kumar",
        "Thomas Weber",
        "Lars Nielsen",
        "Michael Anderson",
        "Chen Wei"
    ],

    "IsActive": [
        True,
        True,
        True,
        True,
        True
    ]
}

# Create Pandas DataFrame
df_plant = pd.DataFrame(plant_data)

# Export to CSV
output_file = DIMENSION_DIR / "DimPlant.csv"

df_plant.to_csv(output_file, index=False)

# Display the generated dataset
print("\n========== DIMPLANT ==========")
print(df_plant)

print("\nDataset shape:", df_plant.shape)
print("File saved:", output_file)


#----------------------

# Basic validation

print("\n========== VALIDATION ==========")

print("Total records:", len(df_plant))

print("Duplicate PlantKeys:",
      df_plant["PlantKey"].duplicated().sum())

print("Missing values:\n",
      df_plant.isnull().sum())

print("Unique countries:",
      df_plant["Country"].nunique())

#//////////////////////////////////////////////

# ============================================================
# 5. DIMENSION TABLE: DIMPRODUCT
# ============================================================

# Product catalogue
product_catalog = {

    "Hydraulics": [
        "Hydraulic Pump",
        "Hydraulic Motor",
        "Directional Control Valve",
        "Pressure Relief Valve",
        "Hydraulic Cylinder",
        "Gear Pump",
        "Piston Pump",
        "Flow Control Valve",
        "Hydraulic Filter",
        "Hydraulic Manifold",
        "Steel Housing",
        "Hydraulic Seal",
        "Pump Shaft"
    ],

    "Drives": [
        "Variable Frequency Drive",
        "Industrial Electric Motor",
        "Servo Motor",
        "Motor Controller",
        "Drive Inverter",
        "Power Module",
        "Cooling Fan",
        "Control Board",
        "Copper Winding",
        "Motor Shaft",
        "Bearing Assembly",
        "Aluminium Housing",
        "Power Cable"
    ],

    "Cooling": [
        "Industrial Heat Exchanger",
        "Refrigeration Unit",
        "Industrial Condenser",
        "Evaporator Assembly",
        "Cooling Compressor",
        "Expansion Valve",
        "Cooling Pump",
        "Temperature Sensor",
        "Refrigerant Pipe",
        "Copper Coil",
        "Aluminium Fin",
        "Compressor Housing"
    ],

    "Controls": [
        "Industrial PLC Controller",
        "Pressure Sensor",
        "Temperature Controller",
        "Digital Display Unit",
        "Industrial Flow Sensor",
        "Electronic Control Module",
        "Signal Converter",
        "Proximity Sensor",
        "Circuit Board",
        "Power Supply Unit",
        "Control Panel",
        "Sensor Connector"
    ]
}

# ------------------------------------------------------------
# PRODUCT TYPE CLASSIFICATION
# ------------------------------------------------------------

finished_goods = [
    "Hydraulic Pump",
    "Hydraulic Motor",
    "Directional Control Valve",
    "Hydraulic Cylinder",
    "Gear Pump",
    "Piston Pump",
    "Variable Frequency Drive",
    "Industrial Electric Motor",
    "Servo Motor",
    "Drive Inverter",
    "Industrial Heat Exchanger",
    "Refrigeration Unit",
    "Industrial Condenser",
    "Cooling Pump",
    "Industrial PLC Controller",
    "Temperature Controller",
    "Digital Display Unit",
    "Industrial Flow Sensor",
    "Control Panel"
]

raw_materials = [
    "Steel Housing",
    "Hydraulic Seal",
    "Copper Winding",
    "Aluminium Housing",
    "Power Cable",
    "Refrigerant Pipe",
    "Copper Coil",
    "Aluminium Fin"
]
product_families = {
        "Hydraulics": "Hydraulic Systems",
        "Drives": "Electric Drive Systems",
        "Cooling": "Thermal Management",
        "Controls": "Industrial Control Systems"
        }
# ------------------------------------------------------------
# PRODUCT GENERATION
# ------------------------------------------------------------

product_records = []

product_counter = 1

for category, products in product_catalog.items():

    for product_name in products:

        if product_name in finished_goods:
            product_type = "Finished Good"

        elif product_name in raw_materials:
            product_type = "Raw Material"

        else:
            product_type = "Component"

        # Assign unit of measure
        if product_type == "Raw Material":
            uom = "Kg"
        else:
            uom = "Units"

        # Generate realistic standard costs by category
        cost_ranges = {
            "Hydraulics": (80, 1200),
            "Drives": (150, 2500),
            "Cooling": (100, 1800),
            "Controls": (30, 900)
        }

        min_cost, max_cost = cost_ranges[category]

        unit_cost = round(
            np.random.uniform(min_cost, max_cost), 2
        )

        # Only finished goods have a selling price
        if product_type == "Finished Good":
            selling_price = round(
                unit_cost * np.random.uniform(1.25, 1.70), 2
            )
        else:
            selling_price = np.nan

        # Generate reorder levels
        reorder_level = int(
            np.random.randint(50, 501)
        )

        # Product status
        product_status = (
            "Discontinued"
            if np.random.random() < 0.05
            else "Active"
        )

        product_family = product_families[category]

        product_records.append({

            "ProductKey": f"PRD{product_counter:03d}",
            "ProductName": product_name,
            "ProductCategory": category,
            "ProductType": product_type,
            "UnitOfMeasure": uom,
            "UnitCost": unit_cost,
            "SellingPrice": selling_price,
            "ReorderLevel": reorder_level,
            "ProductStatus": product_status,
            "ProductFamily": product_family

        })

        product_counter += 1

# Convert records into DataFrame
df_product = pd.DataFrame(product_records)

# ------------------------------------------------------------
# EXPORT
# ------------------------------------------------------------

product_file = DIMENSION_DIR / "DimProduct.csv"

df_product.to_csv(product_file, index=False)

print("\n========== DIMPRODUCT ==========")
print(df_product.head(10))

print("\nDataset shape:", df_product.shape)
print("File saved:", product_file)

# ------------------------------------------------------------
# VALIDATION
# ------------------------------------------------------------

print("\n========== PRODUCT VALIDATION ==========")

print("Total products:", len(df_product))

print(
    "Duplicate ProductKeys:",
    df_product["ProductKey"].duplicated().sum()
)

print(
    "Missing values:\n",
    df_product.isnull().sum()
)

print(
    "\nProducts by category:\n",
    df_product["ProductCategory"].value_counts()
)

print(
    "\nProducts by type:\n",
    df_product["ProductType"].value_counts()
)

print(
    "\nProduct status:\n",
    df_product["ProductStatus"].value_counts()
)


print(
    df_product.groupby(
        ["ProductCategory", "ProductFamily"]
    ).size()
)




# ============================================================
# 6. DIMENSION TABLE: DIMCUSTOMER
# ============================================================

# ------------------------------------------------------------
# CUSTOMER MASTER DATA CONFIGURATION
# ------------------------------------------------------------

customer_locations = {

    "India": {
        "Region": "Asia",
        "Cities": ["Chennai", "Mumbai", "Pune", "Bengaluru", "Delhi"]
    },

    "Germany": {
        "Region": "Europe",
        "Cities": ["Hamburg", "Berlin", "Munich", "Frankfurt"]
    },

    "Denmark": {
        "Region": "Europe",
        "Cities": ["Nordborg", "Copenhagen", "Aarhus"]
    },

    "USA": {
        "Region": "North America",
        "Cities": ["Chicago", "Milwaukee", "Detroit", "Houston"]
    },

    "China": {
        "Region": "Asia",
        "Cities": ["Shanghai", "Beijing", "Shenzhen", "Guangzhou"]
    },

    "France": {
        "Region": "Europe",
        "Cities": ["Paris", "Lyon", "Marseille"]
    },

    "United Kingdom": {
        "Region": "Europe",
        "Cities": ["London", "Manchester", "Birmingham"]
    },

    "Australia": {
        "Region": "Oceania",
        "Cities": ["Sydney", "Melbourne", "Brisbane"]
    }
}

industries = [
    "Automotive",
    "Food and Beverage",
    "Pharmaceutical",
    "Industrial Automation",
    "Energy and Utilities",
    "Chemical Processing",
    "HVAC and Refrigeration"
]

customer_segments = [
    "Strategic",
    "Enterprise",
    "Mid-Market",
    "Small Business"
]

# Different credit limits based on customer segment
credit_limits = {
    "Strategic": (500000, 1500000),
    "Enterprise": (200000, 500000),
    "Mid-Market": (50000, 200000),
    "Small Business": (10000, 50000)
}

# ------------------------------------------------------------
# CUSTOMER GENERATION
# ------------------------------------------------------------

customer_records = []

customer_counter = 1

company_prefixes = [
    "Global",
    "Advanced",
    "Prime",
    "United",
    "National",
    "Dynamic",
    "Precision",
    "Industrial",
    "Apex",
    "Integrated"
]

company_suffixes = [
    "Industries",
    "Technologies",
    "Engineering",
    "Solutions",
    "Manufacturing",
    "Systems",
    "Corporation",
    "Enterprises",
    "Group",
    "Works"
]

for i in range(100):

    # Generate customer name
    prefix = np.random.choice(company_prefixes)
    suffix = np.random.choice(company_suffixes)

    customer_name = f"{prefix} {suffix} {i + 1:03d}"

    # Select country
    country = np.random.choice(
        list(customer_locations.keys())
    )

    # Retrieve geographical information
    region = customer_locations[country]["Region"]

    city = np.random.choice(
        customer_locations[country]["Cities"]
    )

    # Select industry and segment
    industry = np.random.choice(industries)

    segment = np.random.choice(
        customer_segments,
        p=[0.10, 0.20, 0.35, 0.35]
    )

    # Generate credit limit based on segment
    min_credit, max_credit = credit_limits[segment]

    credit_limit = int(
        np.random.randint(min_credit, max_credit + 1)
    )

    # Generate customer registration date
    registration_date = pd.Timestamp(
        START_DATE
    ) - pd.Timedelta(
        days=int(np.random.randint(365, 2191))
    )

    # Generate customer status
    customer_status = (
        "Inactive"
        if np.random.random() < 0.08
        else "Active"
    )

    customer_records.append({

        "CustomerKey": f"CUS{customer_counter:03d}",
        "CustomerName": customer_name,
        "Industry": industry,
        "CustomerSegment": segment,
        "City": city,
        "Country": country,
        "Region": region,
        "CustomerStatus": customer_status,
        "CreditLimit": credit_limit,
        "RegistrationDate": registration_date

    })

    customer_counter += 1

# ------------------------------------------------------------
# CREATE DATAFRAME
# ------------------------------------------------------------

df_customer = pd.DataFrame(customer_records)

# ------------------------------------------------------------
# EXPORT TO CSV
# ------------------------------------------------------------

customer_file = DIMENSION_DIR / "DimCustomer.csv"

df_customer.to_csv(customer_file, index=False)

print("\n========== DIMCUSTOMER ==========")

print(df_customer.head(10))

print("\nDataset shape:", df_customer.shape)

print("File saved:", customer_file)

# ------------------------------------------------------------
# VALIDATION
# ------------------------------------------------------------

print("\n========== CUSTOMER VALIDATION ==========")

print("Total customers:", len(df_customer))

print(
    "Duplicate CustomerKeys:",
    df_customer["CustomerKey"].duplicated().sum()
)

print(
    "Duplicate CustomerNames:",
    df_customer["CustomerName"].duplicated().sum()
)

print(
    "Missing values:\n",
    df_customer.isnull().sum()
)

print(
    "\nCustomers by country:\n",
    df_customer["Country"].value_counts()
)

print(
    "\nCustomers by industry:\n",
    df_customer["Industry"].value_counts()
)

print(
    "\nCustomers by segment:\n",
    df_customer["CustomerSegment"].value_counts()
)

print(
    "\nCustomers by status:\n",
    df_customer["CustomerStatus"].value_counts()
)



#/////////////////////////////////


# --------------------------------------------------
# 4. GENERATE DIMSUPPLIER
# --------------------------------------------------

supplier_locations = {
    "India": {
        "Region": "Asia",
        "Cities": ["Chennai", "Mumbai", "Pune", "Bengaluru", "Delhi"]
    },
    "Germany": {
        "Region": "Europe",
        "Cities": ["Hamburg", "Berlin", "Munich", "Frankfurt"]
    },
    "Denmark": {
        "Region": "Europe",
        "Cities": ["Nordborg", "Copenhagen", "Aarhus"]
    },
    "USA": {
        "Region": "North America",
        "Cities": ["Chicago", "Milwaukee", "Detroit", "Houston"]
    },
    "China": {
        "Region": "Asia",
        "Cities": ["Shanghai", "Beijing", "Shenzhen", "Guangzhou"]
    },
    "France": {
        "Region": "Europe",
        "Cities": ["Paris", "Lyon", "Marseille"]
    },
    "Japan": {
        "Region": "Asia",
        "Cities": ["Tokyo", "Osaka", "Nagoya"]
    },
    "South Korea": {
        "Region": "Asia",
        "Cities": ["Seoul", "Busan", "Incheon"]
    }
}

supplier_categories = [
    "Raw Materials",
    "Components",
    "Industrial Equipment",
    "Packaging Materials"
]

supplier_types = [
    "Local",
    "Regional",
    "International"
]

payment_terms = [
    "Net 30",
    "Net 45",
    "Net 60",
    "Net 90"
]

supplier_prefixes = [
    "Apex", "Global", "Prime", "Advanced",
    "Precision", "United", "Dynamic",
    "Northern", "Eastern", "Summit"
]

supplier_suffixes = [
    "Industries", "Technologies", "Engineering",
    "Materials", "Components", "Manufacturing",
    "Solutions", "Supplies"
]

supplier_records = []

for i in range(60):

    # Generate a supplier name
    prefix = np.random.choice(supplier_prefixes)
    suffix = np.random.choice(supplier_suffixes)

    supplier_name = f"{prefix} {suffix} {i + 1:03d}"

    # Select supplier location
    country = np.random.choice(list(supplier_locations.keys()))

    region = supplier_locations[country]["Region"]

    city = np.random.choice(supplier_locations[country]["Cities"])

    # Generate supplier business attributes
    supplier_category = np.random.choice(supplier_categories)

    supplier_type = np.random.choice(
        supplier_types,
        p=[0.35, 0.40, 0.25]
    )

    reliability_score = int(np.random.randint(65, 101))

    average_lead_time = int(np.random.randint(3, 46))

    payment_term = np.random.choice(payment_terms)

    supplier_status = (
        "Inactive" if np.random.random() < 0.05
        else "Active"
    )

    supplier_records.append({
        "SupplierKey": f"SUP{i + 1:03d}",
        "SupplierName": supplier_name,
        "SupplierCategory": supplier_category,
        "SupplierType": supplier_type,
        "City": city,
        "Country": country,
        "Region": region,
        "ReliabilityScore": reliability_score,
        "AverageLeadTimeDays": average_lead_time,
        "PaymentTerms": payment_term,
        "SupplierStatus": supplier_status
    })


# Convert records into a DataFrame
df_supplier = pd.DataFrame(supplier_records)

# Export to CSV
supplier_file = DIMENSION_DIR / "DimSupplier.csv"

df_supplier.to_csv(supplier_file, index=False)

print("\nDimSupplier generated successfully!")
print(f"File saved at: {supplier_file}")
print(f"Total suppliers: {len(df_supplier)}")


#///////////////////////


# ==========================================
# DIMENSION: DATE
# ==========================================

# Define project date range
START_DATE = "2025-01-01"
END_DATE = "2026-12-31"

# Generate continuous daily dates
dim_date = pd.DataFrame({
    "Date": pd.date_range(
        start=START_DATE,
        end=END_DATE,
        freq="D"
    )
})

# Date key: YYYYMMDD
dim_date["DateKey"] = (
    dim_date["Date"].dt.strftime("%Y%m%d").astype(int)
)

# Calendar attributes
dim_date["Year"] = dim_date["Date"].dt.year

dim_date["Quarter"] = (
    "Q" + dim_date["Date"].dt.quarter.astype(str)
)

dim_date["Month"] = dim_date["Date"].dt.month_name()

dim_date["MonthNumber"] = dim_date["Date"].dt.month

dim_date["ShortMonth"] = dim_date["Date"].dt.strftime("%b")

# Year and month attributes
dim_date["YearMonth"] = (
    dim_date["Year"].astype(str)
    + "-"
    + dim_date["ShortMonth"]
)

dim_date["YearMonthSort"] = (
    dim_date["Year"] * 100
    + dim_date["MonthNumber"]
)

# Day attributes
dim_date["Day"] = dim_date["Date"].dt.day

dim_date["DayOfWeek"] = dim_date["Date"].dt.day_name()

# Monday = 1, Sunday = 7
dim_date["DayOfWeekNumber"] = (
    dim_date["Date"].dt.dayofweek + 1
)

# ISO week attributes
dim_date["ISOYear"] = (
    dim_date["Date"].dt.isocalendar().year.astype(int)
)

dim_date["WeekNumber"] = (
    dim_date["Date"].dt.isocalendar().week.astype(int)
)

# Weekend and working-day indicators
dim_date["IsWeekend"] = (
    dim_date["DayOfWeekNumber"] >= 6
)

dim_date["IsWorkingDay"] = (
    dim_date["DayOfWeekNumber"] <= 5
)

# Arrange columns
dim_date = dim_date[
    [
        "DateKey",
        "Date",
        "Year",
        "Quarter",
        "Month",
        "MonthNumber",
        "ShortMonth",
        "YearMonth",
        "YearMonthSort",
        "Day",
        "DayOfWeek",
        "DayOfWeekNumber",
        "ISOYear",
        "WeekNumber",
        "IsWeekend",
        "IsWorkingDay"
    ]
]

# Save CSV
dim_date.to_csv(
    DIMENSION_DIR / "dim_date.csv",
    index=False
)

print("DimDate generated successfully!")
print(f"Total records: {len(dim_date)}")
print(dim_date.head())


# ///////////////////////


# ==========================================
# DIMENSION: PRODUCTION LINE
# ==========================================

# Define production line types
line_types = [
    "Assembly",
    "Machining",
    "Packaging"
]

# Define possible production capacities
capacity_options = np.arange(400, 801, 50)

# Use a dedicated random generator for reproducibility
rng = np.random.default_rng(42)

# Store generated production line records
production_line_data = []

# Generate 3 production lines for each plant
for _, plant in df_plant.iterrows():

    for line_number, line_type in enumerate(line_types, start=1):

        production_line_data.append({
            "LineKey": f"LN{len(production_line_data) + 1:03d}",
            "LineName": f"{line_type} Line {line_number}",
            "PlantKey": plant["PlantKey"],
            "Capacity": rng.choice(capacity_options)
        })

# Convert records into a DataFrame
dim_production_line = pd.DataFrame(production_line_data)

# Save CSV
output_file = DIMENSION_DIR / "DimProductionLine.csv"

dim_production_line.to_csv(
    output_file,
    index=False
)

print("DimProductionLine generated successfully!")
print(f"Total records: {len(dim_production_line)}")
print(dim_production_line.head(15))


#/////////////////////////////////////////////////////


# ==========================================
# DIMENSION: SHIFT
# ==========================================

# Define shift information
shift_data = [
    {
        "ShiftKey": "SH001",
        "ShiftName": "Morning",
        "StartTime": "06:00",
        "EndTime": "14:00"
    },
    {
        "ShiftKey": "SH002",
        "ShiftName": "Afternoon",
        "StartTime": "14:00",
        "EndTime": "22:00"
    },
    {
        "ShiftKey": "SH003",
        "ShiftName": "Night",
        "StartTime": "22:00",
        "EndTime": "06:00"
    }
]

# Convert list of dictionaries into DataFrame
dim_shift = pd.DataFrame(shift_data)

# Save CSV
dim_shift.to_csv(
    DIMENSION_DIR / "DimShift.csv",
    index=False
)

print("DimShift generated successfully!")
print(dim_shift)


#/////////////////////////////////////////////////////

# ==========================================
# DIMENSION: WAREHOUSE
# ==========================================

# Define warehouse types
warehouse_types = [
    "Raw Material",
    "Finished Goods"
]

# Store generated warehouse records
warehouse_data = []

# Generate 2 warehouses for each plant
for _, plant in df_plant.iterrows():

    for warehouse_type in warehouse_types:

        warehouse_data.append({

            "WarehouseKey": f"WH{len(warehouse_data) + 1:03d}",

            "WarehouseName": (
                f"{plant['PlantName']} {warehouse_type} Warehouse"
            ),

            "PlantKey": plant["PlantKey"],

            "WarehouseType": warehouse_type

        })

# Convert list of dictionaries into DataFrame
dim_warehouse = pd.DataFrame(warehouse_data)

# Save CSV
dim_warehouse.to_csv(
    DIMENSION_DIR / "DimWarehouse.csv",
    index=False
)

print("DimWarehouse generated successfully!")
print(f"Total records: {len(dim_warehouse)}")
print(dim_warehouse)


#/////////////////////////////////////////////////////


# ==========================================
# DIMENSION: DEFECT
# ==========================================

# Define defect categories and descriptions
defect_data = [
    {
        "DefectKey": "DF001",
        "DefectCategory": "Dimensional",
        "DefectDescription": "Product dimensions outside specified tolerance"
    },
    {
        "DefectKey": "DF002",
        "DefectCategory": "Surface",
        "DefectDescription": "Scratches, dents or surface damage"
    },
    {
        "DefectKey": "DF003",
        "DefectCategory": "Electrical",
        "DefectDescription": "Electrical connection or circuit failure"
    },
    {
        "DefectKey": "DF004",
        "DefectCategory": "Mechanical",
        "DefectDescription": "Mechanical component malfunction"
    },
    {
        "DefectKey": "DF005",
        "DefectCategory": "Assembly",
        "DefectDescription": "Incorrect or incomplete product assembly"
    },
    {
        "DefectKey": "DF006",
        "DefectCategory": "Packaging",
        "DefectDescription": "Packaging damage or incorrect labelling"
    },
    {
        "DefectKey": "DF007",
        "DefectCategory": "Material",
        "DefectDescription": "Raw material quality issue"
    },
    {
        "DefectKey": "DF008",
        "DefectCategory": "Functional",
        "DefectDescription": "Product fails functional testing"
    }
]

# Convert list of dictionaries into DataFrame
dim_defect = pd.DataFrame(defect_data)

# Save CSV
dim_defect.to_csv(
    DIMENSION_DIR / "DimDefect.csv",
    index=False
)


print("DimDefect generated successfully!")
print(f"Total records: {len(dim_defect)}")
print(dim_defect)
print(dim_defect.columns)



#/////////////////////////////////////////////////////

print(
    dim_defect[
        ["DefectKey", "DefectCategory", "DefectDescription"]
    ]
)