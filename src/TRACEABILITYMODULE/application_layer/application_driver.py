import json

import pandas as pd

from application_layer.request_parser import transform_data
from context_object.traceability_context import TraceabilityContext

def application_layer_driver(input_path: str, sheet_name: str, json_input_flag: bool = True):
    
    context = TraceabilityContext()

    if(json_input_flag):
        
        with open(input_path,"r") as f:
            data = json.load(f)
            context.request_json = data
            ace_df = transform_data(data)
    
    else:
        ace_df = pd.read_excel(input_path,sheet_name=sheet_name)
    
    context.ace_df = ace_df
    
    return context