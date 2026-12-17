import generate_facts as facts
import generate_dimensions as dims


print("\nProduction assignment validation")

print("Total assignments:", len(facts.df_production_assignment))

print(
    "Duplicate assignments:",
    facts.df_production_assignment.duplicated(
        subset=["PlantKey", "LineKey", "ProductKey"]
    ).sum()
)

print(
    "Invalid ProductKeys:",
    (~facts.df_production_assignment["ProductKey"].isin(
        facts.df_product["ProductKey"]
    )).sum()
)

print(
    "Invalid LineKeys:",
    (~facts.df_production_assignment["LineKey"].isin(
        facts.dim_production_line["LineKey"]
    )).sum()
)