"""
Model exported as python.
Name : Hydro network
Group : Distribution analysis
With QGIS : 31609
"""

import processing
from qgis.core import QgsProcessing
from qgis.core import QgsProcessingAlgorithm
from qgis.core import QgsProcessingMultiStepFeedback
from qgis.core import QgsProcessingParameterNumber
from qgis.core import QgsProcessingParameterRasterLayer
from qgis.core import QgsProcessingParameterVectorDestination


class HydroNetwork(QgsProcessingAlgorithm):

    def initAlgorithm(self, config=None):
        self.addParameter(QgsProcessingParameterRasterLayer('DigitalElevationModelDEM', 'Digital Elevation Model (DEM)',
                                                            defaultValue=None))
        self.addParameter(
            QgsProcessingParameterNumber('Watershedsize', 'Watershed size', type=QgsProcessingParameterNumber.Type.Double,
                                         defaultValue=None))
        self.addParameter(QgsProcessingParameterVectorDestination('HydroNetwork', 'Hydro network',
                                                                  type=QgsProcessing.SourceType.TypeVectorAnyGeometry,
                                                                  createByDefault=True, defaultValue=None))

    def processAlgorithm(self, parameters, context, model_feedback):
        # Use a multi-step feedback, so that individual child algorithm progress reports are adjusted for the
        # overall progress through the model
        feedback = QgsProcessingMultiStepFeedback(2, model_feedback)
        results = {}
        outputs = {}

        # Elementos totales de red
        alg_params = {
            '-4': False,
            '-a': False,
            '-b': False,
            '-m': False,
            '-s': False,
            'GRASS_RASTER_FORMAT_META': '',
            'GRASS_RASTER_FORMAT_OPT': '',
            'GRASS_REGION_CELLSIZE_PARAMETER': 0,
            'GRASS_REGION_PARAMETER': None,
            'blocking': None,
            'convergence': 5,
            'depression': None,
            'disturbed_land': None,
            'elevation': parameters['DigitalElevationModelDEM'],
            'flow': None,
            'max_slope_length': None,
            'memory': 300,
            'threshold': parameters['Watershedsize'],
            'stream': QgsProcessing.TEMPORARY_OUTPUT
        }
        outputs['ElementosTotalesDeRed'] = processing.run('grass7:r.watershed', alg_params, context=context,
                                                          feedback=feedback, is_child_algorithm=True)

        feedback.setCurrentStep(1)
        if feedback.isCanceled():
            return {}

        # r.to.vect
        alg_params = {
            '-b': False,
            '-s': False,
            '-t': False,
            '-v': False,
            '-z': False,
            'GRASS_OUTPUT_TYPE_PARAMETER': 0,
            'GRASS_REGION_CELLSIZE_PARAMETER': 0,
            'GRASS_REGION_PARAMETER': None,
            'GRASS_VECTOR_DSCO': '',
            'GRASS_VECTOR_EXPORT_NOCAT': False,
            'GRASS_VECTOR_LCO': '',
            'column': 'value',
            'input': outputs['ElementosTotalesDeRed']['stream'],
            'type': 0,
            'output': parameters['HydroNetwork']
        }
        outputs['Rtovect'] = processing.run('grass7:r.to.vect', alg_params, context=context, feedback=feedback,
                                            is_child_algorithm=True)
        results['HydroNetwork'] = outputs['Rtovect']['output']
        return results

    def name(self):
        return 'Hydro network'

    def displayName(self):
        return 'Hydro network'

    def group(self):
        return 'Dispersion'

    def groupId(self):
        return 'Dispersion'

    def shortHelpString(self):
        return """<html><body><h2>Algorithm description</h2>
<p>Create a hydrological network.</p>
<h2>Input parameters</h2>
<h3>Digital Elevation Model (DEM)</h3>
<p>Digital Elevation Model (DEM).</p>
<h3>Watershed size</h3>
<p>Watershed size.</p>
<h2>Outputs</h2>
<h3>Hydro network</h3>
<p>Hydro network</p>
<br><p align="right">Algorithm author: Roberto Matellanes</p></body></html>"""

    def createInstance(self):
        return HydroNetwork()
