Sample CSV input set for the production planning pipeline.

Files:
- sales_orders.csv
- purchase_orders.csv
- inventory.csv
- items.csv
- bom.csv
- routing.csv
- work_centers.csv

Quick run example from project root:

python3 -c "from src.main import PipelineConfig, run_pipeline; print(run_pipeline(PipelineConfig(sales_orders_file='sample_data/sales_orders.csv', purchase_orders_file='sample_data/purchase_orders.csv', inventory_file='sample_data/inventory.csv', items_file='sample_data/items.csv', bom_file='sample_data/bom.csv', routing_file='sample_data/routing.csv', work_centers_file='sample_data/work_centers.csv', output_dir='outputs', scheduler_engine='heuristic')))"
