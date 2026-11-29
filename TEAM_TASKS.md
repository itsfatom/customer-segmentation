# Team starter: original proposed division

This is an intentionally incomplete revision of the existing AI-assisted project. Assignments are planned implementation tasks, not a record of past authorship. Each student must implement her own TODOs, review the retained AI-assisted portions, and report actual contributions and assistance.

## Responsibilities

| Student | Name | Implementation scope | Review/support |
|---|---|---|---|
| 1 | Fatima Alhajri | Data loading, validation, basic logging and integration (data_loader.py, utils.py, pipeline.py) | Configuration, caching, logging scaffolding; test_data_loader.py, test_pipeline.py |
| 2 | Baraa Derbaa | Transaction cleaning (cleaning.py) | Regex portions; test_cleaning.py |
| 3 | Fatimah Alharbi | EDA and visualization (eda.py) | Retained Streamlit interface (AI-assisted), chart formatting |
| 4 | Sarah Alshmrani | RFM, feature engineering and preprocessing (features.py, pipeline._transform) | Outlier capping in cleaning.py and AI-assisted K-Means training/evaluation in model.py; test_features.py |
| 5 | Noura Alsultan | Results interpretation, profiles, recommendations, input validation, result charts, summary and export (model.py, pipeline.py) | Retained advanced results methods and serialization; test_model.py |

## How to work

1. Create your own branch from the new repository main branch.
2. Implement your assigned TODO blocks. Remove NotImplementedError guards only when replacing them with working code. In mixed functions, replace every TODO block while preserving the marked AI-assisted logic and necessary variable definitions.
3. Run your assigned tests with `python -m pytest tests/test_<module>.py -q`. Integration tests depend on other students completing their functions.
4. Commit your actual changes and open a pull request; coordinate edits to shared files.
5. After merging, run `python -m pytest -q`, `python -m src.pipeline`, and `streamlit run app.py`. Regenerate results and screenshots.

Configuration, custom exceptions, path resolution, logger initialization, CLI entry point, app and original tests are retained as scaffolding to preserve interfaces and enable test collection. Path resolution is retained because logging calls it during imports; Student 1 should review it. Original figures and numerical results are historical references, not results of the unfinished starter.

## Function-level map

| File | Component | Assigned student | Starter status |
|---|---|---|---|
| `src/data_loader.py` | `_read_excel_all_sheets` | Fatima Alhajri | Student implementation TODO |
| `src/data_loader.py` | `_read_csv` | Fatima Alhajri | Student implementation TODO |
| `src/data_loader.py` | `load_raw_data` | Fatima Alhajri | Mixed: student TODO + AI-assisted retained |
| `src/data_loader.py` | `load_uploaded_file` | Fatima Alhajri | AI-assisted retained |
| `src/data_loader.py` | `standardize_columns` | Fatima Alhajri | Student implementation TODO |
| `src/data_loader.py` | `validate_data` | Fatima Alhajri | Student implementation TODO |
| `src/data_loader.py` | `load_and_validate` | Fatima Alhajri | Student implementation TODO |
| `src/data_loader.py` | `create_sample` | Fatima Alhajri | Student implementation TODO |
| `src/data_loader.py` | `main` | Fatima Alhajri | Student implementation TODO |
| `src/utils.py` | `SegmentationError` | Fatima Alhajri | AI-assisted retained |
| `src/utils.py` | `ConfigError` | Fatima Alhajri | AI-assisted retained |
| `src/utils.py` | `DataValidationError` | Fatima Alhajri | AI-assisted retained |
| `src/utils.py` | `InsufficientDataError` | Fatima Alhajri | AI-assisted retained |
| `src/utils.py` | `load_config` | Fatima Alhajri | AI-assisted retained |
| `src/utils.py` | `resolve_path` | Fatima Alhajri | AI-assisted retained |
| `src/utils.py` | `setup_logging` | Fatima Alhajri | AI-assisted retained |
| `src/utils.py` | `get_logger` | Fatima Alhajri | AI-assisted retained |
| `src/cleaning.py` | `drop_duplicates` | Baraa Derbaa | Student implementation TODO |
| `src/cleaning.py` | `drop_missing_customer_id` | Baraa Derbaa | Student implementation TODO |
| `src/cleaning.py` | `remove_cancellations` | Baraa Derbaa | Student implementation TODO |
| `src/cleaning.py` | `remove_non_positive` | Baraa Derbaa | Student implementation TODO |
| `src/cleaning.py` | `remove_non_product_codes` | Baraa Derbaa | Mixed: student TODO + AI-assisted retained |
| `src/cleaning.py` | `clean_description` | Baraa Derbaa | Mixed: student TODO + AI-assisted retained |
| `src/cleaning.py` | `parse_invoice_dates` | Baraa Derbaa | Student implementation TODO |
| `src/cleaning.py` | `add_total_price` | Baraa Derbaa | Student implementation TODO |
| `src/cleaning.py` | `compute_outlier_caps` | Sarah Alshmrani | AI-assisted retained |
| `src/cleaning.py` | `apply_outlier_caps` | Sarah Alshmrani | AI-assisted retained |
| `src/cleaning.py` | `_build_steps` | Baraa Derbaa | Student implementation TODO |
| `src/cleaning.py` | `clean_data` | Baraa Derbaa | Student implementation TODO |
| `src/eda.py` | `summary_statistics` | Fatimah Alharbi | Student implementation TODO |
| `src/eda.py` | `country_revenue_share` | Fatimah Alharbi | Student implementation TODO |
| `src/eda.py` | `plot_monthly_revenue` | Fatimah Alharbi | Mixed: student TODO + AI-assisted retained |
| `src/eda.py` | `plot_top_countries` | Fatimah Alharbi | Mixed: student TODO + AI-assisted retained |
| `src/eda.py` | `plot_top_products` | Fatimah Alharbi | Mixed: student TODO + AI-assisted retained |
| `src/eda.py` | `plot_order_value_distribution` | Fatimah Alharbi | Mixed: student TODO + AI-assisted retained |
| `src/eda.py` | `plot_orders_by_time` | Fatimah Alharbi | Student implementation TODO |
| `src/eda.py` | `plot_rfm_distributions` | Fatimah Alharbi | Mixed: student TODO + AI-assisted retained |
| `src/eda.py` | `plot_rfm_correlation` | Fatimah Alharbi | Student implementation TODO |
| `src/eda.py` | `_shorten` | Fatimah Alharbi | Student implementation TODO |
| `src/eda.py` | `build_eda_figures` | Fatimah Alharbi | Student implementation TODO |
| `src/eda.py` | `save_figure` | Fatimah Alharbi | Student implementation TODO |
| `src/features.py` | `compute_rfm` | Sarah Alshmrani | Student implementation TODO |
| `src/features.py` | `check_enough_customers` | Sarah Alshmrani | Student implementation TODO |
| `src/features.py` | `log_transform` | Sarah Alshmrani | AI-assisted retained |
| `src/features.py` | `transform_rfm` | Sarah Alshmrani | Mixed: student TODO + AI-assisted retained |
| `src/features.py` | `transform_new` | Sarah Alshmrani | Student implementation TODO |
| `src/model.py` | `segment_recommendations` | Noura Alsultan | Student implementation TODO |
| `src/model.py` | `_fit_kmeans` | Sarah Alshmrani | AI-assisted retained |
| `src/model.py` | `evaluate_k_range` | Sarah Alshmrani | AI-assisted retained |
| `src/model.py` | `best_k_by_silhouette` | Sarah Alshmrani | AI-assisted retained |
| `src/model.py` | `plot_k_evaluation` | Noura Alsultan | Student implementation TODO |
| `src/model.py` | `plot_elbow` | Noura Alsultan | Student implementation TODO |
| `src/model.py` | `plot_silhouette` | Noura Alsultan | Student implementation TODO |
| `src/model.py` | `train_kmeans` | Sarah Alshmrani | AI-assisted retained |
| `src/model.py` | `clustering_metrics` | Sarah Alshmrani | AI-assisted retained |
| `src/model.py` | `stability_check` | Noura Alsultan | AI-assisted retained |
| `src/model.py` | `cluster_profiles` | Noura Alsultan | Mixed: student TODO + AI-assisted retained |
| `src/model.py` | `_base_segment_name` | Noura Alsultan | Student implementation TODO |
| `src/model.py` | `name_segments` | Noura Alsultan | AI-assisted retained |
| `src/model.py` | `plot_clusters_pca` | Noura Alsultan | AI-assisted retained |
| `src/model.py` | `plot_snake` | Noura Alsultan | Student implementation TODO |
| `src/model.py` | `plot_segment_bars` | Noura Alsultan | Student implementation TODO |
| `src/model.py` | `rfm_quintile_segments` | Noura Alsultan | AI-assisted retained |
| `src/model.py` | `baseline_comparison` | Noura Alsultan | AI-assisted retained |
| `src/model.py` | `validate_rfm_input` | Noura Alsultan | Student implementation TODO |
| `src/model.py` | `predict_customer` | Noura Alsultan | AI-assisted retained |
| `src/model.py` | `save_model` | Noura Alsultan | AI-assisted retained |
| `src/model.py` | `load_model` | Noura Alsultan | AI-assisted retained |
| `src/model.py` | `SEGMENT_RECOMMENDATIONS` | Noura Alsultan | Student implementation TODO |
| `src/pipeline.py` | `PipelineResult` | Fatima Alhajri | AI-assisted retained |
| `src/pipeline.py` | `_load_validate` | Fatima Alhajri | Student implementation TODO |
| `src/pipeline.py` | `_transform` | Sarah Alshmrani | Student implementation TODO |
| `src/pipeline.py` | `_k_range` | Fatima Alhajri | Student implementation TODO |
| `src/pipeline.py` | `build_summary` | Noura Alsultan | Student implementation TODO |
| `src/pipeline.py` | `export_results` | Noura Alsultan | Mixed: student TODO + AI-assisted retained |
| `src/pipeline.py` | `run_pipeline` | Fatima Alhajri | AI-assisted retained |
| `src/pipeline.py` | `close_figures` | Fatima Alhajri | AI-assisted retained |
| `src/pipeline.py` | `main` | Fatima Alhajri | AI-assisted retained |
| `app.py` | Entire Streamlit interface | Fatimah Alharbi | AI-assisted retained; review and test |
| `config.yaml` | YAML configuration | Fatima Alhajri | AI-assisted retained; review and test |
| `tests/test_data_loader.py` | Acceptance tests | Fatima Alhajri | AI-assisted retained; review and test |
| `tests/test_pipeline.py` | Acceptance tests | Fatima Alhajri | AI-assisted retained; review and test |
| `tests/test_cleaning.py` | Acceptance tests | Baraa Derbaa | AI-assisted retained; review and test |
| `tests/test_features.py` | Acceptance tests | Sarah Alshmrani | AI-assisted retained; review and test |
| `tests/test_model.py` | Acceptance tests | Noura Alsultan | AI-assisted retained; review and test |
