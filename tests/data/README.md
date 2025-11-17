# Test Data Files

This directory contains test data files for integration and performance testing of the DataFormulatorClient.

## Files

### CSV Files

#### `sales_small.csv` (100 rows, ~8 KB)
Sample sales data for basic integration tests.

**Schema:**
- `date` (string): Date in YYYY-MM-DD format
- `product` (string): Product name (Widget A/B/C)
- `revenue` (float): Revenue amount in USD
- `quantity` (integer): Units sold
- `region` (string): Sales region (North/South/East/West)

**Use Cases:**
- Basic file upload tests
- Quick transformation tests
- Schema validation tests

#### `sales_medium.csv` (1,000 rows, ~70 KB)
Medium-sized dataset for realistic testing.

**Schema:** Same as sales_small.csv

**Additional Products:** Gadget X, Gadget Y
**Additional Regions:** Central

**Use Cases:**
- Standard transformation tests
- Visualization generation tests
- Multi-turn refinement tests
- Performance baseline measurements

#### `sales_large.csv` (10,000 rows, ~700 KB)
Large dataset for performance and stress testing.

**Schema:** Same as sales_small.csv

**Additional Products:** Tool Z
**Additional Regions:** Northeast, Southeast
**Date Range:** 4 years (2020-2024)

**Use Cases:**
- Large file upload tests
- Performance benchmarking
- Connection pooling tests
- Memory stability tests
- Sustained load tests

### JSON Files

#### `products.json` (10 records, ~1 KB)
Product catalog data in JSON format.

**Schema:**
- `id` (integer): Product ID
- `name` (string): Product name
- `category` (string): Product category
- `price` (float): Product price in USD
- `stock` (integer): Current stock level
- `supplier` (string): Supplier name

**Use Cases:**
- JSON file upload tests
- Multiple data source tests
- Join/merge operations

## Data Generation

Test data was generated using the following criteria:
- **Realistic values**: Revenue correlates with quantity
- **Temporal patterns**: Data spans multiple years
- **Category distribution**: Multiple product types and regions
- **Random variation**: Realistic variation in sales patterns

## Regenerating Test Data

To regenerate the CSV files (if needed):

```bash
# Medium CSV (1000 rows)
python3 << 'EOF'
import csv
from datetime import datetime, timedelta
import random

products = ["Widget A", "Widget B", "Widget C", "Gadget X", "Gadget Y"]
regions = ["North", "South", "East", "West", "Central"]

rows = []
start_date = datetime(2024, 1, 1)

for i in range(1000):
    date = start_date + timedelta(days=i % 365)
    product = random.choice(products)
    quantity = random.randint(10, 50)
    revenue = round(quantity * random.uniform(40, 60), 2)
    region = random.choice(regions)

    rows.append({
        "date": date.strftime("%Y-%m-%d"),
        "product": product,
        "revenue": revenue,
        "quantity": quantity,
        "region": region
    })

with open("tests/data/sales_medium.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["date", "product", "revenue", "quantity", "region"])
    writer.writeheader()
    writer.writerows(rows)
EOF
```

## File Size Reference

| File | Rows | Size | Load Time (est.) |
|------|------|------|------------------|
| sales_small.csv | 100 | ~8 KB | <100ms |
| sales_medium.csv | 1,000 | ~70 KB | <500ms |
| sales_large.csv | 10,000 | ~700 KB | 1-3s |
| products.json | 10 | ~1 KB | <50ms |

## Notes

- All CSV files use UTF-8 encoding
- Headers are included in all CSV files
- Dates are in ISO 8601 format (YYYY-MM-DD)
- Currency values are in USD with 2 decimal places
- No missing/null values in test data (for simplicity)
