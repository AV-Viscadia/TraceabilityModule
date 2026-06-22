from dataclasses import dataclass, field
from typing import Any, Dict, List

import pandas as pd

@dataclass
class TraceabilityContext:

    request_json: dict = field(default_factory=dict)
    ace_df: pd.DataFrame = field(default_factory=pd.DataFrame)
    column_names: List[str] = field(default_factory=list)
    header_row_df: pd.DataFrame = field(default_factory=pd.DataFrame)
    df_input_ACE: Dict[str, Any] = field(default_factory=dict)
    df_input_ModelSpecs: Dict[str, Any] = field(default_factory=dict)
    df_output_specs: Dict[str, Any] = field(default_factory=dict)
    source_timeline_dict: Dict[str, Any] = field(default_factory=dict)
    all_flow_assumption_output_df: pd.DataFrame = field(default_factory=pd.DataFrame)
    matrix: pd.DataFrame = field(default_factory=pd.DataFrame)
    output_df: pd.DataFrame = field(default_factory=pd.DataFrame)
