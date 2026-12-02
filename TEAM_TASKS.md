# Team Responsibilities

The project was developed collaboratively by five team members. Each member was responsible for specific components, including implementation, review, testing, and integration.

## Responsibilities

| Student | Name | Main Responsibilities | Review and Testing |
|---|---|---|---|
| 1 | Fatima Alhajri | Data loading, validation, logging, configuration, and pipeline integration | Data loading and pipeline tests |
| 2 | Baraa Derbaa | Data cleaning and transaction preprocessing | Cleaning rules, regular expressions, and cleaning tests |
| 3 | Fatimah Alharbi | Exploratory data analysis, visualization, and Streamlit interface | Chart formatting, application functionality, and user interaction |
| 4 | Sarah Alshmrani | RFM analysis, feature engineering, preprocessing, and K-Means clustering | Outlier handling, model evaluation, and feature tests |
| 5 | Noura Alsultan | Results interpretation, customer profiles, marketing recommendations, prediction, summary, and export | Model evaluation, result visualization, and model tests |

## Team Collaboration

The team used GitHub to manage the project and coordinate individual contributions. Each member worked on a dedicated branch and submitted changes through pull requests. All team branches have been merged into the main branch.

| Team Member | GitHub Branch |
|---|---|
| Fatima Alhajri | `data-loading` |
| Baraa Derbaa | `data-cleaning` |
| Fatimah Alharbi | `eda-visualization` |
| Sarah Alshmrani | `feature-engineering` |
| Noura Alsultan | `results-export` |

## Function-Level Responsibilities

| File | Components | Responsible Student |
|---|---|---|
| `src/data_loader.py` | `_read_excel_all_sheets`, `_read_csv`, `load_raw_data`, `load_uploaded_file`, `standardize_columns`, `validate_data`, `load_and_validate`, `create_sample`, `main` | Fatima Alhajri |
| `src/utils.py` | `SegmentationError`, `ConfigError`, `DataValidationError`, `InsufficientDataError`, `load_config`, `resolve_path`, `setup_logging`, `get_logger` | Fatima Alhajri |
| `src/cleaning.py` | `drop_duplicates`, `drop_missing_customer_id`, `remove_cancellations`, `remove_non_positive`, `remove_non_product_codes`, `clean_description`, `parse_invoice_dates`, `add_total_price`, `_build_steps`, `clean_data` | Baraa Derbaa |
| `src/cleaning.py` | `compute_outlier_caps`, `apply_outlier_caps` | Sarah Alshmrani |
| `src/eda.py` | `summary_statistics`, `country_revenue_share`, `plot_monthly_revenue`, `plot_top_countries`, `plot_top_products`, `plot_order_value_distribution`, `plot_orders_by_time`, `plot_rfm_distributions`, `plot_rfm_correlation`, `_shorten`, `build_eda_figures`, `save_figure` | Fatimah Alharbi |
| `src/features.py` | `compute_rfm`, `check_enough_customers`, `log_transform`, `transform_rfm`, `transform_new` | Sarah Alshmrani |
| `src/model.py` | `_fit_kmeans`, `evaluate_k_range`, `best_k_by_silhouette`, `train_kmeans`, `clustering_metrics` | Sarah Alshmrani |
| `src/model.py` | `segment_recommendations`, `plot_k_evaluation`, `plot_elbow`, `plot_silhouette`, `stability_check`, `cluster_profiles`, `_base_segment_name`, `name_segments`, `plot_clusters_pca`, `plot_snake`, `plot_segment_bars`, `rfm_quintile_segments`, `baseline_comparison`, `validate_rfm_input`, `predict_customer`, `save_model`, `load_model`, `SEGMENT_RECOMMENDATIONS` | Noura Alsultan |
| `src/pipeline.py` | `PipelineResult`, `_load_validate`, `_k_range`, `run_pipeline`, `close_figures`, `main` | Fatima Alhajri |
| `src/pipeline.py` | `_transform` | Sarah Alshmrani |
| `src/pipeline.py` | `build_summary`, `export_results` | Noura Alsultan |
| `app.py` | Streamlit application and interactive interface | Fatimah Alharbi |
| `config.yaml` | Project configuration and parameters | Fatima Alhajri |
| `tests/test_data_loader.py` | Data loading and validation tests | Fatima Alhajri |
| `tests/test_pipeline.py` | Pipeline integration tests | Fatima Alhajri |
| `tests/test_cleaning.py` | Data cleaning tests | Baraa Derbaa |
| `tests/test_features.py` | Feature engineering and preprocessing tests | Sarah Alshmrani |
| `tests/test_model.py` | Model functionality and evaluation tests | Noura Alsultan |

## Final Review and Testing

The following steps are used to verify the integrated project before submission:

1. Review the merged source code and project configuration.
2. Run all unit and integration tests using `python -m pytest -q`.
3. Execute the complete processing pipeline using `python -m src.pipeline`.
4. Launch the interactive application using `streamlit run app.py`.
5. Verify data processing, visualizations, clustering, customer prediction, and exported results.
6. Regenerate figures and screenshots and confirm that the documented results match the final implementation.
7. Review the project documentation and prepare the final submission.

All team members are responsible for understanding their assigned components and participating in the final review.

## AI Tool Disclosure

AI tools were used to support project development. Details of AI assistance, individual contributions, code reviews, modifications, and verification procedures are documented in the AI Usage Report.

The responsibilities listed above identify component ownership, including implementation, review, maintenance, and testing.