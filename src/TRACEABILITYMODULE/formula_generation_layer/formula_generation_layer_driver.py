import pandas as pd
from .drivers.formula_generator_driver import FormulaGenerator
from .drivers.preprocessing_driver import PreProcess

def formula_generation_layer_driver(context):
    context = PreProcess.preprocess_sheet(context)

    context = FormulaGenerator.formula_driver(context)

    return context
    