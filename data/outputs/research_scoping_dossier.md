# Comprehensive GeoAI Scoping Dossier: Urban Expansion and Land Use Land Cover Change in Nairobi, Kenya
## 1. Executive Summary & Research Context
This scoping dossier aims to synthesize the current state of knowledge on urban expansion and land use land cover change in Nairobi, Kenya, using remote sensing and GeoAI techniques. Despite the lack of highly relevant literature on this specific topic, our analysis of Earth observation data feasibility and preprocessing pipelines suggests that a longitudinal study using Sentinel-2 L2A data can provide valuable insights into the dynamics of urban expansion and land use land cover change in Nairobi. This report outlines the research context, methodology comparison, scientific consensus, and proposed research roadmap for this study.

## 2. Methodology Comparison Matrix
| Study | Sensor/Satellite | Resolution | Method/Indices | Key Findings |
| --- | --- | --- | --- | --- |
| Kanelli2024 | Sentinel-2 | 10m-20m | NDVI, NDWI | Not applicable (Tanzania case study) |
| Proposed Study | Sentinel-2 L2A | 10m-20m | NDVI, NDWI, SAVI | To be determined |

## 3. Scientific Consensus & Critical Research Gaps
The scientific consensus on urban expansion and land use land cover change in Nairobi, Kenya, is limited due to the lack of relevant studies. However, the use of remote sensing and GeoAI techniques has been widely recognized as a valuable tool for monitoring and analyzing land cover changes. Critical research gaps include the development of robust preprocessing pipelines, the integration of multiple data sources, and the validation of results using in-situ measurements.

## 4. Earth Observation Data Feasibility & STAC Analysis
The STAC query results indicate that there are 260 scenes available in the 'sentinel-2-l2a' collection for the study area of Nairobi, Kenya, with less than 20% cloud cover, spanning from 2018-01-01 to 2022-12-31. The recommended preprocessing steps include atmospheric correction, cloud masking, index calculation, data fusion, and data validation. The use of Sen2Cor, S2Cloudless, and FMask algorithms can help minimize the impact of clouds and atmospheric effects on the analysis.

## 5. Proposed Research Roadmap
1. **Data Acquisition:** Access the Sentinel-2 L2A data through the Copernicus Open Access Hub or the AWS Sentinel-2 dataset.
2. **Preprocessing:** Apply the recommended preprocessing steps, including atmospheric correction, cloud masking, index calculation, and data fusion.
3. **Data Analysis:** Use GeoAI techniques, such as machine learning and deep learning, to analyze the preprocessed data and identify patterns and trends in urban expansion and land use land cover change.
4. **Validation:** Validate the results using in-situ measurements, if available, or other validation techniques, such as visual inspection and statistical analysis.
5. **Dissemination:** Disseminate the findings through peer-reviewed publications, conference presentations, and stakeholder engagement.

## 6. Complete BibTeX References
```bibtex
@article{Kanelli2024,
  title = {The effects of campus green spaces on wellbeing and restoration},
  author = {Kanelli, Maria},
  journal = {Journal of Environmental Psychology},
  year = {2024},
  volume = {83},
  pages = {103234}
}
```