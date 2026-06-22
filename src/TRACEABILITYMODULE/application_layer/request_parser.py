import json
import re

import numpy as np
import pandas as pd

def normalize_columns(df):
    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
    )
    return df

def _create_design_vals_df(block,row_count): 

    design_vals_df = pd.DataFrame([block["meta_data"]["design_vals"]])
    design_vals_df = design_vals_df.loc[design_vals_df.index.repeat(row_count)].reset_index(drop=True)
    
    if(block["block_info"]["block_type"] == "Model Specifications" and block["block_info"]["block_id"]==0):
        design_vals_df = pd.concat([pd.DataFrame([design_vals_df.columns], columns=design_vals_df.columns), design_vals_df], ignore_index=True)

    return design_vals_df

def _create_helper_df(block,row_count):

    helper_vals_list = block["meta_data"]["helper_vals"]
    helper_val = "|".join(helper_vals_list)
    helper_df = pd.DataFrame({"Helper":[helper_val]})
    helper_df = helper_df.loc[helper_df.index.repeat(row_count)].reset_index(drop=True)
    
    if(block["block_info"]["block_type"] == "Model Specifications" and block["block_info"]["block_id"]==0):
        helper_df = pd.concat([pd.DataFrame([helper_df.columns], columns=helper_df.columns), helper_df], ignore_index=True)

    return helper_df


def _create_rows_df(block):
    rows_df = pd.json_normalize(block["data"]["rows"])

    if("pre_source" in rows_df.columns):
        pre_source_df = pd.DataFrame(rows_df["pre_source"].tolist())
        rows_df = pd.concat([rows_df.drop(columns="pre_source"),pre_source_df],axis=1)

    return rows_df


def _infer_row_count(block):
    """Infer row_count for a block.

    Priority:
    1) meta_data.structure_info.row_repetition_count if present and int-convertible
    2) Parse last row's row_id (supports int or strings like 'row_15')
    3) Fallback to len(block.data.rows)
    """
    # 1) Try explicit structure_info
    try:
        val = block.get("meta_data", {}).get("structure_info", {}).get("row_repetition_count", None)
        if val is not None:
            return int(val)
    except Exception:
        pass

    # 2) Use last row's row_id if available
    rows = block.get("data", {}).get("rows", [])
    if rows:
        rid = rows[-1].get("row_id")
        if isinstance(rid, int):
            return rid
        if isinstance(rid, str):
            m = re.search(r"(\d+)$", rid.strip())
            if m:
                return int(m.group(1))
    
    # 3) Fallback: count of rows
    return len(rows)


def _infer_gap_count(block):
    """Infer gap_count (rows per group before inserting a blank separator).

    Strategy:
    - If meta_data.structure_info.gap_after_row is present and numeric, use it.
    - For Curve Library: default to row_count + 1 (accounts for header+rows grouping).
    - For Assumptions Data: default to row_count; if first row Assumption is
      'Market Event - Share', decrement by 1 to match existing layout.
    - Otherwise: default to row_count (at least 1).
    """
    try:
        val = block.get("meta_data", {}).get("structure_info", {}).get("gap_after_row", None)
        if val is not None:
            return max(1, int(val))
    except Exception:
        pass

    block_type = block.get("block_info", {}).get("block_type", "")
    block_name = block.get("block_info", {}).get("block_name", "")
    base = max(1, int(_infer_row_count(block) or 1))

    if block_type == "Curve Library":
        # header_row_df = header + rows; keep a single blank after each header+rows group
        return max(1, base + 1)

    if block_type == "Assumptions Data":
        try:
            first_row = block.get("data", {}).get("rows", [{}])[0]
            assumption = (
                first_row.get("pre_source", {}).get("Assumption")
                if isinstance(first_row, dict) else None
            )
            if assumption == "Market Event - Share":
                return max(1, base - 1)
        except Exception:
            pass
        return base

    # Output Specifications and others
    return base

def _model_specifications_df_builder(type):
    
    model_specifications_df = pd.DataFrame()

    for block in type:

        row_count = _infer_row_count(block)

        design_vals_df = _create_design_vals_df(block,row_count)

        helper_df = _create_helper_df(block,row_count)

        header_df = pd.DataFrame([block["data"]["header_row"]])

        rows_df = _create_rows_df(block)

        # Concating individual DFs
        model_specifications_block_df = pd.concat([design_vals_df.reset_index(drop=True),helper_df.reset_index(drop=True),header_df.reset_index(drop=True),rows_df.reset_index(drop=True)],axis=1)

        if(block["block_info"]["block_id"]!=0):
            model_specifications_block_df = model_specifications_block_df.drop(columns=["row_id", "Source"])
            model_specifications_block_df.columns = model_specifications_block_df.columns.str.split('.').str[-1]
    
        model_specifications_block_df.columns = range(model_specifications_block_df.shape[1]) 

        model_specifications_df = pd.concat([model_specifications_df.reset_index(drop=True),model_specifications_block_df.reset_index(drop=True)],axis=0)
        # print("STOP")
    
    # print("Model Specifications CheckPoint")
    return model_specifications_df

def _add_nan_rows(df,gap_count,block):

    g = np.arange(len(df)) // gap_count

    if block["block_info"]["block_name"]=="Market Event - ON/OFF" or block["block_info"]["block_name"]=="Event Shares (Enhertu New Patient Starts)":
        g = np.zeros(len(df), dtype=int)
        g[6:] = 1

    df = (
        df
        .groupby(g, group_keys=False)
        .apply(lambda x: pd.concat(
            [x, pd.DataFrame([[np.nan]*df.shape[1]], columns=df.columns)]
        ))
        .reset_index(drop=True)
    )

    return df

def _assumptions_data_df_builder(type):

    assumptions_data_df = pd.DataFrame()
    for block in type:

        row_count = _infer_row_count(block)
        gap_count = block["meta_data"]["design_vals"]["Rows"]

        # if(block["block_info"]["block_type"]=="Assumptions Data"):
        #     assumption = block["data"]["rows"][0]["pre_source"]["Assumption"]
        #     if (assumption=="Market Event - Share"):
        #         row_count -= 1

        if(block["block_info"]["block_name"]=="Market Event - ON/OFF" or block["block_info"]["block_name"]=="Event Shares (Enhertu New Patient Starts)"):
            design_vals = block["meta_data"]["design_vals"]
            rows = []
            pattern_count = len(design_vals["Rows"])

            for i in range(pattern_count):
                row_dict = {}
                for k,v in design_vals.items():
                    row_dict[k] = v[i]
                if i == 0:
                    repeat = 6
                else:
                    repeat = row_count-6
                for _ in range(repeat):
                    rows.append(row_dict.copy())
                
                gap_count = block["meta_data"]["design_vals"]["Rows"][i]
        
            design_vals_df = pd.DataFrame(rows)
        
        else:
            design_vals_df = _create_design_vals_df(block,row_count)

        design_vals_df = _add_nan_rows(design_vals_df,gap_count,block)

        # Always prepend a header row for design values to keep
        # row counts aligned with Helper and Rows sections
        design_vals_df = pd.concat(
            [pd.DataFrame([design_vals_df.columns], columns=design_vals_df.columns), design_vals_df],
            ignore_index=True
        )

        if(block["block_info"]["block_name"]=="Market Event - ON/OFF" or block["block_info"]["block_name"]=="Event Shares (Enhertu New Patient Starts)"):
            helper_vals_list = block["meta_data"]["helper_vals"]
            
        
            rows = []

            for i,val in enumerate(helper_vals_list):
                if isinstance(val,list):
                    val.append("Share")
                    for j, inner in enumerate(val):
                        temp = helper_vals_list.copy()
                        temp[i] = inner
                        helper_string  = "|".join(map(str,temp))

                        if j >= 6:
                            repeat = row_count - 6
                        else:
                            repeat = 1
                    
                        for _ in range(repeat):
                            rows.append(helper_string)
                    break
            
            else:
                raise ValueError("No inner list found in helper_vals")

            helper_df = pd.DataFrame({"Helper":rows})

        else:
            helper_df  = _create_helper_df(block,row_count)

        helper_df = _add_nan_rows(helper_df,gap_count,block)
        helper_df = pd.concat([pd.DataFrame([helper_df.columns], columns=helper_df.columns), helper_df], ignore_index=True)

        header_df = pd.DataFrame([block["data"]["header_row"]])

        # Normalize rows and flatten nested dict keys
        rows_df = pd.json_normalize(block["data"]["rows"])
        rows_df = rows_df.drop(columns=["row_id"])
        rows_df.columns = rows_df.columns.str.split('.').str[-1]

        if(block["block_info"]["block_name"] == "Rollup Output"):
            rows_df = rows_df.rename(columns={rows_df.columns[1]: "S.No."})
        
        if "Enhertu" in rows_df.columns:
            rows_df["Enhertu"] = rows_df["Enhertu"].astype(str)
        if(block["block_info"]["block_type"]=="Assumptions Data"):   
            cols = ["flow","region","indication"]
            pos = rows_df.columns.get_loc(cols[0])

            rows_df.insert(
                pos,
                "Flow | Region | Indication",
                rows_df[cols].apply(lambda r: " | ".join(r.dropna().astype(str)), axis=1)
            )
            rows_df.drop(columns=cols,inplace=True)

        # Revert to original flow: add NaN separators, prepend row-level header, then align to header_df
        rows_df = _add_nan_rows(rows_df,gap_count,block)

        rows_df = pd.concat([pd.DataFrame([rows_df.columns], columns=rows_df.columns), rows_df], ignore_index=True)

        if(block["block_info"]["block_type"]=="Curve Library"):
            cols = header_df.loc[0].dropna().tolist()
            rows_df = rows_df.reindex(columns=cols, fill_value=0)
        else:
            
            rows_df = rows_df.reindex(columns=header_df.loc[0])

        assumptions_data_block_df = pd.concat([design_vals_df.reset_index(drop=True),helper_df.reset_index(drop=True),rows_df.reset_index(drop=True)],axis=1)
        assumptions_data_block_df.columns = range(assumptions_data_block_df.shape[1])

        assumptions_data_df = pd.concat([assumptions_data_df.reset_index(drop=True),assumptions_data_block_df.reset_index(drop=True)],axis=0)

    return assumptions_data_df

def _curve_library_df_builder(type):

    curve_library_df = pd.DataFrame()

    for block in type:
        row_count = _infer_row_count(block)
        gap_count = _infer_gap_count(block)

        design_vals_df = _create_design_vals_df(block,row_count)
        design_vals_df = _add_nan_rows(design_vals_df,gap_count,block)
        design_vals_df = pd.concat([pd.DataFrame([design_vals_df.columns], columns=design_vals_df.columns), design_vals_df], ignore_index=True)

        helper_df = _create_helper_df(block,row_count)
        helper_df = _add_nan_rows(helper_df,gap_count,block)
        helper_df = pd.concat([pd.DataFrame([helper_df.columns], columns=helper_df.columns), helper_df], ignore_index=True)

        header_df = pd.DataFrame([block["data"]["header_row"]])

        rows_df = pd.json_normalize(block["data"]["rows"])
        rows_df = rows_df.drop(columns=["row_id","Source"])
        rows_df.columns = rows_df.columns.str.split('.').str[-1]
        
        helper_vals_list = block["meta_data"]["helper_vals"]
        if(helper_vals_list[-1]=="Persistence Curves"):
            rows_df = rows_df.fillna(0)

        header_df.columns = range(header_df.shape[1])
        rows_df.columns = range(rows_df.shape[1])
        header_row_df = pd.concat([header_df.reset_index(drop=True),rows_df.reset_index(drop=True)],axis=0,ignore_index=True)
        if(helper_vals_list[-1]=="Persistence Curves"):
            header_row_df = header_row_df.fillna(0)

        header_row_df = _add_nan_rows(header_row_df,gap_count,block)

        curve_library_block_df = pd.concat([design_vals_df.reset_index(drop=True),helper_df.reset_index(drop=True),header_row_df.reset_index(drop=True)],axis=1)
        curve_library_block_df.columns = range(curve_library_block_df.shape[1])

        curve_library_df = pd.concat([curve_library_df.reset_index(drop=True),curve_library_block_df.reset_index(drop=True)],axis=0)

    return curve_library_df

def _format_df(merged_df):
    
    merged_df = merged_df.copy()
    merged_df = merged_df.rename(columns={merged_df.columns[6]: "ACE"})

    nan_row = pd.DataFrame([[np.nan]*merged_df.shape[1]], columns=merged_df.columns)
    merged_df = pd.concat([nan_row,merged_df],ignore_index=True)

    row_index = merged_df[merged_df.iloc[:,1]=="Headers"].index[-1]
    nan_block = pd.DataFrame(np.nan,index=range(4),columns=merged_df.columns)
    merged_df = pd.concat(
        [
            merged_df.iloc[:row_index+1],
            nan_block,
            merged_df.iloc[row_index+1:]
        ]
    ).reset_index(drop=True)

    merged_df.iloc[34,1] = "Flow Start"
    merged_df.iloc[34,6] = "Flow 1:Primary Model Flow"

    merged_df.replace("", np.nan, inplace=True)

    print("Final formatted DF")
    return merged_df

def transform_data(data):
    
    # Extracting each block separately
    model_specifications_type = data["data_sections"]['model_specifications']
    assumptions_data_type = data["data_sections"]['assumptions_data']
    output_specifications_type = data["data_sections"]['output_specifications']
    curve_library_type = data["data_sections"].get("curve_library")  # handle both naming variants

    # Initialising Final ACE DF
    ace_df = pd.DataFrame()

    model_specifications_df = _model_specifications_df_builder(model_specifications_type)

    assumptions_data_df = _assumptions_data_df_builder(assumptions_data_type)
    
    output_specifications_df = _assumptions_data_df_builder(output_specifications_type)

    curve_library_df = _curve_library_df_builder(curve_library_type)

    print("Individual DF Checkpoint")

    ace_df = pd.concat([model_specifications_df.reset_index(drop=True),assumptions_data_df.reset_index(drop=True),output_specifications_df.reset_index(drop=True),curve_library_df.reset_index(drop=True)],axis=0,ignore_index=True)
    ace_df = _format_df(ace_df)

    return ace_df