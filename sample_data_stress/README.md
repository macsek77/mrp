Stress test CSV input set with intentional shortages and capacity pressure.

Expected behavior:
- Higher `net_shortage` values in `exceptions.csv`.
- Larger procurement recommendations in `procurement_plan.csv`.
- Higher tardiness risk due to constrained work centers.

Quick run (heuristic):

python3 -c "from src.main import PipelineConfig, run_pipeline; print(run_pipeline(PipelineConfig(sales_orders_file='sample_data_stress/sales_orders.csv', purchase_orders_file='sample_data_stress/purchase_orders.csv', inventory_file='sample_data_stress/inventory.csv', items_file='sample_data_stress/items.csv', bom_file='sample_data_stress/bom.csv', routing_file='sample_data_stress/routing.csv', work_centers_file='sample_data_stress/work_centers.csv', output_dir='outputs_stress', scheduler_engine='heuristic')))"
