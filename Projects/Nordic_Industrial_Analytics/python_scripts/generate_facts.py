import pandas as pd
import numpy as np

import generate_dimensions as dims
np.random.seed(42)

# Dimension DataFrames required for FactProduction

df_product = dims.df_product.copy()
dim_date = dims.dim_date.copy()
dim_production_line = dims.dim_production_line.copy()
dim_shift = dims.dim_shift.copy()

print("FactProduction input validation")

print("Products:", df_product.shape)
print("Dates:", dim_date.shape)
print("Production Lines:", dim_production_line.shape)
print("Shifts:", dim_shift.shape)

print("\nProduct columns:")
print(df_product.columns.tolist())


# Creating production assignments
# Plant product family specialisation

plant_product_families = {
    "PL001": ["Hydraulic Systems", "Industrial Control Systems"],
    "PL002": ["Electric Drive Systems", "Industrial Control Systems"],
    "PL003": ["Thermal Management", "Electric Drive Systems"],
    "PL004": ["Hydraulic Systems", "Thermal Management"],
    "PL005": ["Electric Drive Systems", "Thermal Management"]
}

# Product types allowed on each production line

line_product_rules = {
    "Assembly": ["Finished Good", "Component"],
    "Machining": ["Component"],
    "Packaging": ["Finished Good"]
}

# Generate product assignments

assignment_data = []

for _, line in dim_production_line.iterrows():

    plant_key = line["PlantKey"]
    line_key = line["LineKey"]
    line_type = line["LineName"].split()[0]

    eligible_types = line_product_rules[line_type]
    eligible_families = plant_product_families[plant_key]

    eligible_products = df_product[
        (df_product["ProductType"].isin(eligible_types)) &
        (df_product["ProductFamily"].isin(eligible_families))
    ]

    for _, product in eligible_products.iterrows():

        assignment_data.append({
            "PlantKey": plant_key,
            "LineKey": line_key,
            "ProductKey": product["ProductKey"],
            "ProductName": product["ProductName"],
            "LineType": line_type
        })

df_production_assignment = pd.DataFrame(assignment_data)


# Production frequency distribution

PRODUCTION_FREQUENCY = {
    "High": 0.60,
    "Medium": 0.30,
    "Low": 0.10
}

# Probability of product selection per shift

PRODUCTION_PROBABILITY = {
    "High": 0.85,
    "Medium": 0.55,
    "Low": 0.25
}

# Assign production frequency to products

df_product["ProductionFrequency"] = np.random.choice(
    list(PRODUCTION_FREQUENCY.keys()),
    size=len(df_product),
    p=list(PRODUCTION_FREQUENCY.values())
)


print("\nProduction frequency distribution")

print(df_product["ProductionFrequency"].value_counts())

print("\nProduction frequency percentage")

print(
    df_product["ProductionFrequency"]
    .value_counts(normalize=True)
    .mul(100)
    .round(2)
)

#Create a product selection function based on production frequency and probability

def select_products_for_shift(plant_key, line_key):

    # Get products assigned to this plant and production line
    eligible_products = df_production_assignment[
        (df_production_assignment["PlantKey"] == plant_key) &
        (df_production_assignment["LineKey"] == line_key)
    ]

    # Exclude Packaging from manufacturing production
    eligible_products = eligible_products[
        eligible_products["LineType"].isin(["Assembly", "Machining"])
    ]

    # Get production frequency for eligible products
    eligible_products = eligible_products.merge(
        df_product[
            ["ProductKey", "ProductionFrequency"]
        ],
        on="ProductKey",
        how="left"
    )

    # Get selection probability for each product
    eligible_products["SelectionProbability"] = (
        eligible_products["ProductionFrequency"]
        .map(PRODUCTION_PROBABILITY)
    )

    # Randomly decide which products will be produced
    eligible_products["Selected"] = np.random.random(
        len(eligible_products)
    ) < eligible_products["SelectionProbability"]


    if not eligible_products["Selected"].any():
        random_index = np.random.choice(eligible_products.index)
        eligible_products.loc[random_index, "Selected"] = True

    return eligible_products[
        eligible_products["Selected"]
    ].copy()


#Test with one production line
#Test with one production line

sample_selection = select_products_for_shift(
    plant_key="PL001",
    line_key="LN001"
)

print("Selected products:", len(sample_selection))

print(
    sample_selection[
        [
            "PlantKey",
            "LineKey",
            "ProductKey",
            "ProductName",
            "ProductionFrequency",
            "SelectionProbability"
        ]
    ]
)


def allocate_planned_quantity(selected_products, capacity):

    selected_products = selected_products.copy()

    if selected_products.empty:
        selected_products["PlannedQuantity"] = pd.Series(dtype="int64")
        return selected_products

    utilization = np.random.uniform(0.40, 0.90)

    total_planned = int(capacity * utilization)

    # Reserve at least one unit for every selected product
    minimum_quantity = len(selected_products)

    total_planned = max(total_planned, minimum_quantity)

    remaining_quantity = total_planned - minimum_quantity

    weights = np.random.random(len(selected_products))
    weights = weights / weights.sum()

    quantities = np.floor(
        weights * remaining_quantity
    ).astype(int)

    remainder = remaining_quantity - quantities.sum()

    quantities[:remainder] += 1

    # Add the minimum one unit to every selected product
    selected_products["PlannedQuantity"] = quantities + 1

    return selected_products


# Get capacity of Chennai Assembly Line 1

capacity = dim_production_line.loc[
    dim_production_line["LineKey"] == "LN001",
    "Capacity"
].iloc[0]

# Allocate planned production

sample_planned = allocate_planned_quantity(
    sample_selection,
    capacity
)

print(sample_planned[
    ["ProductKey", "ProductName", "PlannedQuantity"]
])

print("\nProduction summary")

print("Line capacity:", capacity)

print(
    "Total planned quantity:",
    sample_planned["PlannedQuantity"].sum()
)

print(
    "Capacity utilization:",
    round(
        sample_planned["PlannedQuantity"].sum() / capacity * 100,
        2
    ),
    "%"
)

#Actual Quantity and Rejected Quantity generation.

def generate_actual_and_rejected(selected_products):

    selected_products = selected_products.copy()

    if selected_products.empty:
        selected_products["ActualQuantity"] = pd.Series(dtype="int64")
        selected_products["RejectedQuantity"] = pd.Series(dtype="int64")
        return selected_products

    # Generate actual production percentage
    achievement_rate = np.random.uniform(
        0.85, 1.05, size=len(selected_products)
    )

    # Calculate actual production
    selected_products["ActualQuantity"] = np.rint(
        selected_products["PlannedQuantity"] * achievement_rate
    ).astype(int)

    # Generate rejection percentage
    rejection_rate = np.random.uniform(
        0.00, 0.05, size=len(selected_products)
    )

    # Calculate rejected quantity
    selected_products["RejectedQuantity"] = np.floor(
        selected_products["ActualQuantity"] * rejection_rate
    ).astype(int)

    return selected_products


sample_actual = generate_actual_and_rejected(sample_planned)

print(
    sample_actual[
        [
            "ProductKey",
            "ProductName",
            "PlannedQuantity",
            "ActualQuantity",
            "RejectedQuantity"
        ]
    ]
)

print("\nProduction summary")

print("Total planned:", sample_actual["PlannedQuantity"].sum())

print("Total actual:", sample_actual["ActualQuantity"].sum())

print("Total rejected:", sample_actual["RejectedQuantity"].sum())

print(
    "Good quantity:",
    sample_actual["ActualQuantity"].sum()
    - sample_actual["RejectedQuantity"].sum()
)


def calculate_production_cost(selected_products):

    selected_products = selected_products.merge(
        df_product[["ProductKey", "UnitCost"]],
        on="ProductKey",
        how="left",
        validate="many_to_one"
    )

    if selected_products["UnitCost"].isna().any():
        raise ValueError("Missing UnitCost found!")

    selected_products["ProductionCost"] = (
        selected_products["ActualQuantity"]
        * selected_products["UnitCost"]
    )

    return selected_products


sample_cost = calculate_production_cost(sample_actual)

print(
    sample_cost[
        [
            "ProductKey",
            "ProductName",
            "ActualQuantity",
            "UnitCost",
            "ProductionCost"
        ]
    ].to_string(index=False)
)

print("\nTotal Production Cost:")
print(round(sample_cost["ProductionCost"].sum(), 2 ))

print("Missing UnitCost:", df_product["UnitCost"].isna().sum())

# Validation of production assignment and product selection

test_selection = select_products_for_shift("PL001", "LN001")

print("Selected products:", len(test_selection))
print(test_selection[["ProductKey", "ProductName", "Selected"]])


#/////////


def allocate_downtime(selected_products):

    selected_products = selected_products.copy()

    if selected_products.empty:
        selected_products["DowntimeMinutes"] = pd.Series(dtype="int64")
        return selected_products

    total_downtime = np.random.randint(0, 121)

    weights = np.random.random(len(selected_products))
    weights = weights / weights.sum()

    downtime = np.floor(weights * total_downtime).astype(int)

    remainder = total_downtime - downtime.sum()

    downtime[:remainder] += 1

    selected_products["DowntimeMinutes"] = downtime

    if selected_products["DowntimeMinutes"].sum() != total_downtime:
        raise ValueError("Downtime allocation mismatch!")

    return selected_products

# testing 

sample_downtime = allocate_downtime(test_selection)

print(sample_downtime[
    ["ProductKey", "ProductName", "DowntimeMinutes"]
])

print("\nTotal Downtime:", sample_downtime["DowntimeMinutes"].sum())


# Test  
print("Line Capacity:", 400)
print("Planned Quantity:", sample_planned["PlannedQuantity"].sum())
print("Planned Utilization:",
      round(sample_planned["PlannedQuantity"].sum() / 400 * 100, 2), "%")


# test 

sample_actual = generate_actual_and_rejected(sample_planned)

total_planned = sample_actual["PlannedQuantity"].sum()
total_actual = sample_actual["ActualQuantity"].sum()

print("Line Capacity:", 400)
print("Total Planned:", total_planned)
print("Total Actual:", total_actual)
print("Capacity Remaining:", 400 - total_actual)

print(
    "Actual Utilization:",
    round(total_actual / 400 * 100, 2),
    "%"
)


# ///////////////////


production_records = []
production_id = 1

for _, date in dim_date.iterrows():

    for _, plant in dims.df_plant.iterrows():

        plant_key = plant["PlantKey"]

        plant_lines = dim_production_line[
            dim_production_line["PlantKey"] == plant_key
        ]

        for _, line in plant_lines.iterrows():

            line_key = line["LineKey"]
            capacity = line["Capacity"]

            line_type = line["LineName"].split()[0]

            # Exclude Packaging lines
            if line_type == "Packaging":
                continue

            for _, shift in dim_shift.iterrows():

                shift_key = shift["ShiftKey"]

                # Product generation logic comes here
                       
                shift_key = shift["ShiftKey"]

                selected_products = select_products_for_shift(
                plant_key,
                line_key)

                selected_products = allocate_planned_quantity(
                selected_products,
                capacity
                )

                selected_products = generate_actual_and_rejected(
                selected_products
                )

                selected_products = calculate_production_cost(
                selected_products
                )

                selected_products = allocate_downtime(
                selected_products
                )

                for _, product in selected_products.iterrows():

                    production_records.append({
                        "ProductionID": f"PROD{production_id:06d}",
                        "DateKey": date["DateKey"],
                        "ProductKey": product["ProductKey"],
                        "LineKey": line_key,
                        "ShiftKey": shift_key,
                        "PlannedQuantity": product["PlannedQuantity"],
                        "ActualQuantity": product["ActualQuantity"],
                        "RejectedQuantity": product["RejectedQuantity"],
                        "ProductionCost": product["ProductionCost"],
                        "DowntimeMinutes": product["DowntimeMinutes"]
                    })

                    production_id += 1

fact_production = pd.DataFrame(production_records)

print("FactProduction Shape:", fact_production.shape)
print(fact_production.head())




production_records = []
production_id = 1

print("FactProduction Shape:", fact_production.shape)

print(
    "Zero Planned Quantities:",
    (fact_production["PlannedQuantity"] == 0).sum()
)

print(
    "Minimum Planned Quantity:",
    fact_production["PlannedQuantity"].min()
)

print(
    "Maximum Planned Quantity:",
    fact_production["PlannedQuantity"].max()
)



fact_production.to_csv(
    dims.FACT_DIR / "fact_production.csv",
    index=False
)

print("FactProduction exported successfully!")

#  : Create the probability dictiona

DEFECT_PROBABILITY = {
    "Dimensional": 0.20,
    "Surface": 0.22,
    "Electrical": 0.10,
    "Mechanical": 0.12,
    "Assembly": 0.15,
    "Packaging": 0.05,
    "Material": 0.08,
    "Functional": 0.08
}

print("Total Probability:", sum(DEFECT_PROBABILITY.values()))

print(
    "Missing Defect Categories:",
    set(dims.dim_defect["DefectCategory"])
    - set(DEFECT_PROBABILITY.keys())
)

print(
    "Extra Defect Categories:",
    set(DEFECT_PROBABILITY.keys())
    - set(dims.dim_defect["DefectCategory"])
)


np.random.multinomial(
    n=10,
    pvals=[0.20, 0.22, 0.10, 0.12, 0.15, 0.05, 0.08, 0.08]
)

# : Create allocate_defects()

def allocate_defects(rejected_quantity):

    if rejected_quantity <= 0:
        return []

    defect_categories = list(DEFECT_PROBABILITY.keys())

    probabilities = list(DEFECT_PROBABILITY.values())

    defect_quantities = np.random.multinomial(
        n=rejected_quantity,
        pvals=probabilities
    )

    defect_records = []

    for category, quantity in zip(
        defect_categories,
        defect_quantities
    ):

        if quantity > 0:
            defect_records.append({
                "DefectCategory": category,
                "DefectQuantity": quantity
            })

    return defect_records

test_defects = allocate_defects(10)

print(pd.DataFrame(test_defects))

print(
    "Total Defect Quantity:",
    sum(item["DefectQuantity"] for item in test_defects)
)


#First, let's inspect the rejected production records

rejected_production = fact_production[
    fact_production["RejectedQuantity"] > 0
]

print("Total Production Records:", len(fact_production))

print("Records With Rejections:", len(rejected_production))

print(
    "Total Rejected Quantity:",
    rejected_production["RejectedQuantity"].sum()
)

print(
    "Production Records Without Rejections:",
    (fact_production["RejectedQuantity"] == 0).sum()
)

quality_records = []

quality_id = 1

for _, production in rejected_production.iterrows():

    defect_allocations = allocate_defects(
        production["RejectedQuantity"]
    )

    for defect in defect_allocations:

        defect_key = dims.dim_defect.loc[
            dims.dim_defect["DefectCategory"]
            == defect["DefectCategory"],
            "DefectKey"
        ].iloc[0]

        quality_records.append({


            "QualityID": f"QUAL{quality_id:06d}",

            "ProductionID": production["ProductionID"],

            "DefectKey": defect_key,

            "DefectQuantity": defect["DefectQuantity"]

        })

        quality_id += 1


fact_quality = pd.DataFrame(quality_records)

print("FactQuality Shape:", fact_quality.shape)

print(fact_quality.head(10))

quality_check = (
    fact_quality
    .groupby("ProductionID", as_index=False)
    .agg(
        TotalDefectQuantity=("DefectQuantity", "sum")
    )
)

quality_check = quality_check.merge(
    rejected_production[
        ["ProductionID", "RejectedQuantity"]
    ],
    on="ProductionID",
    how="left",
    validate="one_to_one"
)

quality_check["Difference"] = (
    quality_check["TotalDefectQuantity"]
    - quality_check["RejectedQuantity"]
)

print(
    "Total Defect Quantity:",
    fact_quality["DefectQuantity"].sum()
)

print(
    "Total Rejected Quantity:",
    rejected_production["RejectedQuantity"].sum()
)

print(
    "Quantity Mismatches:",
    (quality_check["Difference"] != 0).sum()
)


# generation of fact_quality.csv dataset 
fact_quality.to_csv(
    dims.FACT_DIR / "fact_quality.csv",
    index=False
)

print("FactQuality exported successfully!")

warehouse_product_rules = {
    "Raw Material": ["Raw Material", "Component"],
    "Finished Goods": ["Finished Good"]
}

print(dims.dim_warehouse.columns.tolist())
print(df_product.columns.tolist())


# Generate product-warehouse assignments
#First, create the unique list of products manufactured at each plant.

plant_product = (
    df_production_assignment[
        ["PlantKey", "ProductKey"]
    ]
    .drop_duplicates()
)



plant_product = plant_product.merge(
    df_product[
        ["ProductKey", "ProductName", "ProductType"]
    ],
    on="ProductKey",
    how="left",
    validate="many_to_one"
)

#Next, merge the warehouse details using PlantKey:
product_warehouse = plant_product.merge(
    dims.dim_warehouse,
    on="PlantKey",
    how="inner",
    validate="many_to_many"
)

#Now apply the warehouse allocation rules:

warehouse_product_rules = {
    "Raw Material": ["Raw Material", "Component"],
    "Finished Goods": ["Finished Good"]
}

product_warehouse = product_warehouse[
    product_warehouse.apply(
        lambda row: row["ProductType"] in warehouse_product_rules[
            row["WarehouseType"]
        ],
        axis=1
    )
].copy()



# 1. Identify product families manufactured at each plant

plant_family = (
    df_production_assignment[
        ["PlantKey", "ProductKey"]
    ]
    .drop_duplicates()
    .merge(
        df_product[["ProductKey", "ProductFamily"]],
        on="ProductKey",
        how="left",
        validate="many_to_one"
    )
    [["PlantKey", "ProductFamily"]]
    .drop_duplicates()
)

#2. Identify raw materials

raw_materials = df_product.loc[
    df_product["ProductType"] == "Raw Material",
    ["ProductKey", "ProductName", "ProductType", "ProductFamily"]
].copy()



#3. Match raw materials with plant families
raw_material_assignment = plant_family.merge(
    raw_materials,
    on="ProductFamily",
    how="inner",
    validate="many_to_many"
)

# 4. Assign the Raw Material warehouse

raw_warehouses = dims.dim_warehouse.loc[
    dim_warehouse["WarehouseType"] == "Raw Material"
].copy()

raw_material_assignment = raw_material_assignment.merge(
    raw_warehouses[
        ["PlantKey", "WarehouseKey", "WarehouseName", "WarehouseType"]
    ],
    on="PlantKey",
    how="inner",
    validate="many_to_one"
)


## 5. Combine both assignment DataFrames
product_warehouse = pd.concat(
    [
        product_warehouse,
        raw_material_assignment
    ],
    ignore_index=True
)

product_warehouse = product_warehouse.drop_duplicates(
    subset=["PlantKey", "ProductKey", "WarehouseKey"]
).reset_index(drop=True)


# 3. Validate warehouse allocation rules

invalid_assignments = product_warehouse[
    ~product_warehouse.apply(
        lambda row: row["ProductType"] in warehouse_product_rules[
            row["WarehouseType"]
        ],
        axis=1
    )
]

print("Invalid Warehouse Assignments:", len(invalid_assignments))


# 4. Validate plant and warehouse consistency

plant_warehouse_check = product_warehouse.merge(
    dim_warehouse[["WarehouseKey", "PlantKey"]],
    on=["WarehouseKey", "PlantKey"],
    how="left",
    indicator=True
)

print(
    "Invalid Plant-Warehouse Combinations:",
    (plant_warehouse_check["_merge"] != "both").sum()
)

''' 
Important: First remove the existing empty ProductFamily column,
 otherwise Pandas may create ProductFamily_x and ProductFamily_y.
Use this safer version if the column already exists:
'''

product_warehouse = product_warehouse.drop(
    columns=["ProductFamily"],
    errors="ignore"
)

product_warehouse = product_warehouse.merge(
    df_product[
        ["ProductKey", "ProductFamily"]
    ],
    on="ProductKey",
    how="left",
    validate="many_to_one"
)

# 1. Define opening stock ranges
OPENING_STOCK_RANGES = {
    "Raw Material": (500, 2000),
    "Component": (200, 1000),
    "Finished Good": (50, 500)
}

#2. Generate opening stock

product_warehouse["OpeningStock"] = product_warehouse[
    "ProductType"
].apply(
    lambda product_type: np.random.randint(
        OPENING_STOCK_RANGES[product_type][0],
        OPENING_STOCK_RANGES[product_type][1] + 1
    )
)