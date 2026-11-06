# -*- coding: utf-8 -*-
"""can change parameters then call in the contract type using one of the following functions:
    - for fixed price use: fixed_price
    - for cost+ use: cost_plus
    - for IPD use: ipd
"""

#import functionsfile as ff
import csv
import os
import numpy as np


from functionsfile import PDSystems

import sys
from pathlib import Path

import pandas as pd

actors = ("vendor", "AE", "constructor", "utility", "government")
pds = ("fixed_price", "cost_plus","ipd")


def row_to_inputs(row):
    if len(row) < 45:
        raise ValueError("Each row needs 45 columns")

    actual_design = [float(x) for x in row.iloc[14].split(",")]
    actual_build = [float(x) for x in row.iloc[15].split(",")]
    target_design = [float(x) for x in row.iloc[16].split(",")]
    target_build = [float(x) for x in row.iloc[17].split(",")]

    f = float
    i = lambda j: int(float(row.iloc[j]))

    return {
        "name": str(row.iloc[0]).strip(),
        "operating_time": i(1),
        "commission_time": i(2),
        "target_design_cost": f(row.iloc[3]),
        "target_build_cost": f(row.iloc[4]),
        "target_ipd_cost": f(row.iloc[5]),
        "design_cost": f(row.iloc[6]),
        "build_cost": f(row.iloc[7]),
        "om_per_year": f(row.iloc[8]),
        "revenue_per_year": f(row.iloc[9]),
        "discount_rate": f(row.iloc[10]),
        "contingency": f(row.iloc[11]),
        "ipd_contingency": f(row.iloc[12]),
        "profit_margin": f(row.iloc[13]),
        "actual_design_progress": actual_design,
        "actual_build_progress": actual_build,
        "target_design_progress": target_design,
        "target_build_progress": target_build,
        "percent_design": {
            "vendor": f(row.iloc[18]),
            "AE": f(row.iloc[19]),
            "constructor": f(row.iloc[20]),
            "utility": f(row.iloc[21]),
            "government":f(row.iloc[22]) ,
        },
        "percent_build": {
            "vendor": f(row.iloc[23]),
            "AE": f(row.iloc[24]),
            "constructor": f(row.iloc[25]),
            "utility": f(row.iloc[26]),
            "government": f(row.iloc[27]),
        },
        "percent_OM_to": {
            "vendor": f(row.iloc[28]),
            "AE": f(row.iloc[29]),
            "constructor": f(row.iloc[30]),
            "utility": f(row.iloc[31]),
            "government": f(row.iloc[32]),
        },
        "percent_revenue_to": {
            "vendor": f(row.iloc[33]),
            "AE": f(row.iloc[34]),
            "constructor": f(row.iloc[35]),
            "utility": f(row.iloc[36]),
            "government": f(row.iloc[37]),
        },
        "percent_pool_to": {
            "vendor": f(row.iloc[38]),
            "AE": f(row.iloc[39]),
            "constructor": f(row.iloc[40]),
            "utility": f(row.iloc[41]),
            "government": f(row.iloc[42]),
        },
        "ld_rate": f(row.iloc[43]),
        "gov_ITC": f(row.iloc[44]),
        "gov_PTC": f(row.iloc[45]),
    }


def run_models(inputs):
    """runs all three and returns NPV per actor for each"""
    m = PDSystems(inputs)
    npvs = {}
    m.fixed_price()
    npvs["fixed_price"] = {
        "actors": dict(m.NPV),
        "total": m.project_NPV
    }
    m.cost_plus()
    npvs["cost_plus"] = {
        "actors": dict(m.NPV),
        "total": m.project_NPV
    }
    m.ipd()
    npvs["ipd"] = {
        "actors": dict(m.NPV),
        "total": m.project_NPV
    }
    return npvs


def main():
    #this is where to change which inputs are plugged in
    #input_csv = Path("test_inputs_copy.csv")
    #input_csv = Path("test_inputs.csv")
    input_csv = Path("cost_risk_inputs_with_ld.csv")
    #input_csv = Path(r"C:\Users\Veronica\Downloads\bl_inputs.csv")
    output_csv = input_csv.with_name(input_csv.stem + "_results.csv")

    df = pd.read_csv(input_csv, dtype=str, keep_default_na=False)
    if df.shape[1] < 46:
        print(f"Error: run needs 45 columns, found {df.shape[1]}.")
        sys.exit(1)

    results = []
    for idx in range(len(df)):
        row = df.iloc[idx]
        record = row.to_dict()
        npvs = run_models(row_to_inputs(row))
        try:
            for model in pds:
                for actor in actors:
                    record[f"{model}_npv_{actor}"] = npvs[model]["actors"][actor]
                record[f"{model}_npv_total"] = npvs[model]["total"]
        except Exception as e:
            for model in pds:
                for actor in actors:
                    record[f"{model}_npv_{actor}"] = None
            record["error"] = str(e)
        results.append(record)

    pd.DataFrame(results).to_csv(output_csv, index=False)
    print(f"Wrote {len(results)} row(s) to {output_csv}")

if __name__ == "__main__":
    main()