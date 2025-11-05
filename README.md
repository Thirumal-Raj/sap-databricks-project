# SAP BW to Databricks Migration Project

## 🎯 Project Overview
Enterprise-grade data migration from SAP BW/4HANA to Azure Databricks with Medallion Architecture and RAG-based AI chatbot.

**Architecture:** SAP BW → Azure Data Factory → ADLS Gen2 → Databricks (Bronze/Silver/Gold) → RAG Chatbot

## 📊 Data Generated
- **1,000** Materials (MARA, MAKT, MVKE, MARC)
- **500** Customers (KNA1, KNVV, KNB1)
- **200** GL Accounts (SKA1, SKB1)
- **10,000** Sales Orders (VBAK, VBAP)
- **8,000** Billing Documents (VBRK, VBRP)
- **24,000** AR Line Items (BSID, BSAD)

## 📁 Project Structure
```
sap-databricks-project/
├── sap_data_generator.py        # Data generation script
├── sap_synthetic_data/           # Generated SAP data (not in git)
│   ├── material_master.parquet
│   ├── customer_master.parquet
│   ├── gl_accounts.parquet
│   ├── sales_order_header.parquet
│   ├── sales_order_items.parquet
│   ├── billing_header.parquet
│   ├── billing_items.parquet
│   ├── ar_open_items.parquet
│   ├── ar_cleared_items.parquet
│   └── DATA_DICTIONARY.csv
├── databricks_notebooks/         # Databricks implementation (coming soon)
│   ├── 01_bronze_ingestion.py
│   ├── 02_silver_transformation.py
│   ├── 03_gold_dimensional.py
│   └── 04_rag_chatbot.py
├── adf_pipelines/                 # Azure Data Factory pipelines (coming soon)
└── README.md
```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip3 install pandas numpy faker pyarrow
```

### 2. Generate SAP Data
```bash
python3 sap_data_generator.py
```

### 3. Upload to Azure ADLS
```bash
# Configure Azure CLI
az login

# Run upload script (coming soon)
./upload_to_azure.sh
```

## 🏗️ Architecture

### Data Flow
```
┌─────────────────────┐
│  SAP BW/4HANA       │
│  - 0SD_O01/O02/O03  │
│  - 0FI_AR_4         │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Azure Data Factory  │
│  - Incremental Load │
│  - CDC Processing   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   ADLS Gen2         │
│  - Landing Zone     │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Databricks         │
│  - Bronze Layer     │
│  - Silver Layer     │
│  - Gold Layer       │
│  - Unity Catalog    │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   RAG Chatbot       │
│  - Vector Search    │
│  - LangChain        │
│  - Natural Language │
└─────────────────────┘
```

### Medallion Architecture
- **Bronze:** Raw SAP data, no transformations
- **Silver:** Cleaned, deduplicated, validated
- **Gold:** Business-ready dimensional model (Star Schema)

## 📋 SAP Tables Covered

### Master Data
| Table | Description | Records |
|-------|-------------|---------|
| MARA, MAKT, MVKE, MARC | Material Master | 1,000 |
| KNA1, KNVV, KNB1 | Customer Master | 500 |
| SKA1, SKB1 | GL Accounts | 200 |

### SD Transactions (0SD_O01, 0SD_O03)
| Table | Description | Records |
|-------|-------------|---------|
| VBAK | Sales Order Header | 10,000 |
| VBAP | Sales Order Items | ~50,000 |
| VBRK | Billing Header | 8,000 |
| VBRP | Billing Items | ~40,000 |

### FI Transactions (0FI_AR_4)
| Table | Description | Records |
|-------|-------------|---------|
| BSID | AR Open Items | ~7,200 |
| BSAD | AR Cleared Items | ~16,800 |

## 🎯 Business Use Cases
1. **Order-to-Cash Analytics:** Track full lifecycle from sales order to payment
2. **Revenue Recognition:** Billing data linked to GL postings
3. **Customer Analytics:** Payment behavior, credit risk, DSO analysis
4. **Sales Performance:** Product-wise, region-wise revenue analysis
5. **AI-Powered Insights:** Natural language queries via RAG chatbot

## 🔧 Technology Stack
- **Data Generation:** Python (Pandas, NumPy, Faker)
- **Storage:** Azure Data Lake Storage Gen2
- **Processing:** Azure Databricks (PySpark)
- **Orchestration:** Azure Data Factory
- **Governance:** Unity Catalog
- **AI/ML:** LangChain, OpenAI, Vector Search

## 📝 Next Steps
- [ ] Generate synthetic SAP data
- [ ] Upload to ADLS Gen2
- [ ] Set up Unity Catalog
- [ ] Build Bronze layer
- [ ] Build Silver layer
- [ ] Build Gold dimensional model
- [ ] Implement RAG chatbot

## 👤 Author
Data Engineering Portfolio Project
SAP BW → Modern Data Stack Migration

## 📄 License
This is a portfolio/learning project. Synthetic data only - not for production use.
