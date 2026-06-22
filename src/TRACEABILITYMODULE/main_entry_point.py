from pathlib import Path

from application_layer.application_driver import application_layer_driver
from formula_generation_layer.formula_generation_layer_driver import formula_generation_layer_driver
from output_layer.output_driver import OutputDriver

def main():

    # Flag that lets the User decide the input format
    json_input_flag = True

    # Defining the Path of Input File. Input File can be either JSON File or Excel Sheet
    input_path = rf"FilesRepo\Enhertu_mEC_ace_filled.json"
    
    path = Path(input_path)
    if not path.is_file():
        raise FileNotFoundError(f"Excel file not found: {path}")
    
    sheet_name = "ACE"

    initial_context = application_layer_driver(input_path,sheet_name,json_input_flag)

    context = formula_generation_layer_driver(initial_context)

    context = OutputDriver.output_layer_driver(context)

main()
    
    


