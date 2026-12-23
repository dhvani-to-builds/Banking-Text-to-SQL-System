
from pathlib import Path
import json

from schema_inspector import (
    inspect_database,
    discover_semantic_relationships,
    profile_database,
    detect_banking_concepts,
    validate_relationship_with_data
)


def build_semantic_catalog(database_path):

    database_path = Path(database_path)

    # Discover database schema
    schema_info = inspect_database(database_path)

    # Profile database columns
    profiles = profile_database(
        database_path,
        schema_info
    )

    # Detect banking concepts
    detected_concepts = detect_banking_concepts(
        profiles
    )

    # Discover semantic relationships
    relationships = discover_semantic_relationships(
        schema_info
    )

    # Create catalog
    catalog = {
        "database": database_path.name,
        "tables": {},
        "relationships": []
    }

    # Add table and column information
    for table_name, columns in schema_info.items():

        catalog["tables"][table_name] = {
            "columns": {}
        }

        for column in columns:

            column_name = column["column_name"]

            profile = profiles[table_name][column_name]

            concept_info = detected_concepts.get(
                table_name, {}
            ).get(column_name)

            catalog["tables"][table_name]["columns"][
                column_name
            ] = {

                "data_type": column["data_type"],
                "total_rows": profile["total_rows"],
                "non_null_values": profile["non_null_values"],
                "distinct_values": profile["distinct_values"],
                "sample_values": profile["sample_values"],

                "banking_concept": (
                    concept_info["concept"]
                    if concept_info else None
                ),

                "confidence_score": (
                    concept_info["confidence_score"]
                    if concept_info else None
                )
            }

    # Add relationship information
    for relationship in relationships:

        validation = validate_relationship_with_data(
            database_path,
            relationship["source_table"],
            relationship["source_column"],
            relationship["target_table"],
            relationship["target_column"]
        )

        catalog["relationships"].append({

            "source_table": relationship["source_table"],
            "source_column": relationship["source_column"],
            "target_table": relationship["target_table"],
            "target_column": relationship["target_column"],
            "match_percentage": validation["match_percentage"],
            "total_distinct_values": validation["total_values"],
            "matched_values": validation["matched_values"]

        })

    return catalog


def save_semantic_catalog(catalog, output_path):

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            catalog,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nSEMANTIC SCHEMA CATALOG SAVED")
    print("-----------------------------")
    print(f"Location: {output_path}")


if __name__ == "__main__":

    project_folder = Path(__file__).resolve().parent

    database_path = (
        project_folder / "database" / "banking.duckdb"
    )

    output_path = (
        project_folder / "database" / "semantic_catalog.json"
    )

    print("BUILDING SEMANTIC SCHEMA CATALOG")
    print("--------------------------------")

    catalog = build_semantic_catalog(database_path)

    save_semantic_catalog(catalog, output_path)

    print("\nCATALOG SUMMARY")
    print("---------------")

    print(f"Total tables: {len(catalog['tables'])}")

    total_columns = sum(
        len(table["columns"])
        for table in catalog["tables"].values()
    )

    print(f"Total columns: {total_columns}")

    print(
        f"Total relationships: {len(catalog['relationships'])}"
    )

    print("\nBANKING CONCEPTS")

    for table_name, table_info in catalog["tables"].items():

        for column_name, column_info in table_info["columns"].items():

            if column_info["banking_concept"]:

                print(
                    f"{table_name}.{column_name}"
                    f" -> {column_info['banking_concept']}"
                )
