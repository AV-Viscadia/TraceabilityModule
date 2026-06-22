import pandas as pd

from ..UDF.preprocess import SegmentCreator
from context_object.traceability_context import TraceabilityContext

class PreProcess:

    @staticmethod
    def preprocess_sheet(context: TraceabilityContext):
        df_inputSheetACE, df_input_ModelSpecs, df_output_specs, df_timelines = SegmentCreator.assumptionCatalogueDataManipulation(context,context.ace_df)
        SegmentCreator.forecastModuleDictionaryCreator(context, df_inputSheetACE, df_input_ModelSpecs, df_output_specs, df_timelines)
        total_lines, context.lot, subSegmentName = SegmentCreator.header_matrix(context)
        return context
